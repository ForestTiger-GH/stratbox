"""One physical January release, two verifiable source tables."""
from io import BytesIO

import pytest
from openpyxl import Workbook

from stratbox.domains.rosstat.common.population.editions import OPERATIONAL, BULLETIN, candidate
from stratbox.domains.rosstat.common.population.records import rows, table_metadata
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
        assert len(result.records_refs) == 2
        reopened = space.open_result(REFRESH, result.run_id)
        assert reopened.assessment == result.assessment
        assert reopened.table("regions") == result.table("regions")
        regions, municipalities = result.table("regions"), result.table("municipalities")
        assert regions.parent_path == municipalities.parent_path
        assert table_metadata(regions)["observation_count"] == 87 * (6 if target == BULLETIN else 3)
        records = list(rows(space.read(municipalities), "municipalities", target, issue))
        assert len(records) == 90
        assert records[-3]["total_status"] == "unparsed" and records[-3]["rural"] == "0"
        assert "component_mismatch" in records[-2]["quality_flags"]
        assert records[-1]["urban_status"] == "dash" and records[-1]["total"] == "0"
        first = next(rows(space.read(regions), "regions", target, issue))
        assert first["average_total"] == ("500" if target == BULLETIN else "")
        assert (first["row_id"] == records[0]["row_id"]) == (target == OPERATIONAL)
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
        with box.invoke("operation.rosstat.population.extract", target=OPERATIONAL,
                        inputs={"material": Material(january(), source_id=OPERATIONAL,
                                                     metadata={"issue_id": "2025"})},
                        parameters={"format": "xlsx", "issue_id": "2025"}) as result:
            result.require()
            assert result.output("regions").startswith(b"publication_channel,")
            assert result.output("municipalities").startswith(b"publication_channel,")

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
    from stratbox.domains.rosstat.common.population.editions import LAYOUTS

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
            first = next(rows(space.read(ref), role, BULLETIN, year))
            assert first["source_sha256"] == sha256(payload).hexdigest()
            assert first["member_sha256"] == sha256(book).hexdigest() and first["member_path"] == name
            if role == "regions":
                proof = json.loads(first["cell_evidence"])["total"]
                assert proof["fidelity"] == "decoded_binary" and proof["token"] is None
                assert len(ref.metadata["controls"]) == 9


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
    from stratbox.domains.rosstat.common.population.editions import LAYOUTS
    from stratbox.domains.rosstat.common.population.records import observations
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
        with box.invoke("operation.rosstat.population.extract", target=BULLETIN,
                        inputs={"material": material},
                        parameters={"format": "zip", "issue_id": year}) as result:
            result.require()
            regions = list(rows(result.output("regions"), "regions", BULLETIN, year))
            municipal = list(rows(result.output("municipalities"), "municipalities", BULLETIN, year))
    assert len(regions) == len(municipal) == expected
    assert [r["row_id"] for r in regions] == [r["row_id"] for r in municipal]
    assert all(r["source_table"] == "municipalities" and not r["average_start"] for r in regions)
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
        with box.invoke("operation.rosstat.population.extract", target=OPERATIONAL,
                        inputs={"material": Material(output.getvalue(), source_id=OPERATIONAL,
                                                     metadata={"issue_id": "2025"})},
                        parameters={"format": "xlsx", "issue_id": "2025"}) as result:
            if repeat_total != 501:
                with pytest.raises(ExecutionFailure):
                    result.require()
                return
            result.require()
            regions = list(rows(result.output("regions"), "regions", OPERATIONAL, "2025"))
            municipal = list(rows(result.output("municipalities"), "municipalities", OPERATIONAL, "2025"))
    assert len(regions) == 87 and len(municipal) == 91
    assert municipal[0]["region_id"] == municipal[-1]["region_id"] == regions[0]["region_id"]
    assert municipal[0]["row_id"] != municipal[-1]["row_id"]
