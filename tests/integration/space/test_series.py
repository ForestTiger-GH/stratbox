"""Real managed source operations with bounded fixtures and no live network calls."""

from hashlib import sha256
import json

import pytest

from stratbox.domains.russia.cbr.common.publications import FORMS_INDEX, OFFICES_PAGE
from stratbox.sdk import DataSpace
from tests.domains_target.fns.fixtures import encoded, fixture
from tests.integration.notebook_tasks.http_fixture import ResourceHTTP
from tests.integration.notebook_tasks.test_dbf_exports import archive_bytes
from tests.integration.standard_routes.test_selective_form_exports_example import dbf_bytes
from tests.unit.cbr_offices.helpers import BANK, HTML


REFRESH = "scenario.series.refresh"
FORM = "cbr.reporting_forms.f101"
DAY = "2026-04-01"
SME = "fns.sme"
OFFICE_TIME = "2026-10-12T23:11:12+00:00"


def test_manual_sme_records_before_product_and_repeat_offline(tmp_path):
    payload = encoded(fixture(count=2))
    with DataSpace.open(tmp_path, mode="offline") as space:
        source = space.incoming(SME) / "manual.json"
        source.write_bytes(payload)
        first = space.run(REFRESH, target=SME, product=True)
        assert space.read(first.original_ref) == payload
        rows = first.table("counters")
        assert rows.prefix == first.original_ref.prefix == "russia/authorities/fns/sme/2026/2026-11-10/statistics"
        assert rows.metadata["source_sha256"] == sha256(payload).hexdigest()
        assert rows.metadata["row_count"] == 21
        assert first.product_refs[0].relative_path.startswith("wiki/")
        assert first.files()[0].suffix == ".csv"
        source.unlink()
    with DataSpace.open(tmp_path, mode="offline") as space:
        second = space.run(REFRESH, target=SME, issue="2026-11-10", product=True)
        assert second.selection == first.selection
        with pytest.raises(ValueError, match="issue_conflict"):
            space.acquire(SME, issue="2020-01-10", material=payload)
        assert len(space.inventory(SME)) == 1


def test_manual_office_capture_date_and_no_html_replay(tmp_path):
    expected = HTML.with_suffix(".csv").read_bytes()
    with DataSpace.open(tmp_path, mode="offline") as space:
        source = space.incoming(BANK) / "c20261012t231112z.html"
        source.write_bytes(HTML.read_bytes())
        assert space.preflight(REFRESH, target=BANK).counts == {'admit': 1}
        first = space.run(REFRESH, target=BANK, official_as_of="2026-10-01", product="cbr.offices.table")
        rows = first.table("offices")
        assert first.original_refs == first.technical_refs == ()
        assert rows.metadata["observed_at"] == OFFICE_TIME
        assert rows.metadata["captured_on"] == "2026-10-13"
        assert rows.metadata["official_as_of"] == "2026-10-01"
        assert rows.metadata["source_sha256"] == sha256(source.read_bytes()).hexdigest()
        assert space.read(rows) == expected
        assert first.files()[0].suffix == ".xlsx"
        source.unlink()
    with DataSpace.open(tmp_path, mode="offline") as space:
        second = space.run(REFRESH, target=BANK, issue="2026-10-13T02:11:12+03:00")
        assert first.records_refs == second.records_refs
        assert len(second.dataset.rows) == 8
        assert not space.inventory(BANK)
        with pytest.raises(ValueError, match="contradict"):
            space.run(REFRESH, target=BANK, captured_on="2026-10-10")


def test_office_csv_source_requires_an_observation_and_checks_conflicts(tmp_path):
    data = HTML.with_suffix(".csv").read_bytes()
    with DataSpace.open(tmp_path, mode="offline") as space:
        (space.incoming(BANK) / "offices.csv").write_bytes(data)
        with pytest.raises(ValueError, match="observed_at"):
            space.acquire(BANK)
        rows = space.acquire(BANK, observed_at=OFFICE_TIME).table("offices")
        assert space.read(rows) == data
        assert rows.metadata["source_sha256"] == rows.sha256
        with pytest.raises(ValueError, match="disagree"):
            space.acquire(BANK, issue=OFFICE_TIME, observed_at="2026-10-12T15:22:05Z", material=data)
        (space.incoming(BANK) / "alternative.html").write_bytes(HTML.read_bytes())
        with pytest.raises(ValueError, match="ambiguous"):
            space.acquire(BANK, observed_at=OFFICE_TIME)
        assert len(space.inventory(BANK, role="records")) == 1


