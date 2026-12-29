"""Coordinate article receipts with the journal across independent durability boundaries."""
from hashlib import sha256
from uuid import uuid4

from stratbox.actions.model.targets import FeedTarget
from stratbox.shared.errors import StratboxError, StratboxValueError


def _change(store, head, job, status, **fields):
    return store.record_publication(dict(feed=head['feed'], sequence=head['sequence'],
        issue=job['issue'], generation=job['generation'], run_id=uuid4().hex,
        kind='release', status=status, **fields))


def _verified(space, ref, digest):
    if (ref.role != 'readables' or ref.sha256 != digest or not space.store.verify(ref)
            or sha256(space.read(ref)).hexdigest() != digest):
        raise StratboxValueError('evidence.commit_conflict')
    return ref


def _matching(space, feed, issue, digest):
    route = space.routes.resolve(feed, 'main')
    refs = space.store.list('readables', prefix=route.prefix)
    for ref in reversed(refs):
        if ref.metadata.get('target') == feed and ref.metadata.get('issue') == issue:
            if ref.sha256 == digest and ref.metadata.get('format') == 'md':
                return _verified(space, ref, digest)
            break
    return None


def _finish(store, space, head, job, ref, silent):
    _verified(space, ref, job['plan']['content_sha256'])
    return _change(store, head, job, 'saved', path=ref.relative_path, key=ref.key,
                   sha256=ref.sha256, space_id=ref.space_id, silent=silent)


def _one(box, store, space, feed, issue, silent):
    head = store.publication_state(feed)
    job = head['jobs'][issue]
    if job['status'] == 'writing':
        ref = _matching(space, feed, issue, job['plan']['content_sha256'])
        if ref:
            return _finish(store, space, head, job, ref, silent)
    with box.invoke('operation.publication.render_readable', target=FeedTarget(feed),
                    inputs={'issue': issue}) as result:
        result.require()
        document = result.output('document')
        if document['status'] != 'verified':
            return _change(store, head, job, 'needs_review', reason=document['reason'], silent=silent)
        content, digest = document['content'], document['content_sha256']
        if (document['format'] != 'md' or not content or sha256(content).hexdigest() != digest
                or document['issue_id'] != issue or document['source_url'] != job['url']
                or any(document[key] != job[key] for key in ('period', 'publication_date'))):
            raise StratboxValueError('publication.observation_scope_invalid')
        plan = dict(content_sha256=digest, source_sha256=document['source_sha256'],
                    annual=document['annual'])
    conflict = [other for other in head['jobs'].values() if other['issue'] != issue
                and other['period'] == job['period'] and other.get('digest')]
    if conflict:
        return _change(store, head, job, 'needs_review', reason='period_already_present', silent=silent)
    if job['status'] == 'writing' and job['plan']['content_sha256'] != digest:
        return _change(store, head, job, 'needs_review', reason='changed_during_recovery', silent=silent)
    staged = _change(store, head, job, 'writing', plan=plan, silent=silent)
    if staged['status'] != 'writing':
        return staged
    head = store.publication_state(feed)
    job = head['jobs'][issue]
    if head['sequence'] != staged['sequence']:
        return {'status': 'superseded'}
    ref = _matching(space, feed, issue, digest)
    if ref is None:
        leaf = f"{job['publication_date']}_{issue}.md"
        ref, = space.capture(feed, issue, role='readables', asset_id='main', members={leaf: content},
            metadata={'source_sha256': plan['source_sha256'], 'member_sha256': {leaf: digest},
                      'format': 'md', 'source_url': job['url'], 'period': job['period'],
                      'publication_date': job['publication_date'], 'annual': plan['annual']}, basis=digest)
    return _finish(store, space, head, job, ref, silent)


