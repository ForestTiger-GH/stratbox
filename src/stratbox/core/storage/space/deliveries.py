"""Monotonic source precedence, independent of revision and build numbers."""
from __future__ import annotations

from stratbox.shared.data.space.refs import FileRef


def ensure_delivery_index(db):
    """Build the index once under the owner's lock, including pre-index catalogs.

    The historic observation sequence is exact for originals. Earlier direct
    inputs have only a publication sequence. Merge them at their first recorded
    edition, preserving the relative order of every original observation.
    """
    if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='deliveries'").fetchone():
        return
    with db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("""CREATE TABLE deliveries (
            id INTEGER PRIMARY KEY,
            edition INTEGER NOT NULL REFERENCES editions(id),
            sighting INTEGER UNIQUE REFERENCES sightings(id),
            prefix TEXT NOT NULL, source TEXT NOT NULL,
            carrier TEXT REFERENCES members(path)
        )""")
        db.execute("CREATE INDEX delivered_source ON deliveries(prefix, source, id)")
        db.execute("CREATE INDEX delivered_carrier ON deliveries(carrier, id) WHERE carrier IS NOT NULL")
        db.execute("""
            WITH history AS (
                SELECT edition, id AS sighting, MAX(edition) OVER (ORDER BY id) AS position
                FROM sightings
                UNION ALL
                SELECT id, NULL, id FROM editions
                WHERE role IN ('readables','technical','records') AND parent_path IS NULL
            )
            INSERT INTO deliveries(edition, sighting, prefix, source, carrier)
            SELECT e.id, h.sighting, e.prefix, e.source, m.path
            FROM history h JOIN editions e ON e.id=h.edition
            LEFT JOIN members m ON m.edition=e.id AND e.role='originals'
                AND m.member GLOB 'source.*' AND instr(m.member,'/')=0
            WHERE m.path IS NOT NULL OR h.sighting IS NULL
            ORDER BY h.position, h.sighting
        """)


def record_delivery(db, edition, sighting, carrier):
    """Only direct inputs and actual source carriers constitute a delivery."""
    db.execute("""
        INSERT INTO deliveries(edition, sighting, prefix, source, carrier)
        SELECT id, ?, prefix, source, ? FROM editions
        WHERE id=? AND (role!='originals' OR ? IS NOT NULL)
    """, (sighting, carrier, edition, carrier))


def delivery_order(db, space_id, refs):
    """Look up one indexed head per selected path, without reading historical metadata."""
    paths = set()
    for ref in refs:
        if not isinstance(ref, FileRef) or ref.space_id != space_id:
            raise ValueError("Expected references from this data space")
        if ref.role != "wiki":
            paths.add(ref.key)
    order = {}
    paths = tuple(paths)
    for start in range(0, len(paths), 500):
        batch = paths[start:start + 500]
        params = ",".join("?" for _ in batch)
        rows = db.execute(f"""
            SELECT m.path, CASE WHEN e.role='originals' THEN (
                SELECT d.id FROM deliveries d JOIN editions a ON a.id=d.edition
                WHERE d.carrier=m.path AND a.state!='pending' ORDER BY d.id DESC LIMIT 1
            ) ELSE (
                SELECT d.id FROM deliveries d JOIN editions a ON a.id=d.edition
                WHERE d.prefix=e.prefix AND d.source=e.source AND a.state!='pending'
                ORDER BY d.id DESC LIMIT 1
            ) END AS sequence
            FROM members m JOIN editions e ON e.id=m.edition
            WHERE m.path IN ({params}) AND e.state!='pending'
        """, batch)
        order.update((row["path"], row["sequence"]) for row in rows if row["sequence"] is not None)
    return order