def test_cbr_download_to_technical_and_direct_office_records(tmp_path):
    url = "https://www.cbr.ru/vfs/credit/forms/101-20260401.zip"
    data = archive_bytes({"tables/B1.dbf": dbf_bytes(b"0001.20")})
    http = ResourceHTTP({OFFICES_PAGE: (HTML.read_bytes(), "text/html"),
                         FORMS_INDEX: (f'<a href="{url}">101</a>'.encode(), "text/html"),
                         url: (data, "application/zip")})
    with DataSpace.open(tmp_path, providers={"http": http}) as space:
        result = space.run("operation.dbf.export_csv", target=FORM, issue=DAY)
        assert {file.member for file in result} == {"tables/b1.csv", "tables/b1.csv.preservation.json"}
        assert all(file.role == "technical" for file in result)
        assert not space.store.list("readables")
        assert not (tmp_path / "technical").exists()
        assert all(space.store.path(ref).is_relative_to(tmp_path / ".stratbox" / "technical")
                   for ref in result)
        assert not space.inventory(FORM)
        assert any(path.suffix == ".csv" for path in result.files())
        offices = space.acquire(BANK)
        assert not space.inventory(BANK)
        assert space.read(offices.table("offices")) == HTML.with_suffix(".csv").read_bytes()
        assert http.requests == [FORMS_INDEX, url, OFFICES_PAGE]
    with DataSpace.open(tmp_path, mode="offline") as space:
        replay = space.acquire(FORM, issue=DAY, representation="technical")
        assert replay.selection == result.selection
        with pytest.raises(FileNotFoundError):
            space.acquire(FORM, issue=DAY)
        assert space.run(REFRESH, target=BANK).records_refs == offices.records_refs


def test_incoming_form_technical_by_default_for_conversion_then_explicit_original(tmp_path):
    raw = dbf_bytes(b"0001.20")
    with DataSpace.open(tmp_path, mode="offline") as space:
        (space.incoming(FORM) / "101-20260401.dbf").write_bytes(raw)
        readable = space.acquire(FORM, issue=DAY, representation="technical")
        assert not space.inventory(FORM)
        assert len(readable.technical_refs) == 2
        original = space.acquire(FORM, issue=DAY)
        assert space.read(original.original_ref) == raw
        assert original.original_ref.revision == readable.technical_refs[0].revision
        assert original.original_ref.prefix == readable.technical_refs[0].prefix


def test_offline_legal_entities_requires_issue_and_indexes_part_one(tmp_path):
    from tests.domains_target.fns.fixtures import FORM_EPOCHS, form_workbook
    day, _, indicators, kinds = FORM_EPOCHS[-1]
    source = "fns.1yur"
    publisher_archive = archive_bytes({"release_I.xlsx": form_workbook(indicators, kinds),
                                       "release_II.xlsx": b"Separate publisher workbook"})
    with DataSpace.open(tmp_path, mode="offline") as space:
        unlabelled = space.incoming(source) / "publication.zip"
        unlabelled.write_bytes(publisher_archive)
        with pytest.raises(ValueError, match="issue_required"):
            space.run(REFRESH, target=source, issue=day)
        assert not space.inventory(source)
        unlabelled.rename(space.incoming(source, day) / unlabelled.name)
        result = space.run(REFRESH, target=source)
        rows = result.table("legal-entities")
        assert rows.prefix == result.original_ref.prefix == "russia/authorities/fns/1yur/2026/2026-11-01/main"
        assert rows.metadata["source_sha256"] == sha256(publisher_archive).hexdigest()
        assert rows.metadata["row_count"] == 2412
        assert rows.metadata["coverage"] == "partial"
        assert any("release_II.xlsx" in finding for finding in rows.metadata["findings"])
        assert b"member=release_I.xlsx" in space.read(rows)


