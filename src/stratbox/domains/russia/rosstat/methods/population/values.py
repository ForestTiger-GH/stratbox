"""Physical rows, stable geographic roles and individual population cells."""
from datetime import date
from decimal import Decimal, InvalidOperation
from itertools import groupby
import json
import re

from stratbox.domains.russia.rosstat.common.population.editions import BULLETIN
from stratbox.domains.russia.rosstat.common.population.records import COMPONENTS, MEANS, canonical, row_key
from stratbox.domains.russia.rosstat.methods.population.books import require, value
from stratbox.shared.reference.geography.regional import resolve_region


def source_rows(sheet, first):
    for number, group in groupby(sheet.cells, lambda c: c.row):
        if number >= first:
            yield number, {cell.column: cell for cell in group}


# Abbreviations in the 2018 regional table are scoped to that physical source.
_REGIONAL_2018 = {
    "Архангельская область включая Ненецкий авт. округ": "sb-ru:arkhangelsk@with-nao",
    "Архангельская область без Ненецкого авт. округа": "sb-ru:arkhangelsk@without-nao",
    "Ненецкий авт. округ": "sb-ru:nenets@subject",
    "Тюменская область включая авт. округа": "sb-ru:tyumen@with-khmao-yanao",
    "Тюменская область без авт. округов": "sb-ru:tyumen@without-khmao-yanao",
    "Ханты-Мансийский авт. округ": "sb-ru:khanty-mansi@subject",
    "Ямало-Ненецкий авт. округ": "sb-ru:yamal-nenets@subject",
}


def territory(label, issue, *, regional=False):
    """Use one alias family for the shared Rosstat geography, retaining the actual carrier elsewhere."""
    name = " ".join(label.strip(" *").split())
    key = name.casefold()
    if name == "Тюменская область без автономных округов":
        name = "sb-ru:tyumen@without-khmao-yanao"
    elif key.startswith("г. севастополь - город федерального значения"):
        name = "г. Севастополь"
    elif key.startswith("ханты-мансийский автономный округ") and key.endswith("югра"):
        name = "Ханты-Мансийский автономный округ — Югра"
    elif key == "республика северная осетия-алания":
        name = "Республика Северная Осетия — Алания"
    role = "subject"
    if key.startswith(("архангельская область", "тюменская область")):
        if "без " in key or "кроме " in key:
            role = "exclusive"
        elif "включая " in key or regional:
            role = "inclusive"
        else:
            return None
    if regional and name == "Архангельская область включая Ненецкий автономный округ":
        name = "sb-ru:arkhangelsk@with-nao"
    if regional and issue == "2018":
        name = _REGIONAL_2018.get(name, name)
    if not regional and issue in {"2014", "2015"}:
        name = name.removeprefix("Город федерального значения - ")
    early_city = (issue, name) in {
        ("2012", "г. Москва"), ("2012", "г. Санкт-Петербург"), ("2013", "г. Москва"),
    }
    if not regional and not early_city and key.startswith(("г ", "г. ")) and "федерального значения" not in key:
        return None
    result = resolve_region(name, source=BULLETIN, as_of=date(int(issue), 1, 1), role=role)
    return result if result.row_id else None


# Classification aliases only. Output names and evidence retain publisher spelling.
_PUBLISHED_SPELLINGS = {
    "муниипальный": "муниципальный", "мунципальный": "муниципальный",
    "муиципальный": "муниципальный", "селькое": "сельское",
    "посление": "поселение", "поселегие": "поселение",
    "cельское": "сельское",  # initial Latin c
}
_SHORT_DISTRICTS = frozenset({
    "заводской", "ленинский", "октябрьский", "старопромысловский", "правобережный",
    "падунский", "центральный", "демский", "калининский", "кировский", "орджоникидзевский",
    "советский", "железнодорожный", "киевский", "промышленный",
})


