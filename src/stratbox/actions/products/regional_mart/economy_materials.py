"""Decode regional source materials using the same domain rules as series refresh."""

from datetime import date
from pathlib import PurePosixPath
from types import SimpleNamespace
import re

from stratbox.core.formats.archives.members import RarArchiveReader
from stratbox.core.formats.archives.operations import archive_inspect, archive_unpack
from stratbox.core.formats.json import json_decode
from stratbox.core.formats.spreadsheets.decoding import workbook_decode
from stratbox.domains.cbr.methods.interpretation.project_finance import interpret as escrow_values
from stratbox.domains.cbr.methods.tables.project_finance.extraction import extract as escrow_tables
from stratbox.domains.cbr.series.project_finance.escrow import ESCROW_TABLE
from stratbox.domains.fns.common.semantics import LEGAL_RULES, SME_RULES
from stratbox.domains.fns.methods.interpretation.legal_entities import interpret as legal_values
from stratbox.domains.fns.methods.interpretation.sme import interpret_counters
from stratbox.domains.fns.methods.tables.legal_entities import select_archive_members, select_tables
from stratbox.domains.fns.methods.tables.sme import select_records
from stratbox.domains.rosstat.methods.interpretation.population import POPULATION_EDITIONS
from stratbox.domains.rosstat.methods.interpretation.tables import interpret as rosstat_values
from stratbox.domains.rosstat.methods.tables.extraction import extract as rosstat_tables
from stratbox.domains.rosstat.series.population import RULES as POPULATION_RULES
from stratbox.domains.rosstat.series.regional_industry import RULES as INDUSTRY_RULES
from stratbox.shared.data.archives import ArchiveMemberSelection
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.physical import DocumentBlock, DocumentEvidence, DocumentStructure
from stratbox.shared.reference.geography.regional import resolve_region

from .evidence import UnsupportedLayout


SME = SME_RULES.source_id
LEGAL = LEGAL_RULES.source_id
INDUSTRY = INDUSTRY_RULES.source_id
POPULATION = POPULATION_RULES.source_id
ESCROW = ESCROW_TABLE.series_id
_ROUTES = {
    SME: (SME_RULES, select_records, interpret_counters, {'json'}),
    LEGAL: (LEGAL_RULES, select_tables, legal_values, {'xls', 'xlsx', 'zip', 'rar'}),
    POPULATION: (POPULATION_RULES, rosstat_tables, rosstat_values, {'xlsx'}),
    INDUSTRY: (INDUSTRY_RULES, rosstat_tables, rosstat_values, {'xlsx', 'zip', 'rar'}),
    ESCROW: (ESCROW_TABLE, escrow_tables, escrow_values, {'xlsx', 'html', 'htm'}),
}


def _archive(material, context):
    inventory = archive_inspect({'material': material}, {}, {}, context)['inventory']
    if material.source_id == LEGAL:
        selection = select_archive_members({'inventory': inventory}, LEGAL_RULES, context)['selection']
    else:
        books = [item.name for item in inventory.members
                 if item.kind == 'file' and item.name.casefold().endswith('.xlsx')]
        matching = [name for name in books if re.search(
            r'индекс\s+промышленного\s+производства', PurePosixPath(name).name, re.I)]
        if not books:
            raise UnsupportedLayout('regional_industry_workbook_missing')
        if len(books) != 1 and len(matching) != 1:
            raise ValueError('Regional industrial production workbook is absent or ambiguous.')
        selection = ArchiveMemberSelection(names=tuple(matching or books), allow_empty=False)
    result = archive_unpack({'material': material, 'selection': selection}, {}, {}, context)
    member, = result['members']
    return member, result['inventory']


def _escrow_html(material):
    """Reuse the bounded CBR table scanner, with merged headings kept in column order."""
    from stratbox.domains.cbr.methods.tables.service_network.bank_offices.parser import (
        MAX_HTML, SourceScanner, expanded_grid,
    )
    if len(material.data) > MAX_HTML:
        raise ValueError('Project finance HTML limit exceeded.')
    scanner = SourceScanner()
    scanner.feed(material.data.decode('utf-8-sig'))
    scanner.close()
    blocks = []
    for table in scanner.tables:
        rows = []
        for grid in expanded_grid(table.rows):
            # A single label spanning the ordinal and territory cells is a district or RF row.
            rows.append(tuple('' if i and cell is grid[i - 1] else cell.text
                              for i, cell in enumerate(grid)))
        blocks.append(DocumentBlock(len(blocks), 'table', rows=tuple(rows)))
    return DocumentEvidence(material, DocumentStructure('html', tuple(blocks), material.identity))


def population_candidate(label, day):
    # TERSON-MO identifiers may recur and must never be treated as subject codes.
    return bool(resolve_region(label, source=POPULATION, as_of=day).geo_id)


def _population_selection(physical, context):
    # Select plausible published territories before creating three records per municipality.
    year = int(context.parameters['issue_id'])
    if year not in POPULATION_EDITIONS:
        raise UnsupportedLayout('population_edition_unsupported')
    name, first_row, column, _, _ = POPULATION_EDITIONS[year]
    day = date(year, 1, 1)
    selected = []
    for sheet in physical.workbook.sheets:
        if sheet.name == name:
            for index, cell in enumerate(sheet.cells):
                if index % 2048 == 0:
                    context.checkpoint()
                if (cell.column == column and cell.row >= first_row and isinstance(cell.value, str)
                        and population_candidate(cell.value, day)):
                    selected.append(cell.row)
    if not selected:
        raise UnsupportedLayout('population_regions_missing')
    return tuple(selected)


def original_rows(source, sink):
    """Retain the container coordinate alongside the domain's cell-level evidence."""
    rules, select, interpret, formats = _ROUTES[source.target]
    fmt = PurePosixPath(source.name).suffix[1:].casefold()
    if fmt not in formats:
        raise ValueError(f'Unsupported material for {source.target}: {fmt}.')
    context = SimpleNamespace(parameters={'issue_id': source.issue},
                              checkpoint=getattr(sink, 'checkpoint', lambda: None),
                              provider=lambda name: {'archive_reader': RarArchiveReader()}[name])
    material = Material(source.data(), source_id=source.target, metadata={'issue_id': source.issue})
    inputs = {}
    prefix = ''
    if fmt in {'zip', 'rar'}:
        material, inventory = _archive(material, context)
        if source.target == LEGAL:
            inputs['inventory'] = inventory
        prefix = material.metadata['member'] + '#'
    if fmt in {'htm', 'html'}:
        inputs['physical'] = _escrow_html(material)
    else:
        decode = json_decode if fmt == 'json' else workbook_decode
        inputs['physical'] = decode({'material': material}, {}, {}, context)['physical']
    if source.target == POPULATION:
        context.parameters['selected_rows'] = _population_selection(inputs['physical'], context)
    tables = select(inputs, rules, context)['tables']
    dataset = interpret({'tables': tables}, rules, context)['dataset']
    if dataset.source_id != source.target:
        raise ValueError('Regional source identity mismatch.')
    for row in dataset.rows:
        yield {**row, 'evidence_ref': prefix + row['evidence_ref']} if prefix else row
