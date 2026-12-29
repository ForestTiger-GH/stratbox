"""Decode the publisher's cached workbook values and territorial structure."""

from __future__ import annotations
from stratbox.shared.errors import StratboxValueError

from datetime import date

import re

from stratbox.core.formats.archives.members import ArchiveLimits, open_zip
from stratbox.core.formats.xml import XmlError, parse_xml
from stratbox.domains.russia.cbr.methods.tables.service_network.territorial_offices.representation import count_label, serialize


XML = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"


PKGREL = "{http://schemas.openxmlformats.org/package/2006/relationships}"


LIMIT_XLSX = 8_000_000


LIMIT_UNPACKED = 30_000_000


LIMIT_CELLS = 80_000


MAX_WIDTH = 16_384
MAX_ROW = 1_048_576


class CaptureError(StratboxValueError):
    pass


class AmbiguousBlock(CaptureError):
    def __init__(self, candidates: tuple[tuple[str, int, int], ...]):
        self.candidates = candidates
        super().__init__('cbr.service_network.xlsx_national_total_ambiguous')


def require(ok, reason):
    if not ok:
        raise CaptureError(reason)


def clean(value):
    result = re.sub(r"\s+", " ", value).strip()
    require(
        "\ufffd" not in result
        and not any(ord(c) < 32 or 127 <= ord(c) <= 159 for c in result),
        'cbr.service_network.invalid_text',
    )
    return result


def colnum(ref):
    letters = re.fullmatch(r"([A-Z]{1,3})[1-9][0-9]{0,6}", ref)
    require(letters is not None, 'cbr.service_network.xlsx_cell_reference')
    n = 0
    for ch in letters[1]:
        n = n * 26 + ord(ch) - 64
    require(1 <= n <= MAX_WIDTH, 'cbr.service_network.xlsx_column_limit')
    return n


def xlsx_rows(blob, *, budget=None, checkpoint=None):
    require(len(blob) <= LIMIT_XLSX and blob[:2] == b"PK", 'cbr.service_network.xlsx_not_zip')
    limits = ArchiveLimits(250, LIMIT_UNPACKED, LIMIT_UNPACKED, LIMIT_XLSX)
    with open_zip(blob, limits, budget=budget) as archive:
        return _xlsx_rows(archive, budget=budget, checkpoint=checkpoint)


def _xml(archive, name, budget):
    if budget is not None:
        budget.check("decoded_bytes", archive.getinfo(name).file_size)
    try:
        return parse_xml(archive.read(name), budget=budget)
    except XmlError as error:
        code = 'cbr.service_network.xlsx_dtd_unsupported' if error.code == "xml.dtd_forbidden" else 'cbr.service_network.xlsx_xml_invalid'
        raise CaptureError(code) from error


def _header_columns(tree, previous, candidates, columns, territory_column):
    groups = {}
    for item in tree.iter(XML + "mergeCell"):
        ref = item.get("ref", "")
        match = re.fullmatch(r"([A-Z]{1,3})([1-9][0-9]{0,6}):([A-Z]{1,3})([1-9][0-9]{0,6})", ref)
        require(match is not None, 'cbr.service_network.xlsx_bad_merge_range')
        first_col = colnum(match[1] + match[2])
        last_col = colnum(match[3] + match[4])
        first_row, last_row = int(match[2]), int(match[4])
        require(first_col <= last_col and first_row <= last_row <= MAX_ROW, 'cbr.service_network.xlsx_bad_merge_range')
        anchor = previous.get(first_row, {}).get(first_col)
        if not anchor or first_col <= territory_column <= last_col:
            continue
        selected = [col for col in columns if first_col <= col <= last_col]
        if len(selected) < 2:
            continue
        candidates.setdefault(first_row, previous[first_row])
        for col in selected:
            require((first_row, col) not in groups, 'cbr.service_network.xlsx_overlapping_headers')
            groups[first_row, col] = anchor
    return groups


