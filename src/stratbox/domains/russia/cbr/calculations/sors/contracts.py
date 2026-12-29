"""Typed corporate lending contracts owned by this processing boundary."""
from __future__ import annotations

from stratbox.shared.errors import StratboxValueError, StratboxRuntimeError, StratboxTypeError, StratboxKeyError
from stratbox.domains.russia.cbr.calculations.sors._diagnostics import diagnostic_context

_OPTIMIZATION_MODES = {"none", "targets", "priority", "all"}
_CROSSWALK_MODES = {"disabled", "feasibility", "targets", "all"}
_CROSSWALK_SCENARIO_POLICIES = {"single", "feasible_envelope"}
_HIGHS_SOLVERS = {"choose", "simplex", "ipm"}
_HIGHS_CROSSOVER_MODES = {"off", "choose", "on"}

from dataclasses import dataclass, field
from math import isfinite
from datetime import date

from stratbox.domains.russia.cbr.calculations.sors.portfolio import PRIMARY_PORTFOLIO_SCOPE

from stratbox.domains.russia.cbr.calculations.sors.schema import TARGET_METRICS


@dataclass(frozen=True, slots=True)
class SorsTargetScope:
    __semantic_type_id__ = 'domain.cbr.calculations.sors.contracts.sors_target_scope'
    region_codes: tuple[str, ...] = ()
    region_names: tuple[str, ...] = ()
    class_codes: tuple[str, ...] = ()
    metrics: tuple[str, ...] = TARGET_METRICS

    def __post_init__(self) -> None:
        unknown = sorted(set(self.metrics) - set(TARGET_METRICS))
        if unknown:
            raise StratboxValueError('sors.target_metric_unknown', context=diagnostic_context(numbers={'unknown_count': len(unknown)}, sequences={'unknown_metrics': unknown}))


@dataclass(frozen=True, slots=True)
class SorsDeterministicConfig:
    """Cheap publication fixed point executed before and after Solver waves."""
    __semantic_type_id__ = 'domain.cbr.calculations.sors.contracts.sors_deterministic_config'

    max_fixed_point_passes: int = 100
    interval_closure_max_passes: int = 100
    inheritance_enabled: bool = True

    def __post_init__(self) -> None:
        if self.max_fixed_point_passes <= 0:
            raise StratboxValueError('sors.config_fixed_point_passes', context=diagnostic_context(references={'setting': 'max_fixed_point_passes', 'actual_type': type(self.max_fixed_point_passes).__name__}, numbers={'value': self.max_fixed_point_passes, 'boundary': 1}))
        if self.interval_closure_max_passes <= 0:
            raise StratboxValueError('sors.config_interval_passes', context=diagnostic_context(references={'setting': 'interval_closure_max_passes', 'actual_type': type(self.interval_closure_max_passes).__name__}, numbers={'value': self.interval_closure_max_passes, 'boundary': 1}))


