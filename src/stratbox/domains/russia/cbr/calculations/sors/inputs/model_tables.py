"""Exact source-period projections for SORS. Generic labels cannot substitute for parser evidence."""
from __future__ import annotations

from collections import Counter
from collections.abc import Mapping
from dataclasses import replace
from datetime import date

from stratbox.domains.russia.cbr.common.contracts import SourceContentEvidence
from stratbox.domains.russia.cbr.common.workbooks import BOOKS
from stratbox.domains.russia.cbr.methods.interpretation.measurement import MILLION_RUBLES, unit_candidates
from stratbox.domains.russia.cbr.methods.records.workbooks import native_tables, verify
from stratbox.domains.russia.cbr.methods.tables.corporate_lending.observations import (
    CorporateSourceDataset, _COLUMNS, _context_identity, _coordinate, validate_source_dataset,
)
from stratbox.domains.russia.cbr.methods.tables.statistics.matching import role
from stratbox.shared.data.coverage import SnapshotCoverage
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.datasets.statistical import StatisticalTable
from stratbox.shared.data.tables import table_identity
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.evidence import UsedInputReceipt
from stratbox.shared.identity import ByteIdentity

from .dependencies import DEPENDENCIES
from .worksheets import SERIES as REGIONAL, regional_traditional


# Model slices only. Whole workbook membership is a separate assertion, in
# particular for district workbooks which can also contain issuance.
_ROWS = {"C01": 96, "C03": 96, "C05": 96, "C09": 26, "C11": 81,
         "C13": 2, "C14": 81, "C15": 81, "C17": 128, "C18": 128}
_META = ("period_raw", "row", "column", "coordinate", "row_label_raw", "activity_raw",
         "geography_raw", "cell_kind", "formula", "number_format", "measure", "currency")
_SCOPE = "sors.stock."


def _settings(series):
    from stratbox.domains.russia.cbr.series.corporate_lending._manifest import SERIES
    return next(s for s in SERIES if s.id == series).commands["command.table.interpret"].settings


def _check_slice(frame, settings, day):
    book = BOOKS[settings.series_id]
    meaning = settings.corporate
    needed = {key: _ROWS[book.code] for key in book.roles if "issued" not in key}
    roster, counts, cells = {}, Counter(), set()
    for (sheet, title), part in frame.groupby(["sheet", "sheet_title"], sort=False, dropna=False):
        key = role(settings, sheet, title)
        if (key not in needed or key in roster.values() or sheet in roster
                or unit_candidates(title) != {MILLION_RUBLES}):
            raise StratboxValueError("sors.source_meaning_unsupported")
        roster[sheet] = key
        for item in part.itertuples(index=False):
            expected = item.measure + "." + ("source_fx" if item.currency == "fx" else item.currency)
            if book.layout == "F":
                expected = "district." + expected
            scope = "SME_IE" if meaning.row_dimension == "portfolio" and item.row == 4 else meaning.portfolio_scope
            if (expected != key or item.series_id != settings.series_id
                    or item.publisher_code != meaning.publisher_code or item.row_dimension != meaning.row_dimension
                    or item.period != day or item.quantity_kind != "stock" or item.period_basis != "as_of"
                    or item.unit != "million_rubles" or item.portfolio_scope != scope
                    or item.status not in {"numeric", "numeric_text", "formula_cached"}
                    or item.value is None or item.value < 0
                    or not (1 <= item.row <= 1_048_576 and 1 <= item.column <= 16_384)
                    or (sheet, item.coordinate) in cells or _coordinate(item.row, item.column) != item.coordinate):
                raise StratboxValueError("sors.source_observation_missing_or_unresolved")
            cells.add((sheet, item.coordinate))
            counts[key] += 1
        if book.code == "C13" and set(part["portfolio_scope"]) != {"SME", "SME_IE"}:
            raise StratboxValueError("sors.sme_national_scope_invalid")
    if counts != needed:
        raise StratboxValueError("sors.input_dependencies_incomplete")
    return roster


