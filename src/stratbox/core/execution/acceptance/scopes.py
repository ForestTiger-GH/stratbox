"""Logical scope obligations, outcomes and accepted output forwarding."""
from __future__ import annotations
from collections.abc import Mapping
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

    def assess_obligations(self, run, scope, names):
        """Measure the standalone final scope obligations check."""
        with run.measure('acceptance', 'scope', scope_id=scope.scope_id, action_stage=scope.action_stage):
            return self.obligations(run, scope, names)

    def obligations(self, run, scope, names):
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
        waiting, findings = self.obligations(run, scope, (*scope.required_checks,
            *scope.acceptance.required_checks, *scope.acceptance.required_effects))
        if findings:
            for name in scope.outputs: errors[name] = (*errors.get(name, ()), *findings)
        if waiting: pending = frozenset((*pending, *scope.outputs))
        pending = frozenset((*pending, *(name for name in scope.outputs if name not in settled)))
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
        errors = {name: tuple(establish(name, item) for item in findings)
            for name, findings in errors.items()}
        return values, errors, pending


    def publish(self, run, scope, names):
        """Commit one structural decision using exact existing member uses."""
        names = (names,) if isinstance(names, str) else tuple(names)
        names = tuple(name for name in names if not run.scope_output_accepted(scope.scope_id, name))
        if not names:
            return True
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
            if name in scope.data_stages:
                metadata['data_stage'] = scope.data_stages[name]
            members.append(metadata)
        kind = 'output.reported' if all(member['output_disposition'] == 'reported' for member in members) else 'acceptance.committed'
        fact = self.commit_group(run, kind, scope_id=scope.scope_id, records=tuple(members),
            commit_id=fingerprint(('scope-acceptance', 2, run.run_id, scope.scope_id, names)),
            action_id=scope.action_id, action_kind=scope.kind, parent_scope_id=scope.parent_id,
            origin=scope_origin(run, scope), action_stage=scope.action_stage,
            outcome=unsuccessful(member['producer_outcome'] for member in members))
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


