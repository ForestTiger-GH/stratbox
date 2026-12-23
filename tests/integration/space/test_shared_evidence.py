"""Cross-space release acceptance with real source readers and independent stores."""
from copy import deepcopy
from decimal import Decimal
from hashlib import sha256

import pytest

from stratbox.sdk import DataSpace
from stratbox.sdk.space.acquisition.dbf import verified_technical
from stratbox.sdk.space.acquisition.records import record_eligible, records_dataset
from stratbox.sdk.space.acquisition.writer import write_records
from stratbox.sdk.space.results.shared_index import describe, preview, restore, seal
from stratbox.sdk.space.results.shared_metadata import LEGACY_FIELDS, project
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.datasets.models import SourceDataset
from tests.integration.test_shared_location import Files

REFRESH = "scenario.series.refresh"


def _release(tmp_path, space, refs):
    preview(space, refs)
    root = tmp_path / "shared"
    root.mkdir()
    directory = Files(root)
    doc = describe(space, refs, {r.relative_path: r.relative_path for r in refs})
    for ref in refs:
        directory.ensure_parent(ref.relative_path)
        directory.write_new(ref.relative_path, iter((space.read(ref),)))
    seal(directory, doc)
    return directory, doc


def _rejected(directory, doc):
    before = list(directory.writes)
    with pytest.raises(ValueError):
        seal(directory, doc)
    assert directory.writes == before


def test_requalify_legacy_cache_once_and_recheck_method(tmp_path):
    target, issue = "fns.sme", "2026-11-10"
    rows = ({"subject": "007", "value": Decimal("1.50"), "raw_token": "01.50",
             "dimensions": (("section", "a"),), "period": ("2026-11-01", "2026-11-10")},)
    dataset = SourceDataset(target, rows, issue_id=issue, assessment=Assessment("complete"))
    with DataSpace.open(tmp_path / "writer", mode="offline") as space:
        ref, = write_records(space, space.capture, space.routes.resolve(target), issue, dataset,
                             source_sha256=sha256(b"known").hexdigest())
        body = space.read(ref)
        directory, doc = _release(tmp_path, space, (ref,))
    group, = doc["groups"]
    meta = group["metadata"]
    assert doc["schema"] == 2 and meta["dataset_shell"]
    private = dict(meta, headers={"secret": "excluded"}, run_id="excluded",
                   dataset_shell=meta["dataset_shell"].replace("fns.sme", "/private/fns.sme"))
    assert not {"headers", "run_id", "dataset_shell"} & project("records", private).keys()
    for change in ({"table_sha256": "0" * 64}, {"row_count": 8}, {"types": {}},
                   {"dataset_shell": private["dataset_shell"]}, {"headers": {}}, {"slot": "other"}):
        bad = deepcopy(doc)
        bad["groups"][0]["metadata"].update(change)
        _rejected(directory, bad)
    with DataSpace.open(tmp_path / "reader", mode="offline") as reader:
        legacy = {key: value for key, value in meta.items() if key in LEGACY_FIELDS}
        old, = reader.store.publish("records", ref.prefix, {ref.member: body},
                                    metadata=legacy, basis=ref.basis)
        assert not record_eligible(reader, old, target)
        assert restore(reader, directory) == 1
        new = reader.inventory(target, role="records")[-1]
        assert old.key != new.key and old.sha256 == new.sha256
        assert record_eligible(reader, new, target)
        assert not record_eligible(reader, new, target, {"other": 1})
        assert records_dataset(reader, new).identity == dataset.identity
        assert reader.store.member(old.key) == old
    with DataSpace.open(tmp_path / "reader", mode="offline") as reader:
        assert restore(reader, directory) == 0
        assert len(reader.inventory(target, role="records")) == 2


def test_office_clock_survives_without_original_html(tmp_path):
    from tests.unit.cbr_offices.helpers import BANK, HTML

    with DataSpace.open(tmp_path / "writer", mode="offline") as space:
        (space.incoming(BANK) / "c20261012t231112z.html").write_bytes(HTML.read_bytes())
        result = space.run(REFRESH, target=BANK, official_as_of="2026-10-01")
        directory, doc = _release(tmp_path, space, result.records_refs)
    bad = deepcopy(doc)
    bad["groups"][0]["metadata"]["captured_on"] = "2026-10-12"
    _rejected(directory, bad)
    with DataSpace.open(tmp_path / "reader", mode="offline") as reader:
        assert restore(reader, directory) == 1
        replay = reader.run(REFRESH, target=BANK, issue="2026-10-13T02:11:12+03:00")
        assert len(replay.dataset.rows) == 8
        assert replay.records_refs[0].metadata["official_as_of"] == "2026-10-01"
        assert not reader.inventory(BANK)


