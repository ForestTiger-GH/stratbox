"""CBR period and unit evidence shared by source interpretation and retained observations."""
from __future__ import annotations

import calendar
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
import re

from stratbox.domains.russia.cbr.common.contracts import StatisticalSettings
from stratbox.domains.russia.cbr.common.regional_finance import YEAR_START
from stratbox.shared.data.observations import PeriodRef
from stratbox.shared.time.reporting_dates import month_end

MILLION_RUBLES = ('RUB', 1_000_000)
_CUMULATIVE = re.compile(r'нарастающ|накоплен|накопительн|с начала|с января|\bytd\b|cumulativ')
_OTHER_BASIS = re.compile(
    r'\b(?:квартал\w*|полугоди\w*|с начала (?:месяца|квартала)|с момента|прирост\w*|'
    r'темп\w* роста|среднемесяч\w*|среднегод\w*|начислен\w* процентов)\b')
_INCOMPATIBLE_UNIT = re.compile(r'\b(?:шт|штук\w*|количество|кол-во|млрд|трлн|тыс|тысяч\w*)\b|₽')


_MONTHS = {name: index for index, name in enumerate(
    ("янв", "фев", "мар", "апр", "май", "июн", "июл", "авг", "сен", "окт", "ноя", "дек"), 1)}


MONTH_TOKEN = r"(?:янв(?:арь|аря)?|фев(?:раль|раля)?|мар(?:т|та)?|апр(?:ель|еля)?|ма[йя]|июн[ья]?|июл[ья]?|авг(?:уст|уста)?|сен(?:тябрь|тября)?|окт(?:ябрь|ября)?|ноя(?:брь|бря)?|дек(?:абрь|абря)?)\.?"


_SCALES = {"тыс": Decimal(1000), "млн": Decimal(1_000_000), "млрд": Decimal(1_000_000_000)}


_CURRENCY = r"(?:руб(?:\.|лей|ля|ль)?|долл(?:\.|аров|ара|ар)?|\$|usd|rub)"


def normalized_text(value):
    return " ".join(str(value).lower().replace("\xa0", " ").split())


def _date(value):
    if type(value) is datetime:
        return value.date()
    if type(value) is date:
        return value
    if isinstance(value, str):
        for pattern in ("%d.%m.%Y", "%Y-%m-%d", "%d/%m/%Y"):
            try:
                return datetime.strptime(value.strip(), pattern).date()
            except ValueError:
                pass
    return None


def month_period(year, month, frequency="month", *, start_month=None):
    end_month = month + 2 if frequency == "quarter" else 12 if frequency == "year" else month
    return PeriodRef("interval", start=date(year, start_month or month, 1),
                     end=date(year, end_month, calendar.monthrange(year, end_month)[1]))


def month_number(token):
    text = normalized_text(token)
    if re.fullmatch(MONTH_TOKEN, text):
        return 5 if text.rstrip(".") in {"май", "мая"} else _MONTHS.get(text[:3])
    return None


def direct_period(value):
    value = re.sub(r"\*+$", "", value.strip()).strip() if isinstance(value, str) else value
    parsed = _date(value)
    if parsed is not None:
        return PeriodRef("as_of", as_of=parsed)
    if not isinstance(value, str):
        return None
    match = re.fullmatch(rf"({MONTH_TOKEN})[\s\-–]*((?:19|20|21)\d{{2}}|2200)(?:\s*г\.?)?", normalized_text(value))
    if match:
        return month_period(int(match[2]), month_number(match[1]))
    return None


def parse_period(value, *, number_format='', period_basis=None):
    """Recognize the published period. A date alone is never evidence of a monthly flow."""
    if isinstance(value, str) and period_basis in {'source_interval', 'as_of'}:
        text = normalized_text(value).rstrip('*').strip()
        text = re.sub(r'(?<=\d)\s*г(?:ода|\.)?$', '', text)
        if period_basis == 'source_interval':
            text = text.removeprefix('за ')
            match = re.fullmatch(r'((?:19|20|21)\d{2}|2200)-(0[1-9]|1[0-2])|(0?[1-9]|1[0-2])[./]((?:19|20|21)\d{2}|2200)', text)
            if match:
                return month_period(int(match[1] or match[4]), int(match[2] or match[3]))
        else:
            text = re.sub(r'^(?:по состоянию )?на ', '', text)
        value = text
    period = direct_period(value)
    if (period is not None and period.kind == 'as_of' and period_basis == 'source_interval'
            and type(value) in {date, datetime}):
        display = re.sub(r'"[^"]*"', '', (number_format or '').lower())
        if 'm' in display and 'y' in display and 'd' not in display:
            return month_period(period.as_of.year, period.as_of.month)
    return period


