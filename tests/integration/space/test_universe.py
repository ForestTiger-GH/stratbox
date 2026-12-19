"""Portable, verifiable economic integration with no implicit entity joins."""
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
import sqlite3

import pytest

from stratbox.core.storage.space import SpaceStore
from stratbox.sdk.space.universe import Universe

DB = "universe/economy/database/economy.sqlite3"
HEADERS = ("subject_namespace,subject,period_kind,period,perimeter,metric,unit,"
           "measure_kind,scale,value_status,value,raw_token,evidence_ref\n")


def records(store, *, value="1.50", subject="007", period="2026-11-10", source="census"):
    text = HEADERS + f"region,{subject},as_of,{period},all,total,count,stock,1,reported,{value},{value},line1\n"
    ref, = store.publish("records", f"world/surveys/test/{source}/2026/{period}/main",
                         {"counters/part-0001.csv": text.encode()},
                         metadata={"target": source}, basis="observation-v1")
    return ref


def approved(universe, sources=("census", "monitor")):
    subjects = universe.register("dictionaries", "geography", {"entities": {"central": "Central Region"}})
    regions = universe.register("mappings", "regions", {"entities": [
        {"namespace": "region", "subject": "007", "entity": "central", "from": "2026-01-01"}]})
    model = universe.register("models", "economy", {"measures": [
        {"target": key, "metric": "total", "measure": "enterprise-count", "unit": "count",
         "scale": "1", "measure_kind": "stock"} for key in sources]})
    return {"model": model, "dictionaries": (subjects,), "mappings": (regions,)}


def test_one_fact_with_two_sources_immutable_revisions_and_reopen(tmp_path):
    with SpaceStore(tmp_path, create=True) as store:
        u = Universe(tmp_path, store)
        first = records(store)
        second = records(store, value="1.5", source="monitor")
        entries = approved(u)
        exact = u.integrate([first, second], strict=True, **entries)
        assert exact == u.integrate([second, first], **entries)
        assert (exact.rows, exact.facts, exact.conflicts, exact.unmapped) == (2, 1, 0, 0)
        fact, = u.facts(exact.snapshot_id)
        assert (fact["entity"], fact["measure"], fact["value"]) == ("central", "enterprise-count", "1.5")
        evidence = list(u.evidence(exact.snapshot_id, fact["fact_id"]))
        assert {entry["observation"]["raw_token"] for entry in evidence} == {"1.50", "1.5"}
        assert {entry["sha256"] for entry in evidence} == {first.sha256, second.sha256}
        assert set(store.load_snapshot(exact.input_snapshot_id)) == {first, second}
        assert (tmp_path / DB).is_file()
        assert json.loads((tmp_path / exact.manifest_path).read_text())["basis"]["model"] == entries["model"]

        later = records(store, value="2")
        update = u.integrate([later], strict=True, **entries)
        assert update.snapshot_id != exact.snapshot_id
        assert next(u.facts(update.snapshot_id))["value"] == "2"

    with SpaceStore(tmp_path) as store:
        other = Universe(tmp_path, store)
        assert other.snapshot(exact.snapshot_id) == exact
        assert list(other.facts(exact.snapshot_id)) == [fact]
        assert approved(other) == entries


def test_unmapped_and_conflicting_rows_are_separate_from_facts(tmp_path):
    with SpaceStore(tmp_path, create=True) as store:
        u = Universe(tmp_path, store)
        first = records(store, value="0")
        other = records(store, value="20", source="monitor")
        old = records(store, period="2025-11-10")
        entries = approved(u)
        plain = u.integrate([first])
        assert (plain.rows, plain.unmapped, plain.facts) == (1, 1, 0)
        assert next(u.observations(plain.snapshot_id))["restriction"] == "measure_unmapped"
        with pytest.raises(ValueError, match="unresolved"):
            u.integrate([first, other], strict=True, **entries)
        with sqlite3.connect(tmp_path / DB) as db:
            assert db.execute("SELECT COUNT(*) FROM source_observation").fetchone()[0] == 1
        check = u.integrate([first, other, old], **entries)
        assert (check.facts, check.conflicts, check.unmapped) == (0, 1, 1)
        assert {row["value"] for row in u.conflicts(check.snapshot_id)} == {"0", "20"}
        assert not list(u.facts(check.snapshot_id))
        assert {row["restriction"] for row in u.observations(check.snapshot_id)} == {"", "entity_unmapped"}


