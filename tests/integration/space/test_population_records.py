"""One physical January release, two verifiable source tables."""
from io import BytesIO

import pytest
from openpyxl import Workbook

from stratbox.domains.russia.rosstat.common.population.editions import OPERATIONAL, BULLETIN, candidate
from stratbox.domains.russia.rosstat.common.population.records import rows, table_metadata
from stratbox.sdk import DataSpace
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.errors.failures import ExecutionFailure

REFRESH = "scenario.series.refresh"
# Printed subject labels and perimeters, in source order. The counts below are synthetic.
SUBJECTS = """Республика Адыгея
Республика Алтай
Республика Башкортостан
Республика Бурятия
Республика Дагестан
Республика Ингушетия
Кабардино-Балкарская Республика
Республика Калмыкия
Карачаево-Черкесская Республика
Республика Карелия
Республика Коми
Республика Крым
Республика Марий Эл
Республика Мордовия
Республика Саха (Якутия)
Республика Северная Осетия-Алания
Республика Татарстан
Республика Тыва
Удмуртская Республика
Республика Хакасия
Чеченская Республика
Чувашская Республика
Алтайский край
Забайкальский край
Камчатский край
Краснодарский край
Красноярский край
Пермский край
Приморский край
Ставропольский край
Хабаровский край
Амурская область
Архангельская область, включая Ненецкий автономный округ
Архангельская область без Ненецкого автономного округа
Ненецкий автономный округ
Астраханская область
Белгородская область
Брянская область
Владимирская область
Волгоградская область
Вологодская область
Воронежская область
Ивановская область
Иркутская область
Калининградская область
Калужская область
Кемеровская область - Кузбасс
Кировская область
Костромская область
Курганская область
Курская область
Ленинградская область
Липецкая область
Магаданская область
Московская область
Мурманская область
Нижегородская область
Новгородская область
Новосибирская область
Омская область
Оренбургская область
Орловская область
Пензенская область
Псковская область
Ростовская область
Рязанская область
Самарская область
Саратовская область
Сахалинская область
Свердловская область
Смоленская область
Тамбовская область
Тверская область
Томская область
Тульская область
Тюменская область включая автономные округа
Тюменская область (кроме Ханты-Мансийского автономного округа - Югры и Ямало-Ненецкого автономного округа)
Ханты-Мансийский автономный округ - Югра
Ямало-Ненецкий автономный округ
Ульяновская область
Челябинская область
Ярославская область
г Москва - город федерального значения
г Санкт-Петербург - город федерального значения
г Севастополь - город федерального значения
Еврейская автономная область
Чукотский автономный округ""".splitlines()


def january(year=2025, *, broken=False, bulletin=None):
    book = Workbook()
    sheet = book.active
    sheet.title = "Численность_по_МО"
    sheet["B4"] = f"ПО МУНИЦИПАЛЬНЫМ ОБРАЗОВАНИЯМ на 1 января {year} года"
    sheet["A7"], sheet["A8"] = "Коды территорий", "ТЕРСОН-МО"
    sheet["C7"], sheet["D7"], sheet["E7"] = "население", "городское", "сельское"
    sheet["C8"] = "(человек)"
    for index, label in enumerate(SUBJECTS):
        sheet.append([str(index).zfill(10), label, 501, 300, 201])
    sheet.append(["00000000001", "г Пример", 12.5, 12.5, 0])
    sheet.append(["00000000002", "Городское поселение Пример", 99, 2, 98])
    sheet.append(["00000000003", "Пример", 0, "-", None])
    if broken:
        sheet["D7"] = "сельское"
    if bulletin is True or (bulletin is None and year == 2024):
        book.create_sheet("Титул")["B14"] = "НА 1 ЯНВАРЯ 2024 года"
        region = book.create_sheet("Таб_1")
        region["A3"] = "(человек)"
        region["B4"], region["E4"] = "На 1 января 2024 года", "В среднем за 2023 год"
        region.append(["", *(["Все население", "Городское население", "Сельское население"] * 2)])
        region.append(["Российская Федерация", 85 * 501, 85 * 300, 85 * 201, 42500, 25500, 17000])
        for i in range(8):
            region.append([f"{i} федеральный округ", 0, 0, 0, 0, 0, 0])
        for name in SUBJECTS:
            region.append([name, 501, 300, 201, 500, 300, 200])
        sheet.delete_rows(1)
    output = BytesIO()
    book.save(output)
    return output.getvalue()


