"""Executable transition controls for integration, closed reads and replay."""
from dataclasses import replace
import sqlite3

import pytest

from stratbox.core.storage.space import SpaceStore
from stratbox.sdk.space.universe import Universe
from stratbox.shared.data.space.universe import SliceQuery
from tests.integration.space.test_universe import DB, approved, records


@pytest.fixture
def sample(tmp_path):
    with SpaceStore(tmp_path, create=True) as store:
        u = Universe(tmp_path, store)
        members = (records(store, value="7"), records(store, source="monitor", value="7"))
        yield u, members, approved(u)


def test_agreement_and_conflict_evidence(sample):
    u, members, model = sample
    known = u.integrate(members, strict=True, **model)
    proof = u.slice(known.pin)
    assert proof.to_dict()["content_sha256"] == known.content_sha256
    assert {row["key"] for row in proof.rows} == {item.key for item in members}
    assert len({row["fact_id"] for row in proof.rows}) == 1
    assert len(u.slice(known, {"projection": "facts"}).rows) == 1
    later = records(u._store, value="8")
    conflict = u.integrate((*members, later), **model)
    assert (conflict.rows, conflict.facts, conflict.conflicts) == (3, 0, 1)
    assert len(u.slice(conflict, {"statuses": ["conflict"]}).rows) == 3
    assert not u.slice(conflict, {"conflicts": "exclude"}).rows
    with pytest.raises(ValueError, match="slice_conflict"):
        u.slice(conflict, {"conflicts": "reject"})
    with pytest.raises(ValueError, match="unresolved_inputs"):
        u.integrate((*members, later), strict=True, **model)


def test_expected_gap_is_not_an_unmapped_observation(sample):
    u, members, model = sample
    expected = ({"entity": "central", "measure": "enterprise-count", "period_start": "2026-12-10"},)
    snap = u.integrate(members, expected=expected, **model)
    assert (snap.gaps, snap.unmapped, snap.facts) == (1, 0, 1)
    gap, = u.slice(snap, {"statuses": ["missing"]}).rows
    assert gap["reason"] == "expected_fact_missing"
    with pytest.raises(ValueError, match="unresolved_inputs"):
        u.integrate(members, expected=expected, strict=True, **model)
    with pytest.raises(ValueError, match="expected_invalid"):
        u.integrate(members, expected=[{**expected[0], "invalid": "x"}], **model)


def test_cached_limits_staging_and_cancel(sample, monkeypatch):
    u, members, model = sample
    snap = u.integrate(members, memory_bytes=1, **model)
    assert snap.facts == 1

    def unexpected(*args):
        pytest.fail("A valid cache hit must not decode the input.")

    monkeypatch.setattr(u, "_read", unexpected)
    assert u.integrate(members[::-1], **model) == snap
    for option, problem in (("max_rows", "row_limit"), ("max_raw_rows", "raw_row_limit"),
                            ("max_stage_bytes", "stage_limit"), ("max_input_bytes", "total_input_limit"),
                            ("max_row_bytes", "field_limit")):
        with pytest.raises(ValueError, match=problem):
            u.integrate(members, **{option: 1}, **model)
    with pytest.raises(ValueError, match="insufficient_facts"):
        u.integrate(members, min_facts=2, **model)
    with pytest.raises(InterruptedError):
        u.integrate(members, checkpoint=lambda: (_ for _ in ()).throw(InterruptedError()), **model)


def test_strict_regional_subset(sample):
    u, members, model = sample
    local = records(u._store, subject="municipality")
    full = u.integrate((*members, local), scope="joint", **model)
    assert (full.coverage, full.facts, full.unmapped) == ("partial", 1, 1)
    with pytest.raises(ValueError, match="unresolved_inputs"):
        u.integrate((*members, local), strict=True, scope="joint", **model)
    selected = u.integrate(members, scope="regions", strict=True, **model)
    assert (selected.coverage, selected.facts, selected.unmapped) == ("complete", 1, 0)
    assert selected.snapshot_id != full.snapshot_id