def test_schema_checks_and_rollback_on_malformed_records(tmp_path):
    with SpaceStore(tmp_path, create=True) as store:
        u = Universe(tmp_path, store)
        item = records(store)
        bad, = store.publish("records", item.prefix,
                             {"bad.csv": b"name,name\n1,2\n"}, basis="bad",
                             metadata={"target": "other"})
        with pytest.raises(ValueError, match="header_invalid"):
            u.integrate([item, bad])
        with pytest.raises(ValueError, match="duplicate_input"):
            u.integrate([item, item])
        with pytest.raises(ValueError, match="records_required"):
            u.integrate([replace(item, role="readables")])
        with pytest.raises(ValueError, match="input_size_limit"):
            u.integrate([item], max_file_bytes=1)
        with pytest.raises(ValueError, match="row_limit"):
            u.integrate([item, records(store, period="2026-12-01")], max_rows=1)
        with pytest.raises(ValueError, match="edition_invalid"):
            u.register("models", "../foreign", {"measures": []})
        with pytest.raises(ValueError, match="edition_invalid"):
            u.edition("../foreign/" + "a" * 64)
        entries = approved(u)
        with pytest.raises(ValueError, match="mapping_overlap"):
            u.integrate([item], model=entries["model"], mappings=entries["mappings"] * 2)
        assert u.integrate([item], strict=True, **entries).facts == 1


def test_registry_and_snapshot_tampering_is_not_silently_adopted(tmp_path):
    with SpaceStore(tmp_path, create=True) as store:
        u = Universe(tmp_path, store)
        item = records(store)
        entries = approved(u)
        snap = u.integrate([item], **entries)
        edition, = (tmp_path / "_registry/models").rglob("edition.json")
        edition.write_text("{}")
        with pytest.raises(ValueError, match="edition_changed"):
            u.integrate([item], **entries)
        assert u.snapshot(snap.snapshot_id) == snap
        with sqlite3.connect(tmp_path / DB) as db:
            db.execute("UPDATE fact_version SET value='3'")
        with pytest.raises(ValueError, match="snapshot_changed"):
            list(u.facts(snap.snapshot_id))


def test_unavailable_manifest_recovers_only_through_same_integration(tmp_path):
    with SpaceStore(tmp_path, create=True) as store:
        u = Universe(tmp_path, store)
        item = records(store)
        snap = u.integrate([item])
        manifest = tmp_path / snap.manifest_path
        manifest.unlink()
        with pytest.raises(FileNotFoundError):
            u.snapshot(snap.snapshot_id)
        assert u.integrate([item]) == snap
        assert u.snapshot(snap.snapshot_id) == snap


def test_wide_offices_admission_uses_receipt_without_html(tmp_path):
    with SpaceStore(tmp_path, create=True) as store:
        source = Path(__file__).parents[2] / "fixtures/universal_core/offices-basic.csv"
        raw = source.read_bytes()
        info = {"target": "cbr.service_network.bank_offices", "captured_on": "2026-11-11",
                "official_as_of": "2026-11-01", "observed_at": "2026-11-11T00:00:00+00:00",
                "schema": "cbr.bank-offices.wide.v1", "table_sha256": sha256(raw).hexdigest(),
                "source_sha256": sha256(raw).hexdigest(), "row_count": 2}
        item, = store.publish("records", "russia/authorities/cbr/network/2026/c20261111t000000z/offices",
                             {"offices/part-0001.csv": raw}, metadata=info, basis="wide-1")
        u = Universe(tmp_path, store)
        snap = u.integrate([item])
        assert (snap.rows, snap.unmapped) == (8, 8)
        observed = [entry["observation"] for entry in u.observations(snap.snapshot_id)]
        assert {record["period"] for record in observed} == {"2026-11-01"}
        assert {row["value_status"] for row in observed} == {"reported", "blank", "dash"}
        assert any(row["subject"] == "0007" and row["value"] == 0 for row in observed)


