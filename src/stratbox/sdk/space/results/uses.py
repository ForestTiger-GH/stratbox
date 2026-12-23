"""One output relation per requested use, independently of physical deduplication."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import asdict, dataclass

from stratbox.sdk._requests import logical, request_digest
from stratbox.shared.data.space.pins import MemberPin


@dataclass(frozen=True, slots=True)
class OutputUse:
    goal_id: str
    child: tuple[int, ...]
    operation: str
    case: str
    scope: str
    unit: str
    port: str
    position: str | None
    purpose: str
    key: str | None
    sha256: str
    origin: str
    group: str
    parent: str | None = None

    def __post_init__(self):
        if (self.purpose not in {'primary', 'supporting', 'intermediate', 'evidence', 'diagnostic'}
                or not self.goal_id or not self.operation or not self.port
                or any(type(i) is not int or i < 0 for i in self.child)):
            raise ValueError('Invalid goal output relation.')


def _purpose(ref, roles):
    role = roles.get(ref.relative_path)
    if role in {'metadata', 'marker', 'evidence'} or (
            ref.role == 'technical' and ref.member.endswith('.preservation.json')):
        return 'evidence'
    if role in {'diagnostic', 'report'}:
        return 'diagnostic'
    if role == 'supporting':
        return 'supporting'
    return None


def _port(ref, purpose):
    if ref.role == 'readables':
        return 'publication'
    if ref.role == 'technical':
        return 'evidence_reference' if purpose == 'evidence' else 'csv_reference'
    if ref.role == 'records':
        return ref.member.partition('/')[0] if ref.metadata.get('tables') else 'dataset'
    if ref.role == 'wiki':
        return 'member'
    return 'original'


def _objective(task, request, refs):
    if task in {'operation.series.extract_any', 'operation.records.extract_group',
                'scenario.series.refresh'}:
        return 'wiki' if request.get('product') else 'records'
    if task in {'operation.dbf.export_csv', 'dbf_csv'}:
        return 'technical'
    if task in {'operation.series.acquire', 'operation.material.acquire', 'operation.material.receive'}:
        # Managed normalization chooses a role for each source and purpose.
        if request.get('representation'):
            return request['representation']
        if len({ref.role for ref in refs}) > 1:
            raise ValueError('Acquisition requires an explicit representation.')
        return refs[0].role if refs else 'originals'
    from stratbox.sdk.analytical.catalog import TASKS
    if task in TASKS:
        return TASKS[task].output
    roles = {ref.role for ref in refs}
    if len(roles) == 1:
        return next(iter(roles))
    if refs:
        raise ValueError('An output goal is required for a mixed selection.')
    return None


def _goal_uses(doc, goal, refs, by_key, origin):
    primary = tuple(goal.get('primary_keys', ()))
    if len(set(primary)) != len(primary) or not set(primary) <= by_key.keys():
        raise ValueError('Invalid primary member assignment.')
    ordered = [by_key[key] for key in primary]
    chosen = set(primary)
    bound = goal.get('group_keys', ())
    related = set(bound) if 'group_keys' in goal else None
    if related is not None and not chosen <= related:
        raise ValueError('Primary member outside the admitted group.')
    for ref in refs:
        if ref.key in chosen or related is not None and ref.key not in related:
            continue
        if (doc['task']['name'] != 'statistical.goals' and goal.get('target')
                and ref.metadata.get('target') not in {None, goal['target']}):
            continue
        if (doc['task']['name'] != 'statistical.goals' and goal.get('issue')
                and str(ref.metadata.get('issue')) != str(goal['issue'])):
            continue
        ordered.append(ref)
    for ref in ordered:
        pin = MemberPin.from_member(ref)
        purpose = _purpose(ref, doc['space_roles'])
        if pin.key in chosen:
            if purpose in {'evidence', 'diagnostic'} and goal.get('output') != purpose:
                raise ValueError('A companion cannot replace the requested result.')
            purpose = 'primary'
        elif not purpose:
            purpose = 'supporting' if pin.position == goal.get('output') else 'intermediate'
        group = request_digest([ref.space_id, ref.prefix, ref.revision, ref.build, ref.basis])
        yield asdict(OutputUse(str(goal['goal_id']), (), goal.get('operation') or doc['task']['name'],
            str(goal.get('variant') or goal.get('output') or 'direct'), doc['task']['run_id'],
            (f"{goal['ordinal']}/{ref.member}" if 'ordinal' in goal else ref.member),
            _port(ref, purpose), pin.position, purpose, pin.key, pin.sha256,
            origin, group, ref.parent_path))


def build_uses(doc, refs, children):
    task = doc['task']['name']
    origin = doc.get('reused_from') or doc['task']['run_id']
    if task == 'sources_batch':
        for child in children:
            slot = child.manifest['space_lineage']['ordinal']
            for row in child.output_uses():
                yield dict(row, child=[slot, *row['child']])
        return
    if 'value_proof' in doc:
        proof = doc['value_proof']
        for port, identity in proof['ports'].items():
            purpose = {'gaps': 'diagnostic', 'assessment': 'diagnostic',
                       'proof': 'evidence', 'evidence': 'evidence'}.get(port, 'primary')
            position = 'universe' if port in {'snapshot', 'slice'} else None
            yield asdict(OutputUse('result', (), proof['operation'], 'direct', doc['task']['run_id'],
                port, port, position, purpose, None, identity, origin, proof['request_digest']))
        return
    by_key = {ref.key: ref for ref in refs}
    if 'goals' in doc:
        for index, goal in enumerate(doc['goals']):
            # One goal may cover many issues. The ordered unit identifies each occurrence.
            if goal.get('ordinal', index) != index or not goal['goal_id']:
                raise ValueError('Invalid goal occurrence.')
            if task == 'statistical.goals':
                for port, identity in goal['ports'].items():
                    purpose = ('diagnostic' if port in {'assessment', 'diagnostics', 'gaps', 'unresolved'}
                               else 'evidence' if port in {'applications', 'claim', 'evidence'} else 'primary')
                    yield asdict(OutputUse(goal['goal_id'], (), goal['operation'], goal['variant'],
                        doc['task']['run_id'], str(index), port, None, purpose,
                        None, identity, origin, doc['witness']))
                yield from _goal_uses(doc, goal, refs, by_key, origin)
                continue
            if goal.get('status', 'verified') != 'verified':
                if goal.get('primary_keys'):
                    raise ValueError('Unverified primary result.')
                continue
            yield from _goal_uses(doc, goal, refs, by_key, origin)
        return
    request = doc.get('space_request') or {}
    role = _objective(task, request, refs)
    selected = request.get('select') or ()
    if isinstance(selected, str):
        selected = (selected,)
    primary = [r.key for r in refs if r.role == role and not _purpose(r, doc['space_roles'])
               and (not selected or r.member.partition('/')[0] in selected)]
    yield from _goal_uses(doc, dict(goal_id='result', output=role, primary_keys=primary),
                          refs, by_key, origin)


def primary_keys(rows):
    return list(dict.fromkeys(row['key'] for row in rows
                              if row['purpose'] == 'primary' and row['key'] is not None))


def bind_outputs(doc, refs, children):
    rows = logical(list(build_uses(doc, refs, children)))
    doc['output_uses'] = rows
    if 'batch_result_keys' in doc or doc['task']['name'] == 'sources_batch':
        doc['batch_result_keys'] = primary_keys(rows)
    if 'goal_result_keys' in doc and list(doc['goal_result_keys']) != primary_keys(rows):
        raise ValueError('Goal projection differs from its member assignments.')


def result_digest(doc):
    # The outer snapshot is content-addressed. Exclude its own ID to avoid recursion.
    # Roles are separately authenticated against the original names by the snapshot.
    return request_digest(logical({k: v for k, v in doc.items()
                                   if k not in {'space_snapshot', 'space_roles', 'output_uses'}}) |
                          {'output_uses': request_digest(doc['output_uses'])})


def check_outputs(doc, refs, snapshot):
    if result_digest(doc) != snapshot['metadata'].get('result_digest'):
        raise ValueError('Run differs from its verified inventory.')
    by_key = {r.key: r for r in refs}
    for row in doc['output_uses']:
        if not isinstance(row, Mapping):
            raise ValueError('Invalid output relation.')
        use = OutputUse(**row)
        if use.key is not None:
            ref = by_key.get(use.key)
            if ref is None or ref.sha256 != use.sha256 or ref.role != use.position:
                raise ValueError('A result use has lost its verified member.')