def municipal_kind(label, empty):
    key = " ".join(_PUBLISHED_SPELLINGS.get(word, word)
                   for word in label.casefold().replace("ё", "е").split())
    if empty and (key.endswith(":") or key.startswith(("в том числе", "из них", "внутригородские районы"))):
        return "section"
    if key.startswith(("итого", "всего", "в том числе", "из них")):
        return "subtotal"
    if "межселенн" in key:
        return "inter_settlement"
    if "внутригородск" in key or "внутригородское муниципальное образование" in key:
        return "intra_city"
    if (key == "коми-пермяцкий округ" or "территория с особым статусом" in key
            or key.startswith("муниципальные образования территории с особым статусом")
            or key.startswith("бежтинский участок")):
        return "territorial_group"
    if "муниципальный район" in key or key == "муниципальный чукотский район":
        return "district"
    if "городской округ" in key or "муниципальный округ" in key:
        return "borough"
    if ("сельское поселение" in key or "городское поселение" in key
            or key.startswith("сельское национальное юкагирское поселение ")
            or key in {"вышетравинское сельское население", "большемордовско-пошатское сельское посел."}
            or key.endswith((" сельсовет", " сельс. муниципальное образование", " городское муниципальное образование",
                             " сельское муниципальное образование"))):
        return "settlement"
    # Some releases close the abbreviation with a full stop and omit the space.
    if (re.match(r"^(?:г\.|п\.|пгт\.|р\.п\.)\s*[а-яё]", key)
            or key.startswith(("п ", "пос. ", "населенный пункт ", "н.п. ", "нп "))
            or key in {"пгг. синдор", "птг. тальменка", "гсимферополь"}):
        return "locality"
    if re.match(r"^(г\.?|город|п\.?\s*г\.?\s*т\.?|р\.?\s*п\.?|рабочий пос[её]лок|"
                r"пос[её]лок городского типа|пос[её]лок|село|деревня|станица)\s", key):
        return "locality"
    return "unknown"


def component(cell, coordinate):
    raw = value(cell).strip()
    reason, result = "", ""
    if cell is None:
        status = "missing"
    elif not raw and cell.formula is None:
        status = "blank"
    elif raw in {"-", "–", "—"}:
        status = "dash"
    else:
        try:
            number = Decimal(raw.replace("\xa0", "").replace(" ", "").replace(",", "."))
            if (not number.is_finite() or number < 0 or number.adjusted() > 12
                    or "%" in cell.number_format):
                raise InvalidOperation
        except (ValueError, InvalidOperation):
            status, reason = "unparsed", "invalid_person_count"
        else:
            if number != number.to_integral_value():
                status, reason = "unparsed", "non_integral_person"
            else:
                status, result = "reported", str(int(number))
    proof = dict(cell=coordinate, status=status, value=result)
    if cell is not None:
        proof.update(kind=cell.kind, format=cell.number_format, fidelity=cell.evidence_kind,
                     token=None if cell.evidence_kind == "decoded_binary" else cell.raw_token,
                     decoded=value(cell), formula=cell.formula)
    if reason:
        proof["reason"] = reason
    return proof


def record(origin, cells, number, label, kind, match, first_column, *, annual=False, balance_sheets=()):
    row = dict(origin, source_row=number, source_label=label, row_kind=kind,
               region_id=match.row_id if match else "", perimeter=match.perimeter_id if match else "")
    row["row_id"] = row_key(row)
    emissions = COMPONENTS + (MEANS if annual else ()) if kind != "section" else ()
    evidence, flags = {}, set()
    for column, key in enumerate(emissions, first_column):
        address = "G" if balance_sheets else chr(column + 64)
        item = component(cells.get(column), address + str(number))
        if balance_sheets:
            item["sheet"] = balance_sheets[column - first_column]
        evidence[key] = item
        row[key], row[key + "_status"] = item["value"], item["status"]
        if item.get("reason"):
            flags.add(item["reason"])
    if annual:
        year = int(origin["issue_id"]) - 1
        row.update(average_start=f"{year}-01-01", average_end=f"{year}-12-31")
    for group, flag in ((COMPONENTS, "component_mismatch"), (MEANS, "mean_component_mismatch")):
        if all(row.get(key + "_status") == "reported" for key in group):
            total, urban, rural = (int(row[key]) for key in group)
            if total != urban + rural:
                flags.add(flag)
                evidence[group[0]]["difference"] = total - urban - rural
    return dict(row, cell_evidence=canonical(evidence), quality_flags=canonical(sorted(flags)))