def test_intake_aliases_do_not_cross_channels():
    for name in ("chisl_МО_Site_01-01-2022.xlsx", "Chisl_MO_01-01-2022.xlsx"):
        assert candidate(name) == (OPERATIONAL, "2022")
    assert candidate("Сhisl_MO_01-01-2025.xlsx") == (OPERATIONAL, "2025")
    assert candidate("BUL_MO_2019.zip") == (BULLETIN, "2019")
    assert candidate("regional_2024.xlsx") is None


@pytest.mark.parametrize("target,issue,name", [
    (OPERATIONAL, "2025", "Chisl_MO_01-01-2025.xlsx"), (BULLETIN, "2024", "BUL_MO_2024.xlsx")])
def test_pair_roundtrip_and_reuse(tmp_path, target, issue, name):
    source = tmp_path / "source"
    source.mkdir()
    (source / "README.md").write_text("Notes")
    (source / name).write_bytes(january(int(issue)))
    with DataSpace.open(tmp_path / "profile", mode="offline") as space:
        space.import_originals(space.plan_import(target, source, paths=[name]))
        result = space.run(REFRESH, target=target, issue=issue)
        assert len(result.records_refs) == (4 if target == BULLETIN else 3)
        reopened = space.open_result(REFRESH, result.run_id)
        assert reopened.assessment == result.assessment
        assert reopened.table("regions") == result.table("regions")
        regions, municipalities = result.table("regions"), result.table("municipalities")
        assert regions.parent_path == municipalities.parent_path
        assert table_metadata(regions)["observation_count"] == 87 * 3
        records = list(rows(space.read(municipalities), "municipalities", target, issue))
        assert len(records) == 2
        assert "component_mismatch" in records[0]["quality_flags"]
        assert records[-1]["urban_status"] == "missing" and records[-1]["total"] == "0"
        assert regions.metadata["hierarchy"]["counts"]["subject_rows"] == 87
        assert regions.metadata["hierarchy"]["counts"]["unresolved"] == 1
        assert table_metadata(result.table("localities"))["findings"]["non_integral_person"] == 1
        assert space.read(regions).splitlines()[0] == b"region,total,urban,rural"
        assert space.read(municipalities).splitlines()[0] == b"region,municipality,total,urban,rural"
        first = next(rows(space.read(regions), "regions", target, issue))
        assert first["total"] == "501" and "average_total" not in first
        if target == BULLETIN:
            average = result.table("averages")
            assert average.relative_path.endswith("/2023_POPULATION-AVG.csv")
            assert next(rows(space.read(average), "averages", target, issue))["total"] == "500"
        assert space.run(REFRESH, target=target, issue=issue).records_refs == result.records_refs


def test_bad_header_does_not_publish_a_half_pair(tmp_path):
    with DataSpace.open(tmp_path, mode="offline") as space:
        with pytest.raises((ValueError, ExecutionFailure)):
            space.run(REFRESH, target=OPERATIONAL, issue="2025",
                      filename="Chisl_MO_01-01-2025.xlsx", material=Material(january(broken=True)))
        assert not space.inventory(OPERATIONAL, role="records")


def test_population_action_without_space():
    from stratbox.sdk import StrategyBox
    with StrategyBox() as box:
        with box.invoke("operation.records.extract_group", target=OPERATIONAL,
                        inputs={"material": Material(january(), source_id=OPERATIONAL,
                                                     metadata={"issue_id": "2025"})},
                        parameters={"format": "xlsx", "issue_id": "2025"}) as result:
            result.require()
            assert result.output("tables")["regions"].startswith(b"region,total,urban,rural\n")
            assert result.output("tables")["municipalities"].startswith(b"region,municipality,")