def test_form_refresh_from_readable_archive_and_verified_offline_replay(tmp_path):
    from tests.integration.standard_routes.test_selected_cbr_forms import form_archive
    data = form_archive()
    with DataSpace.open(tmp_path, mode="offline") as space:
        manual = space.incoming(FORM) / "101-20260401.zip"
        manual.write_bytes(data)
        result = space.run(REFRESH, target=FORM, issue=DAY)
        manual.unlink()
        assert result.original_refs == ()
        assert not space.inventory(FORM)
        assert len(result.technical_refs) == 2
        ref = result.table("form-observations")
        assert ref.metadata["source_sha256"] == sha256(data).hexdigest()
        assert ref.parent_path == result.technical_refs[0].key
        assert space.store.member(ref.parent_path) == result.technical_refs[0]
        row, = result.dataset.rows
        assert row["source_code"] == "30102" and row["raw_token"] == "10"
        assert row["evidence_ref"].startswith("sha256:" + result.technical_refs[0].sha256)
        assert result.dataset.source_uses[0].input_role == "source_dbf_csv"
    with DataSpace.open(tmp_path, mode="rebuild") as space:
        replay = space.run(REFRESH, target=FORM, issue=DAY)
        assert replay.selection == result.selection
        assert replay.dataset == result.dataset
        raw, companion = result.technical_refs
        evidence = json.loads(space.read(companion))
        evidence["csv"]["sha256"] = "0" * 64
        space.capture(FORM, DAY, role="technical", basis="unrelated-sidecar", metadata=dict(raw.metadata),
                      members={raw.member: space.read(raw), companion.member: json.dumps(evidence).encode()})
        with pytest.raises(ValueError, match="another table"):
            space.run(REFRESH, target=FORM, issue=DAY, representation="technical")
        assert space.inventory(FORM, role="records") == result.records_refs


def test_analytical_technical_preserve_deleted_ordinals_and_archive_selection(tmp_path):
    from tests.unit.macrobanks.cbr_forms.support import dbf
    forms = dbf((("REGN", "C", 4, 0), ("NUM_SC", "C", 5, 0), ("IITG", "C", 8, 0)), (
        (b"*", (b"1000", b"30101", b"999")),
        (b" ", (b"0007", b"30102", b"0001.20"))))
    archive = archive_bytes({"tables/FORM.dbf": forms})
    with DataSpace.open(tmp_path, mode="offline") as space:
        manual = space.incoming(FORM) / "101-20260401.zip"
        manual.write_bytes(archive)
        result = space.run("dbf_csv", form_codes=("101",), dates_override=(DAY,),
                           save_dbf=True, save_originals=True)
        assert result.outcome == "succeeded", result.manifest["failure"]
        manual.unlink()
    with DataSpace.open(tmp_path, mode="rebuild") as space:
        assert space.read(space.acquire(FORM, issue=DAY).original_ref) == archive
        replay = space.run(REFRESH, target=FORM, issue=DAY, representation="technical")
        assert replay.technical_refs == result.technical_refs
        row, = replay.dataset.rows
        assert row["raw_token"] == "0001.20"
        assert "#record=2&field=IITG" in row["evidence_ref"]
        assert row["subject"] == "7"


def test_sme_network_policy_and_content_date_validation(tmp_path):
    from stratbox.domains.russia.fns.common.access import SME_DATA, SME_INDEX
    day = "2026-11-10"
    data = encoded(fixture(count=2))
    index = b'<select id="statDate"><option value="10.11.2026">10.11.2026</option></select>'
    http = ResourceHTTP({SME_INDEX: (index, "text/html"), SME_DATA: (data, "application/json")})
    with DataSpace.open(tmp_path, providers={"http": http}) as space:
        with pytest.raises(FileNotFoundError):
            space.acquire(SME, issue=day)
        assert not http.requests
    with DataSpace.open(tmp_path, network="registered", providers={"http": http}) as space:
        result = space.run(REFRESH, target=SME, issue=day)
        assert http.requests == [SME_INDEX, SME_DATA]
        assert space.read(result.original_ref) == data
        assert result.table("counters").metadata["issue"] == day


