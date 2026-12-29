"""Atomic publication heads alongside the canonical journal.

The ledger owns writer exclusion, capacity admission and recovery. Each new
head and its corresponding notification fact share one SQLite commit.
"""
from __future__ import annotations

from datetime import date, datetime, timezone
from hashlib import sha256
import json

from stratbox.shared.errors import StratboxValueError

SCHEMA = """
CREATE TABLE IF NOT EXISTS publication_heads(
    feed TEXT PRIMARY KEY, day TEXT, issue TEXT, status TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS publication_work(
    feed TEXT PRIMARY KEY, sequence INTEGER NOT NULL,
    payload BLOB NOT NULL, digest TEXT NOT NULL);
"""

MAX_HEAD_BYTES = 2 * 1024**2
MAX_JOBS = 1500


_READ = """SELECT h.feed,h.day,h.issue,h.status,w.sequence,w.payload,w.digest
FROM publication_heads h JOIN publication_work w ON h.feed=w.feed"""


def _digest(feed, day, issue, status, sequence, payload):
    prefix = json.dumps([feed, day, issue, status, sequence]).encode()
    return sha256(prefix + payload).hexdigest()


def _decode(row, tail):
    feed, day, issue, status, sequence, payload, digest = row
    if sequence < 1 or digest != _digest(*row[:-1]):
        raise StratboxValueError('evidence.ledger_corrupt')
    head = json.loads(payload)
    if head.get('event_sequence', 0) > tail:
        raise StratboxValueError('evidence.ledger_corrupt')
    head.update(feed=feed, sequence=sequence, status=status)
    if day:
        head['day'] = day
    if issue:
        head['issue'] = issue
    return head


def validate_heads(db, tail):
    size = 0
    for row in db.execute(_READ):
        _decode(row, tail)
        size += 1
    if any(db.execute('SELECT count(*) FROM ' + table).fetchone()[0] != size
           for table in ('publication_heads', 'publication_work')):
        raise StratboxValueError('evidence.ledger_corrupt')


def install_head(db, head, fact=None):
    """Replace one short status. Only a business change creates a journal fact."""
    feed = head['feed']
    head['sequence'] += 1
    if fact is not None:
        head['event_sequence'] = fact.sequence
    compact = (feed, head.get('day'), head.get('issue'), head.get('status', 'waiting'))
    work = {k: v for k, v in head.items() if k not in ('feed', 'day', 'issue', 'status', 'sequence')}
    payload = json.dumps(work, ensure_ascii=False, sort_keys=True, separators=(',', ':'),
                         allow_nan=False).encode()
    if len(payload) > MAX_HEAD_BYTES or len(head.get('jobs', {})) > MAX_JOBS:
        raise StratboxValueError('evidence.scan_limit')
    db.execute('INSERT INTO publication_heads VALUES(?,?,?,?) ON CONFLICT(feed) DO UPDATE SET '
               'day=excluded.day,issue=excluded.issue,status=excluded.status', compact)
    db.execute('INSERT OR REPLACE INTO publication_work VALUES(?,?,?,?)',
               (feed, head['sequence'], payload, _digest(*compact, head['sequence'], payload)))


def _date(head, observation):
    previous = head.get('day', '')
    day = observation['day']
    head['observed_day'] = day
    if not day or not observation['qualified']:
        return 'unknown', {}
    if day != date.fromisoformat(day).isoformat() or day > observation['today']:
        return 'unknown', {}
    if previous and day < previous:
        return ('superseded' if observation['sequence'] < head['sequence'] else 'date_regressed'), {}
    head.update(day=day, successful_at=head['attempted_at'], proof=observation['proof'])
    if previous == day:
        return 'unchanged', {'day': day}
    if not previous:
        return 'first_seen', {'day': day}
    return 'date_advanced', dict(previous_day=previous, day=day,
                                 item_count=observation['count'], title=observation['title'][:140],
                                 topics=tuple(observation['topics'][:4]),
                                 url=observation['url'])


