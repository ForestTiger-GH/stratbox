"""Prepare logical candidates and commit authority after mandatory journal facts."""
from __future__ import annotations
from types import MappingProxyType
from stratbox.shared.errors.failures import ExecutionFailure, error_code
from stratbox.core.execution.runner.accounting import account_inputs, account_outputs
from stratbox.core.execution.acceptance.uses import output_use
from stratbox.core.execution.acceptance.index import AcceptedIndex, snapshot_inputs, reference_records

from stratbox.core.execution.acceptance.validation import validate as _validate


class Acceptance:
    def __init__(self, *, values, condition, worker_local, settings, record, pinned, source_state):
        self.values, self.condition, self.worker_local = values, condition, worker_local
        self.settings, self.record, self.pinned, self.source_state = settings, record, pinned, source_state
        self.records = AcceptedIndex()

    def snapshot_for(self, run, task):
        return snapshot_inputs(self.records, self.values, run, task)

    def input_keys(self, run, task, inputs):
        return {record['id'] for record in snapshot_inputs(self.records, self.values, run, task, inputs).records}

    def result_keys(self, run, outputs):
        references = getattr(run.plan, 'outputs', {})
        return {record['id'] for name, value in outputs.items()
            for record in reference_records(self.records, self.values, run, references.get(name, value), value)}

    def validate(self, task, outputs, outcome):
        command = task.spec.command
        if outcome == "partial" and not command.acceptance.partial_allowed:
            raise ExecutionFailure("completion.partial_not_allowed")
        if set(outputs) - command.outputs.keys(): raise ExecutionFailure("output.unknown")
        selected = {}
        for name, port in command.outputs.items():
            if outcome not in port.outcomes: continue
            if name in outputs:
                _validate(port, outputs[name]); selected[name] = outputs[name]
            elif port.required:
                raise ExecutionFailure('output.required', context={"subject":name})
        if not selected and outcome not in {"succeeded", "partial"}:
            return selected
        command.acceptance.validate(selected)
        return selected


    def prepare(self, run, task, completion, accepted_index):
        """Seal, validate and describe a logical use on a bounded worker."""
        self.worker_local.active = True
        try:
            from stratbox.core.execution.acceptance.records import accepted_record, accepted_fact
            from stratbox.core.execution.context import _LockedMeter
            from stratbox.shared.data.processing import processing_basis
            outputs, outcome, findings = completion
            logical = self.logical_outputs(run, task, outputs)
            cancelled = run.cancel.is_set() or task.cancelled
            outcome = 'cancelled' if cancelled and outcome != 'unknown' else outcome
            selected = self.validate(task, logical, outcome)
            owner = 'acceptance:' + run.run_id + ':' + task.spec.task_id
            # A neutral decoder can acquire new logical attribution; this is a
            # new sealed value, not permission to mutate the shared physical one.
            selected = self.values.seal(selected, owner, as_bundle=True)
            if not task.physical_producer and not run.journal_failed and (not cancelled or selected):
                meter = _LockedMeter(run.meter, self.condition)
                cells_before = account_inputs(meter, task.owned_inputs)
                account_outputs(meter, selected if cancelled else logical,
                    cells_before=cells_before, output_owner=(run.run_id, task.spec.task_id))
            records = {}
            if outcome in {'succeeded', 'partial'}:
                command = task.spec.command
                # Dynamic graph containers are sealed here; their children are
                # already private and retain their existing descriptors.
                self.values.seal(task.owned_inputs, owner, as_bundle=True)
                try:
                    basis = processing_basis(task.owned_inputs, action_id=command.id,
                        method=command.method, settings=command.settings, parameters=task.bound_parameters,
                        build_identity=run.plan.build_identity, _input_identity=self.values.processing_identity)
                except ValueError as error:
                    if error_code(error) != 'value.unsealed_processing_input':
                        raise
                    # A safely owned native runtime value can execute without
                    # acquiring fabricated reusable or portable authority.
                    basis = None
                for name, value in selected.items():
                    key = self.values.identity(value)
                    if key is None or basis is None:
                        continue
                    record = accepted_record(self.values, self.source_state(), run, task, name, value, task.owned_inputs,
                        value_identity=key, basis=basis, accepted_index=accepted_index)
                    record['fact'] = accepted_fact(record, value, inputs=task.owned_inputs, outputs=selected)
                    records[name] = MappingProxyType(record)
            return selected, outcome, findings, records
        finally:
            self.worker_local.active = False


    def reserve(self,task,outputs):
        incoming = {record['id'] for name, record in task.output_records.items() if name in outputs}
        needed = max(0,len(self.records)+len(incoming-self.records.keys())-self.settings.max_accepted_values)
        if needed:
            pinned = set(incoming)
            pinned.update(self.pinned())
            victims = [key for key in self.records if key not in pinned]
            if len(victims) < needed: raise ExecutionFailure("value.acceptance_metadata_capacity_exhausted")
            for key in victims[:needed]: self.records.pop(key)
        return incoming


    def commit(self, run, task):
        """Reuse identities only within acceptance of these private outputs."""
        task.output_uses = {name: output_use(run, task, name) for name in task.outputs}
        if task.state not in {"succeeded", "partial"}:
            # A checked diagnostic value reports an unsuccessful command; it
            # grants neither successful-stage nor source/certificate authority.
            for name in task.outputs:
                fact = self.record(run, "output.reported", task, output_name=name, outcome=task.state)
                if fact is not None:
                    run.accepted_scopes.add((task.spec.scope_id, name))
            return
        if run.cancel.is_set() or task.cancelled:
            task.outputs.clear()
            raise ExecutionFailure('execution.cancelled', outcome='cancelled')
        incoming = self.reserve(task, task.outputs)
        committed = []
        for name, value in task.outputs.items():
            record = task.output_records.get(name)
            fact = self.record(run, 'output.accepted', task, output_name=name, accepted_value=record)
            if fact is None:
                # Facts already appended remain historical evidence; this failed
                # candidate grants no authority to downstream logical consumers.
                task.outputs.clear()
                failure = next((item for item in run.diagnostics
                    if item.code == 'journal.publication_failed' and item.cause_refs), None)
                raise ExecutionFailure(failure or 'journal.publication_failed')
            committed.append((name, record))
            if run.cancel.is_set() or task.cancelled:
                task.outputs.clear()
                raise ExecutionFailure('execution.cancelled', outcome='cancelled')
        if (run.cancel.is_set() or task.cancelled) and task.state != 'unknown':
            task.outputs.clear()
            raise ExecutionFailure('execution.cancelled', outcome='cancelled')
        if run.journal_failed:
            task.outputs.clear()
            raise ExecutionFailure('journal.publication_failed')
        for name, record in committed:
            if record is not None:
                key = record['id']
                self.records[key] = record
                self.records.move_to_end(key)
            run.accepted_scopes.add((task.spec.scope_id, name))
        task.accepted_keys.update(incoming)


    def logical_outputs(self, run, task, outputs):
        from stratbox.core.materials.attribution import apply_logical_output_policy
        return apply_logical_output_policy(task.spec.command.logical_output, inputs=task.owned_inputs, outputs=outputs)