def _short_month_period(value, known):
    if not isinstance(value, str):
        return None
    text = re.sub(r"\*+$", "", normalized_text(value)).strip()
    match = re.fullmatch(rf"({MONTH_TOKEN})[\s.\-–]*(\d{{2}})", text)
    if not match or not known:
        return None
    years = [(period.as_of or period.end).year for period in known]
    candidates = [year for year in range(min(years) - 1, max(years) + 2) if year % 100 == int(match[2])]
    return month_period(candidates[0], month_number(match[1])) if len(candidates) == 1 else None


def period_columns(cells, period_basis):
    """Resolve abbreviated month labels only beside unambiguous dated columns."""
    cells = tuple(cell for cell in cells if cell.column > 1)
    periods = {cell.column: period for cell in cells
               if (period := parse_period(cell.value, number_format=cell.number_format,
                                          period_basis=period_basis)) is not None}
    if periods:
        known = tuple(periods.values())
        for cell in cells:
            if cell.column not in periods:
                period = _short_month_period(cell.value, known)
                if period is not None:
                    periods[cell.column] = period
    return dict(sorted(periods.items()))


def display_period(cell, variant):
    return parse_period(cell.value, number_format=cell.number_format, period_basis=variant.period_basis)


def unit_candidates(text):
    """Read explicit measurement phrases, not currency/rate words in labels."""
    text = normalized_text(text)
    units = set()
    if "рублей за единицу иностранной валюты" in text:
        return {("RUB_per_foreign_currency", Decimal(1))}
    scaled = list(re.finditer(rf"\b(тыс|млн|млрд)\.?\s*({_CURRENCY}|ед\.?|единиц\w*)", text))
    for match in scaled:
        token = match[2]
        currency = "RUB" if token.startswith("руб") or token == "rub" else "count" if token.startswith("ед") else "USD"
        units.add((currency, _SCALES[match[1]]))
    # Remove matched phrases before looking for unscaled units. Otherwise a
    # published million-ruble unit would conflict with its own 'rubles' token.
    remainder = re.sub(rf"\b(тыс|млн|млрд)\.?\s*({_CURRENCY}|ед\.?|единиц\w*)", " ", text)
    if "%" in text or re.search(r"(?:^|[,;(])\s*процент(?:ов|ы|ах)?(?:\s+годовых)?(?:\W|$)|\bв процентах\b", text):
        units.add(("percent", Decimal(1)))
    if re.search(r"\bмесяцев\b", text):
        units.add(("month", Decimal(1)))
    if re.search(r"(?<!\w)ед\.(?!\w)|\bединиц(?:а|ах|ы)?\b", remainder):
        units.add(("count", Decimal(1)))
    for match in re.finditer(rf"(?:^|[,;(])\s*({_CURRENCY})(?:\s+сша)?(?=$|[,;)*\s])", remainder):
        units.add(("RUB" if match[1].startswith("руб") or match[1] == "rub" else "USD", Decimal(1)))
    return units


def year_to_date(header: str) -> bool:
    return bool(YEAR_START.search(normalized_text(header).replace('ё', 'е')))


def accumulated_period(period: PeriodRef) -> PeriodRef:
    """An explicit annual reset extends a reported interval back to January 1."""
    if period.kind == 'interval':
        return PeriodRef('interval', start=period.end.replace(month=1, day=1), end=period.end)
    return period


class MeasurementError(ValueError):
    """A contradiction or an evidence gap, independent of the consumer's publication policy."""

    def __init__(self, reason: str, message: str):
        self.reason = reason
        super().__init__(message)


@dataclass(frozen=True, slots=True)
class FinancialHeader:
    series_id: str
    sheet: str
    revision: str
    text: str | None
    kind: str
    basis: str
    reset: str | None
    proof: str


@dataclass(frozen=True, slots=True)
class FinancialMeasurement:
    kind: str
    unit: str
    scale: int
    period_kind: str
    start: date
    end: date
    basis: str
    reset: str | None
    evidence: FinancialHeader
    coordinate: str
    raw_token: object


