"""One bound command invocation with isolated inputs and restricted ports."""
from __future__ import annotations
from typing import Mapping
from stratbox.shared.errors import Diagnostic, ErrorRef
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.shared.data.codecs.isolation import isolate as _isolate
from stratbox.core.execution.contracts import CommandCompletion
from stratbox.core.execution.runner.accounting import account_inputs, account_outputs

from stratbox.core.execution.acceptance.validation import validate as _validate


class Runner:
    def __init__(self, *, values, settings, worker_local, context, diagnostic):
        self.values, self.settings, self.worker_local = values, settings, worker_local
        self.context, self.diagnostic = context, diagnostic

    def execute(self,run,task,inputs):
        self.worker_local.active = True
        try: return self.invoke(run,task,_isolate(inputs, max_bytes=self.settings.max_retained_bytes))
        finally:
            self.values.release_working(task.physical_id)
            self.worker_local.active = False


    def prepare_inputs(self, run, task, inputs, parameters):
        """Describe an exposed private field on the existing bounded worker pool.

        A typed payload's field can become a first-class later graph input.
        Its parent remains pinned while this worker constructs the descriptor.
        """
        self.worker_local.active = True
        try:
            owner = 'input:' + run.run_id + ':' + task.spec.task_id
            return (self.values.seal(inputs, owner, as_bundle=True),
                self.values.seal(parameters, owner, as_bundle=True))
        finally:
            self.worker_local.active = False


    def invoke(self, run, task, inputs):
        if task.spec.command.parameter_contracts:
            from stratbox.actions.model.parameters import normalize_parameters
            task.bound_parameters = normalize_parameters(task.spec.command.parameter_contracts,
                task.bound_parameters)
        if task.spec.command.applicability is not None:
            task.spec.command.applicability.assess({
                'format': task.bound_parameters.get('format'),
                'date': task.bound_parameters.get('date'),
            })
        context = self.context(run, task, inputs)
        context.checkpoint()
        if task.spec.command.scientific_limitations:
            raise ExecutionFailure('scientific.binding_unavailable', context={"subject":task.spec.command.scientific_limitations[0]})
        cells_before = account_inputs(context.budget, inputs)
        method = task.spec.command.method
        method = method.resolve() if hasattr(method, "resolve") else method
        for provider in getattr(task.spec.command, "required_providers", ()):
            context.provider(provider)
        for name, port in task.spec.command.inputs.items():
            if name in inputs:
                _validate(port, inputs[name])
            elif getattr(port, "required", True):
                raise ExecutionFailure('input.required', context={"subject":name})
        # Each source-qualified port validates its actual typed SourceUse facts.
        # Labels projected from an entire input bundle cannot replace that check.
        # Every method receives an independent owner for mutable scientific
        # buffers; immutable source bytes remain shared by reference.
        answer = method(inputs, _isolate(task.spec.command.settings,
            max_bytes=self.settings.max_retained_bytes), context)
        if isinstance(answer, CommandCompletion) or hasattr(answer, "outputs") and hasattr(answer, "outcome"):
            outputs, outcome, findings = dict(answer.outputs), answer.outcome, getattr(answer, "findings", ())
        elif isinstance(answer, Mapping):
            outputs, outcome, findings = dict(answer), "succeeded", ()
        elif len(task.spec.command.outputs) == 1:
            outputs, outcome, findings = {next(iter(task.spec.command.outputs)): answer}, "succeeded", ()
        else:
            raise ExecutionFailure("output.mapping_required")
        if outcome not in {"succeeded", "partial", "failed", "unknown", "cancelled"}:
            raise ExecutionFailure("completion.invalid_outcome")
        if not isinstance(findings,(tuple,list)) or len(findings)>1024 or any(
                not isinstance(item,(Diagnostic,ErrorRef)) for item in findings):
            raise ExecutionFailure('completion.typed_findings_required')
        if any(receipt.status == "unknown" for receipt in context.effect_receipts.values()):
            outcome = "unknown"
        # Even a rejected/unknown result consumes its real boundary byte budget.
        account_outputs(context.budget, outputs, cells_before=cells_before,
                        output_owner=(run.run_id, task.spec.task_id))
        sealed = self.values.seal(outputs, 'producer:' + task.physical_id, detach=True, as_bundle=True)
        return sealed, outcome, tuple(self.diagnostic(run,value,task,stage="command",outcome=outcome) for value in findings)


