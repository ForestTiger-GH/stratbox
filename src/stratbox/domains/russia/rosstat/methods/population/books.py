"""Bind reviewed archive members and worksheets to their physical evidence."""
from io import BytesIO
from pathlib import PurePosixPath
import re

from stratbox.core.formats.archives.operations import archive_inspect, archive_unpack
from stratbox.core.formats.spreadsheets.binary_cells import _xls
from stratbox.core.formats.spreadsheets.cells import WorkbookSheetSelector, read_workbook_cells_stream
from stratbox.domains.russia.rosstat.common.envelopes import detect_bytes
from stratbox.shared.data.archives import ArchiveMemberSelection
from stratbox.shared.errors import StratboxValueError


def value(cell):
    return "" if cell is None or cell.value is None else str(cell.value)


def clean(cell):
    return " ".join(value(cell).casefold().split())


def require(test, code="rosstat.population_columns_unreviewed"):
    if not test:
        raise StratboxValueError(code)


def _members(material, paths, context):
    options = dict(max_members=1000, max_member_bytes=32 * 1024**2, max_unpacked_bytes=128 * 1024**2)
    inventory = archive_inspect({"material": material}, None, options, context)["inventory"]
    for path in paths:
        matches = [item for item in inventory.members
                   if PurePosixPath(item.name).name.casefold() == PurePosixPath(path).name.casefold()]
        require(len(matches) == 1 and matches[0].name == path and matches[0].kind == "file"
                and not matches[0].encrypted, "rosstat.population_table_missing")
    if inventory.format == "rar" and any(
            item.name in paths and item.compression not in {"48", "0", "stored"}
            for item in inventory.members):
        probe = getattr(context.provider("archive_reader"), "verify_compressed_support", None)
        if probe:
            probe()
    selection = ArchiveMemberSelection(names=paths, allow_empty=False)
    extracted = archive_unpack({"material": material, "selection": selection}, None, options, context)
    books = {item.metadata["member"]: item for item in extracted["members"]}
    require(set(books) == set(paths) and all(
        item.metadata["parent"] == material.identity.sha256 for item in books.values()),
        "rosstat.population_series_mismatch")
    return tuple(books[path] for path in paths)


def _xlsx(book, first, others, context):
    def related(sheet, inventory):
        return tuple(name for name in inventory if name in others or
                     re.search(r"субъект|предислов|перечень|примечани", name, re.I))
    selector = WorkbookSheetSelector("rosstat.population", lambda inventory: first, related)
    cells = read_workbook_cells_stream(BytesIO(book.data), book.identity, budget=context.budget,
                                      checkpoint=context.checkpoint, selector=selector)
    return {sheet.name: sheet for sheet in cells.sheets}


def bind(material, fmt, edition, context, *, regions=True, municipal=True, independent=False):
    require(fmt in ({"rar", "zip"} if edition.members else {"xlsx"}), "rosstat.population_layout_unsupported")
    detect_bytes(material.data, expected=fmt)
    sheets, origins = {}, {}
    if edition.members:
        paths = []
        if regions and edition.regional:
            paths.append(edition.members[0])
        if municipal:
            paths.append(edition.members[-1])
        books = _members(material, tuple(paths), context)
        if municipal:
            book = books[-1]
            if edition.members[-1].endswith(".xls"):
                sheets = {sheet.name: sheet for sheet in _xls(book.data, context.budget, context.checkpoint)}
            else:
                sheets = _xlsx(book, edition.sheet, (), context)
            origins[edition.sheet] = book
        if regions and edition.regional:
            legacy = _xls(books[0].data, context.budget, context.checkpoint)
            for name in edition.balance_sheets or (edition.regional,):
                matches = [s for s in legacy if s.name == name]
                require(len(matches) == 1, "rosstat.population_table_missing")
                sheets[name] = matches[0]
                origins[name] = books[0]
    else:
        prefer_regions = independent and regions and bool(edition.regional)
        first = edition.sheet if municipal and not prefer_regions else edition.regional
        related = ["Титул"] if edition.regional else []
        if regions and edition.regional and municipal:
            related.append(edition.sheet if prefer_regions else edition.regional)
        sheets = _xlsx(material, first, related, context)
    require((not municipal or edition.sheet in sheets or independent and edition.regional in sheets)
            and (not regions or not edition.regional or edition.regional in sheets),
            "rosstat.population_table_missing")
    return sheets, origins


def _header(sheet, first):
    return {(c.row, c.column): clean(c) for c in sheet.cells if c.row < first}


def headers(sheets, edition, issue):
    if edition.regional and not edition.members:
        require("Титул" in sheets, "rosstat.population_title_missing")
        require(issue in clean(sheets["Титул"].cell(14, 2)), "rosstat.population_issue_date_mismatch")
    if edition.balance_sheets and edition.regional in sheets:
        labels = ("все население", "городское население", "сельское население")
        for name, label in zip(edition.balance_sheets, labels):
            header = _header(sheets[name], edition.start)
            require(header.get((6, 1)) == label and header.get((6, 7)) == "на 1 января")
            require(header.get((7, 7), "").startswith(issue + " "), "rosstat.population_issue_date_mismatch")
            require(header.get((8, 7)) == "человек", "rosstat.population_units_unreviewed")
    elif edition.regional in sheets:
        header = _header(sheets[edition.regional], edition.start)
        require("1 января " + issue in header.get((4, 2), "") and
                "в среднем за " + str(int(issue) - 1) in header.get((4, 5), ""),
                "rosstat.population_issue_date_mismatch")
        require("(человек)" in header.values(), "rosstat.population_units_unreviewed")
        for start in (2, 5):
            require(header.get((5, start)) == "все население")
            require(header.get((edition.start - 1, start + 1), "").startswith("городское"))
            require(header.get((edition.start - 1, start + 2), "").startswith("сельское"))
    if edition.sheet not in sheets:
        return
    header = _header(sheets[edition.sheet], edition.first)
    dates = {match[1] for text in header.values()
             if (match := re.search(r"муниципальным образованиям на 1 января (\d{4})", text))}
    require(dates == {issue}, "rosstat.population_stock_date_unreviewed")
    start = 3 if edition.codes else 2
    require([header.get((edition.first - 2, i)) for i in range(start, start + 3)] ==
            ["население", "городское", "сельское"])
    require(header.get((edition.first - 1, start)) == "(человек)", "rosstat.population_units_unreviewed")
    if edition.codes:
        require("терсон-мо" in header.values() and "коды территорий" in header.values(),
                "rosstat.population_code_system_unreviewed")


def methodology(sheets, edition):
    notes = []
    for sheet in sheets.values():
        for cell in sheet.cells:
            if not isinstance(cell.value, str):
                continue
            if sheet.name == edition.sheet and edition.first <= cell.row < sheet.rows - 40:
                continue
            token = clean(cell).replace("ё", "е")
            if any(part in token for part in ("впн-2020", "всероссийской переписи",
                    "предварительн", "без учета статистической", "донецкой народной")):
                notes.append({"sheet": sheet.name, "cell": cell.coordinate, "text": value(cell)})
    combined = " ".join(note["text"] for note in notes).casefold().replace("ё", "е")
    basis = "unknown"
    census_notes = [item["text"].casefold().replace("ё", "е") for item in notes
                    if re.search(r"впн-2020|всероссийской переписи", item["text"], re.I)]
    if any("без учета" in text for text in census_notes):
        basis = "before_census"
    elif any("с учетом" in text for text in census_notes):
        basis = "census_adjusted"
    return dict(census_basis=basis,
                release_status="preliminary" if "предварительн" in combined else "unspecified",
                notes=notes)
