"""Publisher identity shared by intake, extraction and analytical planning."""
from dataclasses import dataclass
import re
from urllib.parse import unquote

BULLETIN = "rosstat.population_municipalities"
OPERATIONAL = "rosstat.population_operational"
CHANNELS = {BULLETIN: "bulletin", OPERATIONAL: "operational"}
ASSETS = {BULLETIN: "population_workbook", OPERATIONAL: "population_operational"}
COLLECTION = "russia/authorities/rosstat/population-municipalities"
MO = "Численность_по_МО"


@dataclass(frozen=True)
class Edition:
    sheet: str
    first: int
    codes: bool
    regional: str = ""
    start: int = 0
    members: tuple[str, ...] = ()
    subject_rows: int = 87
    balance_sheets: tuple[str, ...] = ()
    regional_only: tuple[str, ...] = ()

    @property
    def annual(self):
        return bool(self.regional and not self.balance_sheets)


def _balance(sheet, codes, regional_member, municipal_member, subjects, municipal_subjects):
    # Closing stocks are reported in persons in column G of each matching sheet.
    names = ("Табл. 4 Все население", "Табл. 4 Городское население", "Табл. 4 Сельское население")
    extra = ("sb-ru:arkhangelsk@without-nao",) if subjects > municipal_subjects else ()
    return Edition(sheet, 8, codes, names[0], 9, (regional_member, municipal_member),
                   subjects, names, extra)


# The 2012 municipal sheet also has Tyumen excluding its autonomous areas.
LAYOUTS = {
    (BULLETIN, "2012"): Edition("Табл. 35", 8, False,
        members=("mun_obr2012/МуницОбр2012/Tabl-35-12.xls",), subject_rows=84),
    (BULLETIN, "2013"): _balance("Табл.33", False,
        "mun_obr2013/Gorod2013-Sity/Tabl-04-12.xls",
        "mun_obr2013/Gorod2013-Sity/Tabl-33-13.xls", 85, 84),
    (BULLETIN, "2014"): _balance("Табл.33", False,
        "mun_obr2014/Gorod2014-Site/Tabl-04-14.xls",
        "mun_obr2014/Gorod2014-Site/Табл-33-14.xls", 85, 84),
    (BULLETIN, "2015"): _balance("Табл.34", False,
        "mun_obr2015/Gorod2015_Site/Tabl-04-15.xls",
        "mun_obr2015/Gorod2015_Site/Tabl-34-15.xls", 87, 86),
    (BULLETIN, "2016"): _balance("Табл.36", True,
        "mun_obr2016/Gorog2016_Site/Tabl-04-16.xls",
        "mun_obr2016/Gorog2016_Site/Tabl-36-16.xls", 87, 86),
    (BULLETIN, "2017"): _balance("Табл.36", True,
        "mun_obr2017/Gorod2017_Site/Tabl-04-17.xls",
        "mun_obr2017/Gorod2017_Site/Tabl-36-17.xls", 87, 87),
    (BULLETIN, "2018"): Edition("Табл.26", 8, True, "Табл. 1", 7,
        ("mun_obr2018/Tabl-01-18.xls", "mun_obr2018/Tabl-26-18.xlsx")),
    (BULLETIN, "2019"): Edition("Табл.26", 8, True, "Табл. 1", 7,
        ("mun_obr2019/Tabl-01-19.xls", "mun_obr2019/Tabl-26-19.xlsx")),
    (BULLETIN, "2020"): Edition("Табл. 25", 8, True, "Табл. 1", 7,
        ("mun_obr2020/Tabl-01-20.xls", "mun_obr2020/Tabl-25-20.xlsx")),
    (BULLETIN, "2021"): Edition("Табл._27", 8, True, "Табл. 1", 6,
        ("Gorod2021/Tabl-01-21.xls", "Gorod2021/Tabl-27-21.xlsx")),
    (BULLETIN, "2022"): Edition("Таб_27", 9, False, "Таб_1", 6),
    (BULLETIN, "2023"): Edition(MO, 9, False, "Таб_1", 6),
    (BULLETIN, "2024"): Edition(MO, 8, True, "Таб_1", 6),
    (OPERATIONAL, "2020"): Edition("Численность по МО", 8, True),
    (OPERATIONAL, "2021"): Edition(MO, 8, True),
    (OPERATIONAL, "2022"): Edition(MO, 8, True),
    (OPERATIONAL, "2023"): Edition(MO, 8, False),
    (OPERATIONAL, "2024"): Edition(MO, 9, True),
    (OPERATIONAL, "2025"): Edition(MO, 9, True),
}


def candidate(filename):
    name = unquote(filename)
    match = re.fullmatch(r"BUL_MO_([0-9]{4})\.(?:xlsx|zip|rar)", name, re.I)
    if match:
        return BULLETIN, match[1]
    match = re.fullmatch(r"Chisl_MO_01-01-([0-9]{4})\.xlsx", name, re.I)
    if match:
        return OPERATIONAL, match[1]
    legacy = re.fullmatch(r"Сhisl_MO_01-01-(2020|2021|2024|2025)\.xlsx", name, re.I)
    if legacy:
        return OPERATIONAL, legacy[1]
    if name in {"chisl_МО_Site_01-01-2022.xlsx", "chisl_MO_Site_01-01-2023.xlsx"}:
        return OPERATIONAL, name[-9:-5]
    return None


def native(route, filename):
    target = route.publication_id.removesuffix(".publications")
    if target in CHANNELS and route.asset_id == ASSETS[target]:
        match = candidate(filename)
        return match[1] if match and match[0] == target else None
    return None


def carrier_name(target, issue, fmt):
    return f"BUL_MO_{issue}.{fmt}" if target == BULLETIN else f"Chisl_MO_01-01-{issue}.xlsx"
