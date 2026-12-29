"""Prepare a complete, reusable set of SORS presentation tables."""
from __future__ import annotations

from stratbox.shared.errors import StratboxValueError
from dataclasses import asdict
import re
import pandas as pd
from stratbox.domains.russia.cbr.calculations.sors.results import SorsRestorationResult, SorsCrosswalkResult
from stratbox.domains.russia.cbr.products.corporate_lending.sors.contracts import SorsWorkbookRequest
from stratbox.domains.russia.cbr.products.corporate_lending.sors.results import SorsViewPack
from stratbox.domains.russia.cbr.products.corporate_lending.sors.views import build_sors_pivot
from stratbox.domains.russia.cbr.calculations.sors.identity import source_uses

_PRIMARY_COLUMNS = (
    'as_of_date', 'region_code', 'class_code', 'metric',
    'value', 'value_precision', 'published_value', 'exact_value',
    'publication_status', 'latent_status', 'evidence_method', 'assumption_tier', 'evidence_strength', 'fact_id',
    'feasibility_confirmed', 'lower_bound', 'upper_bound',
    'lower_attained', 'upper_attained', 'interval_width',
    'identification_status', 'derivation_method', 'is_primary_fact',
    'is_reconstructed', 'bounds_certified', 'value_identified',
    'is_final_accepted', 'is_estimate', 'is_benchmark_estimate',
    'benchmark_value', 'evidence_layer', 'evidence_profile', 'mapping_fingerprint',
    'scenario_ids', 'scenario_coverage_complete', 'source_observation_ids',
    'supporting_partition_ids', 'supporting_relation_ids', 'supporting_fact_ids', 'proof_ids', 'is_zero_at_published_precision', 'is_exact_zero',
    'is_lp_certified', 'lp_lower_certified', 'lp_upper_certified',
)


_REGION_COLUMNS = (
    'region_code', 'region_name', 'region_order',
    'federal_district_code', 'federal_district_name',
    'federal_district_order',
)

_CLASS_COLUMNS = (
    'class_code', 'class_name', 'class_order',
    'section_code', 'section_name', 'section_order',
    'publication_category_code', 'is_individually_published',
)

_METRIC_COLUMNS = ('metric', 'metric_name', 'metric_order', 'unit')



def _sheet_name(value: str, used: set[str]) -> str:
    cleaned = re.sub(r'[:\\/?*\[\]]', '_', value).strip() or 'Sheet'
    candidate = cleaned[:31]
    suffix = 2
    while candidate in used:
        tail = f'_{suffix}'
        candidate = f'{cleaned[:31-len(tail)]}{tail}'
        suffix += 1
    used.add(candidate)
    return candidate


