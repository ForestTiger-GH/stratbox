"""Resolve and confirm closed graph control uses before applying their decisions."""
from __future__ import annotations

from collections.abc import Mapping
from contextlib import ExitStack, contextmanager
from dataclasses import dataclass, replace

from stratbox.actions.model.parameters import ABSENT
from stratbox.actions.plan.models import CanonicalValueRef, ValueRef
from stratbox.core.execution.acceptance.index import exact_control_records
from stratbox.core.execution.admission.reliance import exact_positive_obligations
from stratbox.core.execution.context import _LockedMeter
from stratbox.core.execution.coordinator.synchronization import outside
from stratbox.core.execution.graph.expressions import append_control_path, project, scalar_equals
from stratbox.core.execution.inputs.canonical import restore_exact_inputs
from stratbox.core.execution.state.transitions import is_active, is_usable_completion
from stratbox.core.execution.values.owned import MAX_INPUT_VALUE_NODES
from stratbox.shared.data.codecs.identity import exact_fingerprint, fingerprint
from stratbox.shared.errors import StratboxError
from stratbox.shared.errors.context import reference_context
from stratbox.shared.errors.failures import ExecutionFailure


class ControlPending(Exception):
    """The source is still active, or this evaluation has lost its demand."""


class ControlFailure(ExecutionFailure):
    """A local refusal while determining or confirming graph control."""

    def __init__(self, kind, error):
        code = error.code
        if code == 'value.field_projection_required':
            code = 'graph.control_invalid'
        context = error.context or ({'kind': kind} if code == 'graph.control_invalid' else None)
        super().__init__(error.diagnostic or code, context=context,
            outcome=error.outcome, cause_refs=error.cause_refs)
        self.control_stage = ('admission.graph_control'
            if code.startswith(('qualification.', 'evidence.')) or code == 'graph.control_read_failed'
            else 'graph.control.' + kind)


def control_failure_stage(kind, error):
    return getattr(error, 'control_stage', 'graph.control.' + kind)


@dataclass(frozen=True, slots=True)
class ControlDecision:
    decision_id: str
    outcome: str
    selection: dict
    value: object = None
    bindings: tuple = ()


@dataclass(frozen=True, slots=True)
class _RejectedControl:
    code: str
    context: tuple
    cause_refs: tuple
    diagnostic: object
    failure_outcome: str
    outcome = 'rejected'

    @classmethod
    def from_failure(cls, failure):
        return cls(failure.code, tuple(failure.context.items()), failure.cause_refs[:32],
            failure.diagnostic, failure.outcome)

    def failure(self, kind):
        return ControlFailure(kind, ExecutionFailure(self.diagnostic or self.code,
            context=dict(self.context), cause_refs=self.cause_refs, outcome=self.failure_outcome))


@dataclass(frozen=True, slots=True)
class _Occurrence:
    binding: object
    value: object
    coordinates: dict
    accepted_uses: tuple


@dataclass(frozen=True, slots=True)
class _Operand:
    role: str
    source: object
    binding: object
    value: object
    basis: object
    occurrences: tuple[_Occurrence, ...]


def _limit(dimension, current, limit):
    return ExecutionFailure('graph.control_limit',
        context={'dimension': dimension, 'current': current, 'limit': limit})


