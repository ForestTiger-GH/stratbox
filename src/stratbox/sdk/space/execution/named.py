"""Admit independent ready plans to the existing coordinator from the space writer."""
from __future__ import annotations

from collections import Counter, defaultdict, deque
from contextlib import ExitStack
from time import monotonic_ns, sleep

from stratbox.sdk.analytical.execution.progress import TaskCancelled
from ..planning.named import bind
from ..results.receipts import receipt
from .producers import Call, finish, prepare, substitute


class Execution:
    def __init__(self, space, run, graph, lease):
        self.space, self.run, self.graph, self.lease = space, run, graph, lease
        self.request = run.plan.arguments['request']
        self.goals = {g.key: g for g in self.request.goals}
        self.routes = {r.demand.key: r for r in graph.routes}
        self.outputs = {output.goal: output for output in graph.outputs}
        self.values, self.failures, self.live = {}, {}, {}
        from ..results.membership import Payloads
        self.payloads = Payloads(space.space_id, lease)
        self.selection_cache = {}
        self.calls, self.peak, self.released = Counter(), 0, 0
        self.started = monotonic_ns()
        self.measured = Counter()
        self.settled = 0
        self.causes = {}
        self.consumers, self.pending = defaultdict(list), {}
        self.ready, self.users = deque(), Counter()
        self.demand = Counter()
        for step in graph.steps:
            self.pending[step.index] = len(step.requires)
            if not step.requires:
                self.ready.append(step)
            for parent in step.requires:
                self.consumers[parent].append(step)
                self.users[parent] += 1
        for output in graph.outputs:
            for index in (output.value, *output.writes):
                self.users[index] += 1
                self.demand[index] += 1
        for step in reversed(graph.steps):
            self.demand.update(step.requires)
        self.withdrawn = set()

    def resolve(self, value):
        return substitute(self, value)

    def deliver(self, goal):
        from ..results.leases import delivery
        return delivery(self, goal)

    def _withdraw(self):
        for key in self.run.progress.withdrawn() - self.withdrawn:
            self.withdrawn.add(key)
            output = self.outputs[key]
            stack = [output.value, *output.writes]
            while stack:
                index = stack.pop()
                self.demand[index] -= 1
                if self.demand[index] == 0:
                    if index in self.live:
                        self.live[index][1][0].cancel()
                    stack.extend(self.graph.steps[index].requires)

    def _measure(self, step, value):
        """Count observed producer outputs once, regardless of logical fan-out."""
        if step.kind == 'fetch':
            materials = value.get('materials', ())
            self.measured['acquired_materials'] += len(materials)
            self.measured['acquired_bytes'] += sum(getattr(getattr(m, 'identity', None), 'size', 0)
                                                  for m in materials)
        elif step.kind in ('records', 'original'):
            route = self.routes[step.owner]
            if route.entrance and route.entrance.case in ('records', 'originals'):
                self.measured['opened_members'] += 1
                self.measured['opened_bytes'] += route.entrance.size
        elif step.kind == 'extract':
            if 'tables' in value:
                self.measured['extracted_tables'] += len(value['tables'])
                self.measured['extracted_csv_bytes'] += sum(len(b) for b in value['tables'].values())
            elif isinstance(value.get('dataset'), dict):
                self.measured['extracted_tables'] += len(value['dataset'])
            else:
                self.measured['extracted_tables'] += 1
        elif step.kind in ('project', 'calculate', 'align_group'):
            dataset = value.get('dataset')
            rows = dataset if isinstance(dataset, tuple) else getattr(dataset, 'rows', None)
            if isinstance(rows, (list, tuple)):
                self.measured[step.kind + '_rows'] += len(rows)

    def _done(self, step, value=None, failure=None):
        self.settled += 1
        if failure is not None:
            self.failures[step.index] = failure
            self.causes.setdefault(step.index, step.index)
        else:
            self._measure(step, value)
            if self.users[step.index]:
                self.values[step.index] = value
        for parent in step.requires:
            self.users[parent] -= 1
            if not self.users[parent]:
                self.values.pop(parent, None)
                self.released += 1
        # Submit a ready parser before the writer starts a sibling O commit.
        children = sorted(self.consumers[step.index], key=lambda s: not bool(s.action))
        for child in reversed(children):
            self.pending[child.index] -= 1
            if not self.pending[child.index]:
                # Prefer continuing an admitted occurrence to retaining a whole release in RAM.
                self.ready.appendleft(child)

    def _failed(self, step, error):
        from ..acquisition.failures import session_failed
        if session_failed(error):
            raise error
        state = ('cancelled' if isinstance(error, TaskCancelled) else getattr(error, 'outcome', 'failed'))
        code = str(getattr(error, 'code', '') or type(error).__name__)
        if isinstance(error, ValueError) and str(error).startswith(('goals.', 'space.', 'records.')):
            code = str(error).split(':')[0][:140]
        self._done(step, failure=(state, code))

    def _admit(self, step):
        if self.run.progress.cancelled or not self.demand[step.index]:
            return self._done(step, failure=('cancelled', 'goals.cancelled'))
        blocked = next((p for p in step.requires if p in self.failures), None)
        if blocked is not None:
            origin = self.causes[blocked]
            self.causes[step.index] = origin
            state, reason = self.failures[origin]
            if self.graph.steps[origin].owner != step.owner:
                state, reason = 'blocked', 'goals.prerequisite:' + str(origin) + ':' + reason
            return self._done(step, failure=(state, reason))
        try:
            self.calls[step.kind] += 1
            spec = prepare(self, step)
            if not isinstance(spec, Call):
                return self._done(step, value=spec)
            plan = self.box.prepare(step.action, target=spec.target, inputs=spec.inputs,
                                    parameters=dict(spec.parameters))
            stage = next((s.action_stage for s in plan.scopes
                          if s.scope_id == 'root' and s.action_stage), step.kind)
            ticket = self.run.begin_prepared(self.box, plan, stage, unit=step.owner)
            self.live[step.index] = spec, ticket
            self.peak = max(self.peak, len(self.live))
        except Exception as error:
            self._failed(step, error)

    def _settle(self, index):
        step = self.graph.steps[index]
        call, ticket = self.live.pop(index)
        try:
            value = self.run.finish_prepared(ticket, lambda result: finish(self, step, call, result))
        except Exception as error:
            self._failed(step, error)
        else:
            self._done(step, value=value)

    def drive(self, box):
        self.box = box
        try:
            while self.ready or self.live:
                self._withdraw()
                if self.ready and len(self.live) < self.request.window:
                    self._admit(self.ready.popleft())
                    continue
                ready = next((i for i, (_, ticket) in self.live.items() if ticket[0].done()), None)
                if ready is None:
                    # Only the writer waits. No Core worker waits on another submission.
                    sleep(0.002)
                else:
                    self._settle(ready)
        finally:
            for _, ticket in self.live.values():
                self.run.abort_prepared(ticket)
        self.run.progress.close_admission()
        self._withdraw()

    def complete(self):
        from ..results.leases import NamedResult, goal_row
        values, rows, members = {}, [], {}
        for ordinal, output in enumerate(self.graph.outputs):
            row, accepted, refs = goal_row(self, output, ordinal)
            for ref in refs:
                members[ref.key] = ref
            values[output.goal] = accepted
            rows.append(row)
        counts = Counter(row['outcome'] for row in rows)
        verified = counts['succeeded']
        status = ('unknown' if counts['unknown'] else
                  'cancelled' if self.run.progress.cancelled or counts['cancelled'] == len(rows) else
                  'succeeded' if verified == len(rows) else
                  'partial' if verified or any(values.values()) else 'failed')
        metrics = dict(joins=self.graph.joins, shared=self.graph.shared, released=self.released,
                       peak_actions=self.peak, admitted=dict(self.calls), eliminated=sum(
                           len(r.eliminated) for r in self.graph.routes),
                       retained_bytes=sum(ref.size for ref in members.values()),
                       scratch_bytes=sum(v['offer'].size for v in values.values() if 'offer' in v))
        metrics.update(logical_goals=len(rows), planned_steps=len(self.graph.steps),
                       admitted_steps=sum(self.calls.values()), settled_steps=self.settled, verified_goals=verified,
                       elapsed_ns=monotonic_ns() - self.started, observed=dict(self.measured),
                       failed_steps=len(self.failures), membership_decisions=len(self.selection_cache),
                       coordinator=self.run.progress.terminal_work())
        restricted = sum(row['assessment_status'] not in (None, 'complete') for row in rows)
        coverage = ('unknown' if status == 'unknown' else
                    'complete' if verified == len(rows) and not restricted else
                    'partial' if verified else 'none')
        doc = dict(goals=rows, witness=self.graph.witness, work=metrics,
                   outcome=dict(execution=status, expected=len(rows), verified=verified,
                                rejected=len(rows) - verified, restricted=restricted, coverage=coverage))
        if self.failures:
            doc['step_failures'] = [dict(step=index, producer=self.causes[index],
                                          state=state, diagnostic=diagnostic)
                                    for index, (state, diagnostic) in sorted(self.failures.items())]
        if status == 'unknown':
            doc['retry'] = 'reconcile_before_retry'
        base = receipt(self.space, self.run.plan.task, members.values(), manifest=doc, outcome=status)
        self.run.progress.finish(doc['outcome'], groups=dict(counts),
                                 confirmed={'goals': verified, 'files': len(members)})
        return NamedResult(base, values, self.lease.pop_all())


def execute(space, run):
    graph = bind(space, run.plan)
    if run.witness and graph.witness != run.witness:
        raise ValueError('space.binding_changed')
    with ExitStack() as lease:
        execution = Execution(space, run, graph, lease)
        with run.segment_session() as box:
            execution.drive(box)
        return execution.complete()
