"""CBR issuance XLSX parser: verified month, 26 industries and 96 geographic rows."""

from __future__ import annotations

from stratbox.shared.errors.context import reference_context, safe_reference
from stratbox.shared.errors import StratboxValueError

import re
import warnings
from dataclasses import replace
from datetime import date

import pandas as pd
from openpyxl.utils import get_column_letter

from stratbox.core.formats.spreadsheets.workbook_input import open_ooxml_workbook
from stratbox.shared.identity import ByteIdentity
from stratbox.domains.russia.cbr.methods.tables.corporate_lending.industry.contracts import IndustryValidationIssue
from stratbox.domains.russia.cbr.methods.tables.corporate_lending.industry.contracts import IndustrySelection
from stratbox.domains.russia.cbr.methods.tables.corporate_lending.issuance.selection import resolve_industry_codes
from stratbox.domains.russia.cbr.methods.tables.corporate_lending.industry.parsing import _coerce_numeric_value
from stratbox.domains.russia.cbr.methods.tables.corporate_lending.industry.parsing import _non_empty_industry_headers
from stratbox.domains.russia.cbr.methods.tables.corporate_lending.industry.parsing import _region_names
from stratbox.domains.russia.cbr.methods.tables.corporate_lending.industry.parsing import _match_sheet_regions
from stratbox.domains.russia.cbr.methods.tables.corporate_lending.industry.parsing import _sheet_rows
from stratbox.domains.russia.cbr.methods.tables.corporate_lending.industry.parsing import _check_published_unit
from stratbox.domains.russia.cbr.methods.tables.corporate_lending.industry.streams import STREAM_COLUMNS
from stratbox.domains.russia.cbr.methods.tables.corporate_lending.industry.streams import optimize_industry_stream_dtypes
from stratbox.domains.russia.cbr.methods.tables.corporate_lending.industry.geography import build_cbr_0105a_debt_corp_region_specs
from stratbox.domains.russia.cbr.methods.tables.corporate_lending.industry.schema import select_industry_headers
from stratbox.domains.russia.cbr.methods.tables.corporate_lending.industry.normalization import normalize_industry_text

from stratbox.domains.russia.cbr.methods.tables.corporate_lending.issuance.contracts import IssuanceSheetSpec
from stratbox.domains.russia.cbr.methods.tables.corporate_lending.issuance.contracts import ParsedIssuanceFile
from stratbox.domains.russia.cbr.methods.publications.corporate_lending.issuance_rules import SERIES_CODE
from stratbox.domains.russia.cbr.methods.publications.corporate_lending.issuance_rules import reference_period
from stratbox.domains.russia.cbr.methods.publications.corporate_lending.issuance_rules import report_date_from_filename

_SHEETS = (
    IssuanceSheetSpec("issuance_rubles", "rubles", "В рублях", "в рублях", 1),
    IssuanceSheetSpec("issuance_foreign", "foreign_currency_and_precious_metals",
                      "В иностранной валюте и драгоценных металлах", "в инвалюте", 2),
    IssuanceSheetSpec("issuance_total", "total", "Итого", "итого", 3),
)
_MONTHS = (
    ("январь", "января"), ("февраль", "февраля"), ("март", "марта"),
    ("апрель", "апреля"), ("май", "мая"), ("июнь", "июня"),
    ("июль", "июля"), ("август", "августа"), ("сентябрь", "сентября"),
    ("октябрь", "октября"), ("ноябрь", "ноября"), ("декабрь", "декабря"),
)


def _recognize_sheet(title: object) -> IssuanceSheetSpec | None:
    text = normalize_industry_text(title)
    words = set(text.split())
    if not {"объем", "кредитов", "юридическим", "лицам", "индивидуальным", "предпринимателям"} <= words:
        return None
    if "иностранной валюте" in text:
        if "драгоценных металлах" not in text:
            raise StratboxValueError('cbr.corporate_table_invalid', context={'condition': 'currency_scope', 'series': 'issuance', **reference_context(title_ref=title)})
        return _SHEETS[2] if "в рублях" in text else _SHEETS[1]
    if "в рублях" in text:
        return _SHEETS[0]
    return _SHEETS[2]


def _verify_reference_month(raw: object, report_date: str) -> str:
    text = normalize_industry_text(raw)
    years = re.findall(r"(?<!\d)\d{4}(?!\d)", text)
    matches = [index for index, month_names in enumerate(_MONTHS, 1)
               if any(re.search(rf"\b{month}\b", text) for month in month_names)]
    if len(years) != 1 or len(matches) != 1:
        raise StratboxValueError('cbr.corporate_table_invalid', context={'condition': 'month_ambiguous', 'series': 'issuance', 'cell': 'A2', 'year_count': len(years), 'month_count': len(matches), **reference_context(value_ref=raw)})
    actual = f"{int(years[0]):04d}-{matches[0]:02d}"
    expected = reference_period(report_date)
    if actual != expected:
        raise StratboxValueError('cbr.corporate_table_invalid', context={'condition': 'reference_period_mismatch', 'series': 'issuance', 'report_date': report_date, 'expected_period': expected, 'actual_period': actual, 'cell': 'A2'})
    return actual