class GraphControl:
    def __init__(self, *, values, records, scopes, evidence, reliance, pin, condition,
                 max_bytes, current, publish):
        self.values, self.records, self.scopes = values, records, scopes
        self.evidence, self.reliance, self.pin = evidence, reliance, pin
        self.condition, self.max_bytes = condition, max_bytes
        self.current, self.publish = current, publish

    def identity(self, value):
        return self.values.identity(value) or exact_fingerprint(value, max_nodes=MAX_INPUT_VALUE_NODES)

    def conditions(self, run, clauses, *, task=None, scope=None):
        for clause in clauses:
            decision = self.decide(run, task, scope=scope, kind='condition', site_id=clause.site_id,
                sources=(('condition', clause.source),),
                evaluate=lambda value: self._compare(value, clause.expected))
            if decision.outcome == 'false':
                return False
        return True

    @staticmethod
    def _compare(value, expected):
        result = scalar_equals(value, expected)
        return ('true' if result else 'false',
            {'matches': result, 'operator': 'equals', 'expected_identity': fingerprint(expected)}, None)

    def decide(self, run, task, *, kind, site_id, sources, evaluate, scope=None):
        task_id = task.descriptor.task_id if task is not None else None
        scope_id = scope.scope_id if scope is not None else None
        key = (kind, site_id)
        settled = run.control_result(key)
        if settled is not None:
            if not run.control_allowed(task_id=task_id, scope_id=scope_id):
                raise ControlPending
            if isinstance(settled, _RejectedControl):
                raise settled.failure(kind)
            run.note_control(settled.decision_id, task_id=task_id, scope_id=scope_id)
            return settled
        token = run.begin_control(key, task_id=task_id, scope_id=scope_id)
        if token is None:
            raise ControlPending
        decision_id = fingerprint(('graph/control', 1, run.run_id, run.plan.fingerprint, key))
        owner = 'control:' + decision_id
        restored, pins = {}, ExitStack()
        pins_closed = False

        def checkpoint():
            if not self.current(run, key, token):
                raise ControlPending

        try:
            checkpoint()
            operands = tuple(self._operand(run, role, source, kind, owner, restored, pins, checkpoint)
                for role, source in sources)
            outcome, selection, value = evaluate(*(operand.value for operand in operands))
            evidence, obligations = [], []
            for operand in operands:
                trace, required = self._describe(run, operand, kind, selection)
                evidence.append(trace)
                obligations.extend(required)
            cut = None
            if obligations:
                with self._read(checkpoint):
                    cut = self.reliance.admit_explicit(tuple(obligations))
            fact = self.publish(run, key, token, task=task, scope_id=scope_id, decision_id=decision_id,
                site_id=site_id, kind=kind, outcome=outcome, sources=tuple(evidence), selection=selection,
                **({'basis_cut': cut} if cut is not None else {}))
            if fact is None:
                raise ControlPending
            if restored:
                pins_closed = True
                with outside(self.condition):
                    pins.close()
                checkpoint()
            decision = ControlDecision(decision_id, outcome, selection, value,
                tuple(operand.binding for operand in operands))
            summary = ControlDecision(decision_id, outcome, {})
            if not run.confirm_control(key, token, summary):
                raise ControlPending
            if restored and task_id is not None and kind != 'condition':
                for body in restored.values():
                    self.values.pin_graph(body, 'output:' + run.run_id + ':' + task_id)
                run.retain_control_bodies(task_id, restored)
            run.note_control(decision_id, task_id=task_id, scope_id=scope_id)
            return decision
        except ControlPending:
            raise
        except StratboxError as error:
            failure = ControlFailure(kind, error)
            if not run.journal_failed:
                checkpoint()
                if kind == 'condition':
                    run.reject_control(key, token, _RejectedControl.from_failure(failure))
            raise failure from None
        except (AttributeError, KeyError, TypeError, ValueError, ArithmeticError):
            checkpoint()
            failure = ControlFailure(kind, ExecutionFailure('graph.control_invalid'))
            if kind == 'condition':
                run.reject_control(key, token, _RejectedControl.from_failure(failure))
            raise failure from None
        finally:
            run.abandon_control(key, token)
            self.values.release(owner)
            if restored and not pins_closed:
                with outside(self.condition):
                    pins.close()

    @contextmanager
    def _read(self, checkpoint):
        try:
            with outside(self.condition):
                yield
        except StratboxError:
            raise
        except Exception:
            checkpoint()
            raise ExecutionFailure('graph.control_read_failed') from None
        checkpoint()

    def _operand(self, run, role, source, kind, owner, restored, pins, checkpoint):
        scopes = {scope.scope_id: scope for scope in (*run.plan.scopes, *run.extra_scopes)} if source.guards else {}
        for guard in source.guards:
            scope = scopes[guard.scope_id]
            if run.scope_output_accepted(guard.scope_id, guard.port):
                continue
            available, errors, pending = self.scopes.assess(run, scope)
            checkpoint()
            if guard.port in pending:
                raise ControlPending
            if guard.port in errors or guard.port not in available:
                findings = errors.get(guard.port, ())
                raise ExecutionFailure(findings[0] if findings else 'acceptance.output_unavailable',
                    cause_refs=tuple(item.diagnostic_id for item in findings)[-32:])
            published = self.scopes.publish(run, scope, (guard.port,))
            checkpoint()
            if not published:
                raise ExecutionFailure('journal.publication_failed')

        if source.reference is ABSENT:
            self._unavailable(kind, source)
        reference = append_control_path(source.reference, source.basis_projection)
        # When a projection selects one member of a literal expression, only
        # that member participates; unrelated references are never resolved.
        if (source.projection and not source.qualifications
                and not isinstance(reference, (ValueRef, CanonicalValueRef))):
            selected = append_control_path(reference, source.projection)
            walk_reference, projection = selected, ''
        else:
            walk_reference, projection = reference, source.projection

        occurrences, nodes = [], 0

        def visit(binding, at=(), *, wanted=''):
            nonlocal nodes
            nodes += 1
            if nodes > MAX_INPUT_VALUE_NODES:
                raise _limit('source_nodes', nodes, MAX_INPUT_VALUE_NODES)
            if len(at) > 64:
                raise _limit('source_depth', len(at), 64)
            if isinstance(binding, ValueRef):
                producer = run.tasks.get(binding.task_id)
                use = producer.output_uses.get(binding.port) if producer is not None else None
                if use is None or binding.port not in producer.outputs:
                    if producer is not None and is_active(producer.state):
                        raise ControlPending
                    self._unavailable(kind, source, producer, binding)
                if use.disposition != 'accepted' or not is_usable_completion(use.outcome):
                    self._unavailable(kind, source, producer, binding)
                root = producer.outputs[binding.port]
                self.values.pin_graph(root, owner)
                basis = project(root, binding.path)
                value = project(basis, wanted)
                records = exact_control_records(self.records, self.values, run, binding, basis)
                self._add_occurrence(occurrences, _Occurrence(binding, basis, {
                    'task_id': binding.task_id, 'scope_id': producer.descriptor.scope_id,
                    'port': binding.port, 'path': binding.path, 'at': at,
                    'output_outcome': use.outcome, 'output_disposition': use.disposition},
                    tuple(dict.fromkeys(record['accepted_use_ref'] for record in records
                        if 'accepted_use_ref' in record))))
                return basis, value
            if isinstance(binding, CanonicalValueRef):
                reference = binding.reference
                if reference not in restored:
                    with self._read(checkpoint):
                        _, bodies, lease = restore_exact_inputs(self.evidence, (reference,), pin=self.pin,
                            max_bytes=self.max_bytes, meter=_LockedMeter(run.meter, self.condition),
                            command_evidence=False)
                        pins.enter_context(lease)
                        restored.update(bodies)
                        value = self.values.seal(bodies[reference], owner)
                        if self.values.identity(value) != reference.value_identity:
                            raise ExecutionFailure('evidence.object_corrupt')
                basis = project(restored[reference], binding.path)
                self._add_occurrence(occurrences, _Occurrence(binding, basis,
                    {'at': at, 'path': binding.path}, (reference,)))
                return basis, project(basis, wanted)
            if binding is ABSENT:
                self._unavailable(kind, source)
            descriptor = self.values.descriptor(binding)
            if descriptor is not None and not descriptor.expressions:
                return binding, project(binding, wanted)
            if isinstance(binding, Mapping):
                value = {name: visit(item, (*at, offset))[1]
                         for offset, (name, item) in enumerate(binding.items())}
            elif type(binding) in {tuple, list}:
                value = tuple(visit(item, (*at, index))[1] for index, item in enumerate(binding))
            else:
                value = binding
            return value, project(value, wanted)

        basis, value = visit(walk_reference, wanted=projection)
        binding = append_control_path(reference, source.projection)
        if not occurrences:
            self.values.pin_graph(basis, owner)
        return _Operand(role, source, binding, value, basis, tuple(occurrences))

    @staticmethod
    def _add_occurrence(occurrences, occurrence):
        # The portable journal record has a finite collection-field limit.
        # Large literal collections need one receipt; explicit dependencies
        # must all fit, so their coordinates are never silently truncated.
        limit = 64
        if len(occurrences) >= limit:
            raise _limit('source_occurrences', len(occurrences) + 1, limit)
        occurrences.append(occurrence)

    def _describe(self, run, operand, kind, selection):
        source, occurrences = operand.source, operand.occurrences
        value_id = selection['sequence_identity'] if kind == 'map' else self.identity(operand.value)
        basis_identity = value_id if operand.basis is operand.value else self.identity(operand.basis)
        origin = 'plan'
        if len(occurrences) == 1 and not occurrences[0].coordinates['at']:
            origin = 'output' if isinstance(occurrences[0].binding, ValueRef) else 'canonical'
        elif occurrences:
            origin = 'expression'
        trace = {'role': operand.role, 'origin': origin, 'identity': value_id,
            'basis_identity': basis_identity, 'projection': source.projection,
            **reference_context(declaration=source.origin)}
        if source.scope_use is not None:
            trace.update(scope_id=source.scope_use.scope_id, scope_port=source.scope_use.port)
        if len(occurrences) == 1 and not occurrences[0].coordinates['at']:
            occurrence = occurrences[0]
            direct = {key: value for key, value in occurrence.coordinates.items()
                      if key not in trace and key != 'at'}
            if 'scope_id' in trace and 'scope_id' in occurrence.coordinates:
                direct['producer_scope_id'] = occurrence.coordinates['scope_id']
            trace.update(direct)
            trace['basis_path'] = direct.get('path', '')
            trace['path'] = '.'.join(filter(None, (trace['basis_path'], source.projection)))
            if len(occurrence.accepted_uses) == 1:
                trace['accepted_use_ref'] = occurrence.accepted_uses[0]
            elif occurrence.accepted_uses:
                trace['accepted_use_refs'] = occurrence.accepted_uses
        elif occurrences:
            trace['occurrences'] = tuple({**entry.coordinates,
                'identity': self.identity(entry.value), 'accepted_use_refs': entry.accepted_uses}
                for entry in occurrences)
        else:
            trace['plan_identity'] = run.plan.fingerprint

        if not source.qualifications:
            return trace, ()
        use = trace.get('accepted_use_ref')
        obligations = exact_positive_obligations(use, basis_identity, source.qualifications)
        trace['qualification_ids'] = tuple(fingerprint(item) for item in source.qualifications)
        return trace, obligations

    @staticmethod
    def _unavailable(kind, source, producer=None, binding=None):
        code = {'condition': 'input.condition_unavailable', 'map': 'map.membership_unavailable'}.get(
            kind, 'graph.control_unavailable')
        context = reference_context(subject=binding.port if binding is not None else source.origin)
        if code == 'graph.control_unavailable':
            context['kind'] = kind
        causes = () if producer is None else tuple(item.diagnostic_id for item in producer.findings)[-32:]
        raise ExecutionFailure(code, context=context, cause_refs=causes)
