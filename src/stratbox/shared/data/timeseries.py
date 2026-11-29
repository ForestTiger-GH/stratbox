"""Timeseries semantic contracts."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError

from collections.abc import Mapping
from dataclasses import dataclass, field, fields, is_dataclass, replace
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.codecs.immutable import immutable




@dataclass(frozen=True)
class TimeSeries:
    __semantic_type_id__ = 'data.time_series'
    coordinates: Mapping[str, object]
    periods: tuple[object, ...]
    values: tuple[object, ...]
    unit: str
    frequency: str
    measure_kind: str
    lineage: tuple[object, ...] = ()
    assessment: Assessment = Assessment()
    source_uses: tuple[object, ...] = ()

    def __post_init__(self):
        if len(self.periods) != len(self.values) or len(set(self.periods)) != len(self.periods):
            raise StratboxValueError("timeseries.invalid_periods")
        object.__setattr__(self, "coordinates", immutable(self.coordinates))
        for name in ("periods", "values", "lineage", "source_uses"):
            object.__setattr__(self, name, tuple(getattr(self, name)))


@dataclass(frozen=True)
class AdjustmentDiagnostics:
    __semantic_type_id__ = 'data.adjustment_diagnostics'
    input_identity: str
    checks: Mapping[str, bool]
    findings: tuple[str, ...] = ()
    assessment: Assessment = Assessment()

    def __post_init__(self):
        object.__setattr__(self, "checks", immutable(self.checks))
        object.__setattr__(self, "findings", tuple(self.findings))
        if not self.checks or any(type(value) is not bool for value in self.checks.values()):
            raise StratboxValueError("timeseries.diagnostic_checks_required")


@dataclass(frozen=True)
class TimeSeriesAdjustment:
    __semantic_type_id__ = 'data.time_series_adjustment'
    input_identity: str
    original: TimeSeries
    adjusted: TimeSeries
    method: str
    diagnostics: AdjustmentDiagnostics
    assessment: Assessment = Assessment()