def build_sors_views(result: SorsRestorationResult | SorsCrosswalkResult,
                     request: SorsWorkbookRequest, *, checkpoint=lambda: None, budget=None) -> SorsViewPack:
    used: set[str] = set()
    frames: list[tuple[str, pd.DataFrame]] = []

    def queue(frame: pd.DataFrame, name: str) -> None:
        frames.append((_sheet_name(name, used), frame))

    if request.include_primary_grid:
        columns = [
            column
            for column in _PRIMARY_COLUMNS
            if column in result.regional_okved2_grid
        ]
        primary = result.regional_okved2_grid[columns]
        chunk_size = request.primary_grid_rows_per_sheet
        if chunk_size is None:
            queue(primary, 'Regional_OKVED2')
        else:
            for start in range(0, len(primary), chunk_size):
                part = start // chunk_size + 1
                name = 'Regional_OKVED2' if part == 1 else f'Regional_OKVED2_{part:02d}'
                queue(primary.iloc[start : start + chunk_size], name)
    if request.include_dimensions:
        region_columns = [
            column for column in _REGION_COLUMNS
            if column in result.regional_okved2_grid
        ]
        class_columns = [
            column for column in _CLASS_COLUMNS
            if column in result.regional_okved2_grid
        ]
        metric_columns = [
            column for column in _METRIC_COLUMNS
            if column in result.regional_okved2_grid
        ]
        queue(
            result.regional_okved2_grid[region_columns]
            .drop_duplicates('region_code')
            .sort_values('region_order', kind='stable')
            .reset_index(drop=True),
            'Regions',
        )
        queue(
            result.regional_okved2_grid[class_columns]
            .drop_duplicates('class_code')
            .sort_values('class_order', kind='stable')
            .reset_index(drop=True),
            'OKVED2',
        )
        queue(
            result.regional_okved2_grid[metric_columns]
            .drop_duplicates('metric')
            .sort_values('metric_order', kind='stable')
            .reset_index(drop=True),
            'Metrics',
        )
    strict_source = (
        result
        if isinstance(result, SorsRestorationResult)
        else result.strict_result
    )
    if request.include_restored_facts and strict_source is not None:
        columns = [
            column for column in _PRIMARY_COLUMNS
            if column in strict_source.restored_facts_grid
        ]
        queue(strict_source.restored_facts_grid[columns], 'Restored_Facts')
    if isinstance(result, SorsCrosswalkResult):
        if request.include_crosswalk_facts:
            columns = [
                column for column in _PRIMARY_COLUMNS
                if column in result.crosswalk_facts_grid
            ]
            queue(result.crosswalk_facts_grid[columns], 'Crosswalk_Facts')
        if request.include_crosswalk_bounds:
            queue(result.crosswalk_bounds_grid, 'Crosswalk_Bounds')
            queue(result.scenario_bounds_grid, 'Crosswalk_Scenarios')
        if request.include_crosswalk_mapping:
            queue(result.mapping_edges_grid, 'Crosswalk_Edges')
            queue(result.relations_grid, 'Crosswalk_Relations')
    if request.include_validation and strict_source is not None:
        queue(strict_source.validation_grid, 'Validation')
    if request.include_conflicts:
        queue(result.conflicts_grid, 'Conflicts')
    if request.include_source_grid and strict_source is not None:
        queue(strict_source.source_grid, 'SourceGrid')
    if request.include_components and strict_source is not None:
        queue(strict_source.components_grid, 'Components')
    if request.include_fact_ledger and strict_source is not None:
        queue(strict_source.facts_ledger_grid, 'Fact_Ledger')
        queue(strict_source.current_component_facts_grid, 'Current_Component_Facts')
    if request.include_publication_partitions and strict_source is not None:
        queue(strict_source.publication_partitions_grid, 'Publication_Partitions')
    if request.include_publication_tokens and strict_source is not None:
        queue(strict_source.publication_tokens_grid, 'Publication_Tokens')
    if request.include_inheritance_events and strict_source is not None:
        queue(strict_source.inheritance_events_grid, 'Inheritance_Events')
    if request.include_promotion_events and strict_source is not None:
        queue(strict_source.promotion_events_grid, 'Promotions')
    if request.include_fixed_point_passes and strict_source is not None:
        queue(strict_source.fixed_point_passes_grid, 'Fixed_Point_Passes')
    if request.include_optimization_rounds and strict_source is not None:
        queue(strict_source.optimization_rounds_grid, 'Optimization_Rounds')
    if request.include_target_bounds and strict_source is not None:
        queue(strict_source.target_bounds_grid, 'Target_Bounds')
    if request.include_rounding_profiles and strict_source is not None:
        queue(strict_source.rounding_profiles_grid, 'Rounding_Profiles')
    if request.include_selection_attempts and strict_source is not None:
        queue(strict_source.selection_attempts_grid, 'Selection_Attempts')
    if request.include_derivations:
        queue(result.derivations_grid, 'Derivations')
    if request.include_constraints:
        queue(result.constraints_grid, 'Constraints')
    if request.include_solver_runs:
        queue(result.solver_runs_grid, 'SolverRuns')
    if request.include_metadata_sheet:
        queue(result.audit_grid, 'Audit')
        if strict_source is not None:
            queue(pd.DataFrame([asdict(strict_source.summary)]), 'Parameters')
    for position, pivot_request in enumerate(request.pivots, start=1):
        pivot = build_sors_pivot(result, pivot_request, budget=budget)
        selector = pivot.selected_region_name if pivot.orientation == 'REGION_TO_CLASSES' else pivot.selected_class_code
        queue(pivot.table, f'Pivot_{position}_{selector}')

    if not frames:
        raise StratboxValueError('cbr.sors_product_invalid', context={'condition': 'sheets_empty', 'actual_count': len(frames)})
    checkpoint()
    if budget is not None:
        budget.check("cells", sum((len(frame) + 1) * len(frame.columns) for _, frame in frames))
    return SorsViewPack(tuple((name, frame.copy(deep=True)) for name, frame in frames),
                        result.evidence.output if result.evidence is not None else None,
                        source_uses=source_uses(result))