def test_packaged_reference_editions_are_offline_immutable_and_separate_from_crosswalks(tmp_path):
    with SpaceStore(tmp_path, create=True) as store:
        u = Universe(tmp_path, store)
        editions = u.install_references()
        assert set(editions) == {"geography", "banks", "okved2"}
        assert u.install_references() == editions
        pack = u.edition(editions["banks"])["reference_pack"]
        assert {item["role"] for item in pack["assets"]} >= {"official_xlsx", "aliases"}
        snapshot = u.integrate(records(store), dictionaries=editions.values())
        assert (snapshot.unmapped, snapshot.facts) == (1, 0)
        registry = tmp_path / "_registry/dictionaries/banks"
        official, = registry.rglob("*.xlsx")
        official.write_bytes(b"edited")
        with pytest.raises(ValueError, match="reference_changed"):
            u.edition(editions["banks"])
        with pytest.raises(ValueError, match="reference_changed"):
            u.integrate(records(store), dictionaries=editions.values())


def test_foreign_db_rejection_link_guard_and_closed_owner(tmp_path):
    with SpaceStore(tmp_path, create=True) as store:
        u = Universe(tmp_path, store)
        ref = records(store)
        directory = tmp_path / "universe/economy/database"
        directory.mkdir(parents=True)
        with sqlite3.connect(tmp_path / DB) as db:
            db.execute("CREATE TABLE payload (name TEXT)")
        before = (tmp_path / DB).read_bytes()
        with pytest.raises(ValueError):
            u.integrate(ref)
        assert before == (tmp_path / DB).read_bytes()
        (tmp_path / DB).unlink()
        try:
            (tmp_path / DB).symlink_to(tmp_path / "unrelated")
        except OSError:
            pass
        else:
            with pytest.raises((PermissionError, ValueError)):
                u.integrate(ref)
            assert not (tmp_path / "unrelated").exists()
    with pytest.raises(ValueError, match="closed"):
        u.register("models", "economy", {"measures": []})


def test_data_space_integrates_reopened_offline_inputs(tmp_path):
    from stratbox.sdk import DataSpace

    with DataSpace.open(tmp_path, mode="offline") as space:
        dataset = (HEADERS + "region,007,as_of,2026-11-10,all,total,count,stock,1,reported,7,007,A1\n")
        refs = space.capture("fns.sme", "2026-11-10", role="records",
                             members={"counters/part-0001.csv": dataset.encode()})
        editions = space.universe.install_references()
        result = space.run("universe.integrate", refs=refs, dictionaries=tuple(editions.values()))
        selected, = result.primary()
        assert selected["rows"] == 1
        assert selected["unmapped"] == 1
        assert result.outcome == selected["coverage"] == "partial"
        assert result.coverage() == "partial"
        assert result.files() == ()
    with DataSpace.open(tmp_path, create=False, mode="offline") as reopened:
        saved, = reopened.open_result("universe.integrate", result.run_id).primary()
        assert saved == selected
        observation, = reopened.universe.observations(saved["snapshot_id"])
        assert observation["observation"]["subject"] == "007"
        assert observation["observation"]["raw_token"] == "007"


def test_strict_inputs_require_complete_declared_coverage_and_valid_crosswalks(tmp_path):
    with SpaceStore(tmp_path, create=True) as store:
        u = Universe(tmp_path, store)
        original = records(store)
        partial, = store.publish("records", original.prefix, {original.member: store.read(original)},
                                 basis="incomplete-v1", metadata={"target": "census", "coverage": "partial"})
        with pytest.raises(ValueError, match="partial_inputs"):
            u.integrate(partial, strict=True, **approved(u))
        result = u.integrate(partial, **approved(u))
        manifest = json.loads((tmp_path / result.manifest_path).read_text())
        assert manifest["basis"]["incomplete_inputs"] == [partial.relative_path]
        bad = u.register("mappings", "misspelled", {"entries": []})
        with pytest.raises(ValueError, match="invalid_review"):
            u.integrate(original, mappings=[bad])


