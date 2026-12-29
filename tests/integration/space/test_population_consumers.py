"""Receipt chronology, physical evidence and independent downstream consumers."""
from datetime import date

import pytest

from stratbox.domains.russia.rosstat.common.population.editions import BULLETIN, OPERATIONAL
from stratbox.domains.russia.rosstat.common.population.selection import choose
from stratbox.sdk import DataSpace
from stratbox.sdk.analytical.regional.inputs import sources
from stratbox.sdk.analytical.regional.population import ensure_records
from tests.integration.space.test_population_records import REFRESH, january


def test_preference_and_knowledge_cutoff():
    releases = [(OPERATIONAL, "op", "2024-03-10T00:00:00Z", "2024-03-09"),
                (BULLETIN, "b", "2024-09-10T00:00:00Z", None)]
    assert choose("2024", releases, known_at=date(2024, 5, 1)).digest == "op"
    assert choose("2024", releases[::-1]).digest == "b"
    assert choose("2024", releases, published_by=date(2025, 1, 1)).restriction == "availability_unknown"
    releases.append((BULLETIN, "b2", "2024-10-10T00:00:00Z", None))
    assert choose("2024", releases).restriction == "revision_conflict"
    assert choose("2024", releases, preferred="b").digest == "b"


def test_pair_selection_replay_and_strict_universe(tmp_path):
    with DataSpace.open(tmp_path, mode="offline") as space:
        space.capture(OPERATIONAL, "2024", january(2024, bulletin=False), filename="Chisl_MO_01-01-2024.xlsx")
        first = space.run(REFRESH, target=OPERATIONAL, issue="2024")
        pinned = space.pin_population()
        space.capture(BULLETIN, "2024", january(2024), filename="BUL_MO_2024.xlsx")
        pending, = space.select_population()
        assert pending.restriction == "records_required" and pending.target == BULLETIN
        second = space.run(REFRESH, target=BULLETIN, issue="2024")
        current, = space.select_population()
        previous, = space.select_population(pinned=pinned)
        assert current.regions_ref == second.table("regions")
        assert previous.regions_ref == first.table("regions")
        assert previous.municipalities_ref == first.table("municipalities")
        assert current.municipalities_ref == second.table("municipalities")
        u = space.universe
        qualified = u.population_model()
        only_regions = u.integrate(current.regions_ref, strict=True, **qualified)
        assert only_regions.rows == only_regions.facts == 87 * 3
        complete = u.integrate(current.records_refs, **qualified)
        assert complete.rows == 87 * 6 + 3 * 3 and complete.facts == 87 * 6
        assert complete.unmapped == 3 * 3 and complete.conflicts == 0
        facts = list(u.facts(complete.snapshot_id))
        assert len(list(u.evidence(complete.snapshot_id, facts[0]["fact_id"]))) == 1
        with pytest.raises(ValueError, match="universe.unresolved_inputs"):
            u.integrate(current.records_refs, strict=True, **qualified)


def test_regional_snapshot_never_opens_municipalities_on_warm_read(tmp_path, monkeypatch):
    folder = tmp_path / "source"
    folder.mkdir()
    (folder / "Chisl_MO_01-01-2025.xlsx").write_bytes(january())
    (folder / "BUL_MO_2024.xlsx").write_bytes(january(2024))
    (folder / "README.md").write_text("Notes")
    with DataSpace.open(tmp_path / "profile", mode="offline") as space:
        selection = space.plan_population_import(folder)
        assert selection["ignored"] == ("README.md",) and not selection["unrecognized"]
        for plan in selection["plans"]:
            space.import_originals(plan)
        cutoff = date(2025, 1, 1)
        notices = []
        ensure_records(space, cutoff, notices, lambda: None)
        assert not notices
        for method in ("read", "path", "probe", "verify"):
            original = getattr(type(space.store), method)

            def guarded(store, ref, *args, _original=original, **kwargs):
                assert ref.member == "regions/part-0001.csv"
                return _original(store, ref, *args, **kwargs)
            monkeypatch.setattr(type(space.store), method, guarded)
        ensure_records(space, cutoff, notices, lambda: None)
        refs, bound = sources(space, (BULLETIN,), cutoff, None)
        assert len(refs) == 2 and {s.issue for s in bound} == {"2024", "2025"}
        assert all(s.target == BULLETIN and s.data() for s in bound)


def test_estimate_cannot_replace_an_unqualified_bulletin(tmp_path):
    with DataSpace.open(tmp_path, mode="offline") as space:
        space.capture(OPERATIONAL, "2025", january(), filename="Chisl_MO_01-01-2025.xlsx")
        cutoff = date(2026, 1, 1)
        notices = []
        ensure_records(space, cutoff, notices, lambda: None, bulletin_years={"2025"})
        assert notices and not space.inventory(OPERATIONAL, role="records")
        space.run(REFRESH, target=OPERATIONAL, issue="2025")
        assert sources(space, (BULLETIN,), cutoff, None, bulletin_years={"2025"}) == ((), [])
        assert len(sources(space, (BULLETIN,), cutoff, None)[0]) == 1


def test_repeated_operational_subject_is_evidence_in_one_projection(tmp_path):
    with DataSpace.open(tmp_path, mode="offline") as space:
        space.capture(OPERATIONAL, "2025", january(), filename="Chisl_MO_01-01-2025.xlsx")
        pair = space.run(REFRESH, target=OPERATIONAL, issue="2025")
        u = space.universe
        snap = u.integrate(pair.records_refs, **u.population_model())
        assert snap.facts == 87 * 3 and snap.rows == (87 + 3) * 3
        evidence = list(u.observations(snap.snapshot_id))
        assert all(row["restriction"] != "subject_owned_by_regions" for row in evidence)
        proof = list(u.evidence(snap.snapshot_id, next(u.facts(snap.snapshot_id))["fact_id"]))
        assert len(proof) == 1 and proof[0]["key"] == pair.table("regions").key
        assert proof[0]["observation"]["period"] == "2025-01-01"