@dataclass(frozen=True, slots=True)
class SorsSelectionPolicy:
    """Controlled publication-bucket choice after the rounding-optimal face.

    Selection is based on the number of feasible publication buckets and on the
    global rounding cost of each bucket.  Absolute interval width is only an
    optional emergency guard; it is deliberately not the main criterion because
    rounding uncertainty can accumulate through several independent aggregates.
    """
    __semantic_type_id__ = 'domain.cbr.calculations.sors.contracts.sors_selection_policy'

    enabled: bool = True
    bucket_competition_enabled: bool = True
    fallback_benchmark_selection_enabled: bool = True
    max_candidate_buckets: int = 5
    max_relative_interval_width: float | None = 0.25
    max_interval_width_mln: float | None = None
    min_preference_l1_gap_mln: float = 0.01
    allow_zero_selection: bool = False
    max_linf_degradation_mln: float | None = None
    max_l1_degradation_mln: float = 1.0
    max_joint_selection_targets: int = 25

    def __post_init__(self) -> None:
        if self.max_candidate_buckets <= 1:
            raise StratboxValueError('sors.config_candidate_buckets', context=diagnostic_context(references={'setting': 'max_candidate_buckets', 'actual_type': type(self.max_candidate_buckets).__name__}, numbers={'value': self.max_candidate_buckets, 'boundary': 2}))
        if (
            self.max_relative_interval_width is not None
            and self.max_relative_interval_width <= 0
        ):
            raise StratboxValueError('sors.config_relative_interval_width', context=diagnostic_context(references={'setting': 'max_relative_interval_width', 'actual_type': type(self.max_relative_interval_width).__name__}, numbers={'value': self.max_relative_interval_width, 'boundary': 0}))
        if self.max_interval_width_mln is not None and self.max_interval_width_mln <= 0:
            raise StratboxValueError('sors.config_interval_width', context=diagnostic_context(references={'setting': 'max_interval_width_mln', 'actual_type': type(self.max_interval_width_mln).__name__}, numbers={'value': self.max_interval_width_mln, 'boundary': 0}))
        if self.min_preference_l1_gap_mln < 0:
            raise StratboxValueError('sors.config_preference_gap', context=diagnostic_context(references={'setting': 'min_preference_l1_gap_mln', 'actual_type': type(self.min_preference_l1_gap_mln).__name__}, numbers={'value': self.min_preference_l1_gap_mln, 'boundary': 0}))
        if (
            self.max_linf_degradation_mln is not None
            and self.max_linf_degradation_mln < 0
        ):
            raise StratboxValueError('sors.config_linf_degradation', context=diagnostic_context(references={'setting': 'max_linf_degradation_mln', 'actual_type': type(self.max_linf_degradation_mln).__name__}, numbers={'value': self.max_linf_degradation_mln, 'boundary': 0}))
        if self.max_l1_degradation_mln < 0:
            raise StratboxValueError('sors.config_l1_degradation', context=diagnostic_context(references={'setting': 'max_l1_degradation_mln', 'actual_type': type(self.max_l1_degradation_mln).__name__}, numbers={'value': self.max_l1_degradation_mln, 'boundary': 0}))
        if self.max_joint_selection_targets <= 0:
            raise StratboxValueError('sors.config_joint_targets', context=diagnostic_context(references={'setting': 'max_joint_selection_targets', 'actual_type': type(self.max_joint_selection_targets).__name__}, numbers={'value': self.max_joint_selection_targets, 'boundary': 1}))