def test_universe_distinguishes_revisions_sharing_a_public_record_path(tmp_path):
    from stratbox.sdk import DataSpace

    target = "fns.sme"
    issue = "2026-11-10"

    def capture(value):
        line = f"region,007,as_of,{issue},all,total,count,stock,1,reported,{value},{value},A1\n"
        ref, = space.capture(target, issue, role="records",
                             members={"counters/part-0001.csv": (HEADERS + line).encode()})
        return ref

    with DataSpace.open(tmp_path, mode="offline") as space:
        model = approved(space.universe, (target,))
        first = capture("7")
        frozen = space.universe.integrate(first, **model)
        latest = capture("8")
        assert first.key != latest.key and first.relative_path == latest.relative_path
        assert space.universe.integrate(first, **model) == frozen
        current = space.universe.integrate(latest, **model)
        assert current.snapshot_id != frozen.snapshot_id
        both = space.universe.integrate((first, latest), **model)
        assert (both.rows, both.conflicts, both.facts) == (2, 1, 0)
        assert space.universe.integrate((latest, first), **model) == both
        with pytest.raises(ValueError, match="duplicate_input"):
            space.universe.integrate((latest, latest), **model)

    with DataSpace.open(tmp_path, create=False, mode="offline") as space:
        for snap, ref, expected in ((frozen, first, "7"), (current, latest, "8")):
            assert space.store.load_snapshot(snap.input_snapshot_id) == (ref,)
            fact, = space.universe.facts(snap.snapshot_id)
            assert fact["value"] == expected
            entry, = space.universe.evidence(snap.snapshot_id, fact["fact_id"])
            assert (entry["key"], entry["path"], entry["sha256"]) == (ref.key, ref.relative_path, ref.sha256)
            assert space.store.member(entry["key"]) == ref
        rows = list(space.universe.observations(both.snapshot_id))
        assert {row["path"] for row in rows} == {latest.relative_path}
        assert {row["key"]: row["observation"]["value"] for row in rows} == {first.key: "7", latest.key: "8"}
        assert (tmp_path / first.relative_path).read_bytes() == space.read(latest)


def test_mart_uses_pinned_escrow_csv_when_a_later_revision_has_the_same_name(tmp_path):
    from stratbox.actions.products.regional_mart.contracts import PREPARED_SCHEMA
    from stratbox.sdk import DataSpace
    from stratbox.sdk.analytical.regional.pilot_inputs import prepare_mart

    def capture(value):
        text = ("geo_id,metric_id,unit,perimeter_id,value,status,source_coordinate\n"
                f"iso3166-1-alpha2:RU,escrow_balance,rub_million,source-declared,{value},observed,A1\n")
        ref, = space.capture("cbr.project_finance.escrow", "2022-07-01", role="records",
                             members={"regional/part-0001.csv": text.encode()},
                             metadata={"schema_id": PREPARED_SCHEMA})
        return ref

    root = tmp_path / "space"
    with DataSpace.open(root, mode="offline") as space:
        first = capture("1")
        pin = space.store.snapshot([first], metadata={})
        latest = capture("2")
        assert first.relative_path == latest.relative_path and first.key != latest.key

    with DataSpace.open(root, create=False, mode="offline") as space:
        for selected, ref in ((pin, first), (None, latest)):
            options = {"snapshot_id": selected}
            assert prepare_mart(space, tmp_path / ref.revision, options) == (ref,)
            pinned = options["data_root"] / "catalog/snapshots" / (options["snapshot_id"] + ".json")
            asset, = json.loads(pinned.read_bytes())["assets"]
            assert asset["source"] == ref.relative_path
            assert asset["sha256"] == ref.sha256
            assert (options["data_root"] / asset["relative_path"]).read_bytes() == space.read(ref)
            assert space.store.load_snapshot(options["snapshot_id"]) == (ref,)
        assert (root / latest.relative_path).read_bytes() == space.read(latest)
