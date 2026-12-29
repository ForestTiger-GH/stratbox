"""Publish source-local tables, independently of alignment and end-user products."""

import csv
from collections.abc import Mapping
from datetime import date, timedelta, timezone
from decimal import Decimal
from hashlib import sha256
from io import StringIO
from pathlib import PurePosixPath

from stratbox.domains.russia.cbr.methods.tables.service_network.bank_offices.representation import (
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
    observed = utc_instant(metadata["observed_at"])
    day = observed.astimezone(timezone(timedelta(hours=3))).date()
    if (str(day) != _iso_day(metadata["captured_on"])
            or metadata.get("issue") and utc_instant(metadata["issue"]) != observed
            or metadata.get("official_as_of") and _iso_day(metadata["official_as_of"]) > str(day)):
        raise ValueError("records.capture_mismatch")
    issue = {"captured_on": str(day)}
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
    if official_as_of and _iso_day(official_as_of) > str(day):
        raise ValueError("office.publisher_date_after_capture")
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
    """Render a public CSV field with the same lexical policy as managed capture."""
    from stratbox.shared.data.space.observation_csv import encode_cell
    return encode_cell(value)[1]


def records(space, target, route, source, dataset, *, parameters=None):
    """Keep lexical values, native coordinates and qualifications before any integration."""
    from stratbox.sdk.space.acquisition.writer import write_records
    from stratbox.sdk.space.session import current_run
    run = current_run(space)
    if target != route.target:
        raise ValueError('records.target_mismatch')
    digest = source.evidence.get("source_sha256") or source.material.identity.sha256
    return write_records(space, space.capture, route, source.issue, dataset, source_sha256=digest,
                         source_name=source.filename, parent=source.parent, parameters=parameters,
                         progress=run.progress if run else None)


def dbf_technical(box, space, route, source, policy):
    """One technical build contains the verified CSV and sidecar for each DBF member."""
    policy = policy or DBFPreservationPolicy()
    if source.format == "dbf":
        dbfs = (source.material,)
    elif source.format in {"zip", "rar"}:
        selected = ArchiveMemberSelection(suffixes=(".dbf",), allow_empty=False)
        dbfs = invoke(box, "command.archive.unpack", {"material": source.material, "selection": selected},
                      placement="buffered")["members"]
    else:
        raise ValueError("The technical conversion requires a DBF or a DBF collection.")
    members = {}
    for value in dbfs:
        name = relative_path(value.metadata.get("member") or source.filename)
        destination = PurePosixPath(name.lower()).with_suffix(".csv").as_posix()
        if not destination.startswith("tables/"):
            destination = "tables/" + destination
        if destination in members:
            raise ValueError("Conflicting DBF member names.")
        from stratbox.sdk.space.execution.staged import export_pair
        members[destination], members[destination + ".preservation.json"] = export_pair(space, value, policy)
    metadata = {**source.evidence, "schema": "dbf-csv.v1", "policy": fingerprint(policy),
                "filename": source.filename, "encoding": policy.encoding, "include_deleted": policy.include_deleted,
                "dbf_inventory": fingerprint({name: sha256(value).hexdigest() for name, value in members.items()}),
                "source_sha256": source.material.identity.sha256}
    basis = fingerprint((metadata["schema"], metadata["source_sha256"], policy))
    return space.capture(route.target, source.issue, None, role="technical", asset_id=route.asset_id,
                         members=members, parent=source.parent, metadata=metadata, basis=basis)