def _regional_source(sheets, edition):
    if not edition.balance_sheets:
        yield from source_rows(sheets[edition.regional], edition.start)
        return
    tables = [dict(source_rows(sheets[name], edition.start)) for name in edition.balance_sheets]
    positions = [{n for n, cells in table.items() if value(cells.get(7)).strip()} for table in tables]
    require(positions[0] == positions[1] == positions[2], "rosstat.population_selection_incomplete")
    for number in sorted(positions[0]):
        rows = [table[number] for table in tables]
        require(len({value(row.get(1)).strip() for row in rows}) == 1,
                "rosstat.population_selection_incomplete")
        yield number, {1: rows[0][1], 2: rows[0][7], 3: rows[1][7], 4: rows[2][7]}


def regional_rows(sheets, origin, edition, writers):
    controls, subjects = [], {}
    for number, cells in _regional_source(sheets, edition):
        label = value(cells.get(1))
        if not any(value(cells.get(col)).strip() for col in range(2, 8)):
            continue
        key = label.casefold().replace("p", "р").strip(" *")
        kind = ("country" if key == "российская федерация" else
                "country_subset" if key == "российская федерация без крымского федерального округа" else
                "district_total" if "федеральный округ" in key else "subject")
        match = territory(label, origin["issue_id"], regional=True) if kind == "subject" else None
        row = record(origin, cells, number, label, kind, match, 2, annual=edition.annual,
                     balance_sheets=edition.balance_sheets)
        if kind != "subject":
            controls.append(row)
        else:
            require(match and match.row_id not in subjects, "rosstat.population_selection_incomplete")
            subjects[match.row_id] = row
            for writer in writers.values():
                writer.add(row)
    independent = [r for r in subjects.values() if not r["perimeter"].startswith("with-")]
    countries = [r for r in controls if r["row_kind"] == "country"]
    expected_controls = {"2015": 11, "2016": 10}.get(origin["issue_id"], 9)
    require(len(subjects) == edition.subject_rows and len(independent) == edition.subject_rows - 2
            and len(controls) == expected_controls
            and len(countries) == 1, "rosstat.population_selection_incomplete")
    totals = {}
    for key in COMPONENTS + (MEANS if edition.annual else ()):
        if countries[0][key] and all(r[key] for r in independent):
            delta = sum(int(r[key]) for r in independent) - int(countries[0][key])
            totals[key] = delta
        else:
            totals[key] = None
        writer = writers.get("averages" if key in MEANS else "regions")
        if writer and totals[key] != 0:
            writer.findings["national_total_unavailable" if totals[key] is None else "national_total_mismatch"] += 1
    return subjects, controls, totals


