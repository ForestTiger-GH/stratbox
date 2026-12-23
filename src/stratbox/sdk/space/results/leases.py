"""Independent goal proofs and scoped access to retained logical outputs."""
from __future__ import annotations

from contextlib import ExitStack
from dataclasses import dataclass
from threading import RLock

from stratbox.actions.preparation.goals import PORTS
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.statistical import StatisticalTable


def identity(port, value):
    if port == 'offer':
        return fingerprint(value.descriptor)
    return fingerprint(value)


def goal_row(ctx, output, ordinal):
    key = output.goal
    route, goal = ctx.routes[key], ctx.goals[key]
    indices = (output.value, *output.writes)
    errors = [ctx.failures[i] for i in indices if i in ctx.failures]
    states = {state for state, _ in errors}
    state = next((name for name in ('unknown', 'failed', 'cancelled', 'blocked', 'partial')
                  if name in states), 'failed' if errors else 'succeeded')
    ports = ctx.values.get(output.value, {})
    if key in ctx.withdrawn:
        ports = {}
        if state != 'unknown':
            state = 'cancelled'
    accepted = {k: ports[k] for k in PORTS.get(goal.result, ports) if k in ports}
    hashes = {k: identity(k, v) for k, v in accepted.items()}
    from ..execution.producers import written_refs
    refs = written_refs(ctx, output)
    if refs and all(i not in ctx.failures for i in output.writes):
        accepted['group'] = refs
    assessment = accepted.get('assessment')
    status = 'verified' if state == 'succeeded' else state
    step = ctx.graph.steps[output.value]
    row = dict(goal_id=key, ordinal=ordinal, target=goal.target, issue=route.demand.issue,
               operation=goal.action or step.action or step.kind, output=goal.result or 'value',
               variant=route.entrance.case if route.entrance else step.kind, status=status,
               outcome=state, diagnostics=[code for _, code in errors], ports=hashes,
               assessment_status=getattr(assessment, 'status', None),
               select=list(goal.select or ()), checks=list(route.demand.checks), mask=list(route.mask),
               properties=list(route.demand.properties), regions=list(route.demand.regions),
               writes=list(goal.retain), group_complete='group' in accepted,
               primary_keys=[r.key for r in refs if r.role == goal.result],
               group_keys=[r.key for r in refs])
    # A records goal exposes the dataset alone. Preserve the table's proof
    # after its lease expires and count restricted data independently of success.
    dataset = accepted.get('dataset')
    if route.demand.calculation and dataset is not None:
        row["assessment_status"] = dataset.assessment.status
    if route.demand.codec and route.demand.table:
        row.update(table=route.demand.table, periods=list(route.demand.periods),
                   edition=ports.get('source_hash') or route.demand.edition)
        evidence = ports.get('assessment') or getattr(dataset, 'assessment', None)
        if evidence is not None:
            row['assessment_status'] = evidence.status
    if route.demand.table and isinstance(dataset, StatisticalTable):
        coverage = dataset.coverage
        row.update(table=dataset.table, edition=dataset.edition, selection_id=coverage.scope,
                   periods=list(route.demand.periods), pending_controls=list(coverage.pending_controls))
        if row['assessment_status'] in (None, 'complete'):
            row['assessment_status'] = ('complete' if coverage.complete else
                                        'partial' if coverage.expected is not None else 'unknown')
    return row, accepted, refs


@dataclass(frozen=True)
class GoalResult:
    _result: object
    _row: dict

    @property
    def outcome(self):
        return self._row['outcome']

    @property
    def assessment(self):
        if self.accepted('assessment'):
            return self.output('assessment')
        if self.accepted('dataset'):
            dataset = self.output('dataset')
            return getattr(dataset, 'assessment', getattr(dataset, 'coverage', None))
        return None

    @property
    def diagnostics(self):
        return tuple(self._row['diagnostics'])

    def accepted(self, port):
        if port == 'group':
            return self._row['group_complete']
        with self._result._lock:
            values = self._result._live.get(self._row['goal_id'], {})
            return port in values and not (port == 'offer' and values[port].closed)

    def uses(self, port):
        """Read durable proof rows after the transient value has expired."""
        return tuple(item for item in self._result.output_uses(self._row['goal_id'])
                     if (item['key'] is not None if port == 'group'
                         else item['key'] is None and item['port'] == port))

    def output(self, port):
        with self._result._lock:
            if not self.accepted(port):
                if port in self._row['ports']:
                    raise ValueError('goals.expired_lease')
                raise KeyError(port)
            if port == 'group':
                return self._result.members(goal=self._row['goal_id'])
            value = self._result._live[self._row['goal_id']][port]
            if identity(port, value) != self._row['ports'][port]:
                raise ValueError('goals.changed_value')
            return value


class _Selection(tuple):
    """Preserve file iteration for existing store consumers, adding port-based selection."""

    def __new__(cls, owner, refs):
        instance = super().__new__(cls, refs)
        instance.owner = owner
        return instance

    def __call__(self, *ports):
        return select_ports(self.owner, ports)


class NamedResult:
    def __init__(self, base, values=None, lease=None):
        self._base, self._live = base, values or {}
        self._lease, self._lock = lease or ExitStack(), RLock()
        self._rows = {r['goal_id']: r for r in base.manifest['goals']}
        from .membership import Payloads
        self._payloads = Payloads(base.store.space_id, self._lease)

    def __getattr__(self, key):
        return getattr(self._base, key)

    def goal(self, key):
        return GoalResult(self, self._rows[key])

    @property
    def selection(self):
        return _Selection(self, self._base.selection)

    @property
    def closed(self):
        return self._lease is None

    def close(self):
        with self._lock:
            lease, self._lease = self._lease, None
            self._live.clear()
        if lease is not None:
            lease.close()

    def __enter__(self):
        if self.closed:
            raise ValueError('goals.expired_lease')
        return self

    def __exit__(self, *exc):
        self.close()


def select_ports(owner, ports):
    from .membership import members
    return members(owner._payloads, ((key, port, owner.goal(key).output(port)) for key, port in ports))


def delivery(ctx, goal):
    from stratbox.actions.preparation.goals import Members
    from .membership import members
    spec = goal.inputs['selection']
    selected = ctx.selection_cache.get(fingerprint(spec))
    if selected is None:
        if isinstance(spec, Members):
            values = ((ref.goal, ref.port, ctx.resolve(ref)) for ref in spec.refs)
            selection = members(ctx.payloads, values)
        else:
            selection = ctx.resolve(spec)
        selected = ctx.space.freeze(selection)
        ctx.selection_cache[fingerprint(spec)] = selected
    lease = ctx.space.offer(selected, operation=goal.action, checkpoint=ctx.run.check_cancelled,
                            **goal.parameters)
    return {'offer': ctx.lease.enter_context(lease)}
