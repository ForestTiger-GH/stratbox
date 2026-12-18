"""Publish source-local tables, independently of alignment and end-user products."""

import csv
from collections.abc import Mapping
from datetime import date, timedelta, timezone
from decimal import Decimal
from hashlib import sha256
from io import StringIO
import json
from pathlib import PurePosixPath

from stratbox.domains.cbr.methods.tables.service_network.bank_offices.representation import (
    serialize_csv, validate_csv_bytes,
)
from stratbox.shared.data.archives import ArchiveMemberSelection
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.dbf import DBFPreservationPolicy
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.physical import TableEvidenceSet
from stratbox.shared.data.space.layout import relative_path
from stratbox.sdk.space.acquisition.sources import OFFICES, as_text, invoke, utc_instant


def _iso_day(value):
    return date.fromisoformat(as_text(value)).isoformat()


def office_dataset(box, raw, metadata):
    """Interpret verified source rows without creating or claiming HTML evidence."""
    count, _ = validate_csv_bytes(raw)
    if (metadata.get("schema") != "cbr.bank-offices.wide.v1" or not metadata.get("captured_on")
            or metadata.get("table_sha256") != sha256(raw).hexdigest()
            or metadata.get("row_count") != count or not metadata.get("observed_at")
            or not metadata.get("source_sha256")):
        raise ValueError("A matching office observation receipt is required.")
    issue = {"captured_on": _iso_day(metadata["captured_on"])}
    if metadata.get("official_as_of"):
        issue["official_as_of"] = _iso_day(metadata["official_as_of"])
    rows = tuple(tuple(row) for row in csv.reader(StringIO(raw.decode("utf-8"), newline=""), strict=True))
    material = Material(raw, "text/csv", OFFICES, charset="utf-8")
    assessment = Assessment("complete", qualifications=frozenset({"selected_table_rows"}))
    evidence = TableEvidenceSet(rows, material, OFFICES, metadata["observed_at"], assessment,
                                {"data_rows": count, "source_sha256": metadata["source_sha256"]})
    return invoke(box, "operation.series.extract_any", {"tables": evidence, "issue": issue},
                  OFFICES)["dataset"]


def office_rows(box, source, captured_on, official_as_of):
    """The observation clock and the publisher's reference day are independent."""
    if source.format == "csv":
        raw = source.material.data
    else:
        physical = invoke(box, "command.document.decode", {"material": source.material}, OFFICES)["physical"]
        tables = invoke(box, "command.table.extract", {"physical": physical}, OFFICES)["tables"]
        raw = serialize_csv(tables.tables)
    count, cells = validate_csv_bytes(raw)
    observed = utc_instant(source.evidence.get("observed_at") or source.issue)
    day = observed.astimezone(timezone(timedelta(hours=3))).date()
    if captured_on is not None and _iso_day(captured_on) != str(day):
        raise ValueError("Observation instant and capture date disagree.")
    metadata = {**source.evidence, "observed_at": observed.isoformat(),
                "schema": "cbr.bank-offices.wide.v1", "row_count": count, "value_count": cells,
                "table_sha256": sha256(raw).hexdigest(), "captured_on": str(day),
                "official_as_of": _iso_day(official_as_of) if official_as_of else None}
    return raw, metadata