def test_cancellation_inside_sql_verification_rolls_back(sample, monkeypatch):
    from stratbox.core.storage.universe import database
    u, members, model = sample
    committed = u.integrate(members, **model)
    original = database._fingerprint
    interrupted = False

    def stop():
        if interrupted:
            raise InterruptedError("cancelled while verifying")

    def instrument(db, key, checkpoint):
        nonlocal interrupted
        interrupted = True
        return original(db, key, checkpoint)

    with monkeypatch.context() as scoped:
        scoped.setattr(database, "_fingerprint", instrument)
        with pytest.raises(InterruptedError, match="cancelled while verifying"):
            u.integrate(members, scope="different", checkpoint=stop, **model)
        interrupted = False
        with pytest.raises(InterruptedError, match="cancelled while verifying"):
            u.slice(committed, checkpoint=stop)
    assert u.snapshot(committed.snapshot_id) == committed
    assert u.reconcile("operation.universe.integrate", refs=members, scope="different", **model) is None
    with sqlite3.connect(u._store.root / DB) as db:
        assert db.execute("SELECT COUNT(*) FROM integration_audit").fetchone()[0] == 1
        assert db.execute("SELECT COUNT(*) FROM source_observation").fetchone()[0] == len(members)


def test_snapshot_only_export(sample):
    u, members, model = sample
    one = u.integrate(members, strict=True, scope="regional", **model)
    u.integrate(records(u._store, value="19"), **model)
    before = {p.relative_to(u._store.root): p.read_bytes() for p in u._store.root.rglob("manifest.json")}
    query = SliceQuery(entities=("central",), projection="facts", statuses=("accepted",), scope="regional")
    assert u.export_query(one, query, columns=("entity", "value")) == b"entity,value\ncentral,7\n"
    assert before == {p.relative_to(u._store.root): p.read_bytes() for p in u._store.root.rglob("manifest.json")}
    with pytest.raises(ValueError, match="columns_invalid"):
        u.export_query(one, columns=("path",))
    with pytest.raises(ValueError, match="export_limit"):
        u.export_query(one, max_bytes=2)
    with pytest.raises(ValueError, match="pin_mismatch"):
        u.slice(replace(one.pin, content_sha256="0" * 64))
    with pytest.raises(ValueError, match="pin_mismatch"):
        u.slice(one, {"scope": "other"})


def test_paging_replay_is_pinned_to_the_query(sample):
    u, members, model = sample
    one = u.integrate(members, **model)
    query = SliceQuery(page_size=1)
    first = u.slice(one, query)
    last = u.slice(one, query, cursor=first.next_cursor)
    assert first.next_cursor and not last.next_cursor
    assert first.rows[0]["key"] != last.rows[0]["key"]
    assert first.proof != last.proof
    with pytest.raises(ValueError, match="cursor_invalid"):
        u.slice(one, replace(query, page_size=2), cursor=first.next_cursor)
    two = u.integrate(members, scope="other", **model)
    with pytest.raises(ValueError, match="cursor_invalid"):
        u.slice(two, query, cursor=first.next_cursor)


def test_reconcile_requires_exact_commit(sample):
    u, members, model = sample
    op = "operation.universe.integrate"
    assert u.reconcile(op, refs=members, **model) is None
    snap = u.execute(op, refs=members, **model)
    manifest = u._store.root / snap.manifest_path
    original = manifest.read_bytes()
    manifest.unlink()
    assert u.reconcile(op, refs=members, **model) == snap
    assert manifest.read_bytes() == original
    manifest.write_text("{}")
    with pytest.raises(ValueError, match="manifest_changed"):
        u.integrate(members, **model)
    manifest.write_bytes(original)
    with sqlite3.connect(u._store.root / DB) as db:
        db.execute("DELETE FROM integration_snapshot")
    with pytest.raises(ValueError, match="orphan_manifest"):
        u.integrate(members, **model)


def test_stage_verifies_last_record_before_write(sample, monkeypatch):
    u, members, model = sample
    call = u._read

    def invalid(*args):
        yield from call(*args)
        raise ValueError("late row")

    monkeypatch.setattr(u, "_read", invalid)
    with pytest.raises(ValueError, match="late row"):
        u.integrate(members, **model)
    assert not (u._store.root / DB).exists()