def test_previous_profile_upgrade_preserves_numbered_entries_and_detects_drift(tmp_path):
    from dataclasses import replace
    from stratbox.shared.identity import canonical_manifest_bytes

    with DataSpace.open(tmp_path, mode="offline") as space:
        routes = space.routes
        registry = space.store.directory("_registry/routes")

        def prior(group):
            return tuple(replace(route, formats=("xlsx",))
                         if route.publication_id == BULLETIN + ".publications" else route
                         for route in group if route.publication_id != OPERATIONAL + ".publications")

        previous = replace(routes, entries=prior(routes.entries), numbered=prior(routes.numbered))
    filename = registry / "routes-0001.json"
    filename.write_bytes(canonical_manifest_bytes(previous.manifest()))
    with DataSpace.open(tmp_path, mode="offline") as space:
        assert space.routes.resolve(OPERATIONAL).slot == "population-operational"
        assert (registry / "routes-0002.json").read_bytes() == canonical_manifest_bytes(routes.manifest())
    assert filename.read_bytes() == canonical_manifest_bytes(previous.manifest())
    incompatible = replace(previous, products={**previous.products, "regional_mart": "another-path"})
    (registry / "routes-0002.json").write_bytes(canonical_manifest_bytes(incompatible.manifest()))
    with pytest.raises(ValueError, match="space.routes_changed"):
        DataSpace.open(tmp_path, mode="offline")


def test_reviewed_import_paths_are_rechecked_before_publication(tmp_path):
    folder = tmp_path / "source"
    folder.mkdir()
    path = folder / "Chisl_MO_01-01-2025.xlsx"
    path.write_bytes(january())
    (folder / "something_2024.xlsx").write_bytes(january())
    with DataSpace.open(tmp_path / "profile", mode="offline") as space:
        selection = space.plan_population_import(folder)
        assert selection["unrecognized"] == ("something_2024.xlsx",)
        path.write_bytes(january(broken=True))
        with pytest.raises(ValueError, match="import.inventory_changed"):
            space.import_originals(selection["plans"][0])
        assert not space.inventory(OPERATIONAL)
        with pytest.raises(ValueError, match="intake.issue_conflict"):
            space.run(REFRESH, target=OPERATIONAL, issue="2024",
                      filename=path.name, material=Material(january()))
        assert not space.inventory(OPERATIONAL)

def _historical_books(year):
    from openpyxl import load_workbook
    import xlwt
    from stratbox.domains.russia.rosstat.common.population.editions import LAYOUTS

    edition = LAYOUTS[BULLETIN, year]
    source = load_workbook(BytesIO(january(int(year))))
    source.active.title = edition.sheet
    source.active.delete_rows(1)
    municipal = BytesIO()
    source.save(municipal)
    source.close()

    book = xlwt.Workbook()
    sheet = book.add_sheet(edition.regional)
    sheet.write(2, 0, "(человек)")
    sheet.write(3, 1, f"На 1 января {year} года")
    sheet.write(3, 4, f"В среднем за {int(year) - 1} год")
    for start in (1, 4):
        sheet.write(4, start, "Все население")
        sheet.write(edition.start - 2, start + 1, "Городское население")
        sheet.write(edition.start - 2, start + 2, "Сельское население")
    labels = ["Российская Федерация", *(f"{i} федеральный округ" for i in range(8)), *SUBJECTS]
    for index, label in enumerate(labels):
        number = edition.start - 1 + index
        sheet.write(number, 0, label)
        for column, count in enumerate([501, 300, 201, 500, 300, 200], 1):
            sheet.write(number, column, count * (85 if index == 0 else 1))
    output = BytesIO()
    book.save(output)
    return list(zip(edition.members, (output.getvalue(), municipal.getvalue())))