def declared_kind(settings: StatisticalSettings, sheet: str) -> str:
    """Aliases selected by the consumer must share one declared measurement."""
    variants = [v for v in settings.variants if v.role == 'statistics']
    from stratbox.domains.russia.cbr.methods.tables.statistics.matching import variant
    from stratbox.domains.russia.cbr.common.workbooks import BOOKS
    item = variant(settings, sheet)
    matches = (item,) if item else () if settings.series_id in BOOKS else variants
    meanings = {(v.quantity_kind, v.period_basis) for v in matches}
    if meanings == {('stock', 'as_of')}:
        return 'stock'
    if meanings == {('flow', 'source_interval')}:
        return 'flow'
    raise MeasurementError('declaration_conflict', f'Ambiguous CBR measurement for {settings.series_id}: {sheet}.')


def parse_header(settings: StatisticalSettings, sheet: str, text: str, *, revision: str,
                 expected_kind: str, retained: bool = False) -> FinancialHeader:
    """Qualify the amount independently of the consumer's reporting calendar."""
    kind = declared_kind(settings, sheet)
    if expected_kind != kind:
        raise MeasurementError('kind_conflict', f'CBR source and requested measure differ on {sheet}.')
    if not isinstance(text, str) or not sheet:
        raise MeasurementError('invalid_header', 'Expected text for the CBR measurement header.')
    if not re.fullmatch(r'[0-9a-f]{64}', revision):
        raise MeasurementError('revision_missing', 'CBR source revision is required.')
    flow = kind == 'flow'
    if not text.strip() and retained:
        if flow:
            raise MeasurementError('flow_header_missing', 'Cannot distinguish monthly and cumulative issuance.')
        # Legacy stock records carry a pinned source coordinate and an explicit
        # measurement on every row. The individual record still has to prove it.
        return FinancialHeader(settings.series_id, sheet, revision, None, kind,
                               'closing_stock', None, 'declared_stock_record')
    label = normalized_text(text).replace('ё', 'е')
    if unit_candidates(label) != {MILLION_RUBLES} or _INCOMPATIBLE_UNIT.search(label):
        raise MeasurementError('unit_conflict', f'Unexpected CBR unit or scale on {sheet}: {text[:320]}')
    annual = year_to_date(label)
    monthly = re.search(r'\bза (?:отчетный )?месяц\b|ежемесяч|помесяч', label)
    if (_OTHER_BASIS.search(label) or _CUMULATIVE.search(label) and not (flow and annual)
            or annual and monthly
            or flow and re.search(r'задолженност|остат(?:ок|к)|на конец|по состоянию', label)
            or not flow and (monthly or re.search(
                r'\bвыдач(?:а|и|у)?\b|\bвыдано\b|объем (?:предоставленных|выданных) кредит', label))):
        raise MeasurementError('basis_conflict', f'Incompatible CBR period basis on {sheet}: {text[:320]}')
    basis = 'year_to_date' if annual else 'monthly_flow' if flow else 'closing_stock'
    return FinancialHeader(settings.series_id, sheet, revision, text, kind, basis,
                           '01-01' if annual else None, 'published_header')


def qualify_measurement(header: FinancialHeader, period: PeriodRef, *, coordinate: str, raw_token: object,
                        retained_kind: str | None = None, retained_unit: str | None = None,
                        retained_scale: Decimal | None = None) -> FinancialMeasurement:
    """Require the same physical meaning for a workbook cell and its retained record."""
    if not coordinate:
        raise MeasurementError('coordinate_missing', 'Missing CBR source coordinate.')
    retained = any(item is not None for item in (retained_kind, retained_unit, retained_scale))
    if retained or header.text is None:
        if retained_kind != header.kind:
            raise MeasurementError('kind_conflict', f'Unexpected CBR measure kind at {coordinate}.')
        if (retained_unit, retained_scale) != MILLION_RUBLES:
            raise MeasurementError('unit_conflict', f'Unexpected CBR unit or scale at {coordinate}.')
    if header.kind == 'stock':
        if period.kind != 'as_of' or (period.as_of.day != 1 and period.as_of != month_end(period.as_of)):
            raise MeasurementError('stock_period', f'Expected CBR closing stock at {coordinate}.')
        start = end = period.as_of
    else:
        if period.kind != 'interval' or period.end != month_end(period.end):
            raise MeasurementError('flow_period', f'Unqualified CBR flow date at {coordinate}.')
        if header.basis == 'year_to_date' and not retained:
            period = accumulated_period(period)
        start, end = period.start, period.end
        expected = end.replace(day=1, month=1 if header.reset else end.month)
        if start != expected:
            raise MeasurementError('interval_conflict', f'Unexpected CBR measurement interval at {coordinate}.')
    return FinancialMeasurement(header.kind, *MILLION_RUBLES, period.kind, start, end,
                                header.basis, header.reset, header, coordinate, raw_token)