def _xlsx_rows(z, *, budget=None, checkpoint=None):
    files = set(z.namelist())
    require(
        "xl/workbook.xml" in files and "xl/_rels/workbook.xml.rels" in files,
        'cbr.service_network.xlsx_missing_workbook',
    )
    shared = []
    if "xl/sharedStrings.xml" in files:
        ss = _xml(z, "xl/sharedStrings.xml", budget)
        for item in ss.findall(XML + "si"):
            shared.append("".join(n.text or "" for n in item.iter(XML + "t")))
    relations = _xml(z, "xl/_rels/workbook.xml.rels", budget)
    relmap = {}
    relation_ids = set()
    for relationship in relations.findall(PKGREL + "Relationship"):
        key = relationship.get("Id")
        target = relationship.get("Target")
        require(key and key not in relation_ids and target, 'cbr.service_network.xlsx_bad_relation_id')
        relation_ids.add(key)
        if relationship.get("TargetMode") != "External":
            relmap[key] = target
    wb = _xml(z, "xl/workbook.xml", budget)
    sheets = wb.find(XML + "sheets")
    require(sheets is not None, 'cbr.service_network.xlsx_no_sheets')
    out = []
    count = 0
    for sh in sheets.findall(XML + "sheet"):
        name = clean(sh.get("name") or "")
        require(name and "\n" not in name, 'cbr.service_network.xlsx_bad_sheet_name')
        relation = relmap.get(sh.get(REL + "id"), "")
        require(
            relation
            and not relation.startswith(("http:", "https:"))
            and ".." not in relation.split("/"),
            'cbr.service_network.xlsx_bad_sheet_relation',
        )
        target = relation.lstrip("/") if relation.startswith("/") else "xl/" + relation
        require(target in files, 'cbr.service_network.xlsx_missing_sheet')
        if checkpoint is not None:
            checkpoint()
        tree = _xml(z, target, budget)
        sheetdata = tree.find(XML + "sheetData")
        if sheetdata is None:
            continue
        data = []
        formulas = {}
        seen_rows = set()
        for r in sheetdata.findall(XML + "row"):
            rid = int(r.get("r", "0"))
            require(1 <= rid <= MAX_ROW, 'cbr.service_network.xlsx_row_limit')
            require(rid not in seen_rows, 'cbr.service_network.xlsx_duplicate_row')
            seen_rows.add(rid)
            if checkpoint is not None:
                checkpoint()
            cells = {}
            seen_cols = set()
            for c in r.findall(XML + "c"):
                count += 1
                if budget is not None:
                    budget.charge("cells", 1)
                require(count <= LIMIT_CELLS, 'cbr.service_network.xlsx_cell_limit')
                ref = c.get("r", "")
                column = colnum(ref)
                require(int(ref.lstrip("ABCDEFGHIJKLMNOPQRSTUVWXYZ")) == rid, 'cbr.service_network.xlsx_cell_reference')
                require(column not in seen_cols, 'cbr.service_network.xlsx_duplicate_cell')
                seen_cols.add(column)
                kind = c.get("t", "n")
                v = c.find(XML + "v")
                formula = c.find(XML + "f")
                if formula is not None:
                    # Preserve the publisher's cached value, NEVER evaluate the formula.
                    formulas[(rid, column)] = {
                        "formula": formula.text or "",
                        "attributes": dict(sorted(formula.attrib.items())),
                        **({"cache_missing": True} if v is None or v.text is None else {}),
                    }
                if kind == "inlineStr":
                    x = c.find(XML + "is")
                    value = (
                        ""
                        if x is None
                        else "".join(t.text or "" for t in x.iter(XML + "t"))
                    )
                elif kind == "s":
                    require(v is not None and v.text is not None, 'cbr.service_network.xlsx_bad_string_id')
                    index = int(v.text)
                    require(0 <= index < len(shared), 'cbr.service_network.xlsx_bad_string_id')
                    value = shared[index]
                elif kind in ("n", "str", "d"):
                    value = "" if v is None or v.text is None else v.text
                elif kind == "b":
                    require(v is not None and v.text in ("0", "1"), 'cbr.service_network.xlsx_bad_boolean')
                    value = "TRUE" if v.text == "1" else "FALSE"
                elif kind == "e":
                    value = ""
                    formulas.setdefault((rid, column), {})["error_value"] = True
                else:
                    raise CaptureError('cbr.service_network.xlsx_unsupported_type')
                value = clean(value)
                if value:
                    cells[column] = value
            if cells:
                data.append((rid, cells))
        if data:
            out.append((name, data, formulas, tree))
    return out


def is_quantitative(value):
    return re.fullmatch(r"[+-]?\d+(?:[.,]\d+)?", value) is not None


def is_district_label(value):
    # The source's generic grouping label, not a hardcoded district name list.
    return "федеральный округ" in value.casefold()