def _release(head, update):
    issue = update['issue']
    job = head['jobs'][issue]
    if update.get('generation') != job['generation']:
        return 'superseded', {}
    job['last_attempt'] = head['attempted_at']
    status = update['status']
    if status in ('needs_review', 'retry'):
        job.update(status=status, reason=update['reason'])
        return status, {}
    if status == 'writing':
        job.update(status=status, plan=update['plan'])
        return status, {}
    if status != 'saved' or job['status'] != 'writing':
        raise StratboxValueError('evidence.commit_conflict')
    plan = job['plan']
    if plan['content_sha256'] != update['sha256']:
        raise StratboxValueError('evidence.commit_conflict')
    old = job.get('digest')
    job.update(status='saved', path=update['path'], digest=update['sha256'],
               key=update['key'], space_id=update['space_id'], annual=plan['annual'],
               source_sha256=plan['source_sha256'], saved_at=head['attempted_at'],
               generation=job['generation'] + 1, reason='')
    del job['plan']

    def order(item):
        key = item['issue']
        return item['publication_date'], item.get('publication_time', ''), int(key[1:])

    previous = head['jobs'].get(head.get('issue'))
    if not update.get('silent') and (previous is None or order(job) >= order(previous)):
        head.update(day=job['publication_date'], issue=issue)
    if old == job['digest']:
        return 'release_unchanged', {}
    if not job['notify'] or update.get('silent'):
        job['notify'] = True
        return 'release_initial', {}
    fields = dict(issue_id=issue, day=job['publication_date'], period=job['period'],
                  title=job['title'], url=job['url'], path=job['path'], format='md')
    return ('release_corrected' if old else 'release_saved'), fields


class PublicationJournal:
    def publication_summary(self, feed):
        with self._lock:
            row = self._db.execute('SELECT day,issue,status FROM publication_heads WHERE feed=?',
                                   (feed,)).fetchone()
            if row is None:
                return {'status': 'waiting'}
            return {k: v for k, v in zip(('day', 'issue', 'status'), row) if v is not None}

    def publication_state(self, feed):
        with self._lock:
            row = self._db.execute(_READ + ' WHERE h.feed=?', (feed,)).fetchone()
            return _decode(row, self._tail) if row else {'feed': feed, 'sequence': 0}

    def record_publication(self, update):
        """Re-read under the writer lock. A stale page cannot advance a cursor."""
        from stratbox.core.processing.publication_pages import advance
        feed = update['feed']
        with self._publication_owner():
            head = self.publication_state(feed)
            if update['kind'] != 'date' and update['sequence'] != head['sequence']:
                return dict(status='superseded', sequence=head['sequence'])
            self._before_mutation()
            regular = (update['kind'] != 'subscription' and not update.get('silent')
                       and update.get('window', 'regular') == 'regular')
            previous_attempt = head.get('attempted_at')
            if update['kind'] != 'subscription':
                head['attempted_at'] = datetime.now(timezone.utc).isoformat()
            if update['kind'] == 'subscription':
                identity = update['subscription_id']
                registrations = head.setdefault('subscriptions', {})
                if identity in registrations:
                    return registrations[identity]
                if len(registrations) >= 64:
                    raise StratboxValueError('evidence.scan_limit')
                entry = dict(id=identity, route=update['route'], start=update['start'])
                registrations[identity] = entry
                status, fields = 'subscribed', {}
            elif update['kind'] == 'date':
                status, fields = _date(head, update)
            elif update['kind'] == 'page':
                status, fields = advance(head, update)
            elif update['kind'] == 'release':
                status, fields = _release(head, update)
            elif update['kind'] == 'failure':
                status, fields = 'unavailable', {}
            else:
                raise StratboxValueError('evidence.query_invalid')
            if status in ('date_advanced', 'release_saved', 'release_corrected'):
                fields['publication_notice'] = True
            if not regular:
                if previous_attempt is None:
                    head.pop('attempted_at', None)
                else:
                    head['attempted_at'] = previous_attempt
            if regular and status not in ('superseded', 'writing'):
                # Keep the regular status independent of old retries, page scans
                # and silent historical imports.
                if update['kind'] == 'page':
                    head['coverage'] = status
                if update['kind'] == 'failure':
                    head['coverage'] = status
                if update['kind'] != 'release' or head.get('coverage') == 'window_complete':
                    head['status'] = status
                    head['reason'] = update.get('reason', '') or fields.get('reason', '')
                    if update['kind'] == 'release' and update['issue'] != head.get('issue'):
                        head['status'] = 'unchanged'
                    if head.get('coverage') == 'window_complete':
                        waiting = [job for job in head.get('jobs', {}).values()
                                   if job['status'] != 'saved' and job['publication_date'] >= head.get('day', '')]
                        if waiting:
                            latest = max(waiting, key=lambda job: job['publication_date'])
                            head['status'] = latest['status']
                        elif status == 'window_complete' and head.get('day'):
                            head['status'] = 'unchanged'
                    head['failures'] = (head.get('failures', 0) + 1 if status in
                        ('unknown', 'unavailable', 'date_regressed', 'coverage_incomplete') else 0)
            if fields.get('publication_notice'):
                self._append(kind='publication.' + status, run_id=update['run_id'],
                    scope_id=feed, command_id='command.publication.record', output_name='decision',
                    physical_work_id=None, attempt_id=None, data={'watch_id': feed, **fields},
                    reservation_id=None, publication_head=head)
            else:
                with self.ledger.transaction():
                    install_head(self._db, head)
            if status == 'subscribed':
                return entry
            return dict(status=status, sequence=head['sequence'], **fields)