def _project(record, index, digest):
    # Raw lexical and positional properties stay outside the semantic key.
    annotations = {key: record[key] for key in _META}
    annotations["source_order"] = index
    return dict(
        period=record["period"], period_kind="as_of", subject_namespace="cbr.published_row",
        subject=record["row_label"], subject_kind=record["row_dimension"],
        metric=record["activity_raw"] or record["measure"], measure_kind="stock",
        perimeter=record["portfolio_scope"], unit="RUB", scale=1_000_000, value=record["value"],
        value_status="reported", source_status=record["status"], raw_token=record["raw_token"],
        source_sheet_title=record["sheet_title"], annotations=annotations,
        dimensions=(("source_series", record["series_id"]), ("source_sheet", record["sheet"]),
                    ("source_hierarchy", record["row_label"]), ("currency", record["currency"])),
        evidence_ref=f"{digest}:{record['sheet']}!{record['coordinate']}",
    )


def model_tables(dataset, *, as_of_date):
    """Project complete model slices only from previously interpreted, sealed source observations."""
    if date.fromisoformat(as_of_date).isoformat() != as_of_date:
        raise StratboxValueError("sors.report_date_mismatch")
    if type(dataset) is SourceDataset and dataset.source_id == REGIONAL:
        if dataset.issue_id != as_of_date:
            raise StratboxValueError("sors.report_date_mismatch")
        tables = native_tables(dataset)
        projected = regional_traditional(tables)
        if dataset.native is not None and (dataset.native.evidence is None
                or dataset.native.evidence.output != projected.evidence.output):
            raise StratboxValueError("sors.regional_flake_identity_mismatch")
        return tables
    native = dataset.native if type(dataset) is SourceDataset else dataset
    validate_source_dataset(native)
    if type(dataset) is SourceDataset and (
            dataset.source_id != native.series_id or native.source_identity not in dataset.lineage):
        raise StratboxValueError("sors.source_series_mismatch")
    book = BOOKS.get(native.series_id)
    if (not book or book.code not in _ROWS or native.asset_id != "main" or native.diagnostics
            or not book.rolling and native.issue_id not in ("", as_of_date)
            or as_of_date not in native.available_periods
            or as_of_date not in native.selected_periods or len(native.lineage) != 1
            or native.lineage[0].identity != native.source_identity):
        raise StratboxValueError("sors.input_dependencies_invalid")
    frame = native.observations
    frame = frame.loc[frame["period"].eq(as_of_date) &
                      frame["measure"].isin(("debt", "overdue"))].reset_index(drop=True)
    roster = _check_slice(frame, _settings(native.series_id), as_of_date)
    identity = native.source_identity
    source = native.lineage[0]
    meta = dict(
        source="corporate_model_slice", sheet_roles=roster, sheet_names=tuple(roster),
        source_validation_scope=_SCOPE + as_of_date, model_period=as_of_date,
        model_digest=table_identity((("observations", frame),)).sha256,
        model_issue=native.issue_id, available_periods=native.available_periods,
        source_media=source.media_type, source_id=source.source_id,
    )
    rows = tuple(_project(item, i, identity.sha256) for i, item in enumerate(frame.to_dict("records")))
    projected = SourceDataset(native.series_id, rows, meta, "rolling" if book.rolling else as_of_date, (identity,))
    tables = native_tables(projected)
    if len(tables) != len(roster):
        raise StratboxValueError("sors.input_dependencies_incomplete")
    return tuple(replace(t, coverage=replace(t.coverage, scope=_SCOPE + as_of_date,
                         controls=("sheet", "model_slice"), eligible_uses=("model_candidate",)))
                 for t in tables)


def _records(table, meaning):
    meta = table.semantics
    for row in table.rows:
        evidence = row["annotations"]
        item = {key: evidence[key] for key in _META}
        item.update(
            series_id=table.series, issue_id=meta["model_issue"], publisher_code=meaning.publisher_code,
            period=row["period"], period_basis=row["period_kind"], quantity_kind=row["measure_kind"],
            portfolio_scope=row["perimeter"], sheet=meta["sheet"], sheet_title=row["source_sheet_title"],
            row_dimension=row["subject_kind"], row_label=row["subject"], unit="million_rubles",
            value=row["value"], raw_token=row["raw_token"], status=row["source_status"],
        )
        index = evidence["source_order"]
        if {k: v for k, v in row.items() if k != "coordinate"} != _project(item, index, table.edition):
            raise StratboxValueError("sors.content_identity_mismatch")
        yield index, item