def test_qualified_regional_density_both_routes_and_immutable_derivations(tmp_path):
    from stratbox.sdk.space.acquisition.writer import _stage
    from stratbox.shared.data.space.observation_csv import WRITER
    from hashlib import sha256
    from decimal import Decimal
    from stratbox.sdk import DataSpace
    from stratbox.sdk.space.comparison import density_model, stationary_offices_per_100k
    from stratbox.domains.russia.rosstat.common.population.editions import BULLETIN
    from stratbox.domains.russia.rosstat.common.population.records import rows
    from stratbox.shared.data.materials.carriers import Material
    from tests.integration.space.test_population_records import REFRESH, january

    day = "2024-01-01"
    target = "cbr.service_network.territorial_offices"
    records_in = []
    names = ("subject_namespace", "subject", "period_kind", "period", "perimeter", "metric", "unit",
             "measure_kind", "scale", "value_status", "value", "raw_token", "evidence_ref", "dimensions")
    for index, field in enumerate(("головной офис", "филиалы", "дополнительные офисы")):
        records_in.append(dict(zip(names, ("cbr.published_territory", "Республика Адыгея", "as_of", day, "territorial",
                         field, "count", "count", "1", "reported", "10", "10", "line1:" + str(index), ()))))
    path = tmp_path / "territories.csv"
    fields = _stage(iter(records_in), path, (), None)
    data = path.read_bytes()
    path.unlink()
    origin = sha256(data).hexdigest()
    with DataSpace.open(tmp_path, mode="offline") as space:
        offices, = space.capture(target, day, role="records", members={"observations/part-0001.csv": data},
            metadata=dict(schema="source-observations.v1", writer=WRITER, identity=origin,
                          source_sha256=origin, source_name="territories.csv", coverage="complete", **fields))
        pair = space.run(REFRESH, target=BULLETIN, issue="2024", representation="records",
                         retain_original=True, material=Material(january(2024)), filename="BUL_MO_2024.xlsx")
        pop = pair.table("regions")
        assert pop.parent_path and pop.parent_path == pair.table("municipalities").parent_path
        assert space.store.member(pop.parent_path).role == "originals"
        first, *_ = rows(space.read(pop), "regions", BULLETIN, "2024")
        assert first["source_label"] == "Республика Адыгея"
        scope = {"coordinates": ({"date": day, "entity": first["region_id"], "perimeter": first["perimeter"]},)}
        u = space.universe
        settings = density_model(space, offices=offices, population=pop)
        primary = u.integrate([offices, pop], **settings)
        queued = space.submit("operation.universe.slice", snapshot_id=primary.pin,
                              query=SliceQuery(page_size=1)).result(timeout=30)
        assert queued.primary()[0]["snapshot_id"] == primary.snapshot_id
        for bad in ({"snapshot_id": primary.pin, "checkpoint": lambda: None}, {"cursor": "wrong"}):
            with pytest.raises(ValueError):
                space.prepare("operation.universe.slice", **bad)
        direct = stationary_offices_per_100k(space, scope=scope, offices=offices, population=pop)
        projected = stationary_offices_per_100k(space, scope=scope, snapshot=primary)
        assert direct["proof"]["scope_identity"] == projected["proof"]["scope_identity"]
        dataset = projected["dataset"]
        row, = dataset.rows
        assert row["value"] == direct["dataset"].rows[0]["value"]
        assert len(row["parent_fact_ids"]) == 4
        result = u.derive(primary.pin, dataset, gaps=projected["gaps"], strict=True)
        assert result.kind == "derivation" and result.facts == 1
        managed = space.submit("operation.universe.derive", snapshot_id=primary.pin,
                               dataset=dataset, strict=True).result(timeout=30)
        assert managed.primary()[0] == result.to_dict()
        target_id = "regional.stationary_offices_per_100k.table"
        with pytest.raises(ValueError, match="complete_density_derivation_required"):
            space.build(target_id, output="wiki", snapshot_id=primary.snapshot_id)
        query = dict(scope=scope, offices=offices, population=pop)
        derived = space.build(target_id.removesuffix(".table"), output="records", **query)
        saved, = derived.primary()
        assert saved.metadata["kind"] == "derived" and saved.role == "records"
        saved_row, = space.open_records(saved)["rows"]
        assert Decimal(saved_row["value"]) == row["value"] and saved_row["offices"] == "30"
        assert not tuple(space.store.list(role="wiki"))
        direct_wiki, = space.build(target_id, output="wiki", **query).primary()
        replayed, = space.build(target_id, output="wiki", reference=saved).primary()
        assert space.read(direct_wiki) == space.read(replayed)
        publication = space.build(target_id, output="wiki", snapshot_id=result.snapshot_id)
        table, = publication.primary()
        assert table.role == "wiki" and table.prefix.startswith("office-density/")
        assert table.metadata["snapshot"]["content_sha256"] == result.content_sha256
        assert b"2024-01-01" in space.read(table)
        assert space.open_result(target_id, publication.run_id).primary() == (table,)
        with space.offer(publication) as transfer:
            assert b"".join(transfer.chunks()) == space.read(table)
        assert u.derive(primary, dataset) == result
        revised = u.derive(primary, dataset, parameters={"formula_revision": 2})
        assert revised.snapshot_id != result.snapshot_id
        fact, = u.slice(result).rows
        assert fact["status"] == "derived" and Decimal(fact["value"]) == row["value"]
        assert len(fact["parents"]) == 4
        assert not list(u.observations(result.snapshot_id))
        assert len(list(u.evidence(result.snapshot_id, fact["fact_id"]))) == 4
        assert u.snapshot(primary.snapshot_id) == primary
        with pytest.raises(ValueError, match="derived_value_mismatch"):
            u.derive(primary, replace(dataset, rows=({**row, "value": Decimal(999)},)))
        with pytest.raises(ValueError, match="derived_coverage_invalid"):
            u.derive(primary, replace(dataset, rows=({**row, "parent_fact_ids": ()},)))
        altered = {**dataset.semantics["comparison"], "scope_identity": "0" * 64}
        with pytest.raises(ValueError, match="derived_proof_mismatch"):
            u.derive(primary, replace(dataset, semantics={**dataset.semantics, "comparison": altered}))
        with pytest.raises(ValueError, match="parent_changed"):
            u.derive(result, dataset)
        manifest = tmp_path / result.manifest_path
        manifest.unlink()
        assert u.reconcile("operation.universe.derive", snapshot_id=primary, dataset=dataset) == result
        assert manifest.exists()
        with sqlite3.connect(tmp_path / DB) as db:
            db.execute("UPDATE derived_input SET parent_value='1' WHERE snapshot_id=?", (result.snapshot_id,))
        with pytest.raises(ValueError, match="snapshot_changed"):
            u.slice(result)
        assert u.snapshot(revised.snapshot_id) == revised