def test_minfin_indexed_rolling_asset_and_registered_replay(tmp_path):
    from stratbox.domains.russia.minfin.common.access import FEDERAL_INDEX
    from stratbox.domains.russia.minfin.common.semantics import BUDGET_ROWS
    from tests.domains_target.minfin.test_static_domain import workbook
    source = "minfin.fedbud.annex3.monthly"
    attachment = "https://minfin.gov.ru/common/upload/library/Prilozhenie_3_dannye_109-111_demo_mes.xlsx"
    index = f'<a href="{attachment}">Monthly</a>'.encode()
    data = workbook(tuple((r.code, r.label, *values) for r, values in
                          zip(BUDGET_ROWS, (("100.0000", "110"), ("120", "135"), ("-20", "-25"))))).data
    http = ResourceHTTP({FEDERAL_INDEX: (index, "text/html"), attachment: (data, "application/octet-stream")})
    with DataSpace.open(tmp_path, network="registered", providers={"http": http}) as space:
        result = space.run(REFRESH, target=source)
        assert http.requests == [FEDERAL_INDEX, attachment]
        assert space.read(result.original_ref) == data
        assert result.original_ref.prefix == "russia/authorities/minfin/fedbud/rolling/annex3-monthly"
        assert result.original_ref.metadata["issue"] == "id_57:80042"
        assert result.table("observations").prefix == result.original_ref.prefix
        assert result.dataset.issue_id == "id_57:80042"
        assert len(result.dataset.rows) == 6
        assert result.dataset.rows[0]["period"] == ("2025-01-01", "2025-10-31")
        assert result.dataset.validation_certificates
    with DataSpace.open(tmp_path, mode="offline") as space:
        assert space.acquire(source).original_ref == result.original_ref
        reopened = space.run(REFRESH, target=source, issue="id_57:80042")
        assert reopened.selection == result.selection
        assert reopened.dataset == result.dataset


def test_minfin_dated_history_shares_slot_and_keeps_distinct_issues(tmp_path):
    from stratbox.domains.russia.minfin.common.access import FEDERAL_INDEX
    from tests.integration.notebook_tasks.test_originals import workbook_bytes
    source = "minfin.fedbud.annex3.monthly"
    base = "https://minfin.gov.ru/common/upload/library/"
    urls = (base + "older.xlsx", base + "current.xlsx")
    index = "".join(f'<div class="document_card" data-href="/ru/?id_57=80042">'
                    f'<span class="date">Изменено: {day}</span>'
                    f'<a class="file_item" href="{url}">Monthly</a></div>'
                    for day, url in zip(("01.10.2026", "12.11.2026"), urls)).encode()
    data = workbook_bytes("Identical bytes in distinct releases.")
    http = ResourceHTTP({FEDERAL_INDEX: (index, "text/html"),
                         **{url: (data, "application/octet-stream") for url in urls}})
    with DataSpace.open(tmp_path, network="registered", providers={"http": http}) as space:
        latest = space.acquire(source).original_ref
        assert latest.metadata["issue"] == latest.metadata["modified_on"] == "2026-11-12"
        assert latest.metadata["document_id"] == "id_57:80042"
        assert latest.metadata["index_identity"] == sha256(index).hexdigest()
        assert http.requests == [FEDERAL_INDEX, urls[1]]
        older = space.acquire(source, issue="2026-10-01").original_ref
        assert http.requests == [FEDERAL_INDEX, urls[1], FEDERAL_INDEX, urls[0]]
        assert older.sha256 == latest.sha256 and older.revision != latest.revision
        assert older.prefix == latest.prefix
    with DataSpace.open(tmp_path, mode="offline") as space:
        assert space.acquire(source, issue="2026-11-12").original_ref == latest
        assert space.acquire(source, issue="2026-10-01").original_ref == older