def _cell(value):
    if isinstance(value, Mapping):
        return {k: _cell(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [_cell(v) for v in value]
    if isinstance(value, (Decimal, date)):
        return str(value)
    return value


def _field(value):
    if isinstance(value, (Mapping, tuple, list)):
        return json.dumps(_cell(value), separators=(",", ":"), sort_keys=True, ensure_ascii=False,
                          allow_nan=False)
    return _cell(value)


def record_table(target):
    if target.startswith("cbr.reporting_forms."):
        return "form-observations"
    return {OFFICES: "offices", "fns.sme": "counters", "fns.1yur": "legal-entities",
            "rosstat.short_term_indicators": "indicators"}.get(target, "observations")


def record_rows(dataset):
    """Expose the selected corporate model grid when it is the only accepted row set."""
    if dataset.rows or dataset.semantics.get("interpretation") != "corporate_model_input":
        return dataset.rows
    from stratbox.domains.cbr.methods.tables.corporate_lending.observations import validate_source_dataset
    from stratbox.shared.time.reporting_dates import month_end
    grid = validate_source_dataset(dataset.native)
    if grid.series_id != dataset.source_id or grid.issue_id != dataset.issue_id:
        raise ValueError("Corporate observations do not match the selected source.")
    rows = []
    statuses = {"numeric": "reported", "formula_cached": "reported", "numeric_text": "reported",
                "marker": "dash", "unparsed": "unparsed", "blank": "blank", "formula_unresolved": "missing"}
    headers = dataset.semantics.get("measurement_headers", {})
    for cell in grid.observations.itertuples(index=False):
        if cell.unit != "million_rubles":
            raise ValueError("Unknown corporate observation unit.")
        interval = cell.period_basis == "reference_month"
        if interval:
            first = date.fromisoformat(cell.period + "-01")
            period = (first.isoformat(), month_end(first).isoformat())
        else:
            period = date.fromisoformat(cell.period).isoformat()
        dimensions = (("source_series", grid.series_id), ("source_sheet", cell.sheet),
                      ("source_hierarchy", cell.row_label), ("currency", cell.currency),
                      ("source_measure", cell.measure), ("source_activity", cell.activity_raw),
                      ("source_geography", cell.geography_raw), ("source_row_dimension", cell.row_dimension))
        rows.append({"subject_namespace": "cbr.source_row", "subject": cell.row_label,
                     "metric": grid.series_id + "." + cell.measure, "unit": "RUB", "scale": 1_000_000,
                     "measure_kind": cell.quantity_kind, "period": period,
                     "period_kind": "interval" if interval else "as_of",
                     "period_start": period[0] if interval else None, "period_end": period[1] if interval else None,
                     "perimeter": cell.portfolio_scope, "value": cell.value, "value_status": statuses[cell.status],
                     "raw_token": cell.raw_token, "dimensions": dimensions,
                     "annotations": {"source_measurement_header": headers.get(cell.sheet) or cell.sheet_title},
                     "evidence_ref": f"{grid.source_identity.sha256}:{cell.sheet}!{cell.coordinate}"})
    return tuple(rows)


def record_schema(dataset, source_name, source_sha256, columns, *, identity=None, row_count=None):
    metadata = {
        "source_sha256": source_sha256, "source_name": source_name, "schema": "source-observations.v1",
        "identity": identity or dataset.identity, "row_count": len(dataset.rows) if row_count is None else row_count,
        "columns": columns, "coverage": dataset.assessment.status,
        "findings": tuple(str(x) for x in dataset.assessment.findings),
        "lineage": [item.sha256 for item in dataset.lineage if hasattr(item, "sha256")],
    }
    if dataset.source_id == "cbr.project_finance.escrow":
        edition = dataset.semantics.get("source_issues", {}).get(dataset.issue_id, {})
        for key in ("escrow_method", "escrow_layout"):
            if key in edition:
                metadata[key] = edition[key]
    if dataset.semantics.get("interpretation") == "corporate_model_input":
        grid = dataset.native
        if grid.selected_periods != grid.available_periods:
            metadata["period_selection"] = list(grid.selected_periods)
    return metadata


def records(space, target, route, source, dataset):
    """Keep lexical values, native coordinates and qualifications before any integration."""
    if dataset.source_id != target:
        raise ValueError("Dataset does not belong to this source.")
    table = record_table(target)
    rows = record_rows(dataset)
    columns = sorted({key for row in rows for key in row})
    if not columns:
        raise ValueError("An empty dataset lacks a publishable source schema.")
    data = StringIO(newline="")
    writer = csv.writer(data, lineterminator="\n")
    writer.writerow(columns)
    writer.writerows([_field(row.get(column)) for column in columns] for row in rows)
    digest = source.evidence.get("source_sha256") or source.material.identity.sha256
    meta = record_schema(dataset, source.filename, digest, columns, row_count=len(rows))
    return space.capture(target, source.issue, None, asset_id=route.asset_id, role="records",
                         members={f"{table}/part-0001.csv": data.getvalue().encode("utf-8")},
                         parent=source.parent, metadata=meta, basis=fingerprint((meta["schema"], meta["identity"])))


def dbf_readables(box, space, route, source, policy):
    """One readable build contains the verified CSV and sidecar for each DBF member."""
    policy = policy or DBFPreservationPolicy()
    if source.format == "dbf":
        dbfs = (source.material,)
    elif source.format in {"zip", "rar"}:
        selected = ArchiveMemberSelection(suffixes=(".dbf",), allow_empty=False)
        dbfs = invoke(box, "command.archive.unpack", {"material": source.material, "selection": selected},
                      placement="buffered")["members"]
    else:
        raise ValueError("The readable form requires a DBF or a DBF collection.")
    members = {}
    for value in dbfs:
        name = relative_path(value.metadata.get("member") or source.filename)
        destination = PurePosixPath(name.lower()).with_suffix(".csv").as_posix()
        if not destination.startswith("tables/"):
            destination = "tables/" + destination
        if destination in members:
            raise ValueError("Conflicting DBF member names.")
        result = invoke(box, "command.dbf.export_csv", {"material": value, "policy": policy},
                        placement="buffered")
        if not result["assessment"].complete:
            raise ValueError(f"Incomplete DBF conversion for {name}.")
        members[destination] = result["csv"].data
        members[destination + ".preservation.json"] = result["evidence"].data
    metadata = {**source.evidence, "schema": "dbf-csv.v1", "policy": fingerprint(policy),
                "filename": source.filename, "encoding": policy.encoding, "include_deleted": policy.include_deleted,
                "dbf_inventory": fingerprint({name: sha256(value).hexdigest() for name, value in members.items()}),
                "source_sha256": source.material.identity.sha256}
    basis = fingerprint((metadata["schema"], metadata["source_sha256"], policy))
    return space.capture(route.target, source.issue, None, role="readables", asset_id=route.asset_id,
                         members=members, parent=source.parent, metadata=metadata, basis=basis)
