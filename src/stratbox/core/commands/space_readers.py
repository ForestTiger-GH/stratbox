"""Buffered entry points for verified tabular evidence, with no storage access."""
import csv

from stratbox.core.formats.dbf_restore import restore_pair
from stratbox.shared.data.space.observation_csv import decode_rows, verify_claim
from stratbox.shared.errors import StratboxValueError


def restore_dbf(inputs, settings, context):
    physical = restore_pair(inputs['csv'], inputs['companion'], inputs['claim'])
    return {'physical': physical, 'evidence': {
        'member': inputs['claim']['member'], 'rows': len(physical.records),
        'decoded_identity': physical.decoded_identity,
        'csv_sha256': inputs['csv'].identity.sha256,
        'companion_sha256': inputs['companion'].identity.sha256}}


def open_records(inputs, settings, context):
    """Check all rows before projecting an ordered, potentially small page."""
    material, claim = inputs['material'], inputs['claim']
    try:
        from stratbox.shared.data.space.statistical_csv import WRITER, verify_rows
        if claim.get('writer') == WRITER:
            from stratbox.shared.data.codecs.identity import fingerprint
            if (material.source_id != claim['target'] or material.identity.sha256 != claim['sha256']
                    or any(key in material.metadata and material.metadata[key] != claim[key]
                           for key in ('issue', 'edition', 'schema', 'profile_id', 'selection_id'))
                    or set(claim).intersection(('offset', 'limit'))):
                raise ValueError('records.claim_invalid')
            rows = verify_rows(material.data, claim)
            return {'rows': rows, 'evidence': {'descriptor': claim, 'sha256': claim['sha256'],
                    'group_identity': fingerprint(claim), 'rows_identity': fingerprint(rows),
                    'verified_rows': len(rows), 'selected_rows': len(rows), 'offset': 0}}
        verify_claim(material, claim)
        first = claim.get('offset', 0)
        limit = claim.get('limit', claim['max_rows'])
        if (type(first) is not int or first < 0 or type(limit) is not int
                or not 1 <= limit <= claim['max_rows']):
            raise ValueError('records.invalid_range')
        rows, total = [], 0
        for total, row in enumerate(decode_rows(material.data, claim), 1):
            if total % 4096 == 0 and context is not None:
                context.checkpoint()
            if first < total <= first + limit:
                rows.append(row)
        return {'rows': tuple(rows), 'evidence': {
            'schema': claim['schema'], 'target': claim['target'], 'issue': claim['issue'],
            'sha256': material.identity.sha256, 'verified_rows': total,
            'selected_rows': len(rows), 'offset': first}}
    except (ValueError, KeyError, TypeError, ArithmeticError, csv.Error) as error:
        raise StratboxValueError('qualification.authority_required') from error
