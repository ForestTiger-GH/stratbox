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
                        inputs={"material": Material(january(), source_id=OPERATIONAL)},
                        parameters={"format": "xlsx", "issue_id": "2025"}) as result:
            result.require()
            assert result.output("regions").startswith(b"publication_channel,")
            assert result.output("municipalities").startswith(b"publication_channel,")

@pytest.fixture(autouse=True)
def trace_contract_errors(monkeypatch):
    from stratbox.shared.errors import StratboxValueError
    import traceback
    origin = StratboxValueError.__init__
    def inspect_error(self, *args, **kwargs):
        if args and args[0] == "parameter.unknown":
            traceback.print_stack(limit=12)
        return origin(self, *args, **kwargs)
    monkeypatch.setattr(StratboxValueError, "__init__", inspect_error)
