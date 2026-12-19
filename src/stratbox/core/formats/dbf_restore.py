"""Restore a retained CSV with the exact lexical DBF layout and deletion flags."""
import csv
from io import StringIO
import json
from pathlib import PurePosixPath

from stratbox.core.formats.dbf_lossless import DBFTable, validate_table
from stratbox.shared.data.dbf import DBFField, DBFRecord, DbfEvidence
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.space.layout import relative_path
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.identity import ByteIdentity


def _table(data, evidence):
    """Check declared lexical preservation, including deleted rows and physical ordinals."""
    layout, counts = evidence["header"], evidence["counts"]
    encoding = evidence["encoding"]
    total = layout["record_count"]
    deleted = evidence["deleted_record_ordinals"]
    if (layout["integrity"] != "complete_original_verified" or encoding["errors"] != "strict"
            or total != counts["physical_records"] or total != counts["exported_records"]
            or type(total) is not int or not 0 <= total <= 5_000_000
            or total != evidence["csv"]["records"] or not 1 <= counts["fields"] <= 2048
            or evidence["preservation"]["record_order"] != "physical"
            or len(deleted) != counts["deleted_records"]
            or deleted and evidence["preservation"]["deleted_records"] != "included"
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
    records = []
    for i, row in enumerate(rows, 1):
        if i > total or len(row) != len(fields):
            raise ValueError("DBF evidence and CSV geometry disagree.")
        records.append(DBFRecord(i, i in deleted, tuple(row)))
    records = tuple(records)
    if len(records) != total:
        raise ValueError("DBF evidence and CSV row counts disagree.")
    table = DBFTable(ByteIdentity(**evidence["source"]), layout["version"],
                     bytes.fromhex(layout["raw_date_hex"]), layout["header_length"], layout["record_length"],
                     layout["language_driver"], encoding["effective"], encoding["basis"], fields, records,
                     layout["eof_marker"])
    validate_table(table)
    return table


def restore_pair(body, companion, claim):
    """Admit one complete pair. The caller must pin both identities independently."""
    try:
        if (not isinstance(body, Material) or not isinstance(companion, Material)
                or body.identity.sha256 != claim['csv_sha256']
                or companion.identity.sha256 != claim['companion_sha256']
                or companion.identity.size > 64 * 1024**2
                or body.identity.size > 512 * 1024**2):
            raise ValueError('dbf.member_identity')
        evidence = json.loads(companion.data)
        scope = evidence['encoding']['scope']
        source = evidence['source_context']
        native = dict(source['metadata']['value']['mapping'])
        ancestor = native.get('parent') or evidence['source']['sha256']
        target, member = claim['target'], claim['member']
        if (not target or not claim['issue'] or not claim['asset_id'] or not member
                or ancestor != claim['source_sha256']
                or evidence['csv']['sha256'] != body.identity.sha256
                or evidence['csv']['size'] != body.identity.size
                or scope['source_id'] != source['source_id']
                or scope['source_id'] not in {target, claim['publication_id']}
                or scope['issue_id'] != claim['issue'] or scope['asset_id'] != claim['asset_id']
                or body.source_id not in {None, target}
                or companion.source_id not in {None, target}):
            raise ValueError('dbf.pair_mismatch')
        if native.get('member'):
            path = PurePosixPath(relative_path(scope['member'].lower())).with_suffix('.csv').as_posix()
            if native['member'] != scope['member'] or member != 'tables/' + path.removeprefix('tables/'):
                raise ValueError('dbf.member_mismatch')
        table = _table(body.data, evidence)
        restored = Material(body.data, 'text/csv', target, charset='utf-8',
            metadata={'representation': 'dbf_csv', 'issue_id': claim['issue'],
                      'asset_id': claim['asset_id'], 'member': member},
            lineage=(table.source_identity, companion.identity))
        return DbfEvidence.from_decoded(restored, table.fields, table.records, encoding=table.encoding)
    except (AttributeError, ValueError, KeyError, TypeError, OverflowError, csv.Error) as error:
        raise StratboxValueError('dbf.table_invalid') from error
