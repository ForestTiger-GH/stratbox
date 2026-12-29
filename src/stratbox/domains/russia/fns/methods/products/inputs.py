"""Admit the two reviewed regional archive shapes and source-observations.v1."""
import csv
from dataclasses import replace
from decimal import Decimal
from io import StringIO

from stratbox.domains.russia.fns.common.indicators import LEGAL, SME
from stratbox.domains.russia.fns.methods.products.requirements import boundary
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.reference.geography import resolve_region


def wide(series, day, data):
    from stratbox.domains.russia.fns.methods.records import read_wide
    header = next(csv.reader(StringIO(data.decode('utf-8-sig'), newline=''), strict=True), [])
    if header[:2] != ['region_code', 'region_name']:
        raise ValueError('Invalid regional archive header.')
    if series == SME and 'total' in header:
        profile = 'R5' if {'ul_total', 'ip_total'}.intersection(header) else 'R4'
    elif series == LEGAL and 'le_not_ceased__all' in header:
        profile = 'R2'
    else:
        raise ValueError('Regional archive differs from the declared series.')
    boundary(series, day)
    return read_wide(series, day.isoformat(), data, profile)


def parsed(dataset, prefix=''):
    """Preserve extraction lineage and the control evidence of a scoped source."""
    from stratbox.domains.russia.fns.methods.records import native
    if prefix:
        dataset = replace(dataset, rows=tuple(
            dict(row, evidence_ref=prefix + row['evidence_ref']) for row in dataset.rows))
    return native(dataset, 'R1' if dataset.source_id == LEGAL else 'R5')


def original(series, day, rows):
    """Recover typed fields before the same native-scope checks used after extraction."""
    observations = []
    for row in rows:
        if (row['period'] != day.isoformat() or row.get('period_kind', 'as_of') != 'as_of'
                or row['unit'] != 'count' or str(row['scale']) != '1' or not row['evidence_ref']):
            raise ValueError('Unexpected regional observation period, unit or source.')
        entry = dict(row, scale=Decimal(1))
        if row['value_status'] == 'reported':
            token = str(row['value'])
            if not token.isascii() or not token.isdigit() or len(token) > 100:
                raise ValueError('Invalid register count.')
            entry['value'] = int(token)
            entry.setdefault('raw_token', token)
        elif row['value'] not in (None, ''):
            raise ValueError('Unexpected nonreported observation value.')
        else:
            entry['value'] = None
        if series == SME:
            level = entry['geographic_level'] = int(row['geographic_level'])
            entry.setdefault('perimeter', {0: 'published_subject', 1: 'published_federal_district',
                                           2: 'published_national'}[level])
        observations.append(entry)
    if not observations:
        raise ValueError('No regional source observations.')
    dataset = SourceDataset(series, tuple(observations), issue_id=day.isoformat())
    return parsed(dataset)


def audit_archive(series, day, data):
    """Inspect only the admitted scope, without promoting any geography by guesswork."""
    table = wide(series, day, data)
    seen, warnings = set(), set()
    for row in table.rows:
        key = row['region_code'], row['region_name']
        if key in seen:
            continue
        seen.add(key)
        code, label = key
        if code:
            match = resolve_region(label, source=series, code=code, as_of=day, role='region')
            if not match.row_id:
                warnings.add(f'{match.status}: {series} {day} {code}')
    if not seen:
        raise ValueError('Empty regional archive table.')
    return len(seen), tuple(sorted(warnings))
