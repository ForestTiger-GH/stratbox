"""One verified read view over fixed fact, evidence and exception projections."""
from __future__ import annotations

from base64 import urlsafe_b64encode, urlsafe_b64decode
from contextlib import contextmanager
import csv
from io import BytesIO, StringIO
import json
from typing import Mapping

from stratbox.shared.data.space.universe import SliceQuery, UniversePin, UniverseSlice

from .database import _connect, _published, IntegrationSnapshot
from .registry import digest, encode

_CONTRIBUTIONS = """
    SELECT o.path, o.ordinal, o.source, o.sha256, o.observation, o.restriction, f.*,
           CASE WHEN f.fact_id IS NULL THEN 'unmapped'
             WHEN EXISTS(SELECT 1 FROM fact_version x WHERE x.snapshot_id=f.snapshot_id
                         AND x.fact_id=f.fact_id AND x.value<>f.value) THEN 'conflict'
             ELSE 'accepted' END status
    FROM source_observation o
    LEFT JOIN fact_evidence e ON (e.snapshot_id,e.path,e.ordinal)=(o.snapshot_id,o.path,o.ordinal)
    LEFT JOIN fact_version f ON (f.snapshot_id,f.fact_id,f.value)=(e.snapshot_id,e.fact_id,e.value)
    WHERE o.snapshot_id=? AND (o.path,o.ordinal)>(?,?)
    ORDER BY o.path,o.ordinal
"""
_FACTS = """
    SELECT f.*, CASE WHEN EXISTS(SELECT 1 FROM fact_version x WHERE x.snapshot_id=f.snapshot_id
                    AND x.fact_id=f.fact_id AND x.value<>f.value) THEN 'conflict'
                    ELSE 'accepted' END status
    FROM fact_version f WHERE f.snapshot_id=? AND (f.fact_id,f.value)>(?,?)
    ORDER BY f.fact_id,f.value
"""
_COLUMNS = ("snapshot_id", "fact_id", "entity", "measure", "period_kind", "period_start", "period_end",
            "perimeter", "unit", "measure_kind", "scale", "value", "status", "restriction")
_AVAILABLE = {*_COLUMNS, "key", "ordinal", "source", "sha256", "observation", "dimensions",
              "parents", "terms", "reason"}


def _pin(value):
    if isinstance(value, IntegrationSnapshot):
        return value.snapshot_id, value.pin
    if isinstance(value, UniversePin):
        return value.snapshot_id, value
    if isinstance(value, Mapping):
        pin = UniversePin(**{key: value[key] for key in UniversePin.__dataclass_fields__})
        return pin.snapshot_id, pin
    return value, None


def _cursor(raw, selection):
    if not raw:
        return 0, "", ""
    try:
        if not isinstance(raw, str) or len(raw) > 32768:
            raise ValueError
        body, proof = json.loads(urlsafe_b64decode(raw))
        if (proof != digest([selection, body]) or len(body) != 3 or body[0] not in (0, 1)
                or not isinstance(body[1], str) or type(body[2]) not in (int, str)):
            raise ValueError
        return tuple(body)
    except (ValueError, TypeError, KeyError) as error:
        raise ValueError("universe.cursor_invalid") from error


def _encode_cursor(after, selection):
    return urlsafe_b64encode(encode([after, digest([selection, after])])).decode("ascii")


def _entries(db, snap, basis, query, after):
    key = snap.snapshot_id
    part, first, last = after
    if not part and snap.kind == "derivation":
        for item in db.execute("SELECT * FROM derived_value WHERE snapshot_id=? AND fact_id>? ORDER BY fact_id",
                               (key, first)):
            terms = json.loads(item["terms"])
            parents = [dict(p) for p in db.execute(
                "SELECT parent_id,parent_fact,parent_value FROM derived_input "
                "WHERE snapshot_id=? AND fact_id=? ORDER BY parent_id,parent_fact", (key, item["fact_id"]))]
            yield (0, item["fact_id"], ""), dict(
                snapshot_id=key, fact_id=item["fact_id"], entity=item["entity"], measure=item["measure"],
                period_kind="as_of", period_start=item["period"], period_end=item["period"],
                perimeter=item["perimeter"], value=item["value"], status="derived", terms=terms,
                unit=terms["unit"], scale=terms["scale"], measure_kind=terms["measure_kind"],
                parents=parents, dimensions=terms.get("dimensions", {}), restriction="")
    elif not part and query.projection == "facts":
        for item in db.execute(_FACTS, (key, first, last)):
            result = dict(item)
            result["dimensions"] = json.loads(item["dimensions"])
            yield (0, item["fact_id"], item["value"]), result
    elif not part:
        paths = basis.get("record_paths", {})
        for item in db.execute(_CONTRIBUTIONS, (key, first, last or 0)):
            result = dict(item)
            result["snapshot_id"] = key
            result["key"] = item["path"]
            result["path"] = paths.get(item["path"], item["path"])
            obs = result["observation"] = json.loads(item["observation"])
            result["dimensions"] = json.loads(item["dimensions"]) if item["dimensions"] else {}
            if item["status"] == "unmapped":
                result["period_start"] = obs.get("period_start") or obs.get("period")
                result["period_end"] = obs.get("period_end") or obs.get("period")
                result["period_kind"] = obs.get("period_kind")
                result["perimeter"] = obs.get("perimeter")
            yield (0, item["path"], item["ordinal"]), result
    for gap in db.execute("SELECT * FROM coverage_gap WHERE snapshot_id=? AND ordinal>? ORDER BY ordinal",
                          (key, last if part else 0)):
        yield (1, "", gap["ordinal"]), dict(json.loads(gap["detail"]), status="missing",
                                            snapshot_id=key, ordinal=gap["ordinal"])


