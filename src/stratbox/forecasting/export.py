"""Deterministic XLSX representations of a sealed revision or marked draft."""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Context, Decimal, ROUND_HALF_UP, localcontext
from hashlib import sha256
from pathlib import Path

from stratbox.core.formats.spreadsheets.workbook_bytes import openpyxl_bytes, set_cell_value
from stratbox.core.runtime.dependencies import require_extra
from stratbox.core.storage.bytes import write_verified_bytes
from stratbox.forecasting.calendar import ForecastPeriod
from stratbox.forecasting.evaluate import ForecastEvaluation, evaluate
from stratbox.forecasting.models import CellKey, ForecastDocument, ForecastRevision
from stratbox.forecasting.schemas import SCHEMA_VERSION, make_revision
from stratbox.shared.evidence import StoredBytesReceipt
from stratbox.shared.errors import StratboxValueError


@dataclass(frozen=True, slots=True)
class ForecastExportOptions:
    indicator_ids: tuple[str, ...] = ()
    scenario_ids: tuple[str, ...] = ()
    periods: tuple[ForecastPeriod, ...] = ()
    decimals: int = 2
    include_derived: bool = True
    include_facts: bool = True
    include_note: bool = True

    def __post_init__(self):
        if type(self.decimals) is not int or not 0 <= self.decimals <= 15:
            raise StratboxValueError('forecast.export_invalid')
        for field in ('indicator_ids', 'scenario_ids', 'periods'):
            values = tuple(getattr(self, field))
            expected = ForecastPeriod if field == 'periods' else str
            if any(not isinstance(value, expected) for value in values) or len(set(values)) != len(values):
                raise StratboxValueError('forecast.export_invalid')
            object.__setattr__(self, field, values)


@dataclass(frozen=True, slots=True)
class ForecastExport:
    destination: Path
    revision_id: str | None
    draft_version: int | None
    receipt: StoredBytesReceipt


def _cell_label(key: CellKey) -> str:
    return f'{key.indicator_id} / {key.scenario_id} / {key.period.label}'


def _tabular(workbook, name, headers):
    sheet = workbook.create_sheet(name)
    sheet.append(headers)
    sheet.freeze_panes = 'A2'
    return sheet


def _rounded(value: Decimal, decimals: int) -> Decimal:
    quantum = Decimal((0, (1,), -decimals))
    # Excel supports only bounded numeric exponents. Keep values outside that
    # representation explicit rather than writing a silent overflow or zero.
    if value and not -307 <= value.adjusted() <= 307:
        raise StratboxValueError('forecast.export_invalid')
    with localcontext(Context(prec=1100, rounding=ROUND_HALF_UP)):
        return value.quantize(quantum)


def _forecast_sheet(workbook, result: ForecastEvaluation, options: ForecastExportOptions):
    doc = result.document
    indicator_ids = set(options.indicator_ids) or {item.id for item in doc.indicators}
    scenario_ids = set(options.scenario_ids) or {item.id for item in doc.scenarios}
    if (not indicator_ids <= {item.id for item in doc.indicators}
            or not scenario_ids <= {item.id for item in doc.scenarios}):
        raise StratboxValueError('forecast.export_invalid')
    periods = options.periods or tuple(sorted({key.period for key in result.cells} |
                                               {period for item in doc.indicators for period in item.periods}))
    header = ('Scenario', 'Indicator', 'Unit', *(period.label for period in periods))
    sheet = _tabular(workbook, 'Forecast', header)
    trace = _tabular(workbook, 'Calculation trace', ('Cell', 'Origin', 'Rule', 'Inputs', 'Alternate'))
    for scenario in doc.scenarios:
        if scenario.id not in scenario_ids:
            continue
        for indicator in doc.indicators:
            if indicator.id not in indicator_ids:
                continue
            sheet.append((scenario.title, indicator.title, indicator.unit))
            for column, period in enumerate(periods, start=4):
                key = CellKey(indicator.id, scenario.id, period)
                value = result.cells.get(key)
                if (value is None or value.origin == 'derived' and not options.include_derived
                        or value.origin == 'fact' and not options.include_facts):
                    continue
                cell = set_cell_value(sheet.cell(sheet.max_row, column), _rounded(value.value, options.decimals))
                cell.number_format = '0' + ('.' + '0' * options.decimals if options.decimals else '')
                trace.append((_cell_label(key), value.origin, value.rule_id,
                              '\n'.join(_cell_label(item) for item in value.inputs),
                              str(value.alternate) if value.alternate is not None else None))
    sheet.auto_filter.ref = sheet.dimensions


def render_xlsx(subject: ForecastDocument | ForecastRevision, options: ForecastExportOptions = ForecastExportOptions()) -> bytes:
    if isinstance(subject, ForecastRevision):
        if make_revision(subject.document) != subject:
            raise StratboxValueError('forecast.schema_invalid')
        document, revision_id = subject.document, subject.id
    else:
        document, revision_id = subject, None
    result = evaluate(document)
    openpyxl = require_extra('openpyxl', 'excel')
    workbook = openpyxl.Workbook()
    workbook.remove(workbook.active)
    _forecast_sheet(workbook, result, options)
    basis = _tabular(workbook, 'Basis', ('Field', 'Value'))
    for field, value in (('Status', 'sealed' if revision_id else 'draft'), ('Document', document.id),
                         ('Title', document.title), ('Draft version', document.version), ('Revision', revision_id),
                         ('Forecast schema', SCHEMA_VERSION), ('Rule version', document.rules.version),
                         ('Calculation precision', document.rules.precision)):
        basis.append((field, value))
    if document.facts:
        reference = document.facts.reference
        basis.append(('Fact cutoff', document.facts.cutoff.isoformat()))
        basis.append(('Fact stream', reference.stream_id))
        basis.append(('Fact accepted use', reference.accepted_value_id))
        basis.append(('Fact value identity', reference.value_identity))
    checks = _tabular(workbook, 'Checks', ('Cell', 'Severity', 'Code', 'Rule', 'Difference', 'Tolerance', 'Precision',
                                         'Required inputs', 'Present inputs'))
    for item in result.findings:
        checks.append((_cell_label(item.cell_key) if item.cell_key else None, item.severity, item.code, item.rule_id,
                       str(item.difference) if item.difference is not None else None,
                       str(item.tolerance) if item.tolerance is not None else None, item.precision,
                       '\n'.join(_cell_label(key) for key in item.required_inputs),
                       '\n'.join(_cell_label(key) for key in item.present_inputs)))
    if options.include_note:
        note = _tabular(workbook, 'Note', ('ID', 'Kind', 'Text'))
        for block in document.note:
            note.append((block.id, block.kind, block.text))
    return openpyxl_bytes(workbook, literal_text=True)


def save_xlsx(subject: ForecastDocument | ForecastRevision, destination: str | Path,
              options: ForecastExportOptions = ForecastExportOptions(), *, overwrite: bool = False) -> ForecastExport:
    path = Path(destination).absolute()
    if path.suffix.casefold() != '.xlsx':
        raise StratboxValueError('forecast.export_invalid')
    payload = render_xlsx(subject, options)
    receipt = write_verified_bytes(str(path), payload, expected_sha256=sha256(payload).hexdigest(),
                                   mode='best_effort_verified' if overwrite else 'immutable')
    if receipt.status not in {'stored', 'already_present'}:
        raise StratboxValueError(receipt.diagnostic_code or 'forecast.export_unverified')
    is_revision = isinstance(subject, ForecastRevision)
    return ForecastExport(path, subject.id if is_revision else None, None if is_revision else subject.version, receipt)
