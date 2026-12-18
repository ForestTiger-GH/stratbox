"""Physical rows, stable geographic roles and individual population cells."""
from datetime import date
from decimal import Decimal, InvalidOperation
from itertools import groupby
import re

from stratbox.domains.rosstat.common.population.editions import BULLETIN
from stratbox.domains.rosstat.common.population.records import COMPONENTS, MEANS, canonical, row_key
from stratbox.domains.rosstat.methods.population.books import require, value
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


def municipal_kind(label, empty):
    key = " ".join(label.casefold().split())
    if empty and (key.endswith(":") or key.startswith(("в том числе", "из них", "внутригородские районы"))):
        return "section"
    if "муниципальный район" in key or key.startswith("муниципальный район "):
        return "district"
    if "городской округ" in key or "муниципальный округ" in key:
        return "borough"
    if "сельское поселение" in key or "городское поселение" in key:
        return "settlement"
    if re.match(r"^(г\.?|город) ", key):
        return "city"
    if key.startswith(("итого", "всего")):
        return "subtotal"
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


def record(origin, cells, number, label, kind, match, first_column, *, annual=False):
    row = dict(origin, source_row=number, source_label=label, row_kind=kind,
               region_id=match.row_id if match else "", perimeter=match.perimeter_id if match else "")
    row["row_id"] = row_key(row)
    emissions = COMPONENTS + (MEANS if annual else ()) if kind != "section" else ()
    evidence, flags = {}, set()
    for column, key in enumerate(emissions, first_column):
        item = component(cells.get(column), chr(column + 64) + str(number))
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


def regional_rows(sheet, origin, edition, writer):
    controls, subjects = [], {}
    for number, cells in source_rows(sheet, edition.start):
        label = value(cells.get(1))
        if not any(value(cells.get(col)).strip() for col in range(2, 8)):
            continue
        key = label.casefold().replace("p", "р").strip(" *")
        kind = ("country" if key == "российская федерация" else
                "district_total" if "федеральный округ" in key else "subject")
        match = territory(label, origin["issue_id"], regional=True) if kind == "subject" else None
        row = record(origin, cells, number, label, kind, match, 2, annual=True)
        if kind != "subject":
            controls.append(row)
        else:
            require(match and match.row_id not in subjects, "rosstat.population_selection_incomplete")
            subjects[match.row_id] = row
            writer.add(row)
    independent = [r for r in subjects.values() if not r["perimeter"].startswith("with-")]
    countries = [r for r in controls if r["row_kind"] == "country"]
    require(len(subjects) == 87 and len(independent) == 85 and len(controls) == 9
            and len(countries) == 1, "rosstat.population_selection_incomplete")
    totals = {}
    for key in COMPONENTS + MEANS:
        if countries[0][key] and all(r[key] for r in independent):
            delta = sum(int(r[key]) for r in independent) - int(countries[0][key])
            totals[key] = delta
            if delta:
                writer.findings["national_total_mismatch"] += 1
        else:
            totals[key] = None
            writer.findings["national_total_unavailable"] += 1
    return subjects, controls, totals


def municipal_rows(sheet, origin, edition, writer, regional_writer, subjects, checkpoint):
    start = 3 if edition.codes else 2
    region = parent = section = ""
    parent_code = ""
    seen, differences = set(), []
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
        kind = "subject" if match else municipal_kind(label, empty)
        row = record(origin, cells, number, label, kind, match, start)
        if match:
            require(match.row_id not in seen, "rosstat.population_selection_incomplete")
            seen.add(match.row_id)
            if edition.regional:
                reference = subjects.get(match.row_id)
                changed = [key for key in COMPONENTS if not reference or
                           (row[key], row[key + "_status"]) != (reference[key], reference[key + "_status"])]
                if changed:
                    differences.append(dict(region=match.row_id, regions=reference and reference["source_row"],
                                            municipalities=number, fields=changed))
            else:
                regional_writer.add(row)
            region, parent, parent_code, section = number, "", "", ""
        if kind == "section":
            section, parent, parent_code = label, "", ""
        if kind in {"district", "borough"}:
            parent, parent_code, section = number, code, ""
        # A previous row alone does not establish a parent. Require a compatible code prefix.
        nested = (kind in {"settlement", "city"} and parent and parent_code.isdigit()
                  and len(parent_code) == 10 and code.isdigit()
                  and ((kind == "city" and len(code) > 10 and code.startswith(parent_code))
                       or (kind == "settlement" and code.startswith(parent_code[:5]))))
        writer.add(dict(row, code_system="TERSON-MO" if edition.codes else "", source_code=code,
                        region_source_row="" if match else region,
                        parent_source_row=parent if nested else "", section_label=section))
    require(len(seen) == edition.subject_rows and (not subjects or seen == set(subjects)),
            "rosstat.population_selection_incomplete")
    return differences