@dataclass(frozen=True, slots=True)
class SorsOptimizationConfig:
    """Optimization waves after deterministic publication closure is exhausted."""
    __semantic_type_id__ = 'domain.cbr.calculations.sors.contracts.sors_optimization_config'

    mode: str = 'none'
    scope: SorsTargetScope = field(default_factory=SorsTargetScope)
    max_targets: int | None = 250
    max_fixed_point_rounds: int = 20
    include_internal_components: bool = True
    strict_minmax_enabled: bool = True
    rounding_optimal_enabled: bool = True
    selection: SorsSelectionPolicy = field(default_factory=SorsSelectionPolicy)
    per_solve_time_limit_seconds: float | None = 30.0
    solver: str = 'simplex'
    rounding_solver: str = 'ipm'
    run_crossover: str = 'choose'
    threads: int = 1

    def __post_init__(self) -> None:
        if self.mode not in _OPTIMIZATION_MODES:
            raise StratboxValueError('sors.config_optimization_mode', context=diagnostic_context(references={'setting': 'mode', 'actual': self.mode}, sequences={'allowed_values': tuple(sorted(_OPTIMIZATION_MODES))}))
        if self.max_fixed_point_rounds <= 0 or self.threads <= 0:
            raise StratboxValueError('sors.config_rounds_threads', context=diagnostic_context(numbers={'max_rounds': self.max_fixed_point_rounds, 'threads': self.threads}))
        if self.max_targets is not None and self.max_targets < 0:
            raise StratboxValueError('sors.config_max_targets', context=diagnostic_context(references={'setting': 'max_targets', 'actual_type': type(self.max_targets).__name__}, numbers={'value': self.max_targets, 'boundary': 0}))
        if self.mode == 'targets' and not (
            self.scope.region_codes or self.scope.region_names or self.scope.class_codes
        ):
            raise StratboxValueError('sors.config_target_scope', context=diagnostic_context(references={'mode': self.mode}, numbers={'region_codes': len(self.scope.region_codes), 'region_names': len(self.scope.region_names), 'class_codes': len(self.scope.class_codes)}))
        if self.mode == 'priority' and self.max_targets is None:
            raise StratboxValueError('sors.config_priority_target_limit', context=diagnostic_context(references={'mode': self.mode}))
        if self.mode == 'all' and self.max_targets is not None:
            raise StratboxValueError('sors.config_exhaustive_target_limit', context=diagnostic_context(references={'mode': self.mode}, numbers={'max_targets': self.max_targets}))
        for name, value in (
            ('solver', self.solver),
            ('rounding_solver', self.rounding_solver),
        ):
            if value not in _HIGHS_SOLVERS:
                raise StratboxValueError('sors.config_solver', context=diagnostic_context(references={'setting': name, 'actual': value}, sequences={'allowed_values': tuple(sorted(_HIGHS_SOLVERS))}))
        if self.run_crossover not in _HIGHS_CROSSOVER_MODES:
            raise StratboxValueError('sors.config_crossover', context=diagnostic_context(references={'setting': 'run_crossover', 'actual': self.run_crossover}, sequences={'allowed_values': tuple(sorted(_HIGHS_CROSSOVER_MODES))}))
        if (
            self.per_solve_time_limit_seconds is not None
            and self.per_solve_time_limit_seconds <= 0
        ):
            raise StratboxValueError('sors.config_solve_time_limit', context=diagnostic_context(references={'setting': 'per_solve_time_limit_seconds', 'actual_type': type(self.per_solve_time_limit_seconds).__name__}, numbers={'value': self.per_solve_time_limit_seconds, 'boundary': 0}))


