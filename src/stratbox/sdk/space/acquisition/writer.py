"""One source record writer for managed actions and analytical tasks."""
import csv
from contextlib import contextmanager
from dataclasses import replace
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory, TemporaryFile

from stratbox.actions.catalog.selection import source_records
from stratbox.actions.model.immutable import fingerprint
from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.portable import restore_tree
from stratbox.shared.data.space.observation_csv import (
    MAX_COLUMNS, MAX_FIELD, MAX_ROWS, WRITER, empty_selection, encode_cell,
)
from stratbox.shared.data.space.source_profiles import source_profile


def record_method(space, route, parameters=None):
    """Fingerprint only this source, its reader and the chosen interpretation."""
    _, record = source_records(space._catalog.domains, include_feeds=False)[route.target]
    methods = {name: (spec.method, spec.settings, spec.semantic_rules)
               for name, spec in record.commands.items()
               if name not in {'command.publication.list', 'command.material.acquire'}}
    return fingerprint((WRITER, route.target, route.asset_id, source_profile(route),
                        record.lifecycle, methods, parameters or {}))


def _projection(dataset):
    """Reconstruct only a portable, independently identified source dataset."""
    if dataset.native is not None or dataset.history_membership is not None:
        return None
    shell = replace(dataset, rows=())
    try:
        tree = canonical_tree(shell, max_nodes=100_000)
        encoded = json.dumps(tree, separators=(',', ':'), ensure_ascii=False, allow_nan=False)
        if len(encoded.encode()) <= 1024**2 and restore_tree(tree, max_nodes=100_000).identity == shell.identity:
            return encoded
    except (TypeError, ValueError, KeyError):
        pass
    return None


def _stage(rows, path, empty_columns, progress, *, spool_limit=2 * 1024**3):
    """Bound the preliminary pass, including sparse, single-pass inputs."""
    names, count = set(), 0
    with TemporaryFile(dir=path.parent) as spool:
        for count, row in enumerate(rows, 1):
            if progress is not None and count % 4096 == 1:
                progress.check()
            names.update(row)
            if (count > MAX_ROWS or not row or len(names) > MAX_COLUMNS
                    or any(not isinstance(key, str) or not key.strip() for key in row)):
                raise ValueError('records.invalid_row')
            cells = {key: encode_cell(item) for key, item in row.items()}
            if any(len(token) >= MAX_FIELD for _, token in cells.values()):
                raise ValueError('records.field_limit')
            serialized = json.dumps(cells, separators=(',', ':'), ensure_ascii=False).encode() + b'\n'
            if spool.tell() + len(serialized) > spool_limit:
                raise ValueError('records.spool_limit')
            spool.write(serialized)
        columns = sorted(names) if count else list(empty_columns)
        if not columns or len(columns) > MAX_COLUMNS or len(set(columns)) != len(columns):
            raise ValueError('records.invalid_columns')
        spool.seek(0)
        types = {name: [] for name in columns}
        runs = 0
        with path.open('w', encoding='utf-8', newline='') as stream:
            writer = csv.writer(stream, lineterminator='\n')
            writer.writerow(columns)
            for index, line in enumerate(spool):
                if progress is not None and index % 4096 == 0:
                    progress.check()
                values, output = json.loads(line), []
                for key in columns:
                    tag, text = values.get(key, ('missing', ''))
                    output.append(text)
                    if types[key] and types[key][-1][0] == tag:
                        types[key][-1][1] += 1
                    else:
                        runs += 1
                        if runs > 250_000:
                            raise ValueError('records.type_run_limit')
                        types[key].append([tag, 1])
                writer.writerow(output)
    if progress is not None:
        progress.check()
    digest = sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024**2), b''):
            digest.update(block)
    return dict(columns=columns, row_count=count, types=types, table_sha256=digest.hexdigest())


def record_rows(dataset):
    """Expose the selected corporate model grid when it is the only accepted row set."""
    if dataset.rows or dataset.semantics.get("interpretation") != "corporate_model_input":
        yield from dataset.rows
        return
    from stratbox.domains.cbr.methods.tables.corporate_lending.observations import validate_source_dataset
    from stratbox.shared.time.reporting_dates import month_end
    grid = validate_source_dataset(dataset.native)
    if grid.series_id != dataset.source_id or grid.issue_id != dataset.issue_id:
        raise ValueError("Corporate observations do not match the selected source.")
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
        yield {"subject_namespace": "cbr.source_row", "subject": cell.row_label,
                     "metric": grid.series_id + "." + cell.measure, "unit": "RUB", "scale": 1_000_000,
                     "measure_kind": cell.quantity_kind, "period": period,
                     "period_kind": "interval" if interval else "as_of",
                     "period_start": period[0] if interval else None, "period_end": period[1] if interval else None,
                     "perimeter": cell.portfolio_scope, "value": cell.value, "value_status": statuses[cell.status],
                     "raw_token": cell.raw_token, "dimensions": dimensions,
                     "annotations": {"source_measurement_header": headers.get(cell.sheet) or cell.sheet_title},
                     "evidence_ref": f"{grid.source_identity.sha256}:{cell.sheet}!{cell.coordinate}"}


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


@contextmanager
def encode_records(space, route, issue, dataset, *, source_sha256, source_name=None,
                   accepted=None, parameters=None, metadata=None, empty_columns=(),
                   workspace=None, progress=None):
    """Own only the disposable spool and the exact profile proof, without publication."""
    if dataset.source_id != route.target or issue and dataset.issue_id != issue:
        raise ValueError('Source records must identify the selected series and issue.')
    profile = source_profile(route)
    if profile.reader != 'source-observations.v1':
        raise ValueError('records.unsupported_writer')
    with TemporaryDirectory(dir=workspace, prefix='records-') as directory:
        part = Path(directory) / 'part-0001.csv'
        encoded = _stage(record_rows(dataset), part, empty_columns, progress)
        identity = dataset.identity
        accepted_id = accepted.value_identity if accepted is not None else None
        meta = record_schema(dataset, source_name, source_sha256, encoded['columns'],
                             identity=accepted_id or identity, row_count=encoded['row_count'])
        meta.update(encoded, writer=WRITER, dataset_identity=identity, accepted_identity=accepted_id,
                    method_identity=record_method(space, route, parameters),
                    observation_count=encoded['row_count'], dataset_shell=_projection(dataset),
                    encoding='utf-8', null_encoding='typed-empty')
        if metadata and metadata.keys() & meta.keys():
            raise ValueError('records.reserved_metadata')
        meta.update(metadata or {})
        if not encoded['row_count'] and not empty_selection(meta):
            raise ValueError('records.empty_evidence_required')
        basis = fingerprint((route.target, route.asset_id, issue, meta))
        yield dict(members={f'{profile.table}/part-0001.csv': part}, metadata=meta, basis=basis)


def write_records(space, publish, route, issue, dataset, *, source_sha256, source_name=None,
                  parent=None, accepted=None, parameters=None, metadata=None, empty_columns=(),
                  workspace=None, progress=None):
    with encode_records(space, route, issue, dataset, source_sha256=source_sha256, source_name=source_name,
                        accepted=accepted, parameters=parameters, metadata=metadata,
                        empty_columns=empty_columns, workspace=workspace, progress=progress) as encoded:
        return publish(route.target, issue, None, role='records', asset_id=route.asset_id, parent=parent,
                       **encoded)