@pytest.mark.parametrize("year,fmt", [("2018", "zip"), ("2019", "zip"), ("2020", "rar"), ("2021", "zip")])
def test_reviewed_archives_keep_both_member_hashes(tmp_path, year, fmt):
    from hashlib import sha256
    import json
    from tests.core_target.test_physical_streaming import stored_rar_bytes, zip_bytes

    books = _historical_books(year)
    payload = (stored_rar_bytes if fmt == "rar" else zip_bytes)([("other.xlsx", b"unrelated"), *books])
    with DataSpace.open(tmp_path, mode="offline") as space:
        result = space.run(REFRESH, target=BULLETIN, issue=year, material=Material(payload),
                           filename=f"BUL_MO_{year}.{fmt}")
        for role, (name, book) in zip(("regions", "municipalities"), books):
            ref = result.table(role)
            assert ref.metadata["source_sha256"] == sha256(payload).hexdigest()
            assert [name, sha256(book).hexdigest()] in [list(v) for v in ref.metadata["source_members"].values()]
            if role == "regions":
                assert len(ref.metadata["controls"]) == 9
                assert not any(b"source" in line for line in space.read(ref).splitlines()[:1])


@pytest.mark.parametrize("fault", ["missing", "ambiguous", "unsafe"])
def test_unqualified_archive_never_commits_partial_records(tmp_path, fault):
    from tests.core_target.test_physical_streaming import zip_bytes
    books = _historical_books("2019")
    if fault == "missing":
        books.pop()
    elif fault == "ambiguous":
        books.append(("extra/Tabl-26-19.xlsx", books[-1][1]))
    else:
        books.append(("../extra.xlsx", b"unrelated"))
    with DataSpace.open(tmp_path, mode="offline") as space:
        with pytest.raises((ValueError, ExecutionFailure)):
            space.run(REFRESH, target=BULLETIN, issue="2019", material=Material(zip_bytes(books)),
                      filename="BUL_MO_2019.zip")
        assert not space.inventory(BULLETIN, role="records")


def test_archived_subjects_in_persons_share_municipal_evidence():
    year, expected = "2012", 84
    import xlwt
    from stratbox.domains.russia.rosstat.common.population.editions import LAYOUTS
    from stratbox.domains.russia.rosstat.common.population.records import observations
    from stratbox.sdk import StrategyBox
    from tests.core_target.test_physical_streaming import zip_bytes

    edition = LAYOUTS[BULLETIN, year]
    book = xlwt.Workbook()
    sheet = book.add_sheet(edition.sheet)
    start = 2 if edition.codes else 1
    sheet.write(2, 0, f"По муниципальным образованиям на 1 января {year} года")
    if edition.codes:
        sheet.write(4, 0, "Коды территорий")
        sheet.write(5, 0, "ТЕРСОН-МО")
    for col, header in enumerate(("Население", "Городское", "Сельское"), start):
        sheet.write(5, col, header)
    sheet.write(6, start, "(человек)")
    labels = [label for label in SUBJECTS
              if not (year < "2017" and label.startswith("Архангельская область без"))
              and not (year < "2015" and label.startswith(("Республика Крым", "г Севастополь")))]
    assert len(labels) == expected
    for index, label in enumerate(labels, 7):
        if year == "2012" and label.startswith("г Москва"):
            label = "г. Москва"
        sheet.write(index, start - 1, label)
        for col, number in enumerate((501, 300, 201), start):
            sheet.write(index, col, number)
    output = BytesIO()
    book.save(output)
    material = Material(zip_bytes([(edition.members[0], output.getvalue())]), source_id=BULLETIN,
                        metadata={"issue_id": year})
    with StrategyBox() as box:
        with box.invoke("operation.records.extract_group", target=BULLETIN,
                        inputs={"material": material},
                        parameters={"format": "zip", "issue_id": year}) as result:
            result.require()
            regions = list(rows(result.output("tables")["regions"], "regions", BULLETIN, year))
            assert set(result.output("tables")) == {"regions"}
            assert result.output("metadata")["hierarchy"]["counts"]["subject_rows"] == expected
    assert len(regions) == expected
    assert len(list(observations(regions[0], "regions", BULLETIN))) == 3


