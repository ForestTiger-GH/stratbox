"""C07 worksheet records to the admitted regional SORS input, without XLSX replay."""
from __future__ import annotations

from collections.abc import Mapping
from math import isfinite
import re

from stratbox.domains.russia.cbr.calculations.arrears import compare
from stratbox.domains.russia.cbr.common.contracts import SourceContentEvidence
from stratbox.domains.russia.cbr.methods.publications.corporate_lending.debt_rules import (
    CBR_0105A_DEBT_CORP_SERIES_CODE as CODE, report_date_from_cbr_0105a_filename,
)
from stratbox.domains.russia.cbr.methods.tables.corporate_lending.debt.contracts import ParsedCbr0105ADebtCorpFile
from stratbox.domains.russia.cbr.methods.tables.corporate_lending.debt.schema import (
    CBR_0105A_DEBT_CORP_SHEET_SPECS as SHEETS, resolve_cbr_0105a_debt_corp_sheet_spec,
)
from stratbox.domains.russia.cbr.methods.tables.corporate_lending.industry.geography import (
    build_cbr_0105a_debt_corp_region_specs,
)
from stratbox.domains.russia.cbr.methods.tables.corporate_lending.industry.schema import (
    CBR_0105A_DEBT_CORP_INDUSTRY_SPECS as INDUSTRIES,
    CBR_0105A_DEBT_CORP_UNIT, CBR_0105A_DEBT_CORP_UNIT_NAME_RU,
    resolve_cbr_0105a_debt_corp_industries,
)
from stratbox.shared.data.datasets.statistical import StatisticalTable
from stratbox.domains.russia.cbr.methods.records.workbooks import verify
from stratbox.shared.data.tables import table_identity
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.evidence import UsedInputReceipt
from stratbox.shared.identity import ByteIdentity


SERIES = "cbr.corporate_lending.debt_0105a"
_CURRENCY = {"total": "total", "rubles": "rub", "foreign_currency_and_precious_metals": "source_fx"}
_ROLES = {("debt" if spec.measure == "debt" else "overdue") + "." + _CURRENCY[spec.currency_scope]: spec
          for spec in SHEETS}
_MEDIA = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


def _admit(tables):
    tables = tuple(tables.values() if isinstance(tables, Mapping) else tables)
    if len(tables) != len(_ROLES) or any(type(t) is not StatisticalTable for t in tables):
        raise StratboxValueError("sors.regional_flake_incomplete")
    by_name = {table.table: table for table in tables}
    if set(by_name) != set(_ROLES):
        raise StratboxValueError("sors.regional_flake_incomplete")
    first = tables[0]
    filename = first.semantics.get("filename")
    if report_date_from_cbr_0105a_filename(filename) != first.issue:
        raise StratboxValueError("sors.regional_flake_date_mismatch")
    if type(first.semantics.get("source_size")) is not int:
        raise StratboxValueError("sors.regional_flake_unqualified")
    identity = ByteIdentity(first.edition, first.semantics["source_size"])
    for table in tables:
        if (table.kind != "native" or table.series != SERIES or table.issue != first.issue
                or table.edition != identity.sha256 or table.semantics.get("source") != "industry_debt"
                or table.semantics.get("filename") != filename
                or table.semantics.get("source_validation_scope") != "full"
                or table.semantics.get("industry_selection")
                or table.semantics.get("sheet_names") != first.semantics.get("sheet_names")
                or table.semantics.get("sheet") not in first.semantics.get("sheet_names", ())
                or table.semantics.get("source_sha256") != identity.sha256
                or table.semantics.get("source_size") != identity.size):
            raise StratboxValueError("sors.regional_flake_source_mismatch")
        if (not table.coverage.complete or table.coverage.scope != "full"
                or "model_candidate" not in table.coverage.eligible_uses
                or not {"workbook", "sheet"} <= set(table.coverage.controls) or not table.rows):
            raise StratboxValueError("sors.regional_flake_scope_unsupported")
        verify(table)
    for name, overdue in by_name.items():
        if not name.startswith("overdue."):
            continue
        principal = by_name[name.replace("overdue.", "debt.")]
        if ("principal" not in overdue.coverage.controls
                or overdue.semantics.get("principal_identity") != principal.identity
                or any(control is None or row.get("principal") != control
                       for row, control in compare(principal, overdue))):
            raise StratboxValueError("sors.regional_flake_identity_mismatch")
    return by_name, first.issue, filename, identity


def _physical(row, digest):
    prefix = f"sha256:{digest}#"
    ref = row["evidence_ref"]
    # Preserve the exact published tab name, including whitespace and literal '!'.
    name, separator, cell = ref.removeprefix(prefix).rpartition("!")
    match = re.fullmatch(r"([A-Z]{1,3})([1-9][0-9]{0,4})", cell)
    if (not ref.startswith(prefix) or not name or not separator or match is None
            or not 4 <= int(match[2]) <= 32767 or match[1] == "A"):
        raise StratboxValueError("sors.regional_flake_invalid")
    return name, int(match[2]), match[1]