class Hierarchy:
    """Track physical blocks independently of presentation order and selected outputs."""

    def __init__(self, writers, issue, *, mapping_evidence=False):
        self.writers, self.issue = writers, issue
        self.mapping = [] if mapping_evidence else None
        self.blocks, self.current = {}, []
        self.region = self.parent = self.settlement = self.section = ""
        self.previous_area = self.city_block = self.federal_parent = ""
        self.qualifiers = []
        self.counts = dict(input_rows=0, subject_rows=0, controls=0, duplicates=0,
                           municipalities=0, localities=0, unresolved=0, nonempty_totals=0)
        self.exceptions = {}
        self.examples = []
        self.unknown = []

    def finish_block(self):
        if not self.region:
            return
        signature = tuple(self.current)
        if self.region in self.blocks:
            require(self.blocks[self.region] == signature, "rosstat.population_selection_incomplete")
            self.counts["duplicates"] += len(signature)
        self.blocks[self.region] = signature
        self.current = []

    def add(self, row, code=""):
        kind = row["row_kind"]
        self.counts["input_rows"] += 1
        if row.get("total_status") in {"reported", "unparsed"}:
            self.counts["nonempty_totals"] += 1
        flags = json.loads(row["quality_flags"])
        for flag in flags:
            self.exceptions[flag] = self.exceptions.get(flag, 0) + 1
        if flags and len(self.examples) < 20:
            self.examples.append((row["source_row"], row["source_label"], code, flags))
        if kind == "subject":
            self.finish_block()
            self.region = row["region_id"]
            self.parent = self.settlement = self.section = ""
            self.previous_area = self.city_block = self.federal_parent = ""
            self.counts["subject_rows"] += 1
            return
        label = " ".join(row["source_label"].split()).replace("/", "∕")
        if kind in {"section", "subtotal"} or not any(row.get(k + "_status") in {"reported", "unparsed"}
                                                      for k in COMPONENTS):
            self.counts["controls"] += 1
            # The district heading is a subdivision of the preceding city.
            # A zero in its rural cell can make it a subtotal instead of a section.
            if re.fullmatch(r"(?:в том числе )?(?:муниципальные образования[- ]+)?(?:внутри)?городские (?:районы|округа)"
                            r"(?: в составе городского округа)?:?", label.casefold()):
                self.city_block = self.previous_area
                self.parent = self.settlement = ""
            elif kind == "section":
                self.city_block = ""
                self.section = label
                self.parent = self.settlement = ""
            return
        require(self.region and label, "rosstat.population_selection_incomplete")
        key = label.casefold()
        # Moscow and St Petersburg publish an administrative group followed
        # by its intracity municipalities. Even a city name inside that group
        # is a municipal record, independent of the usual locality prefix.
        group = ((self.region == "sb-ru:moscow@subject" and key.endswith(" округ")
                  and not key.startswith("муниципальный округ "))
                 or (self.region == "sb-ru:saint-petersburg@subject"
                     and (key.endswith(" район") or (key.startswith("муниципальные образования ")
                                                    and key.endswith(" района")))))
        if group:
            self.federal_parent = label
            kind = "district"
        elif self.federal_parent:
            self.parent = self.federal_parent
            kind = "intra_city"
        elif self.region == "sb-ru:amur@subject" and key == "благовещенский район":
            kind = "district"
        elif (self.region in {"sb-ru:irkutsk@subject", "sb-ru:sverdlovsk@subject"}
              and (key.startswith("муниципальное образование ") or key.endswith(" муниципальное образование"))
              and kind in {"unknown", "settlement"} and "сельское" not in key):
            kind = "municipal_area"
        elif kind == "unknown" and re.fullmatch(r"[0-9]{15}", code):
            if key.startswith(("гп ", "пгт")) or (
                    key == "балаклава" and self.region == "sb-ru:sevastopol@subject"):
                kind = "locality"
        # The 2012 Ryazan release places four districts after the named city
        # without the subdivision heading used in later releases.
        if (self.region == "sb-ru:ryazan@subject" and self.issue == "2012"
                and self.previous_area == "г. Рязань" and key == "железнодорожный район"):
            self.city_block = self.previous_area
        if row["row_kind"] != kind:
            row = dict(row, row_kind=kind)
        role = "localities" if kind in {"city", "locality"} else "municipalities"
        self.previous_area = label
        if self.city_block and (kind != "unknown" or not (
                re.search(r"(?:^|\s)(район|округ)(?:\s|$)", key)
                or key in _SHORT_DISTRICTS
                or re.fullmatch(r"[0-9]{5}3[0-9]{2}0011000", code))):
            self.city_block = ""
        if self.city_block:
            kind = "intra_city"
            row = dict(row, row_kind=kind)
            names = (self.city_block, label)
        elif kind in {"district", "borough", "territorial_group", "municipal_area"}:
            self.parent, self.settlement = label, ""
            names = (label,)
        elif role == "localities":
            names = (self.parent, self.settlement, label)
        else:
            names = (self.parent, label)
            self.settlement = label if kind == "settlement" else ""
        if kind == "unknown":
            self.counts["unresolved"] += 1
            if len(self.unknown) < 20:
                self.unknown.append((row["source_row"], self.region, self.parent, label, code))
        # Two unnumbered homonyms in the 2013 bulletin disagree. The two
        # Inkerman rows in 2021 have different published codes. Retain both
        # observations in each case without inventing territorial equivalence.
        key = self.issue, self.region, label
        qualifier = ""
        if (key == ("2013", "sb-ru:adygea@subject", "Хакуринохабльское сельское поселение")
                and row["source_row"] in (73, 74) and not code):
            qualifier = f'строка {row["source_row"]}'
        elif (self.issue == "2021" and label.endswith("город Инкерман")
              and code in ("6736500000", "673650000011000")):
            names = (label,)
            qualifier = "код " + code
        name = " / ".join(n for n in names if n)
        if qualifier:
            name += " [" + qualifier + "]"
            self.qualifiers.append(dict(region=self.region, row=row["source_row"], label=label, code=code))
        self.current.append((kind, name, code, tuple((row[k], row[k + "_status"]) for k in COMPONENTS)))
        if self.region in self.blocks:
            return
        self.counts[role] += 1
        if role in self.writers:
            self.writers[role].add(dict(row, region_id=self.region, qualified_name=name))
            if self.mapping is not None:
                # A period-local source key. Preserve text verbatim, including leading zeroes.
                self.mapping.append(dict(channel=row["publication_channel"], date=row["as_of_date"],
                    region_id=self.region, role=role, kind=kind, path=name, sheet=row["source_sheet"],
                    source_row=row["source_row"], source_code=code, code_system="TERSON-MO" if code else "",
                    row_id=row["row_id"]))

    def finish(self):
        self.finish_block()
        counts = self.counts
        require(counts["input_rows"] == sum(counts[k] for k in
                ("subject_rows", "controls", "duplicates", "municipalities", "localities")),
                "rosstat.population_selection_incomplete")
        report = dict(counts=counts, findings=self.exceptions, examples=self.examples, unresolved=self.unknown)
        if self.qualifiers:
            report["qualified_homonyms"] = self.qualifiers
        if self.mapping is not None:
            report["mapping"] = self.mapping
        return report