@pytest.mark.parametrize("repeat_total", [501, 502])
def test_repeated_regional_header_requires_agreement(repeat_total):
    from openpyxl import load_workbook
    from stratbox.sdk import StrategyBox

    workbook = load_workbook(BytesIO(january()))
    workbook.active.append(["0000000000", SUBJECTS[0], repeat_total, 300, repeat_total - 300])
    output = BytesIO()
    workbook.save(output)
    workbook.close()
    with StrategyBox() as box:
        with box.invoke("operation.records.extract_group", target=OPERATIONAL,
                        inputs={"material": Material(output.getvalue(), source_id=OPERATIONAL,
                                                     metadata={"issue_id": "2025"})},
                        parameters={"format": "xlsx", "issue_id": "2025"}) as result:
            if repeat_total != 501:
                with pytest.raises(ExecutionFailure):
                    result.require()
                return
            result.require()
            regions = list(rows(result.output("tables")["regions"], "regions", OPERATIONAL, "2025"))
            details = result.output("metadata")["hierarchy"]["counts"]
    assert len(regions) == 87 and details["subject_rows"] == 88
    assert details["municipalities"] == 2 and details["localities"] == 1


def test_compact_detached_replay_without_originals(tmp_path):
    from stratbox.domains.russia.rosstat.common.population.compact import read_file, identify, filename
    from stratbox.sdk.space.population import extract
    raw = extract(BULLETIN, january(2024), issue="2024")["regions"]
    directory = tmp_path / "copy/russia/authorities/rosstat/population-municipalities"
    directory.mkdir(parents=True)
    file = directory / filename(BULLETIN, "2024", "regions")
    file.write_bytes(raw)
    assert file.name == "2024-01-01_POPULATION.csv"
    assert identify(file.name) == (BULLETIN, "2024", "regions")
    data = read_file(file)
    assert len(data) == 87 and tuple(data[0]) == ("region", "total", "urban", "rural")
    with DataSpace.open(tmp_path / "detached", mode="offline") as space:
        ref, = space.import_population_records(directory)
        assert not ref.parent_path and space.read(ref) == raw
        assert not space.inventory(BULLETIN, role="originals")
    with DataSpace.open(tmp_path / "detached", mode="offline") as space:
        selected, = space.select_population(roles=("regions",))
        assert selected.records_refs == (ref,)
        assert selected.original is None and selected.municipalities_ref is None
        assert space.read(selected.regions_ref) == raw
        assert space.select_population(roles=("municipalities",))[0].restriction == "records_required"


def test_region_only_ignores_damaged_unrequested_municipal_sheet():
    from stratbox.sdk.space.population import extract
    raw = january(2024, broken=True)
    assert set(extract(BULLETIN, raw, issue="2024")) == {"regions"}
    with pytest.raises((ExecutionFailure, ValueError)):
        extract(BULLETIN, raw, issue="2024", roles=("municipalities",))


@pytest.mark.parametrize("filename", ["2024_POPULATION-AVG-OP.csv", "2024-02-01_POPULATION.csv",
    "2024-01-01_POPULATION-OP-MUN.csv", "2012_POPULATION-AVG.csv", "2026-01-01_POPULATION.csv"])
def test_population_filename_requires_proved_role_and_issue(filename):
    from stratbox.domains.russia.rosstat.common.population.compact import identify
    with pytest.raises(ValueError):
        identify(filename)