def _corporate(tables, series, day):
    import pandas as pd

    book = BOOKS[series]
    settings = _settings(series)
    expected = {key for key in book.roles if "issued" not in key}
    if (len(tables) != len(expected) or any(type(t) is not StatisticalTable for t in tables)
            or {t.table for t in tables} != expected):
        raise StratboxValueError("sors.input_dependencies_incomplete")
    first = tables[0]
    meta = first.semantics
    rows = []
    for table in tables:
        if (table.kind != "native" or table.series != series or table.edition != first.edition
                or table.issue != ("rolling" if book.rolling else day)
                or table.semantics.get("source") != "corporate_model_slice"
                or table.semantics.get("model_period") != day
                or table.semantics.get("source_validation_scope") != _SCOPE + day
                or day not in table.semantics.get("available_periods", ())
                or not book.rolling and table.semantics.get("model_issue") not in ("", day)
                or table.semantics.get("industry_selection") is not None
                or tuple(sorted(table.coverage.controls)) != ("model_slice", "sheet")
                or table.coverage.scope != _SCOPE + day
                or table.coverage.eligible_uses != ("model_candidate",) or not table.coverage.complete
                or dict(table.semantics, sheet=None) != dict(meta, sheet=None)):
            raise StratboxValueError("sors.input_dependencies_invalid")
        verify(table)
        rows.extend(_records(table, settings.corporate))
    rows.sort(key=lambda pair: pair[0])
    if tuple(i for i, _ in rows) != tuple(range(len(rows))):
        raise StratboxValueError("sors.content_identity_mismatch")
    frame = pd.DataFrame([item for _, item in rows], columns=_COLUMNS, dtype=object)
    identity = table_identity((("observations", frame),))
    roster = _check_slice(frame, settings, day)
    if (identity.sha256 != meta["model_digest"] or tuple(roster) != meta["sheet_names"]
            or any(roster[t.semantics["sheet"]] != t.table for t in tables)):
        raise StratboxValueError("sors.content_identity_mismatch")
    material = ByteIdentity(first.edition, meta["source_size"])
    receipt = UsedInputReceipt("original", material, meta["source_media"], "reference_only", meta["source_id"])
    value = CorporateSourceDataset(series, meta["model_issue"], material, frame,
        meta["available_periods"], (day,), (), SnapshotCoverage("partial", "Qualified stock slice for one period."),
        lineage=(receipt,))
    return replace(value, evidence=SourceContentEvidence(identity, value.lineage, _context_identity(value)))


def model_sources(worksheet_sets, *, as_of_date):
    """Rebuild the ten required source roles. The normal coupled admission gate still runs."""
    if (not isinstance(worksheet_sets, Mapping)
            or set(worksheet_sets) - {dep.input_name for dep in DEPENDENCIES}):
        raise StratboxValueError("sors.input_dependencies_invalid")
    if any(dep.required and not worksheet_sets.get(dep.input_name) for dep in DEPENDENCIES):
        raise StratboxValueError("sors.input_dependencies_incomplete")
    sources = {}
    for dep in DEPENDENCIES:
        sheets = worksheet_sets.get(dep.input_name)
        if sheets is None:
            continue
        tables = tuple(sheets.values() if isinstance(sheets, Mapping) else sheets)
        if dep.series_id == REGIONAL:
            value = regional_traditional(tables)
            if value.report_date != as_of_date:
                raise StratboxValueError("sors.report_date_mismatch")
        else:
            value = _corporate(tables, dep.series_id, as_of_date)
        sources[dep.input_name] = value
    return sources


def admit_worksheets(worksheet_sets, *, as_of_date, publication_step):
    """Check all roles and cross-source controls before publishing an input selection."""
    from .contracts import SorsSourceInputs
    from .loader import parse_source_inputs

    if (not isinstance(worksheet_sets, Mapping)
            or set(worksheet_sets) - {dep.input_name for dep in DEPENDENCIES}):
        raise StratboxValueError("sors.input_dependencies_invalid")
    normalized = {name: tuple(group.values() if isinstance(group, Mapping) else group)
                  for name, group in worksheet_sets.items() if group is not None}
    sources = model_sources(normalized, as_of_date=as_of_date)
    bundle = parse_source_inputs(SorsSourceInputs(**sources), as_of_date, publication_step)
    ordered = tuple(table for dep in DEPENDENCIES
                    for table in sorted(normalized.get(dep.input_name, ()), key=lambda t: t.table))
    return ordered, bundle