def municipal_rows(sheet, origin, edition, hierarchy, regional_writer, subjects, checkpoint):
    start = 3 if edition.codes else 2
    seen, differences = {}, []
    for number, cells in source_rows(sheet, edition.first):
        if number % 128 == 0:
            checkpoint()
        label = value(cells.get(start - 1))
        code = value(cells.get(1)) if edition.codes else ""
        empty = not any(value(cells.get(column)).strip() for column in range(start, start + 3))
        if not label.strip() and empty:
            continue
        if empty and label.lstrip().startswith(("*", "Примечание", "Источник:")):
            continue
        match = territory(label, origin["issue_id"]) if not empty else None
        if not match and hierarchy is None:
            continue
        kind = "subject" if match else municipal_kind(label, empty)
        row = record(origin, cells, number, label, kind, match, start)
        if match:
            signature = tuple((row[k], row[k + "_status"]) for k in COMPONENTS)
            repeated = match.row_id in seen
            if repeated:
                require(seen[match.row_id] == signature and
                        all(status == "reported" for _, status in signature),
                        "rosstat.population_selection_incomplete")
            seen[match.row_id] = signature
            if subjects:
                reference = subjects.get(match.row_id)
                changed = [key for key in COMPONENTS if not reference or
                           (row[key], row[key + "_status"]) != (reference[key], reference[key + "_status"])]
                if changed:
                    differences.append(dict(region=match.row_id, regions=reference and reference["source_row"],
                                            municipalities=number, fields=changed))
            elif regional_writer and not repeated:
                regional_writer.add(row)
        if hierarchy:
            hierarchy.add(row, code)
    require(len(seen) == edition.subject_rows - len(edition.regional_only)
            and (not subjects or set(seen) == set(subjects).difference(edition.regional_only)),
            "rosstat.population_selection_incomplete")
    return differences