def _validate_stream(stream: pd.DataFrame, report_date: str) -> tuple[IndustryValidationIssue, ...]:
    issues: list[IndustryValidationIssue] = []
    missing = int(stream["value"].isna().sum())
    if missing:
        issues.append(IndustryValidationIssue(
            "missing_values", "warning", "В исходной таблице есть пустые значения.", missing))
    negatives = stream["value"].dropna().lt(0)
    if negatives.any():
        issues.append(IndustryValidationIssue(
            "negative_values", "error", "В выдачах есть отрицательные значения.", int(negatives.sum())))
    values = stream.pivot(index=["region_code", "industry_code"],
                          columns="currency_scope", values="value")
    keys = ("total", "rubles", "foreign_currency_and_precious_metals")
    if all(key in values.columns for key in keys):
        available = values[list(keys)].notna().all(axis=1)
        diff = (values[keys[0]] - values[keys[1]] - values[keys[2]]).abs()
        divergent = available & diff.gt(1.0)
        if divergent.any():
            issues.append(IndustryValidationIssue(
                "currency_components_do_not_match_total", "warning",
                "Итого отличается от рублевой и валютной частей более чем на 1 млн руб.",
                int(divergent.sum()),
                {"report_date": report_date, "max_absolute_gap": float(diff.loc[divergent].max())},
            ))
    # The published agriculture/forestry aggregate must dominate its own
    # agriculture/services subset. Otherwise the shared APK formula would
    # create a negative forestry remainder from an invalid source identity.
    groups = stream.loc[
        stream["industry_code"].isin(("agriculture_hunting_forestry", "agriculture_hunting_services"))
    ].pivot(index=["region_code", "currency_scope"], columns="industry_code", values="value")
    parent = groups["agriculture_hunting_forestry"]
    child = groups["agriculture_hunting_services"]
    violations = parent.notna() & child.notna() & child.gt(parent)
    if violations.any():
        issues.append(IndustryValidationIssue(
            "industry_subcomponent_exceeds_parent", "error",
            "Сельское хозяйство и услуги превышают сельское хозяйство и лесное хозяйство.",
            int(violations.sum()), {"report_date": report_date},
        ))
    return tuple(issues)