def last_district_boundary(data, district_index, territory_col, indicator_cols):
    """Resolve the end of the last district without assigning trailing regions to it.

    The publication may append territories outside the preceding federal district.
    Reconcile the published district subtotal against its following rows. This
    only determines extraction grouping; it does not alter any published value.
    """
    district = data[district_index][1]
    following = data[district_index + 1 :]
    require(following, 'cbr.service_network.xlsx_final_district_empty')
    comparable = [
        c
        for c in indicator_cols
        if district.get(c, "").isascii()
        and district.get(c, "").isdecimal()
        and all(
            cells.get(c, "").isascii() and cells.get(c, "").isdecimal()
            for _, cells in following
        )
    ]
    require(len(comparable) >= 2, 'cbr.service_network.xlsx_final_district_balance_unknown')
    targets = {c: int(district[c]) for c in comparable}
    totals = {c: 0 for c in comparable}
    matches = []
    for offset, (_, cells) in enumerate(following, start=1):
        for c in comparable:
            totals[c] += int(cells[c])
        if totals == targets:
            matches.append(district_index + offset)
    require(len(matches) == 1, 'cbr.service_network.xlsx_final_district_balance_ambiguous')
    return matches[0]


def is_column_number_guide(cells):
    """Recognize Excel's technical column numbering, even when codes skip values.

    Official publications sometimes number their final visible column as 9
    after 1..5, because former office categories were consolidated. Those
    technical ordinals must never be appended to published CSV headings.
    """
    if len(cells) < 3:
        return False
    numbered = [v for _, v in sorted(cells.items())]
    if not all(v.isascii() and v.isdecimal() for v in numbered):
        return False
    codes = [int(v) for v in numbered]
    return codes[0] == 1 and all(a < b for a, b in zip(codes, codes[1:]))


