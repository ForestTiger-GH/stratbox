"""Reopen a complete managed DBF conversion for domain interpretation."""

import csv
from io import StringIO
import json

from stratbox.core.formats.dbf_lossless import DBFTable, validate_table
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.dbf import DBFField, DBFRecord, DbfEvidence
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.identity import ByteIdentity
from ._space_sources import Source, invoke


def _table(data, evidence):
    """Check declared lexical preservation, including deleted rows and physical ordinals."""
    layout, counts = evidence["header"], evidence["counts"]
    encoding = evidence["encoding"]
    total = layout["record_count"]
    deleted = evidence["deleted_record_ordinals"]
    if (layout["integrity"] != "complete_original_verified" or encoding["errors"] != "strict"
            or total != counts["physical_records"] or total != counts["exported_records"]
            or total != evidence["csv"]["records"] or total > 5_000_000
            or counts["fields"] * total > 50_000_000
            or deleted != sorted(set(deleted)) or len(deleted) != counts["deleted_records"]
            or any(type(i) is not int or i < 1 or i > total for i in deleted)):
        raise ValueError("A complete DBF conversion including deleted records is required.")
    fields = tuple(DBFField(f["name"], f["type"], f["length"], f["decimals"], f["offset"])
                   for f in evidence["fields"])
    rows = csv.reader(StringIO(data.decode("utf-8"), newline=""), strict=True)
    if len(fields) != counts["fields"] or next(rows, []) != [field.name for field in fields]:
        raise ValueError("DBF evidence and CSV columns disagree.")
    deleted = set(deleted)
    records = tuple(DBFRecord(i, i in deleted, tuple(row)) for i, row in enumerate(rows, 1))
    if len(records) != total:
        raise ValueError("DBF evidence and CSV row counts disagree.")
    table = DBFTable(ByteIdentity(**evidence["source"]), layout["version"],
                     bytes.fromhex(layout["raw_date_hex"]), layout["header_length"], layout["record_length"],
                     layout["language_driver"], encoding["effective"], encoding["basis"], fields, records,
                     layout["eof_marker"])
    validate_table(table)
    return table


def _physical(space, route, ref, companion):
    """CSV owns the observed rows. The sidecar identifies its physical DBF ancestor."""
    data = space.read(ref)
    evidence = json.loads(space.read(companion))
    scope = evidence["encoding"]["scope"]
    context = evidence["source_context"]
    native = dict(context["metadata"]["value"]["mapping"])
    ancestor = native.get("parent") or evidence["source"]["sha256"]
    issue = ref.metadata["issue"]
    if (ancestor != ref.metadata["source_sha256"] or scope["source_id"] != context["source_id"]
            or evidence["csv"]["sha256"] != ref.sha256 or evidence["csv"]["size"] != ref.size
            or scope["issue_id"] != issue or scope["asset_id"] != route.asset_id
            or scope["source_id"] not in {route.target, route.publication_id}):
        raise ValueError("DBF preservation evidence belongs to another table.")
    table = _table(data, evidence)
    material = Material(data, "text/csv", route.target, charset="utf-8",
                        metadata={"representation": "dbf_csv", "issue_id": issue,
                                  "asset_id": route.asset_id, "member": ref.member},
                        lineage=(table.source_identity, ByteIdentity(companion.sha256, companion.size)))
    decoded = fingerprint((material.identity, table.fields, table.records, table.encoding))
    return DbfEvidence(material, table.fields, table.records,
                       decoded_identity=decoded, encoding=table.encoding)


def readable_dataset(space, box, route, refs, parameters):
    """Use the same geometry, interpretation and validation actions as a physical DBF."""
    files = {ref.member: ref for ref in refs}
    names = sorted(name for name in files if name.endswith(".csv"))
    if not names or files.keys() != set(names) | {name + ".preservation.json" for name in names}:
        raise ValueError("Every readable DBF requires one CSV and one preservation sidecar.")
    try:
        physical = tuple(_physical(space, route, files[name], files[name + ".preservation.json"])
                         for name in names)
    except (AttributeError, KeyError, TypeError, csv.Error) as exc:
        raise ValueError("Malformed DBF preservation evidence.") from exc
    first = files[names[0]]
    issue = first.metadata["issue"]
    source = Source(physical[0].material, issue, first.metadata.get("filename", first.member),
                    "csv", dict(first.metadata), first)
    tables = invoke(box, "command.table.extract", {"physical": physical}, route.target,
                    issue_id=issue)["tables"]
    args = {"tables": tables, "issue": {"issue_id": issue, "as_of": issue}}
    dataset = invoke(box, "operation.series.extract_any", args, route.target, **parameters)["dataset"]
    return source, dataset