def parse_workbook(content: bytes | ByteIdentity, *, source_name: str, source_url: str | None = None,
                   source_sha256: str | None = None, checkpoint=None,
                   selection: IndustrySelection = IndustrySelection(), decoded=None) -> ParsedIssuanceFile:
    """Identity-only entrances require complete previously decoded cells."""
    selected_codes = resolve_industry_codes(selection)
    selected_set = set(selected_codes) if selected_codes is not None else None
    report_date = report_date_from_filename(source_name)
    period = reference_period(report_date)
    if isinstance(content, ByteIdentity) and decoded is None:
        raise StratboxValueError("cbr.industry_decoded_workbook_required")
    identity = content if isinstance(content, ByteIdentity) else ByteIdentity.of(content)
    digest = identity.sha256
    if source_sha256 is not None and source_sha256 != digest:
        raise StratboxValueError('cbr.corporate_table_invalid', context={'condition': 'digest_mismatch', 'series': 'issuance', 'actual_sha256': digest, **reference_context(expected_sha256=source_sha256)})
    source_id = f"{SERIES_CODE}_{report_date.replace('-', '')}"
    workbook = None
    if decoded is None:
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", message="Workbook contains no default style.*", category=UserWarning)
            workbook = open_ooxml_workbook(content, reset_dimensions=True)
        sheets = tuple((worksheet.title, worksheet.iter_rows(values_only=True)) for worksheet in workbook.worksheets
                       if worksheet.sheet_state == 'visible')
    else:
        from stratbox.domains.russia.cbr.methods.tables.decoded_workbooks import decoded_sheets
        sheets = decoded_sheets(decoded, content, checkpoint=checkpoint, visible_only=True)
    try:
        seen: set[str] = set()
        records: list[dict[str, object]] = []
        validation_rows: list[tuple] | None = [] if selected_set is not None else None
        regions = None
        industries = None
        unmapped_headers = []
        for sheet_name, source_rows in sheets:
            if checkpoint is not None:
                checkpoint()
            row_iterator = iter(source_rows)
            first = next(row_iterator, ())
            title = first[0] if first else None
            spec = _recognize_sheet(title)
            if spec is not None:
                from stratbox.domains.russia.cbr.methods.tables.statistics.matching import check_industry_caption
                check_industry_caption(sheet_name, 'issued', spec.currency_scope)
            if spec is None:
                continue
            rows = _sheet_rows(row_iterator, first, checkpoint=checkpoint)
            if len(rows) < 4:
                raise StratboxValueError('cbr.corporate_table_invalid', context={'condition': 'sheet_short', 'series': 'issuance', 'actual_count': len(rows), 'expected_count': 4, **reference_context(sheet_ref=sheet_name)})
            if spec.code in seen:
                raise StratboxValueError('cbr.corporate_table_invalid', context={'condition': 'sheet_duplicate', 'series': 'issuance', 'indicator': spec.code, **reference_context(sheet_ref=sheet_name)})
            seen.add(spec.code)
            observed_period = _verify_reference_month(rows[1][0] if rows[1] else None, report_date)
            if observed_period != period:
                raise StratboxValueError('cbr.corporate_table_invalid', context={'condition': 'reference_period_mismatch', 'series': 'issuance', 'expected_period': period, 'actual_period': observed_period, **reference_context(sheet_ref=sheet_name)})
            _check_published_unit(title)
            headers, current_industries, unmapped = select_industry_headers(
                _non_empty_industry_headers(rows, sheet_name=sheet_name)
            )
            unmapped_headers.extend((sheet_name, label) for label in unmapped)
            if industries is None:
                industries = tuple(sorted(current_industries, key=lambda item: item.order))
            region_rows, names = _region_names(rows, sheet_name=sheet_name)
            if regions is None:
                regions = build_cbr_0105a_debt_corp_region_specs(names)
            matching_regions = _match_sheet_regions(regions, names)
            for source_row, region in zip(region_rows, matching_regions, strict=True):
                row_values = rows[source_row - 1]
                for (source_column, header), industry in zip(headers, current_industries, strict=True):
                    cell = f"{get_column_letter(source_column)}{source_row}"
                    raw = row_values[source_column - 1] if source_column - 1 < len(row_values) else None
                    value = _coerce_numeric_value(raw, coordinate=cell, sheet_name=sheet_name)
                    if validation_rows is not None:
                        validation_rows.append((region.code, industry.code, spec.currency_scope, value))
                    if selected_set is not None and industry.code not in selected_set:
                        continue
                    records.append({
                        "series_code": SERIES_CODE, "report_date": report_date,
                        "reference_period": period,
                        "sheet_code": spec.code, "sheet_order": spec.order,
                        "measure": spec.measure, "measure_name_ru": spec.measure_name_ru,
                        "currency_scope": spec.currency_scope,
                        "currency_scope_name_ru": spec.currency_scope_name_ru,
                        "unit": "million_rubles", "unit_name_ru": "млн руб.",
                        "region_code": region.code, "region_name": region.canonical_name,
                        "region_source_name": region.source_name,
                        "region_kind": region.region_kind,
                        "federal_district_name": region.federal_district_name,
                        "region_order": region.order,
                        "industry_code": industry.code,
                        "industry_name_ru": industry.canonical_name_ru,
                        "industry_source_name": str(header),
                        "industry_parent_code": industry.parent_code,
                        "industry_hierarchy_level": industry.hierarchy_level,
                        "industry_order": industry.order, "value": value,
                        "source_id": source_id, "source_url": source_url,
                        "source_name": source_name, "source_sha256": digest,
                        "source_sheet_name": sheet_name,
                        "source_sheet_title": str(title), "source_row": source_row,
                        "source_column": get_column_letter(source_column),
                    })
        if seen != {spec.code for spec in _SHEETS}:
            raise StratboxValueError('cbr.corporate_table_invalid', context={'condition': 'sheet_set', 'series': 'issuance', 'expected_count': len(_SHEETS), 'actual_count': len(seen), 'missing': tuple(sorted({spec.code for spec in _SHEETS}-seen)), 'unexpected': tuple(sorted(seen-{spec.code for spec in _SHEETS}))})
        assert regions is not None and industries is not None
        stream = pd.DataFrame.from_records(records, columns=[*STREAM_COLUMNS, "reference_period"])
        checked = (stream if validation_rows is None else pd.DataFrame.from_records(
            validation_rows, columns=["region_code", "industry_code", "currency_scope", "value"]
        ))
        issues = _validate_stream(checked, report_date)
        stream = optimize_industry_stream_dtypes(stream)
        return ParsedIssuanceFile(source_id, source_name, source_url, digest, report_date,
                                  period, _SHEETS, industries, regions, issues, stream, len(stream),
                                  unmapped_headers=tuple(unmapped_headers),
                                  selection=selection)
    finally:
        if workbook is not None:
            workbook.close()
