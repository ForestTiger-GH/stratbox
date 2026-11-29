"""The bound method context and synchronized cumulative run budget."""
from __future__ import annotations

from dataclasses import replace
from time import monotonic

from stratbox.shared.data.codecs.identity import fingerprint
from .errors import ExecutionFailure
from .owned_values import _isolate


class _LockedMeter:
    """A single cumulative meter shared by parallel producers of one run."""
    def __init__(self, meter, lock):
        self._meter, self._lock = meter, lock

    def __getattr__(self, name):
        value = getattr(self._meter, name)
        if not callable(value): return value
        def locked(*args, **kwargs):
            with self._lock:
                return value(*args, **kwargs)
        return locked


class _ProducerMeter(_LockedMeter):
    """Cumulative resources with the exact generation's live-demand clock."""
    def __init__(self, service, run, task):
        super().__init__(run.meter, service._condition)
        self._service, self._task = service, task

    def seconds_left(self):
        return self._service._remaining_seconds(self._task)

    def checkpoint(self):
        if self.seconds_left() <= 0:
            raise ExecutionFailure('execution.deadline', outcome='cancelled')

    def __getattr__(self, name):
        value = super().__getattr__(name)
        if name not in {'check', 'charge', 'account_output'}:
            return value
        def active(*args, **kwargs):
            if not kwargs.get('completed', False):
                self.checkpoint()
            return value(*args, **kwargs)
        return active


class CommandContext:
    def __init__(self, service, run, task, inputs):
        self.service, self.run, self.task = service, run, task
        self.run_id, self.task_id = run.run_id, task.spec.task_id
        self.action_id = task.spec.command.id
        self.parameters = _isolate(task.bound_parameters,
            max_bytes=service.settings.max_retained_bytes)
        self.target = _isolate(task.spec.command.target if task.spec.command.target is not None else getattr(run.plan, "target", None),
            max_bytes=service.settings.max_retained_bytes)
        self.inputs = inputs
        self.evidence = []
        self.effect_receipts = {}
        self._active_effects = set()
        self.budget = _ProducerMeter(service, run, task)

    def spend(self, resource, amount):
        self.budget.charge(resource, amount)

    @property
    def binding(self):
        return self.task.binding or self.run.binding

    def remaining_seconds(self):
        self.checkpoint()
        return self.service._remaining_seconds(self.task)

    def accepted_input(self, name):
        if name not in self.inputs:
            return None
        key = self.service._values.identity(self.task.owned_inputs[name])
        with self.service._condition:
            record = self.service._accepted.get(key)
            if record is not None: self.service._accepted.move_to_end(key)
            return record

    @property
    def method_identity(self):
        method = self.task.spec.command.method
        return fingerprint(getattr(method, "locator", str(method)))

    @property
    def build_identity(self):
        return self.run.plan.build_identity

    def verify_source_use(self, use):
        """Verify authority recorded by acquisition/identification, not a label."""
        key = fingerprint(use)
        with self.service._condition:
            if any(key in record.get("trusted_source_use_ids", ())
                   for record in self.service._accepted.values()):
                return True
            state = self.service.providers.get("source_state")
        checker = getattr(state, "has_source_use", None)
        return bool(checker and checker(key))

    def verify_acquisition_evidence(self, evidence):
        key = fingerprint(evidence)
        with self.service._condition:
            record = self.service._accepted.get(key)
            if record and record.get('produced_by') in {
                    'command.material.fetch','command.material.receive','command.material.read'}:
                return True
            state = self.service.providers.get('source_state')
        checker = getattr(state,'has_acquisition_evidence',None)
        return bool(checker and checker(key))

    def provider(self, role):
        declared = self.task.spec.command.required_providers | self.task.spec.command.optional_providers
        if role not in declared: raise ExecutionFailure('provider.undeclared', context={"subject": role})
        return self.service.resolve_bound_provider(self.run, role, self.task)

    def checkpoint(self):
        self.budget.checkpoint()
        if self.service.state == "failed":
            raise ExecutionFailure(self.service.failure or 'execution.coordinator_failed')
        if self.run.journal_failed:
            primary = next((item for item in self.run.diagnostics
                if item.code == 'journal.publication_failed' and item.cause_refs),None)
            raise ExecutionFailure(primary or 'journal.publication_failed')
        if self.run.deadline is not None and monotonic() >= self.run.deadline and not self.service._producer_needed(self.task):
            raise ExecutionFailure("execution.deadline", outcome="cancelled")
        # A shared producer is cancelled only when all its consumers detach.
        if (self.run.cancel.is_set() or self.task.cancelled) and not self.service._producer_needed(self.task):
            raise ExecutionFailure("execution.cancelled", outcome="cancelled")

    def check_cancelled(self):
        self.checkpoint()

    def use(self, evidence):
        self.evidence.append(evidence)

    def diagnostic(self, error, *, stage='command'):
        """Retain a caught command failure before continuing a qualified result."""
        with self.service._condition:
            return self.service._record_failure(self.run,error,self.task,stage=stage,
                return_occurrence=True)

    def stage(self, **properties):
        """Create complete temporary bytes under this physical producer."""
        return self.service.staging.builder("producer:" + self.task.physical_id,
            budget=self.budget, checkpoint=self.checkpoint, **properties)

    def open_material(self, value):
        from stratbox.core.storage.readable import open_material
        return open_material(value, self)

    def verify_material_inspection(self, inspection, material):
        from stratbox.core.storage.readable import carrier
        if getattr(inspection, "material_identity", None) != getattr(carrier(material), "identity", None):
            return False
        with self.service._condition:
            record = self.service._accepted.get(fingerprint(inspection))
            return bool(record and record.get("produced_by") == "command.material.inspect")

    def verify_validation_certificate(self, certificate):
        key = fingerprint(certificate)
        with self.service._condition:
            if any(key in record.get("validation_certificates", ())
                   and record.get("produced_by") == "command.observations.validate"
                   for record in self.service._accepted.values()):
                return True
            state = self.service.providers.get("source_state")
        checker = getattr(state, "has_validation_certificate", None)
        return bool(checker and checker(key))

    def effect(self, kind, effect_id, action, *, reconcile=None, resource=None, intent=None):
        if kind not in self.task.spec.command.effects:
            raise ExecutionFailure('effect.undeclared', context={"subject": kind})
        try:
            receipt = self.service._effect(self, kind, effect_id, action, reconcile, resource, intent)
        finally:
            self._active_effects.discard(effect_id)
        self.effect_receipts[effect_id] = receipt
        return receipt

    def update_effect_intent(self, effect_id, intent):
        """Seal newly observed exact bytes before the current effect commits them."""
        if effect_id not in self._active_effects: raise ExecutionFailure("effect.inactive_authority")
        with self.service._condition:
            self.checkpoint()
            previous = self.service.lookup_effect(effect_id)
            if previous is None or previous.status != "unknown": raise ExecutionFailure("effect.intent_already_settled")
            from .effect_evidence import valid_intent_update
            if not valid_intent_update(previous.intent, intent):
                raise ExecutionFailure('effect.intent_update_conflict')
            self.service._save_effect(replace(previous, intent=intent))
            self.service._fact(self.run, "effect.intent_updated", self.task, effect_id=effect_id, effect_kind=previous.kind)