@pytest.mark.parametrize("old_writer", [False, True])
def test_legacy_reprojection_keeps_original_and_records_mapping(sample, old_writer):
    """Build the original five-table fingerprint from an independent pinned selection."""
    from hashlib import sha256
    from stratbox.core.storage.universe.registry import digest, encode
    from stratbox.core.storage.universe.database import _CONTENT
    u, members, model = sample
    seed = u.integrate(members, **model)
    paths = {}
    if old_writer:
        old = []
        for ref in members:
            data = u._store.read(ref)
            meta = dict(target=ref.metadata["target"], schema="source-observations.v1",
                        columns=data.decode().splitlines()[0].split(","), row_count=1)
            saved, = u._store.publish("records", ref.prefix, {ref.member: data}, metadata=meta,
                                      basis="legacy-source-v1")
            paths[ref.key] = saved.key
            old.append(saved)
        members = tuple(old)
    basis = dict(engine="universe/economy/1", incomplete_inputs=[], **model)
    inputs = u._store.snapshot(members, metadata=basis)
    basis["input_snapshot_id"] = inputs
    key = "s" + digest(basis)[:32]
    path = f"universe/economy/snapshots/{key}/manifest.json"
    h = sha256()
    with sqlite3.connect(u._store.root / DB) as db:
        db.execute("PRAGMA foreign_keys=ON")
        for table, order in _CONTENT[:5]:
            rows = db.execute(f"SELECT * FROM {table} WHERE snapshot_id=? ORDER BY {order}",
                              (seed.snapshot_id,)).fetchall()
            h.update(table.encode())
            for row in rows:
                current = (key, *(paths.get(value, value) for value in row[1:]))
                marks = ",".join("?" for _ in current)
                db.execute(f"INSERT INTO {table} VALUES ({marks})", current)
                h.update(encode(list(current)) + b"\n")
        manifest = dict(snapshot_id=key, input_snapshot_id=inputs, manifest_path=path,
                        content_sha256=h.hexdigest(), rows=2, unmapped=0, facts=1, conflicts=0)
        db.execute("INSERT INTO integration_snapshot VALUES (?,?,?)",
                   (key, encode(basis).decode(), encode(manifest).decode()))
    raw = encode({"basis": basis, **manifest})
    u._store.create_document(path, raw)
    upgraded = u.upgrade_snapshot(key, strict=True)
    assert upgraded.snapshot_id not in {key, seed.snapshot_id}
    assert upgraded == u.upgrade_snapshot(key)
    assert (u._store.root / path).read_bytes() == raw
    assert (u._store.root / "universe/economy/migrations" / key / (upgraded.snapshot_id + ".json")).is_file()
    assert u.slice(upgraded).basis["migration"]["snapshot_id"] == key
