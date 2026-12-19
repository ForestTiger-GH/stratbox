"""Record projections keep the issue visible and the exact build reproducible."""

from zipfile import ZipFile

import pytest

from stratbox.sdk import DataSpace


ESCROW = "cbr.project_finance.escrow"
DAY = "2022-07-01"
COLLECTION = "records/russia/authorities/cbr/project-finance"
YEAR = COLLECTION + "/2022"
NAME = YEAR + "/" + DAY + ".csv"


def record(space, body, *, issue=DAY, target=ESCROW, **options):
    ref, = space.capture(target, issue, body, role="records", filename="output.csv", **options)
    return ref


def test_record_paths_use_only_year_directories_and_calendar_precision(tmp_path):
    with DataSpace.open(tmp_path) as space:
        for day in ("2022-06-01", DAY, "2023-02-01"):
            ref = record(space, day.encode(), issue=day)
            assert ref.relative_path == f"{COLLECTION}/{day[:4]}/{day}.csv"
            assert ref.member == "observations/part-0001.csv"
        folder = tmp_path / COLLECTION
        assert {file.relative_to(folder).as_posix() for file in folder.rglob("*")} == {
            "2022", "2022/2022-06-01.csv", "2022/2022-07-01.csv", "2023", "2023/2023-02-01.csv"}
        assert not (tmp_path / "readables").exists() and not (tmp_path / "originals").exists()
        assert {ref.metadata["issue"] for ref in space.folder(YEAR).members} == {"2022-06-01", DAY}
        with space.export_zip(YEAR, recursive=False) as archive, ZipFile(archive.path) as files:
            assert files.namelist() == ["2022-06-01.csv", "2022-07-01.csv"]


@pytest.mark.parametrize("target,issue,leaf", [
    ("cbr.reporting_forms.f101", DAY, "reporting-forms/2022/form-0409101-2022-07-01.csv"),
    ("cbr.reporting_forms.f102", DAY, "reporting-forms/2022/form-0409102-2022-07-01.csv"),
    ("cbr.corporate_lending.debt_0105a", DAY, "corporate-lending/2022/debt-0105a-2022-07-01.csv"),
    ("cbr.funding.dep_corp", "", "funding/dep-corp.csv"),
    ("fns.sme", DAY, "sme/2022/2022-07-01.csv"),
    ("rosstat.short_term_indicators", "2022-07", "short-term-indicators/2022/main-workbook-2022-07.csv"),
    ("rosstat.population_municipalities", "2022", "population-municipalities/2022/population-workbook-2022.csv"),
    ("cbr.service_network.bank_offices", "2022-07-01T01:02:03.456789+03:00",
     "service-network/2022/bank-offices-2022-06-30T220203-456789Z.csv"),
])
def test_shared_publications_never_depend_on_the_order_of_downloads(tmp_path, target, issue, leaf):
    with DataSpace.open(tmp_path, original_naming="prefix-year") as space:
        ref = record(space, b"one", issue=issue, target=target)
        assert ref.relative_path == f"records/russia/authorities/{target.split('.')[0]}/{leaf}"
        assert space.store.path(ref).read_bytes() == b"one"
        assert not (tmp_path / ref.key).exists()


def test_multiple_tables_and_parts_keep_distinct_logical_and_public_names(tmp_path):
    members = {"observations/part-0001.csv": b"data", "observations/part-0002.csv": b"more",
               "coverage/part-0001.csv": b"evidence"}
    with DataSpace.open(tmp_path) as space:
        refs = space.capture(ESCROW, DAY, role="records", members=members)
        assert {ref.member: space.read(ref) for ref in refs} == members
        assert {file.name for file in (tmp_path / YEAR).iterdir()} == {
            DAY + "-observations.csv", DAY + "-observations-part-0002.csv", DAY + "-coverage.csv"}
        assert space.read(ESCROW, role="records", member="coverage/part-0001.csv") == b"evidence"