def _sheet(table, spec, regions, source_id, filename):
    branches = {branch.code: branch for branch in INDUSTRIES}
    pairs, columns, lines, records = set(), {}, {}, []
    required = {"source_sheet_title", "region_source_name", "industry_source_name", "source_status"}
    if any(not required <= row.keys() for row in table.rows):
        raise StratboxValueError("sors.regional_flake_unqualified")
    title = table.rows[0]["source_sheet_title"]
    if resolve_cbr_0105a_debt_corp_sheet_spec(title) != spec:
        raise StratboxValueError("sors.regional_flake_invalid")
    sheet = _physical(table.rows[0], table.edition)[0]
    if sheet != table.semantics.get("sheet"):
        raise StratboxValueError("sors.regional_flake_identity_mismatch")
    for row in table.rows:
        region = regions.get(row["subject"])
        branch = branches.get(row["metric"])
        pair = row["subject"], row["metric"]
        name, line, column = _physical(row, table.edition)
        if (pair in pairs or region is None or branch is None or name != sheet
                or row["source_sheet_title"] != title
                or row["subject_label"] != region.canonical_name or row["subject_order"] != region.order
                or row["subject_kind"] != region.region_kind
                or row["subject_parent"] != (region.federal_district_name or "")
                or row["region_source_name"] != region.source_name
                or row["metric_label"] != branch.canonical_name_ru or row["metric_order"] != branch.order
                or dict(row["dimensions"]) != {"measure": spec.measure, "currency_scope": spec.currency_scope}
                or row["period"] != table.issue or row["reporting_date"] != table.issue
                or row["measure_kind"] != "stock" or row["perimeter"] != "CORPORATE_TOTAL"
                or row["unit"] != "RUB" or row["scale"] != 1_000_000
                or row["source_status"] != "reported" or row["value_status"] != "reported"
                or row["value"] < 0 or not isfinite(float(row["value"]))):
            raise StratboxValueError("sors.regional_flake_invalid")
        pairs.add(pair)
        header = column, row["industry_source_name"]
        if (lines.setdefault(region.code, line) != line
                or columns.setdefault(branch.code, header) != header):
            raise StratboxValueError("sors.regional_flake_invalid")
        records.append(dict(
            series_code=CODE, report_date=table.issue, sheet_code=spec.code, sheet_order=spec.order,
            measure=spec.measure, measure_name_ru=spec.measure_name_ru,
            currency_scope=spec.currency_scope, currency_scope_name_ru=spec.currency_scope_name_ru,
            unit=CBR_0105A_DEBT_CORP_UNIT, unit_name_ru=CBR_0105A_DEBT_CORP_UNIT_NAME_RU,
            region_code=region.code, region_name=region.canonical_name, region_source_name=region.source_name,
            region_kind=region.region_kind, federal_district_name=region.federal_district_name,
            region_order=region.order, industry_code=branch.code, industry_name_ru=branch.canonical_name_ru,
            industry_source_name=header[1], industry_parent_code=branch.parent_code,
            industry_hierarchy_level=branch.hierarchy_level, industry_order=branch.order,
            value=float(row["value"]), source_id=source_id, source_url=None, source_name=filename,
            source_sha256=table.edition, source_sheet_name=name, source_sheet_title=title,
            source_row=line, source_column=column,
        ))
    if (len(pairs) != len(branches) * len(regions) or len(set(lines.values())) != len(regions)
            or len({column for column, _ in columns.values()}) != len(branches)
            or resolve_cbr_0105a_debt_corp_industries([columns[b.code][1] for b in INDUSTRIES]) != INDUSTRIES):
        raise StratboxValueError("sors.regional_flake_incomplete")
    return sheet, records


def regional_traditional(tables):
    """Return one sealed flake for the existing regional_traditional input role."""
    import pandas as pd

    from stratbox.domains.russia.cbr.methods.tables.corporate_lending.debt.parser import _build_validation_issues
    from stratbox.domains.russia.cbr.methods.tables.corporate_lending.industry.streams import (
        STREAM_COLUMNS, optimize_industry_stream_dtypes,
    )

    by_name, issue, filename, identity = _admit(tables)
    source_id = f"{CODE}_{issue.replace('-', '')}"
    labels = {row["subject_order"]: row.get("region_source_name") for row in by_name["debt.total"].rows}
    regions = build_cbr_0105a_debt_corp_region_specs([labels[n] for n in sorted(labels)])
    by_code = {region.code: region for region in regions}
    names, rows = set(), []
    for role, spec in _ROLES.items():
        name, records = _sheet(by_name[role], spec, by_code, source_id, filename)
        if name in names:
            raise StratboxValueError("sors.regional_flake_invalid")
        names.add(name)
        rows.extend(records)

    frame = optimize_industry_stream_dtypes(pd.DataFrame.from_records(rows, columns=STREAM_COLUMNS))
    frame = frame.sort_values(["report_date", "sheet_order", "region_order", "industry_order"],
                              kind="stable").reset_index(drop=True)
    findings = _build_validation_issues(frame, report_date=issue, source_name=filename)
    if any(item.severity == "error" for item in findings):
        raise StratboxValueError("sors.regional_flake_invalid")
    stream = table_identity((("stream", frame),))
    if any(table.semantics.get("stream_sha256") != stream.sha256 for table in by_name.values()):
        raise StratboxValueError("sors.regional_flake_identity_mismatch")
    receipt = UsedInputReceipt("source_workbook", identity, _MEDIA, "reference_only", SERIES)
    return ParsedCbr0105ADebtCorpFile(
        source_id=source_id, source_name=filename, source_url=None, source_sha256=identity.sha256,
        report_date=issue, sheets=SHEETS, industries=INDUSTRIES, regions=regions,
        validation_issues=findings, df_stream=frame, rows_stream=len(frame),
        evidence=SourceContentEvidence(stream, (receipt,)),
    )