@dataclass(frozen=True, slots=True)
class SorsCrosswalkConfig:
    __semantic_type_id__ = 'domain.cbr.calculations.sors.contracts.sors_crosswalk_config'
    mode: str = 'disabled'
    mapping_fingerprint: str | None = None
    scenario_ids: tuple[str, ...] = ('core',)
    scenario_policy: str = 'feasible_envelope'
    scope: SorsTargetScope = field(default_factory=SorsTargetScope)
    max_targets: int | None = 250
    point_tolerance: float = 1e-6
    closure_max_passes: int = 50
    per_solve_time_limit_seconds: float | None = 300.0
    batch_time_limit_seconds: float | None = None
    model_reset_interval: int = 25
    threads: int = 1

    def __post_init__(self) -> None:
        if self.mode not in _CROSSWALK_MODES:
            raise StratboxValueError('sors.config_crosswalk_mode', context=diagnostic_context(references={'setting': 'mode', 'actual': self.mode}, sequences={'allowed_values': tuple(sorted(_CROSSWALK_MODES))}))
        if not self.scenario_ids:
            raise StratboxValueError('sors.config_crosswalk_scenarios_required', context=diagnostic_context(numbers={'scenario_count': len(self.scenario_ids)}, sequences={'scenario_refs': self.scenario_ids}))
        if len(set(self.scenario_ids)) != len(self.scenario_ids):
            raise StratboxValueError('sors.config_crosswalk_scenarios_unique', context=diagnostic_context(numbers={'scenario_count': len(self.scenario_ids)}, sequences={'scenario_refs': self.scenario_ids}))
        if self.scenario_policy not in _CROSSWALK_SCENARIO_POLICIES:
            raise StratboxValueError('sors.config_crosswalk_scenario_policy', context=diagnostic_context(references={'setting': 'scenario_policy', 'actual': self.scenario_policy}, sequences={'allowed_values': tuple(sorted(_CROSSWALK_SCENARIO_POLICIES))}))
        if self.scenario_policy == 'single' and len(self.scenario_ids) != 1:
            raise StratboxValueError('sors.config_crosswalk_single_scenario', context=diagnostic_context(numbers={'scenario_count': len(self.scenario_ids)}, sequences={'scenario_refs': self.scenario_ids}))
        if not isfinite(self.point_tolerance) or self.point_tolerance <= 0 or self.closure_max_passes <= 0:
            raise StratboxValueError('sors.config_crosswalk_tolerance_passes', context=diagnostic_context(numbers={'tolerance': self.point_tolerance, 'max_passes': self.closure_max_passes}))
        if self.max_targets is not None and self.max_targets < 0:
            raise StratboxValueError('sors.config_crosswalk_target_limit', context=diagnostic_context(references={'setting': 'max_targets', 'actual_type': type(self.max_targets).__name__}, numbers={'value': self.max_targets, 'boundary': 0}))
        if self.mode == 'targets' and not (
            self.scope.region_codes or self.scope.region_names or self.scope.class_codes
        ):
            raise StratboxValueError('sors.config_crosswalk_target_scope', context=diagnostic_context(references={'mode': self.mode}, numbers={'region_codes': len(self.scope.region_codes), 'region_names': len(self.scope.region_names), 'class_codes': len(self.scope.class_codes)}))
        if self.mode == 'all' and self.max_targets is not None:
            raise StratboxValueError('sors.config_crosswalk_exhaustive_limit', context=diagnostic_context(references={'mode': self.mode}, numbers={'max_targets': self.max_targets}))
        if self.model_reset_interval <= 0 or self.threads <= 0:
            raise StratboxValueError('sors.config_crosswalk_reset_threads', context=diagnostic_context(numbers={'reset_interval': self.model_reset_interval, 'threads': self.threads}))
        for name, value in (
            ('per_solve_time_limit_seconds', self.per_solve_time_limit_seconds),
            ('batch_time_limit_seconds', self.batch_time_limit_seconds),
        ):
            if value is not None and (not isfinite(value) or value <= 0):
                raise StratboxValueError('sors.config_crosswalk_time_limit', context=diagnostic_context(references={'setting': name, 'actual_type': type(value).__name__}, numbers={'value': value}))


@dataclass(frozen=True, slots=True)
class SorsRunConfig:
    __semantic_type_id__ = 'domain.cbr.calculations.sors.contracts.sors_run_config'
    as_of_date: str
    publication_step: float = 1.0
    point_tolerance: float = 1e-6
    primary_portfolio_scope: str = 'CORPORATE_TOTAL'
    deterministic: SorsDeterministicConfig = field(default_factory=SorsDeterministicConfig)
    optimization: SorsOptimizationConfig = field(default_factory=SorsOptimizationConfig)

    @property
    def rules_fingerprint(self) -> str:
        from stratbox.domains.russia.cbr.calculations.sors.fingerprints import implementation_fingerprint
        return implementation_fingerprint()

    def __post_init__(self) -> None:
        try:
            date.fromisoformat(self.as_of_date)
        except (TypeError, ValueError):
            raise StratboxValueError('sors.config_as_of_date',
                context={'actual_type': type(self.as_of_date).__name__}) from None
        if not isfinite(self.publication_step) or self.publication_step <= 0:
            raise StratboxValueError('sors.config_publication_step', context=diagnostic_context(references={'setting': 'publication_step', 'actual_type': type(self.publication_step).__name__}, numbers={'value': self.publication_step, 'boundary': 0}))
        if not isfinite(self.point_tolerance) or self.point_tolerance <= 0:
            raise StratboxValueError('sors.config_point_tolerance', context=diagnostic_context(references={'setting': 'point_tolerance', 'actual_type': type(self.point_tolerance).__name__}, numbers={'value': self.point_tolerance, 'boundary': 0}))
        if self.primary_portfolio_scope != PRIMARY_PORTFOLIO_SCOPE:
            raise StratboxValueError('sors.config_primary_portfolio', context=diagnostic_context(references={'actual': self.primary_portfolio_scope, 'expected': PRIMARY_PORTFOLIO_SCOPE}))
