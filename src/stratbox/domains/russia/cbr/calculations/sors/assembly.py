from __future__ import annotations

from stratbox.shared.errors import StratboxValueError, StratboxRuntimeError, StratboxTypeError, StratboxKeyError
from stratbox.domains.russia.cbr.calculations.sors._diagnostics import diagnostic_context

import hashlib
import math
import re
from dataclasses import asdict, is_dataclass
from decimal import Decimal
from datetime import datetime, timezone

import pandas as pd


from stratbox import __version__ as STRATBOX_VERSION
from stratbox.shared.identity import canonical_manifest_bytes
from stratbox.shared.data.tables import table_identity
from stratbox.shared.reference.assets import qualified_reference_use
from stratbox.domains.russia.cbr.calculations.sors.contracts import SorsRunConfig
from stratbox.domains.russia.cbr.calculations.sors.inputs.contracts import SorsSourceBundle
from stratbox.domains.russia.cbr.calculations.sors.inputs.dependencies import DEPENDENCIES
from stratbox.domains.russia.cbr.calculations.sors.portfolio import PORTFOLIO_SCOPES
from stratbox.domains.russia.cbr.calculations.sors.portfolio import PRIMARY_PORTFOLIO_SCOPE
from stratbox.domains.russia.cbr.calculations.sors.result_grid import build_components_grid
from stratbox.domains.russia.cbr.calculations.sors.result_grid import build_regional_okved2_grid
from stratbox.domains.russia.cbr.calculations.sors.results import SorsRestorationResult
from stratbox.domains.russia.cbr.calculations.sors.results import SorsRunSummary
from stratbox.domains.russia.cbr.calculations.sors.strict.compiler import refresh_strict_problem_bounds


def _package_version() -> str:
    return STRATBOX_VERSION


