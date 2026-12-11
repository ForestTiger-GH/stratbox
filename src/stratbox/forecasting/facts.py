"""Select a reproducible historical baseline from an exact accepted dataset."""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date
from decimal import Context, Decimal, InvalidOperation, localcontext
from types import MappingProxyType
from typing import Protocol

from stratbox.forecasting.calendar import ForecastPeriod
from stratbox.forecasting.models import ForecastFacts, HistoricalValue, require_number, require_text
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.state_evidence import AcceptedUseRef
from stratbox.shared.errors import StratboxValueError


class AcceptedDatasetReader(Protocol):
    def value(self, reference: AcceptedUseRef, *, max_bytes: int) -> object: ...


@dataclass(frozen=True, slots=True)
class FactSelection:
    indicator_id: str
    period: ForecastPeriod
    unit: str
    where: Mapping[str, str] = field(default_factory=dict)

    def __post_init__(self):
        require_text(self.indicator_id)
        require_text(self.unit)
        if not isinstance(self.period, ForecastPeriod):
            raise StratboxValueError('forecast.facts_invalid')
        matches = dict(self.where)
        for name, value in matches.items():
            require_text(name)
            require_text(value)
        object.__setattr__(self, 'where', MappingProxyType(matches))


def _calendar_match(row, period: ForecastPeriod) -> bool:
    start = row.get('period_start')
    end = row.get('period_end')
    label = row.get('period')
    if start is not None and str(start) != period.start.isoformat():
        return False
    if end is not None and str(end) != period.end.isoformat():
        return False
    return label == period.label or (start is not None and end is not None
                                    and label in {None, period.start.isoformat(), period.end.isoformat()})


def _historical(row, semantics, selected: FactSelection) -> HistoricalValue:
    unit = row.get('unit', semantics.get('unit'))
    value = row.get('value')
    if (unit != selected.unit or type(value) not in {str, int, float, Decimal}
            or row.get('value_status') not in {None, 'known', 'present', 'observed', 'reported', 'derived', 'reconstructed', 'value', 'zero'}):
        raise StratboxValueError('forecast.facts_invalid')
    try:
        number = Decimal(str(value))
        scale = Decimal(str(row.get('scale', semantics.get('scale', 1))))
        require_number(number)
        require_number(scale)
        if scale <= 0:
            raise StratboxValueError('forecast.facts_invalid')
        # Preserve the source unit at base scale and retain the exact observation identity.
        with localcontext(Context(prec=3072, Emin=-16384, Emax=16384)):
            return HistoricalValue(selected.indicator_id, selected.period, number * scale, unit, fingerprint(row))
    except (InvalidOperation, ArithmeticError, StratboxValueError) as error:
        raise StratboxValueError('forecast.facts_invalid') from error


def load_facts(reader: AcceptedDatasetReader, reference: AcceptedUseRef, *, cutoff: date,
               selections: Sequence[FactSelection], max_bytes: int = 4 * 1024**2) -> ForecastFacts:
    if type(cutoff) is not date or not isinstance(reference, AcceptedUseRef) or not selections or any(
            not isinstance(item, FactSelection) or item.period.end > cutoff for item in selections):
        raise StratboxValueError('forecast.facts_invalid')
    dataset = reader.value(reference, max_bytes=max_bytes)
    if not isinstance(dataset, SourceDataset) or dataset.identity != reference.value_identity:
        raise StratboxValueError('forecast.facts_invalid')
    values = []
    for selection in selections:
        matches = []
        for row in dataset.rows:
            if _calendar_match(row, selection.period) and all(row.get(name) == value for name, value in selection.where.items()):
                matches.append(row)
                if len(matches) > 1:
                    raise StratboxValueError('forecast.facts_ambiguous')
        if not matches:
            raise StratboxValueError('forecast.facts_invalid')
        values.append(_historical(matches[0], dataset.semantics, selection))
    return ForecastFacts(reference, cutoff, tuple(values))