def drain(box, store, space, feed, *, limit, refresh, options):
    """Retry durable work even when listing access failed during this invocation."""
    head = store.publication_state(feed)
    jobs = head.get('jobs', {})
    active = [job for job in jobs.values() if not options or
              options['period_from'] <= job['period'] <= options['period_to']]
    priority = {'writing': 0, 'pending': 1, 'retry': 2, 'needs_review': 3, 'saved': 4}
    active.sort(key=lambda job: job['publication_date'], reverse=True)
    active.sort(key=lambda job: (priority[job['status']], job.get('last_attempt', '')))
    ready = [job for job in active if job['status'] in {'pending', 'retry', 'writing'}
             or refresh and job.get('reason') != 'conflicting_card']
    results = []
    for job in ready[:limit]:
        issue = job['issue']
        try:
            decision = _one(box, store, space, feed, issue, bool(options))
        except (StratboxError, OSError, ValueError) as error:
            fresh = store.publication_state(feed)
            current = fresh['jobs'][issue]
            code = getattr(error, 'code', type(error).__name__)
            if current['status'] == 'writing':
                # A durable file may precede the final journal receipt. Keep the plan.
                decision = {'status': 'writing', 'reason': code}
            else:
                decision = _change(store, fresh, current, 'retry', reason=code, silent=bool(options))
        saved = store.publication_state(feed)['jobs'][issue]
        results.append(dict(decision, issue=issue, path=saved.get('path'),
                            reason=saved.get('reason') or decision.get('reason', '')))
    return tuple(results)


def audit(space, head):
    """Verify stored bytes, visible aliases, periods and suspended work independently."""
    results = []
    for job in head.get('jobs', {}).values():
        state = job['status']
        if state == 'saved':
            try:
                ref = space.store.member(job['key'])
                _verified(space, ref, job['digest'])
                if ref.space_id != job['space_id'] or ref.relative_path != job['path']:
                    state = 'space_conflict'
                elif space.store.inspect_identity(job['path']).sha256 != job['digest']:
                    state = 'projection_conflict'
            except (StratboxError, OSError, ValueError, KeyError):
                state = 'check_failed'
        results.append(dict(issue=job['issue'], period=job['period'], status=state, path=job.get('path')))
    periods = {int(i['period'][:4])*12 + int(i['period'][-2:]) - 1
               for i in results if i['status'] == 'saved'}
    missing = tuple(f'{i//12:04}-{i%12+1:02}' for i in range(min(periods, default=0), max(periods, default=0)) if i not in periods)
    return dict(documents=tuple(results), missing_periods=missing)



def export(space, head, data_root, issues):
    """Use a separate data root and never replace an independently managed file."""
    import os
    from pathlib import Path
    from tempfile import NamedTemporaryFile

    root = Path(data_root).resolve()
    managed = Path(space.root).resolve()
    if managed.is_relative_to(root) or root.is_relative_to(managed):
        raise ValueError('Export requires a separate directory.')
    route = space.routes.resolve(head['feed'], 'main')
    base = root / 'readables' / route.prefix
    jobs = head.get('jobs', {})
    if isinstance(issues, str):
        issues = (issues,)
    keys = sorted(jobs if issues is None else set(issues))
    if not set(keys) <= jobs.keys():
        raise ValueError('Unknown publication ID.')
    receipts = []
    for issue in keys:
        job = jobs[issue]
        if job['status'] != 'saved':
            continue
        ref = _verified(space, space.store.member(job['key']), job['digest'])
        if (ref.space_id != job['space_id'] or ref.metadata.get('issue') != issue
                or ref.metadata.get('format') != 'md' or not space.store.is_current(ref)):
            raise ValueError('Release receipt conflict.')
        path = base / job['publication_date'][:4] / ref.member
        if (path.resolve() != path or not path.is_relative_to(root)
                or path.name != f"{job['publication_date']}_{issue}.md"):
            raise ValueError('Invalid release destination.')
        path.parent.mkdir(parents=True, exist_ok=True)
        other = path.with_suffix('.html')
        if other.exists() or other.is_symlink():
            raise FileExistsError(other)
        status = 'existing'
        if not path.exists():
            with NamedTemporaryFile(dir=path.parent, delete=False) as temp:
                staging = Path(temp.name)
                try:
                    temp.write(space.read(ref))
                    temp.flush()
                    os.fsync(temp.fileno())
                except BaseException:
                    temp.close()
                    staging.unlink(missing_ok=True)
                    raise
            try:
                # Create the visible name atomically, retaining any concurrent winner.
                os.link(staging, path)
                status = 'created'
            finally:
                staging.unlink(missing_ok=True)
        if path.is_symlink() or path.stat().st_size != ref.size or sha256(path.read_bytes()).hexdigest() != ref.sha256:
            raise FileExistsError(path)
        receipts.append(dict(issue=issue, status=status, path=str(path), sha256=ref.sha256))
    return tuple(receipts)
