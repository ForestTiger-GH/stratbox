"""One bound command invocation with isolated inputs and restricted ports."""
from __future__ import annotations
from contextlib import contextmanager
from time import monotonic_ns
from typing import Mapping
from stratbox.actions.model.immutable import freeze
from stratbox.actions.model.parameters import effective_parameters
from stratbox.shared.errors import Diagnostic, ErrorRef
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.shared.data.codecs.isolation import isolate as _isolate
from stratbox.core.execution.contracts import CommandCompletion, InvocationCompletion
from stratbox.core.execution.runner.accounting import account_inputs, account_outputs
from stratbox.core.execution.runner.backend import ExecutionBackend
from stratbox.core.execution.runner.methods import MethodBinding, MethodBindingFailure, bind_method

from stratbox.core.execution.acceptance.validation import validate as _validate


def prepare_parameters(command, resolved):
    """Validate the effective caller parameters and applicability before use."""
    parameters = effective_parameters(command.parameter_contracts, resolved) if command.parameter_contracts else resolved
    if command.applicability is not None:
        command.applicability.assess({'format': parameters.get('format'), 'date': parameters.get('date')})
    return parameters


class Runner:
    def __init__(self, *, backend: ExecutionBackend, values, settings, worker_local,
                 context, diagnostic, evidence, pin, condition, measure_invocation,
                 clock_ns=monotonic_ns):
        self.backend = backend
        self.values, self.settings, self.worker_local = values, settings, worker_local
        self.context, self.diagnostic = context, diagnostic
        self.evidence, self.pin, self.condition = evidence, pin, condition
        self.measure_invocation, self.clock_ns = measure_invocation, clock_ns

    @contextmanager
    def _measure_phase(self, run, task, phase, kind):
        with self.condition:
            timing = run.begin_timing(phase, kind, self.clock_ns(), descriptor=task.descriptor)
        try:
            yield
        finally:
            ended_ns = self.clock_ns()
            with self.condition:
                run.close_timing(timing, ended_ns)

    def execute(self, run, task, inputs, binding: MethodBinding | None):
        self.worker_local.active = True
        try:
            return self.invoke(run, task, inputs, binding)
        finally:
            self.worker_local.active = False


    def prepare_inputs(self, run, task, inputs, parameters):
        """Describe an exposed private field on the existing bounded worker pool.

        A typed payload's field can become a first-class later graph input.
        Its parent remains pinned while this worker constructs the descriptor.
        """
        self.worker_local.active = True
        try:
            with self._measure_phase(run, task, 'input_preparation', 'logical'):
                from stratbox.core.execution.inputs.canonical import restore_canonical_inputs
                from stratbox.core.execution.context import _LockedMeter
                owner = 'input:' + run.run_id + ':' + task.spec.task_id
                expanded, records, restored, pins = restore_canonical_inputs(self.evidence, task,
                    inputs, run, pin=self.pin, max_bytes=self.settings.max_retained_bytes,
                    meter=_LockedMeter(run.meter, self.condition))
                try:
                    return (self.values.seal(expanded, owner, as_bundle=True),
                        self.values.seal(parameters, owner, as_bundle=True), records, restored, pins)
                except BaseException:
                    if pins is not None:
                        pins.close()
                    raise
        finally:
            self.worker_local.active = False


    def invoke(self, run, task, inputs, binding: MethodBinding | None):
        with self._measure_phase(run, task, 'input_preparation', 'producer'):
            inputs = _isolate(inputs, max_bytes=self.settings.max_retained_bytes)
            binding, isolated_settings, context, cells_before = self._prepare_invocation(
                run, task, inputs, binding)
        with self.measure_invocation(run, task):
            answer = self.backend.execute(binding.handler, inputs, isolated_settings, context)
        with self._measure_phase(run, task, 'acceptance', 'runner_output'):
            return self._normalize_answer(run, task, answer, context, cells_before)

    def _prepare_invocation(self, run, task, inputs, binding: MethodBinding | None):
        command = task.spec.command
        parameters = prepare_parameters(command, task.bound_parameters)
        if command.parameter_contracts:
            parameters = freeze(parameters)
            with self.condition:
                task.runtime.bound_parameters = parameters
        context = self.context(run, task, inputs)
        context.checkpoint()
        if task.spec.command.scientific_limitations:
            raise ExecutionFailure('scientific.binding_unavailable', context={"subject":task.spec.command.scientific_limitations[0]})
        cells_before = account_inputs(context.budget, inputs)
        if isinstance(binding, MethodBindingFailure):
            raise binding.error
        if binding is None:
            binding = bind_method(command.method)
        for provider in getattr(task.spec.command, "required_providers", ()):
            context.provider(provider)
        for name, port in task.spec.command.inputs.items():
            if name in inputs:
                _validate(port, inputs[name])
                if port.qualification_requirements:
                    snapshot = task.accepted_snapshot
                    record = snapshot.single(name, self.values.identity(task.owned_inputs[name])) if snapshot is not None else None
                    from stratbox.core.execution.acceptance.reliance import qualified_input_obligations
                    obligations = qualified_input_obligations(port, record,
                        self.values.identity(task.owned_inputs[name]))
                    self.evidence.verify_qualification_reliance(obligations)
            elif getattr(port, "required", True):
                raise ExecutionFailure('input.required', context={"subject":name})
        from stratbox.shared.data.configuration import field_value
        if field_value(task.spec.command.settings, 'semantic_profile') == 'scientific':
            from stratbox.core.execution.acceptance.reliance import scientific_input_obligations
            _, obligations = scientific_input_obligations(task.owned_inputs, task.accepted_snapshot,
                self.values, permitted_assumptions=tuple(field_value(task.spec.command.settings,
                    'permitted_assumptions', ())))
            self.evidence.verify_qualification_reliance(obligations)
        # Each source-qualified port validates its actual typed SourceUse facts.
        # Labels projected from an entire input bundle cannot replace that check.
        # Every method receives an independent owner for mutable scientific
        # buffers; immutable source bytes remain shared by reference.
        isolated_settings = _isolate(command.settings, max_bytes=self.settings.max_retained_bytes)
        return binding, isolated_settings, context, cells_before

    def _normalize_answer(self, run, task, answer, context, cells_before):
        from stratbox.shared.data.processing.basis import BasisUse
        consumed_basis = tuple(item for item in context.evidence if isinstance(item, BasisUse))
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
        if any(item.output_name not in outputs for item in context.qualifications):
            raise ExecutionFailure('qualification.subject_mismatch')
        # Even a rejected/unknown result consumes its real boundary byte budget.
        account_outputs(context.budget, outputs, cells_before=cells_before,
                        output_owner=(run.run_id, task.spec.task_id))
        evidence = _isolate((consumed_basis, tuple(context.qualifications)),
            max_bytes=self.settings.max_retained_bytes)
        if evidence[0] or evidence[1]:
            account_outputs(context.budget, {'evaluations': evidence},
                cells_before=context.budget.used('cells'),
                output_owner=(run.run_id, task.spec.task_id, 'evaluations'))
            sealed, evidence = self.values.seal((outputs, evidence),
                'producer:' + task.physical_id, detach=True, as_bundle=True)
        else:
            # Empty evaluation metadata owns no payload. Preserve the output
            # boundary without retaining an otherwise unused wrapper graph.
            sealed = self.values.seal(outputs,
                'producer:' + task.physical_id, detach=True, as_bundle=True)
        return InvocationCompletion(sealed, outcome,
            tuple(self.diagnostic(run,value,task,stage="command",outcome=outcome) for value in findings),
            evidence[0], evidence[1])