def test_dbf_pair_precedes_child_and_rebinds_to_local_build(tmp_path):
    from tests.integration.standard_routes.test_selected_cbr_forms import form_archive

    target, issue = "cbr.reporting_forms.f101", "2026-04-01"
    with DataSpace.open(tmp_path / "writer", mode="offline") as space:
        (space.incoming(target) / "101-20260401.zip").write_bytes(form_archive())
        first = space.run(REFRESH, target=target, issue=issue)
        with pytest.raises(ValueError, match="incomplete_edition"):
            preview(space, first.technical_refs[:1])
        directory, doc = _release(tmp_path, space, (*first.records_refs, *first.technical_refs))
    bad = deepcopy(doc)
    bad["groups"][1]["metadata"]["dbf_inventory"] = "0" * 64
    _rejected(directory, bad)
    with DataSpace.open(tmp_path / "reader", mode="offline") as reader:
        # Force different local revision numbers for the same publication.
        reader.capture(target, issue, b"earlier", filename="101-20260401.zip")
        assert restore(reader, directory) == 3
        pair = verified_technical(reader, "101", issue)
        record, = reader.inventory(target, role="records")
        assert len(pair) == 2 and record.parent_path == pair[0].key
        assert record.parent_path != first.records_refs[0].parent_path
        assert restore(reader, directory) == 0


def test_population_group_requires_exact_ancestor_and_validated_members(tmp_path):
    from tests.integration.space.test_population_records import BULLETIN, january

    name = "BUL_MO_2024.xlsx"
    folder = tmp_path / "input"
    folder.mkdir()
    (folder / name).write_bytes(january(2024))
    with DataSpace.open(tmp_path / "writer", mode="offline") as space:
        space.import_originals(space.plan_import(BULLETIN, folder, paths=[name]))
        result = space.run(REFRESH, target=BULLETIN, issue="2024")
        refs = result.records_refs
        selection = describe(space, refs, {r.relative_path: r.relative_path for r in refs})
        selected, = selection["groups"]
        assert selected["role"] == "records" and not selected["parent"]["included"]
        original, = space.inventory(BULLETIN)
        directory, doc = _release(tmp_path, space, (*refs, original))
    bad = deepcopy(doc)
    bad["groups"][0]["parent"]["pin"] = "0" * 64
    _rejected(directory, bad)
    with DataSpace.open(tmp_path / "reader", mode="offline") as reader:
        assert restore(reader, directory) == 5
        choice, = reader.select_population(issues=("2024",))
        assert not choice.restriction
        assert len(choice.records_refs) == 4
        assert {r.member.partition("/")[0] for r in choice.records_refs} == {
            "regions", "municipalities", "averages", "localities"}
        assert {r.member: r.sha256 for r in choice.records_refs} == {r.member: r.sha256 for r in refs}
        assert all(r.metadata["source_kind"] == "publication" for r in choice.records_refs)
        assert all(r.parent_path == choice.original.key for r in choice.records_refs)
        assert restore(reader, directory) == 0


def test_legacy_releases_never_grant_a_derived_reader_contract(tmp_path):
    with DataSpace.open(tmp_path / "writer", mode="offline") as space:
        raw, = space.store.publish("originals", "example/one", {"source.csv": b"raw"},
                                   metadata={}, basis="carrier")
        rows, = space.store.publish("records", "example/one", {"data.csv": b"rows"},
                                    metadata={}, basis="derived")
        refs = (raw, rows)
        doc = describe(space, refs, {r.relative_path: r.relative_path for r in refs})
        doc["schema"] = 1
        for group in doc["groups"]:
            del group["parent"]
        root = tmp_path / "shared"
        root.mkdir()
        directory = Files(root)
        for ref in refs:
            directory.ensure_parent(ref.relative_path)
            directory.write_new(ref.relative_path, iter((space.read(ref),)))
        seal(directory, doc)
    with DataSpace.open(tmp_path / "reader", mode="offline") as reader:
        assert restore(reader, directory) == 1
        restored, = reader.store.list("originals")
        assert reader.read(restored) == b"raw"
        assert not reader.store.list("records")


def test_fund_statement_never_gains_complete_coverage_in_transit(tmp_path):
    target, issue = "minfin.nwf.volume", "2026-03-20"
    warning = "minfin.document.anchored_grid_only"
    source = SourceDataset(target, ({"subject": "RU", "value": Decimal("12.5")},),
                           issue_id=issue, assessment=Assessment("partial", (warning,)))
    with DataSpace.open(tmp_path / "writer", mode="offline") as space:
        ref, = write_records(space, space.capture, space.routes.resolve(target), issue, source,
                             source_sha256=sha256(b"statement").hexdigest())
        directory, doc = _release(tmp_path, space, (ref,))
    for change in ({"findings": []}, {"coverage": "complete"},
                   {"findings": ["minfin.document.reviewed_fields_only"]}):
        bad = deepcopy(doc)
        bad["groups"][0]["metadata"].update(change)
        _rejected(directory, bad)
    with DataSpace.open(tmp_path / "reader", mode="offline") as reader:
        assert restore(reader, directory) == 1
        restored, = reader.inventory(target, role="records")
        assert not record_eligible(reader, restored, target)
        assert record_eligible(reader, restored, target, anchored=True)
        assert records_dataset(reader, restored).assessment == source.assessment