def _filtered(entries, query, checkpoint):
    for n, (pos, row) in enumerate(entries):
        if checkpoint is not None and not n % 256:
            checkpoint()
        if query.measures and row.get("measure") not in query.measures:
            continue
        if query.entities and row.get("entity") not in query.entities:
            continue
        if query.period_from and (not isinstance(row.get("period_start"), str)
                                  or row["period_start"] < query.period_from):
            continue
        if query.period_to and (not isinstance(row.get("period_end"), str)
                                or row["period_end"] > query.period_to):
            continue
        if row["status"] == "conflict":
            if query.conflicts == "reject":
                raise ValueError("universe.slice_conflict")
            if query.conflicts == "exclude":
                continue
        if query.statuses and row["status"] not in query.statuses:
            continue
        yield pos, row


@contextmanager
def _view(store, pin, query, cursor, content_sha256, checkpoint):
    key, expected = _pin(pin)
    spec = SliceQuery.parse(query)
    if checkpoint is not None:
        checkpoint()
    with _connect(store) as db:
        snap, basis = _published(db, store, key, checkpoint)
        if ((expected is not None and expected != snap.pin) or snap.space_id != store.space_id
                or content_sha256 is not None and snap.content_sha256 != content_sha256
                or spec.scope and spec.scope != snap.scope):
            raise ValueError("universe.pin_mismatch")
        selection = digest([snap.pin.to_dict(), spec.to_dict()])
        after = _cursor(cursor, selection)
        if spec.conflicts == "reject" and snap.conflicts:
            # Never release the first page of a rejected selection.
            for _ in _filtered(_entries(db, snap, basis, spec, (0, "", "")), spec, checkpoint):
                pass
        rows = _filtered(_entries(db, snap, basis, spec, after), spec, checkpoint)
        yield snap, basis, spec, selection, rows


def page(store, pin, query=None, *, cursor="", content_sha256=None, checkpoint=None):
    with _view(store, pin, query, cursor, content_sha256, checkpoint) as view:
        snap, basis, spec, selection, rows = view
        data, last, following, size = [], None, "", 0
        for pos, row in rows:
            size += len(encode(row))
            if len(data) == spec.page_size or size > 8 * 1024**2:
                if last is None:
                    raise ValueError("universe.page_limit")
                following = _encode_cursor(last, selection)
                break
            data.append(row)
            last = pos
        return UniverseSlice(snap.snapshot_id, snap.content_sha256, basis, tuple(data), following, spec,
                             digest([selection, cursor, data, following]), store.space_id)


def stream(store, pin, query=None, *, content_sha256=None, checkpoint=None):
    with _view(store, pin, query, "", content_sha256, checkpoint) as view:
        for _, row in view[-1]:
            yield row


def export(store, pin, query=None, *, columns=None, max_bytes=64 * 1024**2, checkpoint=None):
    """Export a stable selection without mutating the space or copying backing stores."""
    if type(max_bytes) is not int or not 1 <= max_bytes <= 512 * 1024**2:
        raise ValueError("universe.export_limit")
    if columns is None:
        columns = _COLUMNS
    if (not isinstance(columns, (tuple, list)) or not columns
            or len(columns) != len(set(columns)) or set(columns) - _AVAILABLE):
        raise ValueError("universe.columns_invalid")
    output, line = BytesIO(), StringIO(newline="")
    writer = csv.writer(line, lineterminator="\n")

    def append(values):
        line.seek(0)
        line.truncate()
        writer.writerow(encode(v).decode() if isinstance(v, (dict, list, tuple)) else v for v in values)
        chunk = line.getvalue().encode("utf-8")
        if output.tell() + len(chunk) > max_bytes:
            raise ValueError("universe.export_limit")
        output.write(chunk)

    append(columns)
    for row in stream(store, pin, query, checkpoint=checkpoint):
        append(row.get(name) for name in columns)
    return output.getvalue()