def convert_xlsx(
    blob: bytes | None, *, return_formula_lineage=False, expected_date: date | None = None,
    sheet_name: str | None = None, national_row: int | None = None,
    last_row: int | None = None,
    budget=None, checkpoint=None, evidence=None, decoded_sheets=None,
):
    """Keep only the published table and attach source-derived district context."""
    if blob is None and decoded_sheets is None:
        raise StratboxValueError("cbr.office_decoded_workbook_required")
    sheets = xlsx_rows(blob, budget=budget, checkpoint=checkpoint) if decoded_sheets is None else decoded_sheets
    starts = [
        (sheet, rows, formulas, tree, i, k)
        for sheet, rows, formulas, tree in sheets
        if sheet_name is None or sheet == sheet_name
        for i, (_, cells) in enumerate(rows)
        for k, value in cells.items()
        if "российская федерация" in value.casefold()
        and sum(is_quantitative(v) for v in cells.values()) >= 2
    ]
    selected = [item for item in starts if national_row is None or item[1][item[4]][0] == national_row]
    if len(selected) > 1:
        raise AmbiguousBlock(tuple((sheet, rows[i][0], col) for sheet, rows, _, _, i, col in selected))
    require(bool(selected), 'cbr.service_network.xlsx_national_total_not_found')
    sheet, rows, formulas, tree, idx, territory_col = selected[0]
    require(
        "российская федерация" in rows[idx][1].get(territory_col, "").casefold(),
        'cbr.service_network.xlsx_national_total_position',
    )

    previous = rows[max(0, idx - 6):idx]
    for offset in range(len(previous) - 1, -1, -1):
        cells = previous[offset][1]
        if (sum(is_quantitative(v) for v in cells.values()) >= 2
                and not is_column_number_guide(cells)):
            previous = previous[offset + 1:]
            break
    if expected_date is not None:
        titles = previous
        if not any(item[0] == sheet and item[4] < idx for item in starts):
            titles = rows[:idx]
        printed_dates = {
            date(int(year), int(month), int(day))
            for _, cells in titles
            for text in cells.values()
            for day, month, year in re.findall(
                r"\b(?:на|по состоянию на)\s+(\d{1,2})\.(\d{1,2})\.(20\d{2})\b",
                text, flags=re.I,
            )
        }
        require(
            not printed_dates or printed_dates == {expected_date},
            'cbr.service_network.xlsx_report_date_mismatch',
        )

    # The title is not a table heading. Numbered column guides (1, 2, 3...)
    # are not source indicator names, even when adjacent to the heading row.
    header_candidates = {
        row: cells
        for row, cells in previous
        if len(cells) > 1 and not is_column_number_guide(cells)
    }
    require(header_candidates, 'cbr.service_network.xlsx_header_absent')

    data = []
    next_block = min((item[4] for item in starts if item[0] == sheet and item[4] > idx), default=len(rows))
    require(last_row is None or last_row >= rows[idx][0], 'cbr.service_network.xlsx_selection_empty')
    defective_columns = {}
    for (row, column), formula in formulas.items():
        if formula.get("cache_missing") or formula.get("error_value"):
            defective_columns.setdefault(row, set()).add(column)
    footer_started = False
    for rid, cells in rows[idx:next_block]:
        if last_row is not None and rid > last_row:
            break
        name = cells.get(territory_col, "")
        measures = {k for k, v in cells.items() if k != territory_col and is_quantitative(v)}
        number_count = len(measures | (defective_columns.get(rid, set()) - {territory_col}))
        if not name and is_column_number_guide(cells) and next_block < len(rows):
            footer_started = True
        elif number_count >= 2:
            require(not footer_started, 'cbr.service_network.xlsx_data_after_footer')
            require(name, 'cbr.service_network.xlsx_unlabelled_data_row')
            data.append((rid, cells))
        else:
            require(not number_count, 'cbr.service_network.xlsx_ambiguous_non_data_row')
            footer_started = True
    require(
        len(data) >= (1 if last_row is not None else 30) and len({r for r, _ in data}) == len(data),
        'cbr.service_network.xlsx_too_few_regions',
    )
    cols = sorted({k for rid, cells in data for k in cells.keys() | defective_columns.get(rid, set())})
    require(territory_col in cols and len(cols) >= 4, 'cbr.service_network.xlsx_few_indicators')
    indicator_cols = [k for k in cols if k != territory_col]
    used_rows = {rid for rid, _ in data}
    groups = _header_columns(tree, dict(previous), header_candidates, cols, territory_col)
    for rid, column in formulas:
        if column not in cols:
            continue
        require(rid not in header_candidates, 'cbr.service_network.xlsx_formula_in_header')
    header_candidates = dict(sorted(header_candidates.items()))
    cols = [territory_col, *indicator_cols]
    if evidence is not None:
        evidence.update(
            sheet=sheet, header_rows=tuple(header_candidates), first_row=data[0][0],
            last_row=data[-1][0], territory_column=territory_col,
            column_order=tuple(cols), date_basis="printed" if expected_date is not None and printed_dates else "release",
        )

    header = []
    for k in cols:
        parts = []
        for row, candidate in header_candidates.items():
            value = candidate.get(k) or groups.get((row, k))
            if value and (not parts or parts[-1] != value):
                parts.append(value)
        if not parts:
            parts = [f"source_column_{k}"]
        header.append(" / ".join(parts))
    require(len(set(header)) == len(header), 'cbr.service_network.xlsx_duplicate_header')
    invalid = set().union(*(columns for row, columns in defective_columns.items() if row in used_rows))
    if evidence is not None:
        evidence["unresolved_fields"] = tuple(heading for column, heading in zip(cols, header) if column in invalid)
        evidence["scope"] = "selected_fragment" if last_row is not None else "published_table"

    districts = [
        i
        for i, (_, cells) in enumerate(data)
        if is_district_label(cells[territory_col])
    ]
    qualified_columns = [
        column for column, heading in zip(indicator_cols, header[1:])
        if count_label(heading) is not None and column not in invalid
    ]
    final_boundary = (
        last_district_boundary(data, districts[-1], territory_col, qualified_columns or indicator_cols)
        if districts
        else None
    )
    last_section = ""
    records = [["source_row", "section_label", *header]]
    formula_lineage = {}
    formulas_by_row = {}
    for (rid, column), formula in formulas.items():
        formulas_by_row.setdefault(rid, {})[str(column)] = formula
    for i, (rid, cells) in enumerate(data):
        name = cells[territory_col]
        if i in districts:
            # The source's district subtotal row supplies a structural section
            # label; do not duplicate its aggregate numeric values in the CSV.
            last_section = name
            continue
        if final_boundary is not None and i > final_boundary:
            section = ""  # These territories have no published district heading.
        else:
            section = last_section
        source_formulas = formulas_by_row.get(rid)
        if source_formulas:
            formula_lineage[str(rid)] = source_formulas
        records.append([str(rid), section, *(cells.get(k, "") for k in cols)])
    result = serialize(records)
    return (result, formula_lineage) if return_formula_lineage else result


def inspect_offices_reg_region_names(names, *, resolver=None):
    """Read-only source-name diagnostics; original district boundaries are retained."""
    from stratbox.shared.reference.geography import RegionNameResolver

    matcher = resolver or RegionNameResolver()
    return matcher.resolve_many(names)