def test_rebuilds_and_redeliveries_use_the_same_current_file_as_the_catalog(tmp_path):
    def source(body):
        return space.capture(ESCROW, DAY, body, filename="01072022.xlsx")[0]

    with DataSpace.open(tmp_path) as space:
        a = source(b"a")
        one = record(space, b"build 1", parent=a, basis="first")
        two = record(space, b"build 2", parent=a, basis="second")
        assert one.revision == two.revision and one.build != two.build
        assert space.read(one) == b"build 1" and (tmp_path / NAME).read_bytes() == b"build 2"
        with space.export_zip((one, two)) as archive, ZipFile(archive.path) as z:
            assert {z.read(path) for path in z.namelist()} == {b"build 1", b"build 2"}
        b = source(b"b")
        corrected = record(space, b"correction", parent=b)
        snapshot = space.store.snapshot([one, two, corrected], metadata={})
        frozen = space.folder(YEAR)
        assert frozen.members == (corrected,)
        rebuilt = record(space, b"build 3", parent=a, basis="third")
        assert space.resolve(ESCROW, "records") == space.store.member(NAME) == corrected
        assert (tmp_path / NAME).read_bytes() == b"correction"
        assert source(b"a") == a
        assert space.resolve(ESCROW, "records") == space.store.member(NAME) == rebuilt
        assert (tmp_path / NAME).read_bytes() == b"build 3"
    with DataSpace.open(tmp_path, mode="offline") as space:
        assert space.store.load_snapshot(snapshot) == (one, two, corrected)
        assert space.folder(YEAR).members == (rebuilt,)
        with space.export_zip(frozen) as archive, ZipFile(archive.path) as z:
            assert z.read(DAY + ".csv") == b"correction"
        assert list((tmp_path / YEAR).iterdir()) == [tmp_path / NAME]


def test_direct_records_retry_adopts_exact_bytes_and_blocks_manual_conflicts(tmp_path):
    with DataSpace.open(tmp_path) as space:
        first = record(space, b"a")
        second = record(space, b"b")
        assert record(space, b"a") == first
        assert space.store.member(NAME) == first
        assert space.read(second) == b"b"
        path = tmp_path / NAME
        path.write_bytes(b"manual")
        with pytest.raises(FileExistsError):
            record(space, b"third")
        assert path.read_bytes() == b"manual"
        assert space.inventory(ESCROW, role="records") == (first, second)


def test_interrupted_record_update_recovers_without_rewriting_pins(tmp_path, monkeypatch):
    def interrupt():
        raise OSError("interrupted")

    with DataSpace.open(tmp_path) as space:
        old = record(space, b"earlier")
        monkeypatch.setattr(space.store, "_sync_views", interrupt)
        with pytest.raises(OSError, match="interrupted"):
            record(space, b"later")
        assert space.folder(YEAR).members == (old,)
    with DataSpace.open(tmp_path) as space:
        assert (tmp_path / NAME).read_bytes() == b"later"
        assert space.read(old) == b"earlier"
        assert space.read(ESCROW, role="records") == b"later"
        assert space.folder(YEAR).members == (space.store.member(NAME),)


def test_escrow_publisher_filename_can_be_copied_to_a_clean_offline_space(tmp_path):
    from tests.integration.notebook_tasks.test_escrow import _ten_measure_publication

    with DataSpace.open(tmp_path, mode="offline", original_naming="prefix-day") as space:
        upload = space.incoming(ESCROW) / "escrow_01072022.xlsx"
        upload.write_bytes(_ten_measure_publication())
        result = space.run("escrow_history", issues=(DAY,))
        assert result.outcome == "succeeded", result.manifest.get("failure")
        assert result.files(role="records") == (tmp_path / NAME,)
        assert result.files(role="originals") == (upload.with_name("escrow-2022-07-01.xlsx"),)
        assert result.table("observations").metadata["source_name"] == upload.name
