"""Decode regional source materials using the same domain rules as series refresh."""

from datetime import date
from pathlib import PurePosixPath
from types import SimpleNamespace
import re

from stratbox.core.formats.archives.members import RarArchiveReader
from stratbox.core.formats.archives.operations import archive_inspect, archive_unpack
from stratbox.core.formats.json import json_decode
from stratbox.core.formats.spreadsheets.decoding import workbook_decode
from stratbox.domains.russia.cbr.methods.interpretation.project_finance import interpret as escrow_values
from stratbox.domains.russia.cbr.methods.tables.project_finance.extraction import extract as escrow_tables
from stratbox.domains.russia.cbr.series.project_finance.escrow import ESCROW_TABLE
from stratbox.domains.russia.fns.common.semantics import LEGAL_RULES, SME_RULES
from stratbox.domains.russia.fns.methods.interpretation.legal_entities import interpret as legal_values
from stratbox.domains.russia.fns.methods.interpretation.sme import interpret_counters
from stratbox.domains.russia.fns.methods.tables.legal_entities import select_archive_members, select_tables
from stratbox.domains.russia.fns.methods.tables.sme import select_records
from stratbox.domains.russia.rosstat.methods.interpretation.population import POPULATION_EDITIONS
from stratbox.domains.russia.rosstat.methods.interpretation.tables import interpret as rosstat_values
from stratbox.domains.russia.rosstat.methods.tables.extraction import extract as rosstat_tables
from stratbox.domains.russia.rosstat.series.population import RULES as POPULATION_RULES
from stratbox.domains.russia.rosstat.series.regional_industry import RULES as INDUSTRY_RULES
from stratbox.shared.data.archives import ArchiveMemberSelection
from stratbox.shared.data.materials.carriers import Material
from stratbox.domains.russia.cbr.methods.materials.project_finance import escrow_html as _escrow_html
from stratbox.shared.reference.geography.regional import resolve_region

from ..evidence import UnsupportedLayout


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


def _decode(source, sink):
    """Retain the container coordinate alongside the domain's cell-level evidence."""
    rules, select, interpret, formats = _ROUTES[source.target]
    fmt = PurePosixPath(source.name).suffix[1:].casefold()
    if fmt not in formats:
        raise ValueError(f'Unsupported material for {source.target}: {fmt}.')
    context = SimpleNamespace(parameters={'issue_id': source.issue},
                              checkpoint=getattr(sink, 'checkpoint', lambda: None),
                              provider=lambda name: {'archive_reader': RarArchiveReader()}[name])
    metadata = {'issue_id': source.issue}
    if source.target == ESCROW:
        metadata['name'] = source.name
    material = Material(source.data(), source_id=source.target, metadata=metadata)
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
    if source.target == ESCROW:
        for finding in dataset.assessment.findings:
            sink.warn(f'{source.target} {source.issue} {finding}')
    return dataset, prefix


def original_rows(source, sink):
    dataset, prefix = _decode(source, sink)
    for row in dataset.rows:
        yield {**row, 'evidence_ref': prefix + row['evidence_ref']} if prefix else row


def register_table(source, sink, records=None):
    """Use one native table boundary for retained rows, wide archive files and fresh materials."""
    from stratbox.domains.russia.fns.methods.products.inputs import original, wide

    if source.day is None or source.issue != source.day.isoformat():
        raise ValueError('Register issue and source dates disagree.')
    operations = getattr(sink, 'registers', None)
    if source.schema == 'statistical_csv':
        if operations is not None:
            table = operations.open(source.key)
        elif source.role == 'records' and source.table is not None:
            table = source.table
        else:
            raise ValueError('The retained statistical table requires its verified reference.')
    elif records is not None:
        table = original(source.target, source.day, records)
    elif source.name.casefold().endswith('.csv'):
        table = wide(source.target, source.day, source.data())
    else:
        from stratbox.domains.russia.fns.methods.products.inputs import parsed
        dataset, prefix = _decode(source, sink)
        table = parsed(dataset, prefix)
    if table.series != source.target or table.issue != source.issue:
        raise ValueError('Register source or issue mismatch.')
    if operations is not None:
        return operations.align(table)
    from stratbox.domains.russia.fns.methods.alignment import evaluate
    return evaluate(table, use='regional')['dataset']