def test_legacy_import_is_verified_before_publication_and_replayable(tmp_path):
    import csv
    from io import StringIO
    from hashlib import sha256
    from stratbox.domains.russia.rosstat.common.population.editions import ASSETS, COLLECTION, LAYOUTS
    from stratbox.domains.russia.rosstat.common.population.records import canonical, row_key
    from stratbox.domains.russia.rosstat.methods.population.legacy import COLUMNS
    from stratbox.domains.russia.rosstat.methods.population.values import territory
    from stratbox.sdk.space.intake.population import migrate_records
    from stratbox.sdk.space.population import extract

    output = StringIO()
    writer = csv.DictWriter(output, fieldnames=COLUMNS["regions"], lineterminator="\n")
    writer.writeheader()
    layout = LAYOUTS[OPERATIONAL, "2025"]
    source = january()
    for number, label in enumerate(SUBJECTS, layout.first):
        match = territory(label, "2025")
        row = dict(publication_channel="operational", publication_id=OPERATIONAL + ".publications",
                   issue_id="2025", asset_id=ASSETS[OPERATIONAL], layout_id="operational-2025",
                   source_path=COLLECTION + "/Chisl_MO_01-01-2025.xlsx",
                   source_sha256=sha256(source).hexdigest(), member_path="",
                   source_sheet=layout.sheet, source_table="municipalities", source_row=number,
                   source_label=label, row_kind="subject", region_id=match.row_id,
                   perimeter=match.perimeter_id, as_of_date="2025-01-01", quality_flags="[]")
        proof = {}
        for name, value, column in (("total", "501", "C"), ("urban", "300", "D"), ("rural", "201", "E")):
            row[name], row[name + "_status"] = value, "reported"
            proof[name] = dict(cell=column + str(number), status="reported", value=value)
        writer.writerow(dict(row, row_id=row_key(row), cell_evidence=canonical(proof)))
    data = output.getvalue().encode()
    file = {"regions": data}
    checks = {"regions": sha256(data).hexdigest()}
    with DataSpace.open(tmp_path, mode="offline") as destination:
        def migrate(files, expected=None):
            return migrate_records(destination, OPERATIONAL, "2025", files, expected=expected)

        with pytest.raises(ValueError, match="digest_invalid"):
            migrate(file, {"regions": "0" * 64})
        with pytest.raises(ValueError, match="header_invalid"):
            migrate(dict(file, municipalities=data))
        assert not destination.inventory(OPERATIONAL, role="records")
        (ref,), report = migrate(file, checks)
        assert migrate(file, checks)[0] == (ref,)
        assert report["compared"]["regions"]["rows"] == 87
        assert ref.metadata["source_kind"] == "legacy_export"
        assert not destination.inventory(OPERATIONAL, role="originals")
        assert destination.read(ref) == extract(OPERATIONAL, source, issue="2025")["regions"]
        with pytest.raises(ValueError):
            migrate({"regions": data.replace(b",501,300,", b",502,300,", 1)})
        assert destination.read(ref)


def test_mapping_evidence_is_separate_and_preserves_terson_text():
    from stratbox.sdk import StrategyBox
    with StrategyBox() as box:
        inputs = {"material": Material(january(), source_id=OPERATIONAL),
                  "issue": {"issue_id": "2025", "roles": ("municipalities",), "mapping_evidence": True}}
        with box.invoke("operation.records.extract_group", target=OPERATIONAL, inputs=inputs,
                        parameters={"issue_id": "2025", "format": "xlsx"}) as result:
            result.require()
            raw = result.output("tables")["municipalities"]
            evidence = result.output("metadata")["hierarchy"]["mapping"]
            assert len(evidence) == 2 and evidence[0]["source_code"] == "00000000002"
            assert evidence[0]["code_system"] == "TERSON-MO"
            assert evidence[0]["date"] == "2025-01-01"
            assert b"00000000002" not in raw and b"row_id" not in raw


def test_metric_selection_distinguishes_channel_and_issue_from_mean_year():
    from stratbox.domains.russia.rosstat.common.population.compact import align, plan_fields
    from stratbox.sdk.space.population import extract
    raw = extract(BULLETIN, january(2024), issue=2024, roles=("averages",))["averages"]
    code = "bulletin.population_mean.urban"
    assert plan_fields(BULLETIN, "2024", (code,))["fields"] == ("urban",)
    assert plan_fields(BULLETIN, "2017", (code,))["gaps"] == (code,)
    model = align(BULLETIN, raw, issue=2024, table="averages", metrics=(code,))
    assert len(model.rows) == 87 and model.rows[0]["period"] == ("2023-01-01", "2023-12-31")
    with pytest.raises(ValueError, match="unknown_population_indicator"):
        align(BULLETIN, raw, issue=2024, table="averages", metrics=("operational.population.total",))
