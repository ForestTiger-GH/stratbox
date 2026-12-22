"""Logical scope obligations, outcomes and accepted output forwarding."""
from __future__ import annotations
from collections.abc import Mapping
from dataclasses import replace
from stratbox.core.execution.acceptance.fulfillment import assess_fulfillment
from stratbox.actions.plan.models import ValueRef
from stratbox.shared.errors import Diagnostic
from stratbox.shared.errors.failures import ExecutionFailure, DiagnosticReference as _DiagnosticReference
from stratbox.core.execution.acceptance.uses import referenced_uses, unsuccessful

from stratbox.core.execution.acceptance.validation import validate as _validate
from stratbox.core.execution.graph.control import ControlPending
from stratbox.core.execution.graph.expressions import resolve, scope_origin
from stratbox.core.execution.graph.members import referenced_tasks
from stratbox.core.execution.acceptance.index import record_for_reference, reference_records
from stratbox.core.execution.state.transitions import is_active, is_terminal
from stratbox.shared.data.codecs.identity import fingerprint


class ScopeAcceptance:
    def __init__(self, *, values, records, commit_group, diagnostic):
        self.values, self.records = values, records
        self.commit_group, self.diagnostic = commit_group, diagnostic
        self.control = None

    def assess_required_work(self, run, scope, names):
        """Measure the standalone final scope obligations check."""
        with run.measure('acceptance', 'scope', scope_id=scope.scope_id, action_stage=scope.action_stage):
            return self.required_work(run, scope, names)

    def required_work(self, run, scope, names):
        pending, errors = False, []
        for name in names:
            task = run.tasks.get(name) or run.tasks.get(scope.scope_id + "/" + name)
            if task is None:
                reference = scope.outputs.get(name)
                task = run.tasks.get(getattr(reference, "task_id", None))
            if task is None:
                errors.append(self.diagnostic(run, scope, ('obligation', name),
                    'acceptance.unknown_obligation', context={'obligation':name}))
            elif is_active(task.state):
                pending = True
            elif task.state != "succeeded":
                causes = tuple(value.diagnostic_id for value in task.findings)[-32:]
                errors.append(self.diagnostic(run, scope, ('obligation', name),
                    'acceptance.required_obligation_failed',
                    context={'obligation':name,'outcome':task.state},cause_refs=causes))
        return pending, tuple(errors)


    def reported_outcome(self, run, reference):
        """Find unsuccessful command origins without changing structural reports."""
        uses = tuple(referenced_uses(run, reference))
        reported = tuple(use.outcome for use in uses if use.disposition == 'reported')
        return unsuccessful(reported) if reported else None


    def assess(self, run, scope):
        with run.measure('acceptance', 'scope', scope_id=scope.scope_id, action_stage=scope.action_stage):
            return self._assess(run, scope)

    def _assess(self, run, scope):
        values, settled, invalid = {}, set(), {}
        try:
            if not self.control.conditions(run, scope.condition, scope=scope):
                occurrence = self.diagnostic(run, scope, ('condition',),
                    'acceptance.condition_not_satisfied', context={'outcome': 'skipped'})
                return {}, {name: (occurrence,) for name in (tuple(scope.outputs) or ('condition',))}, frozenset()
        except ControlPending:
            return {}, {}, frozenset(scope.outputs or ('condition',))
        except ExecutionFailure as error:
            occurrence = self.diagnostic(run, scope, ('condition',), error)
            return {}, {name: (occurrence,) for name in (tuple(scope.outputs) or ('condition',))}, frozenset()
        for name, reference in scope.outputs.items():
            try:
                reported = self.reported_outcome(run, reference)
                if reported is not None and reported not in scope.output_contracts[name].outcomes:
                    raise ExecutionFailure('acceptance.output_outcome_not_admitted',
                        context={'output': name, 'outcome': reported})
                value = resolve(run, reference)
                _validate(scope.output_contracts[name], value)
                if scope.transition is not None:
                    from stratbox.actions.model.transitions import check_representation
                    output = next(item for item in scope.transition.outputs if item.port == name)
                    check_representation(output, value)
                values[name] = value
                settled.add(name)
            except KeyError:
                producers = referenced_tasks(reference)
                if (not scope.output_contracts[name].required
                        or all(key not in run.tasks or is_terminal(run.tasks[key].state) for key in producers)):
                    settled.add(name)
            except (ValueError, TypeError, ExecutionFailure) as error:
                invalid[name] = (self.diagnostic(run, scope, ('port', name), error),)
                settled.add(name)
        errors, pending = scope.acceptance.assess_outputs(values, names=tuple(scope.outputs), settled=settled)
        errors.update(invalid)
        waiting, findings = self.required_work(run, scope, (*scope.required_checks,
            *scope.acceptance.required_checks, *scope.acceptance.required_effects))
        if findings:
            for name in scope.outputs: errors[name] = (*errors.get(name, ()), *findings)
        if waiting: pending = frozenset((*pending, *scope.outputs))
        pending = set(pending)
        pending.update(name for name in scope.outputs if name not in settled)
        for record, item in zip(self.fulfillment(run, scope), scope.fulfillment):
            ports = scope.fulfillment_ports(item.rule)
            if record.admission == 'pending':
                pending.update(ports)
            elif record.admission == 'blocked' and ports:
                finding = self.diagnostic(run, scope, ('fulfillment', record.rule_id),
                    'acceptance.fulfillment_blocked', context={
                        'subject': record.rule_id, 'outcome': record.status})
                for name in ports:
                    errors[name] = (*errors.get(name, ()), finding)
        pending = frozenset(pending)
        def establish(name, item):
            if isinstance(item, (Diagnostic, _DiagnosticReference)):
                return item
            context = {'output': name}
            if item == 'acceptance.coherent_outputs_missing':
                context = {'outputs': tuple(scope.acceptance.coherent_outputs)[:64]}
            elif item == 'acceptance.predicate':
                predicate = next((predicate for predicate in scope.acceptance.predicates
                    if predicate.code == item and not predicate.accepts(values)), None)
                if predicate is not None:
                    context.update(predicate=predicate.path or 'value', operator=predicate.operator)
            definition = run.error_catalog.get(item)
            admitted = {key: value for key, value in context.items()
                if definition is not None and key in definition.context_schema}
            return self.diagnostic(run, scope, ('acceptance', name, item), item, context=admitted)
        if scope.fulfillment_guards:
            scopes = {item.scope_id: item for item in (*run.plan.scopes, *run.extra_scopes)}
            child_assessments = {}
            pending = set(pending)
            for name, guards in scope.fulfillment_guards.items():
                for guard in guards:
                    if run.scope_output_accepted(guard.scope_id, guard.port):
                        continue
                    if guard.scope_id not in child_assessments:
                        child_assessments[guard.scope_id] = self.assess(run, scopes[guard.scope_id])
                    child_values, child_errors, child_pending = child_assessments[guard.scope_id]
                    if guard.port in child_pending:
                        pending.add(name)
                    elif guard.port in child_errors:
                        errors[name] = (*errors.get(name, ()), *child_errors[guard.port])
                    elif guard.port not in child_values:
                        errors[name] = (*errors.get(name, ()), self.diagnostic(run, scope, ('port', name),
                            'acceptance.output_unavailable', context={'output': name}))
            pending = frozenset(pending)
        errors = {name: tuple(establish(name, item) for item in findings)
            for name, findings in errors.items()}
        return values, errors, pending


    def fulfillment(self, run, scope, *, final=False):
        return tuple(assess_fulfillment(run, scope, item, values=self.values,
            records=self.records, final=final) for item in scope.fulfillment)

    def publish_fulfillment(self, run, scope, records, state):
        if not records:
            return None
        records = tuple(replace(record, execution_outcome=state) for record in records)
        fact = self.commit_group(run, 'acceptance.committed', scope_id=scope.scope_id, records=(),
            commit_id=fingerprint(('scope-fulfillment', 1, run.run_id, scope.scope_id)),
            action_id=scope.action_id, action_kind=scope.kind, parent_scope_id=scope.parent_id,
            origin=scope_origin(run, scope), action_stage=scope.action_stage, outcome=state,
            fulfillment_role='final', fulfillment=records)
        if fact is None:
            return False
        reference = (fact.stream_id, fact.sequence, fact.data['commit_id'])
        run.record_fulfillment(scope.scope_id, records, reference)
        return reference

    def publish(self, run, scope, names):
        """Commit one structural decision using exact existing member uses."""
        names = (names,) if isinstance(names, str) else tuple(names)
        names = tuple(name for name in names if not run.scope_output_accepted(scope.scope_id, name))
        if not names:
            return True
        coherent = tuple(scope.acceptance.coherent_outputs)
        if set(names) & set(coherent):
            names = tuple(dict.fromkeys((*names, *coherent)))
        if scope.fulfillment_guards:
            scopes = {item.scope_id: item for item in (*run.plan.scopes, *run.extra_scopes)}
            for guard in dict.fromkeys(guard for name in names for guard in scope.fulfillment_guards.get(name, ())):
                if not self.publish(run, scopes[guard.scope_id], (guard.port,)):
                    return False
        members = []
        for name in names:
            reported = self.reported_outcome(run, scope.outputs[name])
            metadata = {'output_name': name, 'forwarded': True, 'output_authority_epoch': 2}
            value = resolve(run, scope.outputs[name])
            metadata['structural_binding'] = self._binding(run, scope.outputs[name], value)
            if reported is None:
                record = record_for_reference(self.records, self.values, run, scope.outputs[name], value)
                references = reference_records(self.records, self.values, run, scope.outputs[name], value)
                metadata['dependency_uses'] = tuple(dict.fromkeys(item['accepted_use_ref']
                    for item in references if 'accepted_use_ref' in item))
                if record is not None:
                    metadata.update(accepted_value_id=record['id'], value_identity=record['value_identity'],
                        accepted_use_ref=record['accepted_use_ref'])
            uses = tuple(referenced_uses(run, scope.outputs[name]))
            metadata.update(output_disposition='reported' if reported is not None else 'accepted',
                producer_outcome=reported or unsuccessful(use.outcome for use in uses),
                output_role=scope.output_contracts[name].role or
                    ('diagnostic' if uses and all(use.role == 'diagnostic' for use in uses) else 'data'))
            metadata.update(action_stage=scope.action_stage)
            if scope.transition is not None:
                transition = scope.transition
                metadata.update(transition_id=transition.case, transition_digest=transition.digest,
                                operation_function=transition.function.value)
                position = transition.position(name)
                if position is not None:
                    metadata['position'] = position.value
            if name in scope.data_stages:
                metadata['data_stage'] = scope.data_stages[name]
            members.append(metadata)
        kind = 'output.reported' if all(member['output_disposition'] == 'reported' for member in members) else 'acceptance.committed'
        fact = self.commit_group(run, kind, scope_id=scope.scope_id, records=tuple(members),
            commit_id=fingerprint(('scope-acceptance', 2, run.run_id, scope.scope_id, names)),
            action_id=scope.action_id, action_kind=scope.kind, parent_scope_id=scope.parent_id,
            origin=scope_origin(run, scope), action_stage=scope.action_stage,
            outcome=unsuccessful(member['producer_outcome'] for member in members),
            **({'fulfillment_role': 'ports', 'fulfillment': tuple(record
                for item, record in zip(scope.fulfillment, self.fulfillment(run, scope))
                if set(names) & scope.fulfillment_ports(item.rule))}
                if scope.fulfillment else {}))
        if fact is None:
            return False
        run.accept_scope_outputs(scope.scope_id, names)
        return True

    def _binding(self, run, reference, value):
        """Preserve container topology and exact field selections without values."""
        if isinstance(reference, ValueRef):
            records = reference_records(self.records, self.values, run, reference, value)
            return {'kind': 'output', 'task_id': reference.task_id, 'output_name': reference.port,
                'field_path': reference.path, 'value_identity': self.values.identity(value),
                'accepted_uses': tuple(dict.fromkeys((record['accepted_use_ref'], record.get('component_identity'))
                    for record in records if 'accepted_use_ref' in record))}
        if isinstance(reference, Mapping) and isinstance(value, Mapping):
            return {'kind': 'mapping', 'members': tuple((key, self._binding(run, item, value[key]))
                for key, item in reference.items())}
        if isinstance(reference, (tuple, list)) and isinstance(value, (tuple, list)):
            return {'kind': 'tuple' if isinstance(value, tuple) else 'list',
                'members': tuple(self._binding(run, item, part) for item, part in zip(reference, value))}
        return {'kind': 'literal', 'value_identity': self.values.identity(value),
            'value_kind': type(value).__module__ + ':' + type(value).__qualname__}
