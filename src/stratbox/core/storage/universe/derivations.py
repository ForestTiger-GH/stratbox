"""Persist checked calculation terms with a closed set of parent fact versions."""
from __future__ import annotations

from .database import _published, commit, lookup
from .registry import encode, digest


def retain(store, parent, basis, values, gaps, *, strict, checkpoint, reconcile):
    """The one admitted parent kind is an integration. This enforces acyclicity."""
    if (parent.kind != "integration" or parent.space_id != store.space_id
            or parent.snapshot_id != basis["parent_id"] or parent.content_sha256 != basis["parent_hash"]):
        raise ValueError("universe.parent_changed")

    def check():
        if checkpoint is not None:
            checkpoint()

    def admit(db, result):
        check()
        if strict and result.coverage != "complete":
            raise ValueError("universe.unresolved_inputs")

    prior = lookup(store, basis, admit, check)
    if prior or reconcile:
        return prior

    def insert(db, key):
        current, _ = _published(db, store, parent.snapshot_id, check)
        if current != parent or key == current.snapshot_id:
            raise ValueError("universe.parent_changed")
        db.execute("INSERT INTO derivation_header VALUES (?,?,?,?,?,?)",
                   (key, current.snapshot_id, current.content_sha256, basis["method"],
                    encode(basis["parameters"]).decode(), basis["proof"]))
        claimed = set()
        for ordinal, (item, parents) in enumerate(values):
            if not ordinal % 128:
                check()
            identity = digest([item[k] for k in ("subject", "metric", "period", "perimeter", "dimensions")])
            if not parents or identity in claimed:
                raise ValueError("universe.derived_coordinate_invalid")
            claimed.add(identity)
            db.execute("INSERT INTO derived_value VALUES (?,?,?,?,?,?,?,?)",
                       (key, identity, item["subject"], item["metric"], item["period"], item["perimeter"],
                        item["value"], encode(item).decode()))
            for fact, amount in parents:
                # The FK checks the exact parent amount. An extra alternative makes it ineligible.
                rows = db.execute("SELECT value FROM fact_version WHERE snapshot_id=? AND fact_id=? LIMIT 2",
                                  (current.snapshot_id, fact)).fetchall()
                if len(rows) != 1 or rows[0][0] != amount:
                    raise ValueError("universe.derived_parent_invalid")
                db.execute("INSERT INTO derived_input VALUES (?,?,?,?,?)",
                           (key, identity, current.snapshot_id, fact, amount))
        db.executemany("INSERT INTO coverage_gap VALUES (?,?,?)",
                       ((key, i, encode(detail).decode()) for i, detail in enumerate(gaps, 1)))

    return commit(store, basis, insert, admit, check)
