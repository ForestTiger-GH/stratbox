"""One APK provider for live CBR sheets, independent records and read-only legacy evidence."""
from collections import defaultdict
from decimal import Decimal
import json

from stratbox.domains.russia.cbr.calculations.industry.records import (
    DEBT, ISSUANCE, MEASURES, SCOPES, SHEETS, _fixed, derive, verify,
)
from stratbox.domains.russia.cbr.common.industry_formulas import (
    AGRICULTURE, FORESTRY_AGRICULTURE, amount, terms,
)


def from_publication(series, issue, filename, payload, checkpoint, *, fields=('apk',)):
    """Read the XLSX once through the same interpreter as command.table.interpret."""
    from stratbox.core.formats.spreadsheets.cells import read_workbook_cells
    from stratbox.domains.russia.cbr.common.contracts import FamilySettings
    from stratbox.domains.russia.cbr.methods.interpretation.industries import interpreted
    from stratbox.domains.russia.cbr.methods.records.workbooks import native_tables
    from stratbox.shared.data.materials.carriers import Material

    kind = {DEBT: 'industry_debt', ISSUANCE: 'industry_issuance'}[series]
    material = Material(payload, source_id=series)
    book = read_workbook_cells(payload, checkpoint=checkpoint)
    options = dict(source_name=filename, issue_id=issue, fields=fields)
    dataset = interpreted(book, material, FamilySettings(series, kind), options, checkpoint)['dataset']
    sheets = native_tables(dataset)
    if {t.table for t in sheets} != set(SHEETS[series]):
        raise ValueError('cbr.product_industry_sheet_set_incomplete')
    return sheets


def regional_points(series, issue, table):
    """Emit independently qualified coordinates, preserving local gaps and source evidence."""
    if table.series != series or table.issue != issue:
        raise ValueError('cbr.industry_issue_date_mismatch')
    if table.kind == 'native':
        from stratbox.domains.russia.cbr.methods.records.workbooks import verify as check_native
        check_native(table)
        calculated = derive(table)
    else:
        verify(table)
        calculated = table
    if calculated.semantics['member'] != 'apk' or calculated.semantics['use'] != 'regional':
        raise ValueError('records.ineligible_use')
    for row in calculated.rows:
        evidence = tuple(proof[4] for proof in row['operands'] if proof[4])
        yield (calculated.table, row['subject'], row['subject_label'], row['value'],
               ' + '.join(evidence) or row['evidence_ref'], row['finding'])


def observation_points(series, issue, records):
    """Compatibility only. Old CSV lacks workbook controls and cannot certify a derived record."""
    measures = {value: key for key, value in MEASURES.items()}
    currencies = {value: key for key, value in SCOPES.items()}
    expression = terms('apk', 'regional')
    roles = set(dict(expression))
    groups, labels = defaultdict(dict), {}
    for row, dimensions in records:
        if row['metric'] not in roles:
            continue
        sheet = measures.get(dimensions.get('measure'), '') + '.' + currencies.get(dimensions.get('currency_scope'), '')
        expected = _fixed(series, issue, sheet)
        period = tuple(json.loads(row['period'])) if series == ISSUANCE else row['period']
        observed = dict(row, dimensions=expected['dimensions'], period=period, scale=Decimal(row['scale']))
        code, label = row['subject'], row['subject_label']
        if (not code or not label or labels.setdefault(code, label) != label or not row['evidence_ref']
                or any(observed[key] != value for key, value in expected.items())):
            raise ValueError('Incompatible CBR industry records.')
        if row['value_status'] == 'reported':
            value = Decimal(row['value'])
            if not value.is_finite() or value < 0:
                raise ValueError('Invalid CBR industry amount.')
        elif row['value_status'] in ('missing', 'blank', 'dash', 'withheld') and not row['value']:
            value = None
        else:
            raise ValueError('Invalid CBR industry record value.')
        group = groups[sheet, code]
        if row['metric'] in group:
            raise ValueError('Duplicate CBR industry component.')
        group[row['metric']] = value, row['evidence_ref']
    if not groups:
        raise ValueError('No CBR industry components for APK.')
    for (sheet, code), group in groups.items():
        values = {key: pair[0] for key, pair in group.items()}
        reference = ' + '.join(group[key][1] for key in sorted(group))
        if set(group) != roles or None in values.values():
            value, finding = None, 'incomplete'
        elif values[AGRICULTURE] > values[FORESTRY_AGRICULTURE]:
            value, finding = None, 'industry_subcomponent_exceeds_parent'
        else:
            value, finding = amount(expression, values), ''
        yield 'apk.' + sheet, code, labels[code], value, reference, finding
