from __future__ import annotations
from concurrent.futures import Future
from dataclasses import dataclass, field
from threading import Event
from stratbox.core.execution.admission.binding import ExecutionBinding


@dataclass
class _Task:
    spec: object
    state: str = "pending"
    outputs: dict = field(default_factory=dict)
    findings: tuple = ()
    future: Future | None = None
    claims: dict = field(default_factory=dict)
    work_key: str | None = None
    physical_id: str | None = None
    expansion: dict | None = None
    cancelled: bool = False
    owned_inputs: object = None
    bound_parameters: object = None
    wait_ticket: int | None = None
    accepted_keys: set = field(default_factory=set)
    input_keys: set = field(default_factory=set)
    accepted_snapshot: object = None
    inputs_prepared: bool = False
    restored_input_records: dict = field(default_factory=dict)
    restored_input_values: dict = field(default_factory=dict)
    restored_input_pins: object = None
    authority_queries: dict = field(default_factory=dict)
    persistent_authority_read: bool = False
    consumed_basis: tuple = ()
    qualification_evaluations: tuple = ()
    basis_cut: object = None
    effect_ids: set = field(default_factory=set)
    output_uses: dict = field(default_factory=dict)
    generation_id: str | None = None
    physical_producer: bool = False
    reused: bool = False
    output_records: dict = field(default_factory=dict)
    capacity_reserved: bool = False
    settlement_only: bool = False
    acceptance_reserved: bool = False
    acceptance_commit_id: str | None = None
    physical_outcome: str | None = None
    binding: ExecutionBinding | None = None



@dataclass
class _Run:
    run_id: str
    plan: object
    tasks: dict
    action_id: str | None = None
    future: Future = field(default_factory=Future)
    cancel: Event = field(default_factory=Event)
    deadline: float | None = None
    diagnostics: list = field(default_factory=list)
    scopes: dict = field(default_factory=dict)
    outputs: dict = field(default_factory=dict)
    started: bool = False
    finishing: bool = False
    closed: bool = False
    extra_scopes: list = field(default_factory=list)
    effect_ids: set = field(default_factory=set)
    meter: object = None
    accepted_scopes: set = field(default_factory=set)
    root_ids: tuple[str, ...] = ()
    journal_failed: bool = False
    acceptance_unknown: bool = False
    capacity_reserved: bool = False
    started_work: bool = False
    admission_bytes: int = 0
    admission_nodes: int = 0
    binding: ExecutionBinding | None = None
    provider_references: dict = field(default_factory=dict)
    catalog_snapshot: object = None
    error_catalog: object = None
    scope_failures: dict = field(default_factory=dict)
    scope_failure_refs: dict = field(default_factory=dict)
    diagnostic_contracts: dict = field(default_factory=dict)
    failure_refs: tuple[str, ...] = ()



@dataclass(frozen=True)
class _TaskSummary:
    task_id: str
    scope_id: str
    required: bool = True
    origin: str = "data"