@pytest.mark.parametrize("selection", ({}, {"issue": "rolling"}))
def test_cbr_undated_rolling_capture_and_offline_refresh(tmp_path, selection):
    from datetime import date
    from io import BytesIO
    from openpyxl import Workbook
    from stratbox.domains.russia.cbr.series.funding.funds_all import FUNDS_ALL_PUBLICATION
    source = FUNDS_ALL_PUBLICATION.series_id
    target_url = FUNDS_ALL_PUBLICATION.locator
    data = BytesIO()
    book = Workbook()
    book.active.title = "итого"
    book.active.append(["Amount, млн руб.", date(2026, 1, 1)])
    book.active.append(["Total", 10])
    book.save(data)
    book.close()
    http = ResourceHTTP({target_url: (data.getvalue(), "application/octet-stream")})
    with DataSpace.open(tmp_path, providers={"http": http}) as space:
        result = space.run(REFRESH, target=source, **selection)
        assert http.requests == [target_url]
        assert result.original_ref.metadata["issue"] == ""
        assert "/rolling/" in result.original_ref.prefix
        assert result.table("observations").prefix == result.original_ref.prefix
        row, = result.dataset.rows
        assert row["value"] == 10 and row["period"] == "2026-01-01"
    with DataSpace.open(tmp_path, mode="offline") as space:
        assert space.run(REFRESH, target=source, **selection).selection == result.selection


def test_returning_original_supersedes_a_direct_readable_without_new_revision(tmp_path):
    from tests.unit.macrobanks.cbr_forms.support import character_dbf
    def report(token):
        return character_dbf(("REGN", "NUM_SC", "IITG"), (("0007", "30102", token),))

    first, second = report("11.00"), report("22.00")
    with DataSpace.open(tmp_path, mode="offline") as space:
        saved = space.acquire(FORM, DAY, material=first).original_ref
        direct = space.run(REFRESH, target=FORM, issue=DAY, material=second)
        assert not direct.original_refs
        current = space.run(REFRESH, target=FORM, issue=DAY)
        assert current.selection == direct.selection
        assert current.dataset.rows[0]["raw_token"] == "22.00"
        assert space.acquire(FORM, DAY, material=first).original_ref == saved
    with DataSpace.open(tmp_path, mode="rebuild") as space:
        planned, = space.preflight(REFRESH, target=FORM, issue=DAY).items
        assert (planned.action, planned.role) == ('compute', 'originals')
        restored = space.run(REFRESH, target=FORM, issue=DAY)
        assert restored.original_ref == saved
        assert restored.dataset.rows[0]["raw_token"] == "11.00"
        assert restored.table("form-observations").revision == saved.revision
        assert space.run(REFRESH, target=FORM, issue=DAY).selection == restored.selection
        assert space.inventory(FORM) == (saved,)
        assert space.read(direct.table("form-observations")) != space.read(restored.table("form-observations"))


def test_latest_office_delivery_beats_an_older_capture_build(tmp_path):
    html = HTML.read_bytes()
    original_rows = HTML.with_suffix(".csv").read_bytes()
    corrected_rows = original_rows.replace(b"0007", b"0017")
    with DataSpace.open(tmp_path, mode="offline") as space:
        first = space.acquire(BANK, OFFICE_TIME, representation="originals", material=html)
        direct = space.acquire(BANK, OFFICE_TIME, material=corrected_rows)
        assert space.read(space.acquire(BANK, OFFICE_TIME).table("offices")) == corrected_rows
        restored = space.acquire(BANK, OFFICE_TIME, representation="originals", material=html)
        assert restored.original_ref == first.original_ref
    with DataSpace.open(tmp_path, mode="rebuild") as space:
        replay = space.run(REFRESH, target=BANK, issue=OFFICE_TIME)
        assert space.read(replay.table("offices")) == original_rows
        assert space.read(direct.table("offices")) == corrected_rows
        assert space.acquire(BANK, OFFICE_TIME).table("offices") == replay.table("offices")
