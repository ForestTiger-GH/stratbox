"""Immutable execution configuration and command completion contracts."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Mapping
from types import MappingProxyType
from stratbox.shared.errors import Diagnostic, ErrorRef, StratboxTypeError, StratboxValueError
from stratbox.core.limits import ExecutionBudget


@dataclass(frozen=True)
class ExecutionSettings:
    max_workers: int = 4
    active_runs: int = 8
    capacities: Mapping[str, int] = field(default_factory=lambda: {
        "worker": 4, "network": 2, "parse": 2, "cpu": 4, "solver": 1,
        "render": 2, "storage_io": 4, "storage_read": 4, "storage_write": 2,
        "converter": 1, "notification": 2,
    })
    max_retained_bytes: int = 256 * 1024 * 1024
    event_capacity: int = 10000
    run_limits: ExecutionBudget = field(default_factory=ExecutionBudget)
    effect_capacity: int = 10000
    max_accepted_values: int = 10000
    max_open_runs: int = 128
    max_pending_runs: int = 64
    max_plan_nodes: int = 10000
    max_plan_bytes: int = 64 * 1024 * 1024
    max_admitted_nodes: int = 100000
    max_admitted_plan_bytes: int = 128 * 1024 * 1024
    observer_queue_capacity: int = 256
    observer_queue_bytes: int = 4 * 1024 * 1024
    observer_diagnostic_capacity: int = 256
    diagnostic_capacity: int = 1024
    max_diagnostic_bytes: int = 1024 * 1024
    max_staged_bytes: int = 16 * 1024**3
    max_staged_objects: int = 10000
    max_staged_readers: int = 64
    staging_directory: str | None = None

    def __post_init__(self):
        if any(type(value) is not int or value < 1 for value in (
                self.max_workers, self.active_runs, self.max_retained_bytes, self.event_capacity, self.effect_capacity, self.max_accepted_values,
                self.max_open_runs,self.max_pending_runs,self.max_plan_nodes,self.max_plan_bytes,
                self.max_admitted_nodes,self.max_admitted_plan_bytes,self.observer_queue_capacity,
                self.observer_queue_bytes,self.observer_diagnostic_capacity,
                self.diagnostic_capacity,self.max_diagnostic_bytes,
                self.max_staged_bytes,self.max_staged_objects,self.max_staged_readers)):
            raise StratboxValueError("execution.invalid_settings")
        if any(type(n) is not int or n < 1 for n in self.capacities.values()):
            raise StratboxValueError("execution.invalid_capacity")
        object.__setattr__(self, "capacities", MappingProxyType(dict(self.capacities)))
        if isinstance(self.run_limits, Mapping):
            object.__setattr__(self, "run_limits", ExecutionBudget(**self.run_limits))
        if not isinstance(self.run_limits, ExecutionBudget):
            raise StratboxTypeError("execution.invalid_run_limits")



@dataclass(frozen=True)
class CommandCompletion:
    outputs: Mapping[str, object]
    outcome: str = "succeeded"
    findings: tuple[Diagnostic | ErrorRef, ...] = ()

    def __post_init__(self):
        if not isinstance(self.findings,(tuple,list)) or len(self.findings)>1024 or any(
                not isinstance(item,(Diagnostic,ErrorRef)) for item in self.findings):
            raise StratboxTypeError('completion.typed_findings_required')
        object.__setattr__(self,'findings',tuple(self.findings))


@dataclass(frozen=True, slots=True)
class OutputQualification:
    """One method's bounded evaluation awaiting exact output acceptance."""
    output_name: str
    kind: str
    evaluation: object
    proof: object = None

    def __post_init__(self):
        from stratbox.shared.data.qualifications import QualificationAssessment
        if (not isinstance(self.output_name, str) or not 1 <= len(self.output_name) <= 256
                or self.kind not in {'scientific_derivation', 'calculation_applicability'}
                or not isinstance(self.evaluation, QualificationAssessment)):
            raise StratboxTypeError('qualification.assessment_invalid')


@dataclass(frozen=True, slots=True)
class InvocationCompletion:
    """Private physical result, including evaluations shared with every consumer.

    Exact logical input occurrences are rebound by acceptance. A reused physical
    evaluation never carries another consumer's accepted subject or authority.
    """
    outputs: Mapping[str, object]
    outcome: str
    findings: tuple
    consumed_basis: tuple = ()
    qualifications: tuple[OutputQualification, ...] = ()

