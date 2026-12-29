"""Typed corporate lending contracts owned by this processing boundary."""
from __future__ import annotations

from stratbox.shared.errors import StratboxValueError
from stratbox.shared.errors.context import reference_context, safe_reference

from dataclasses import dataclass

from stratbox.domains.russia.cbr.calculations.sors.schema import TARGET_METRICS


@dataclass(frozen=True, slots=True)
class SorsPivotRequest:
    __semantic_type_id__ = 'domain.cbr.products.corporate_lending.sors.contracts.sors_pivot_request'
    region_code: str | None = None
    region_name: str | None = None
    class_code: str | None = None
    evidence_layer: str = 'PRIMARY'
    metrics: tuple[str, ...] = TARGET_METRICS
    include_unidentified: bool = True
    include_bounds: bool = False
    include_status: bool = True

    def __post_init__(self) -> None:
        region_selected = bool(self.region_code or self.region_name)
        class_selected = bool(self.class_code)
        if region_selected == class_selected:
            raise StratboxValueError('cbr.sors_product_invalid', context={'condition': 'selector_cardinality', 'actual_count': int(region_selected)+int(class_selected), 'expected_count': 1})
        unknown = sorted(set(self.metrics) - set(TARGET_METRICS))
        if unknown:
            raise StratboxValueError('cbr.sors_product_invalid', context={'condition': 'metrics_unknown', 'actual_count': len(unknown), 'unknown_metrics': tuple(safe_reference(value) for value in unknown[:16])})


@dataclass(frozen=True, slots=True)
class SorsWorkbookRequest:
    __semantic_type_id__ = 'domain.cbr.products.corporate_lending.sors.contracts.sors_workbook_request'
    include_source_grid: bool = False
    include_primary_grid: bool = True
    include_restored_facts: bool = True
    include_crosswalk_facts: bool = True
    include_crosswalk_bounds: bool = False
    include_crosswalk_mapping: bool = False
    include_components: bool = False
    include_fact_ledger: bool = True
    include_publication_partitions: bool = False
    include_publication_tokens: bool = False
    include_inheritance_events: bool = False
    include_promotion_events: bool = False
    include_fixed_point_passes: bool = False
    include_optimization_rounds: bool = False
    include_target_bounds: bool = False
    include_rounding_profiles: bool = False
    include_selection_attempts: bool = False
    include_derivations: bool = False
    include_constraints: bool = False
    include_validation: bool = True
    include_conflicts: bool = True
    include_solver_runs: bool = False
    include_metadata_sheet: bool = True
    include_dimensions: bool = True
    primary_grid_rows_per_sheet: int | None = None
    pivots: tuple[SorsPivotRequest, ...] = ()

    def __post_init__(self) -> None:
        if self.primary_grid_rows_per_sheet is not None and self.primary_grid_rows_per_sheet <= 0:
            raise StratboxValueError('cbr.sors_product_invalid', context={'condition': 'sheet_row_limit', 'actual_count': self.primary_grid_rows_per_sheet, 'expected_count': 1})