def _manifestable(value):
    """Deterministic and strict representation for an identity-bearing parameter."""
    if is_dataclass(value) and not isinstance(value, type):
        return _manifestable(asdict(value))
    if isinstance(value, float):
        if not math.isfinite(value):
            raise StratboxValueError('sors.identity_parameter_nonfinite')
        return Decimal(str(value))
    if isinstance(value, dict):
        if not all(isinstance(k, str) for k in value):
            raise StratboxValueError('sors.identity_parameter_keys', context=diagnostic_context(numbers={'entry_count': len(value)}))
        return {key: _manifestable(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_manifestable(item) for item in value]
    if value is None or type(value) in (str, int, bool, Decimal):
        return value
    raise StratboxTypeError('sors.identity_parameter_type', context=diagnostic_context(references={'actual_type': type(value).__name__}))


def _hash_payload(payload: dict[str, object], length: int = 24) -> str:
    return hashlib.sha256(canonical_manifest_bytes(_manifestable(payload))).hexdigest()[:length]


_STRICT_SOURCE_SERIES = frozenset(item.source_series for item in DEPENDENCIES if item.required)

def _identities(bundle: SorsSourceBundle, config: SorsRunConfig) -> tuple[str, str, str]:
    """Separate input dataset, strict mathematical model and execution settings.

    The basis includes exact packaged classifier evidence and all parameter
    surfaces which influence strict or algorithmic computations.
    """
    manifest = bundle.source_manifest_grid
    if not {"source_series", "sha256"}.issubset(manifest.columns):
        raise StratboxValueError('sors.source_manifest_fields', context=diagnostic_context(sequences={'required_fields': ('source_series','sha256')}))
    manifest = manifest.sort_values("source_series")
    source_rows = manifest[["source_series", "sha256"]].to_dict("records")
    for row in source_rows:
        if (not isinstance(row["source_series"], str) or not row["source_series"]
                or not isinstance(row["sha256"], str)
                or re.fullmatch(r"[0-9a-f]{64}", row["sha256"]) is None):
            raise StratboxValueError('sors.source_manifest_identity_invalid', context=diagnostic_context(references={'source_ref': row["source_series"], 'digest_type': type(row["sha256"]).__name__}))
    if len(set(manifest["source_series"])) != len(manifest):
        raise StratboxValueError('sors.source_manifest_duplicate_series', context=diagnostic_context(numbers={'row_count': len(manifest), 'distinct_series': len(set(manifest["source_series"]))}))
    dataset_id = _hash_payload({
        "identity_schema": "sors.dataset",
        "as_of_date": config.as_of_date,
        "sources": source_rows,
    })
    strict_rows = manifest[manifest["source_series"].isin(_STRICT_SOURCE_SERIES)]
    missing = _STRICT_SOURCE_SERIES - set(strict_rows["source_series"])
    if missing:
        raise StratboxValueError('sors.source_manifest_incomplete', context=diagnostic_context(numbers={'missing_count': len(missing)}, sequences={'missing_series': missing}))
    classifier = qualified_reference_use(
        bundle.lineage, package="stratbox.shared.reference.okved2", role="data"
    )
    strict_model_id = _hash_payload({
        "identity_schema": "sors.strict_model",
        "dataset_sources": strict_rows[["source_series", "sha256"]].to_dict("records"),
        "publication_step": config.publication_step,
        "point_tolerance": config.point_tolerance,
        "rules_fingerprint": config.rules_fingerprint,
        "primary_portfolio_scope": config.primary_portfolio_scope,
        "portfolio_scopes": PORTFOLIO_SCOPES,
        "regions": tuple(bundle.atomic_regions_grid["region_code"].astype(str)),
        "classes": tuple(bundle.okved2_classes_grid["class_code"].astype(str)),
        "classification_reference": classifier.manifest_entry(),
        "interpreted_input_content": table_identity(tuple((name, getattr(bundle, name)) for name in (
            "regional_traditional_grid", "national_traditional_grid", "national_okved2_grid",
            "federal_district_okved2_grid", "sme_national_totals_grid", "sme_national_okved2_grid",
            "sme_ie_national_okved2_grid", "sme_federal_district_okved2_grid", "sme_regional_totals_grid",
            "sme_ie_regional_totals_grid", "geography_nodes_grid", "atomic_regions_grid",
            "okved2_classes_grid", "publication_categories_grid")), allow_infinite=True).sha256,
        "inheritance_enabled": config.deterministic.inheritance_enabled,
    })
    execution_run_id = _hash_payload({
        "identity_schema": "sors.execution",
        "strict_model_id": strict_model_id,
        "deterministic": config.deterministic,
        "optimization": config.optimization,
        "point_tolerance": config.point_tolerance,
        "package_version": _package_version(),
    })
    return dataset_id, strict_model_id, execution_run_id


def _concat(frames: list[pd.DataFrame]) -> pd.DataFrame:
    usable = [frame.dropna(axis=1, how='all') for frame in frames if frame is not None and not frame.empty]
    return pd.concat(usable, ignore_index=True, sort=False) if usable else pd.DataFrame()


def _constraint_records(frame: pd.DataFrame) -> pd.DataFrame:
    """Expose expression coordinates as immutable data, independent of NumPy."""
    result = frame.copy(deep=True)
    for name, convert in (("expression_indices", int), ("expression_coefficients", float)):
        if name in result.columns:
            result[name] = result[name].map(lambda values: tuple(convert(value) for value in values))
    return result


def assemble_result(bundle, config, graph, publication_graph, closure_state, ledger,
                    compilation, feasibility, deterministic, optimization=None,
                    conflicts=None):
    """Assemble qualified data from independently accepted calculation stages."""
    dataset_id, strict_model_id, execution_run_id = _identities(bundle, config)
    strict_status = feasibility.feasibility.status
    if feasibility.feasibility.success:
        strict_status = "OPTIMAL"
    conflicts = pd.DataFrame() if conflicts is None else conflicts.copy(deep=True)
    solver_frames = [feasibility.solver_runs_grid]
    if optimization is not None and not optimization.solver_runs_grid.empty:
        solver_frames.append(optimization.solver_runs_grid)
    final_problem = refresh_strict_problem_bounds(
        compilation.problem, closure_state.quantities_grid
    )
    current_facts = ledger.facts_grid(current_only=True)
    primary_grid = build_regional_okved2_grid(
        bundle,
        closure_state.quantities_grid,
        ledger.facts_grid(),
        as_of_date=config.as_of_date,
        dataset_id=dataset_id,
        strict_model_id=strict_model_id,
        execution_run_id=execution_run_id,
        feasibility_confirmed=bool(ledger.feasibility_confirmed),
        rules_fingerprint=config.rules_fingerprint,
        solver_backend=feasibility.backend,
        solver_version=feasibility.version,
    )
    components_grid = build_components_grid(
        bundle,
        closure_state.quantities_grid,
        ledger.facts_grid(),
        as_of_date=config.as_of_date,
        dataset_id=dataset_id,
        strict_model_id=strict_model_id,
        execution_run_id=execution_run_id,
    )
    restored_facts = primary_grid[primary_grid['is_primary_fact'].astype(bool)].copy()
    component_facts = (
        current_facts[current_facts['quantity_kind'].astype(str).eq('ATOMIC_COMPONENT')].copy()
        if not current_facts.empty
        else pd.DataFrame()
    )

    accepted_current = (
        current_facts[current_facts['is_accepted_fact'].astype(bool)]
        if not current_facts.empty
        else pd.DataFrame()
    )
    primary_accepted = (
        accepted_current[
            accepted_current['portfolio_scope'].astype(str).eq(PRIMARY_PORTFOLIO_SCOPE)
        ]
        if not accepted_current.empty
        else pd.DataFrame()
    )
    auxiliary_accepted = (
        accepted_current[
            ~accepted_current['portfolio_scope'].astype(str).eq(PRIMARY_PORTFOLIO_SCOPE)
        ]
        if not accepted_current.empty
        else pd.DataFrame()
    )
    method_counts = (
        primary_accepted['evidence_method'].value_counts().to_dict()
        if not primary_accepted.empty
        else {}
    )
    publication_zero_facts = (
        int(primary_accepted['published_value'].astype(float).eq(0.0).sum())
        if not primary_accepted.empty
        else 0
    )
    deterministic_passes = deterministic.passes
    deterministic_bound_updates = deterministic.bound_updates
    fixed_point_frames = [deterministic.passes_grid]
    inheritance_frames = [deterministic.inheritance_events_grid]
    token_frames = [deterministic.tokens_grid]
    optimization_status = 'DISABLED'
    optimization_rounds = 0
    optimization_targets = 0
    rounding_profiles = pd.DataFrame()
    optimization_rounds_grid = pd.DataFrame()
    target_bounds_grid = pd.DataFrame()
    selection_attempts_grid = pd.DataFrame()
    if optimization is not None:
        optimization_status = optimization.status
        optimization_rounds = optimization.rounds
        optimization_targets = optimization.targets_attempted
        fixed_point_frames.append(optimization.deterministic_passes_grid)
        inheritance_frames.append(optimization.inheritance_events_grid)
        token_frames.append(optimization.tokens_grid)
        rounding_profiles = optimization.rounding_profiles_grid
        optimization_rounds_grid = optimization.optimization_rounds_grid
        target_bounds_grid = optimization.target_bounds_grid
        selection_attempts_grid = optimization.selection_attempts_grid
    all_fixed_point_passes = _concat(fixed_point_frames)
    all_inheritance = _concat(inheritance_frames)
    all_tokens = _concat(token_frames)
    if not all_tokens.empty and 'token_id' in all_tokens:
        all_tokens = all_tokens.drop_duplicates('token_id', keep='last').reset_index(drop=True)
    solver_runs = _concat(solver_frames)
    if not all_fixed_point_passes.empty:
        deterministic_passes = len(all_fixed_point_passes)
        deterministic_bound_updates = int(
            all_fixed_point_passes.get('interval_bound_updates', pd.Series(dtype=float)).fillna(0).sum()
        )

    tau_star = None
    l1_star = None
    relaxed_l1_star = None
    relaxed_linf_at_l1 = None
    if not rounding_profiles.empty:
        optimal_profiles = rounding_profiles[rounding_profiles['status'].eq('OPTIMAL')]
        if not optimal_profiles.empty:
            profile_row = optimal_profiles.iloc[-1]
            tau_star = float(profile_row.tau_star_mln)
            l1_star = float(profile_row.l1_star_mln)
            relaxed_l1_value = getattr(profile_row, 'relaxed_l1_star_mln', None)
            relaxed_linf_value = getattr(profile_row, 'relaxed_linf_at_l1_mln', None)
            if relaxed_l1_value is not None and not pd.isna(relaxed_l1_value):
                relaxed_l1_star = float(relaxed_l1_value)
            if relaxed_linf_value is not None and not pd.isna(relaxed_linf_value):
                relaxed_linf_at_l1 = float(relaxed_linf_value)

    summary = SorsRunSummary(
        dataset_id=dataset_id,
        strict_model_id=strict_model_id,
        execution_run_id=execution_run_id,
        as_of_date=config.as_of_date,
        publication_step=config.publication_step,
        strict_status=strict_status,
        solver_backend=feasibility.backend,
        solver_version=feasibility.version,
        source_rows=len(bundle.source_grid),
        atomic_regions=len(bundle.atomic_regions_grid),
        okved2_classes=len(bundle.okved2_classes_grid),
        portfolio_scopes=PORTFOLIO_SCOPES,
        primary_component_quantities=int(
            (
                closure_state.quantities_grid['quantity_kind'].eq('ATOMIC_COMPONENT')
                & closure_state.quantities_grid['portfolio_scope'].astype(str).eq(PRIMARY_PORTFOLIO_SCOPE)
            ).sum()
        ),
        auxiliary_component_quantities=int(
            (
                closure_state.quantities_grid['quantity_kind'].eq('ATOMIC_COMPONENT')
                & ~closure_state.quantities_grid['portfolio_scope'].astype(str).eq(PRIMARY_PORTFOLIO_SCOPE)
            ).sum()
        ),
        latent_component_quantities=int(
            closure_state.quantities_grid['quantity_kind'].eq('ATOMIC_COMPONENT').sum()
        ),
        regional_metric_rows=len(primary_grid),
        raw_publication_observations=len(graph.observation_bindings_grid),
        unique_publication_constraints=int(
            compilation.problem.constraints_grid['model_layer'].astype(str).eq('STRICT').sum()
        ),
        deterministic_status=deterministic.status,
        deterministic_passes=deterministic_passes,
        deterministic_bound_updates=deterministic_bound_updates,
        publication_facts=len(primary_accepted),
        publication_zero_facts=publication_zero_facts,
        inherited_facts=int(method_counts.get('PUBLISHED_VALUE_INHERITED', 0)),
        strict_identified_facts=int(
            method_counts.get('LATENT_POINT_IDENTIFIED', 0)
            + method_counts.get('PUBLISHED_BUCKET_IDENTIFIED', 0)
        ),
        rounding_optimal_facts=int(method_counts.get('ROUNDING_OPTIMUM_IDENTIFIED', 0)),
        rounding_preferred_facts=int(
            method_counts.get('ROUNDING_PREFERRED', 0)
            + method_counts.get('ROUNDING_PREFERRED_CLOSURE', 0)
        ),
        rounding_selected_facts=int(
            method_counts.get('ROUNDING_SELECTED', 0)
            + method_counts.get('ROUNDING_SELECTED_CLOSURE', 0)
        ),
        auxiliary_publication_facts=len(auxiliary_accepted),
        optimization_status=optimization_status,
        optimization_rounds=optimization_rounds,
        optimization_targets_attempted=optimization_targets,
        tau_star_mln=tau_star,
        l1_star_mln=l1_star,
        relaxed_l1_star_mln=relaxed_l1_star,
        relaxed_linf_at_l1_mln=relaxed_linf_at_l1,
    )

    audit = pd.DataFrame([
        {'key': 'created_at_utc', 'value': datetime.now(timezone.utc).isoformat()},
        {'key': 'strategy_box_version', 'value': _package_version()},
        {'key': 'dataset_id', 'value': dataset_id},
        {'key': 'strict_model_id', 'value': strict_model_id},
        {'key': 'execution_run_id', 'value': execution_run_id},
        {'key': 'rules_fingerprint', 'value': config.rules_fingerprint},
        {'key': 'primary_portfolio_scope', 'value': config.primary_portfolio_scope},
        {'key': 'auxiliary_portfolio_scopes', 'value': ('SME', 'SME_IE')},
        {'key': 'strict_status', 'value': strict_status},
        {'key': 'deterministic_status', 'value': deterministic.status},
        {'key': 'optimization_status', 'value': optimization_status},
        {'key': 'publication_step', 'value': config.publication_step},
        {'key': 'strict_variables', 'value': final_problem.num_variables},
        {'key': 'solver_constraints', 'value': final_problem.num_constraints},
        {
            'key': 'official_publication_constraints',
            'value': int(
                final_problem.constraints_grid['model_layer'].astype(str).eq('STRICT').sum()
            ),
        },
        {'key': 'strict_nnz', 'value': final_problem.matrix.nnz},
        {'key': 'portfolio_scopes', 'value': PORTFOLIO_SCOPES},
        {'key': 'primary_component_quantities', 'value': summary.primary_component_quantities},
        {'key': 'auxiliary_component_quantities', 'value': summary.auxiliary_component_quantities},
        {'key': 'latent_component_quantities', 'value': summary.latent_component_quantities},
        {'key': 'publication_partitions', 'value': len(publication_graph.partitions_grid)},
        {'key': 'publication_facts', 'value': summary.publication_facts},
        {'key': 'auxiliary_publication_facts', 'value': summary.auxiliary_publication_facts},
        {'key': 'publication_zero_facts', 'value': summary.publication_zero_facts},
        {'key': 'inherited_facts', 'value': summary.inherited_facts},
        {'key': 'rounding_tau_star_mln', 'value': tau_star},
        {'key': 'rounding_l1_star_mln', 'value': l1_star},
        {'key': 'rounding_relaxed_l1_star_mln', 'value': relaxed_l1_star},
        {'key': 'rounding_relaxed_linf_at_l1_mln', 'value': relaxed_linf_at_l1},
        {
            'key': 'restoration_architecture',
            'value': (
                'latent interval graph → deterministic publication fixed point '
                '(zero/bucket ↔ inheritance) → global feasibility → strict min/max '
                '→ deterministic fixed point → minimum rounding distortion → '
                'optimal-face certification/selection → deterministic fixed point'
            ),
        },
        {
            'key': 'crosswalk_relation_system',
            'value': 'separate conditional evidence layer after the official publication fixed point',
        },
    ])

    return SorsRestorationResult(
        source_grid=bundle.source_grid,
        source_manifest_grid=bundle.source_manifest_grid,
        validation_grid=bundle.validation_grid,
        regional_okved2_grid=primary_grid,
        components_grid=components_grid,
        restored_facts_grid=restored_facts,
        derivations_grid=closure_state.derivations_grid,
        constraints_grid=_constraint_records(final_problem.constraints_grid),
        variables_grid=final_problem.variables_grid,
        solver_runs_grid=solver_runs,
        conflicts_grid=conflicts,
        audit_grid=audit,
        summary=summary,
        facts_ledger_grid=ledger.facts_grid(),
        current_component_facts_grid=component_facts,
        publication_partitions_grid=publication_graph.partitions_grid,
        inheritance_events_grid=all_inheritance,
        publication_tokens_grid=all_tokens,
        promotion_events_grid=ledger.promotion_events_grid(),
        fixed_point_passes_grid=all_fixed_point_passes,
        optimization_rounds_grid=optimization_rounds_grid,
        target_bounds_grid=target_bounds_grid,
        rounding_profiles_grid=rounding_profiles,
        selection_attempts_grid=selection_attempts_grid,
        source_bundle=bundle,
        run_config=config,
    )
