"""Read one pinned table through its declared profile and permitted use."""
from datetime import date, timedelta, timezone
from hashlib import sha256

from stratbox.shared.data.space.source_replay import reconstruct_source
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.space.observation_csv import (
    MAX_ROWS, SCHEMA, WRITER, decode_rows, decoded_csv, verify_claim,
)
from stratbox.sdk.space.acquisition.sources import OFFICES, invoke, utc_instant
from stratbox.sdk.space.acquisition.writer import record_method


def record_profile(ref):
    """Metadata-only reader choice. Integrity is checked on consumption."""
    meta = ref.metadata
    if ref.role != 'records':
        raise ValueError('records.source_role_required')
    if meta.get('tables') and meta.get('publication_channel') in {'bulletin', 'operational'}:
        from stratbox.domains.russia.rosstat.common.population.records import table_metadata
        return table_metadata(ref)['schema']
    if meta.get('schema') and meta.get('schema_id') and meta['schema'] != meta['schema_id']:
        raise ValueError('records.ambiguous_schema')
    return meta.get('schema') or meta.get('schema_id') or 'external'


def regional_profile(ref):
    """Regional evidence stays bound to its retained date and original layout."""
    schema = record_profile(ref)
    meta = ref.metadata
    if schema == 'regional-archive.v1':
        if (meta.get('date_basis') != 'archive' or meta.get('source_sha256') != ref.sha256
                or not meta.get('source_name') or not meta.get('source_date')
                or meta['source_date'] != meta.get('issue') or not meta.get('row_count')):
            raise ValueError('records.regional_origin_invalid')
    elif schema == 'regional-observations-v1':
        if not (meta.get('source_date') or meta.get('issue')):
            raise ValueError('records.regional_period_required')
    return schema


def _material(ref, data, max_rows):
    meta = ref.metadata
    if ref.sha256 != meta.get('table_sha256') or meta.get('row_count', 0) > max_rows:
        raise ValueError('universe.row_limit' if meta.get('row_count', 0) > max_rows else 'records.pin_mismatch')
    claim = {key: meta[key] for key in ('target', 'issue', 'source_sha256', 'schema', 'writer', 'types',
                                       'row_count', 'columns', 'selection_status', 'subjects', 'forms_signature',
                                       'forms_accepted', 'identity', 'period_selection') if key in meta}
    claim.update(sha256=ref.sha256, max_rows=min(max_rows, MAX_ROWS))
    evidence = {key: meta[key] for key in ('issue', 'source_sha256', 'schema')}
    return Material(data, 'text/csv', meta['target'], charset='utf-8', metadata=evidence), claim


def record_eligible(space, ref, target, parameters=None, *, anchored=False):
    """Admit complete, replayable source results under the exact interpretation."""
    meta = ref.metadata
    partial_grid = (anchored and meta.get('coverage') == 'partial'
                    and tuple(meta.get('findings', ())) == ('minfin.document.anchored_grid_only',))
    if (ref.role != 'records' or meta.get('schema') != SCHEMA or meta.get('writer') != WRITER
            or meta.get('target') != target or not meta.get('dataset_shell')
            or meta.get('table_sha256') != ref.sha256 or not (partial_grid or meta.get('coverage') == 'complete')
            or not meta.get('dataset_identity') or meta.get('forms_signature')
            or meta.get('period_selection') or not meta.get('row_count')):
        return False
    route = space.routes.resolve(target, meta.get('asset_id'))
    return (meta.get('method_identity') == record_method(space, route, parameters)
            and space.store.check_members((ref,)))


def _offices(data, ref):
    """Expand a wide capture a row at a time without executing another action."""
    from stratbox.domains.russia.cbr.methods.tables.service_network.bank_offices.observations import _observations
    from stratbox.domains.russia.cbr.methods.tables.service_network.bank_offices.representation import validate_csv_bytes
    from stratbox.domains.russia.cbr.methods.interpretation.statistics import observation_row
    from stratbox.sdk.space.acquisition.tables import _cell

    count, cells = validate_csv_bytes(data)
    meta = ref.metadata
    observed = utc_instant(meta['observed_at'])
    captured = observed.astimezone(timezone(timedelta(hours=3))).date()
    if (meta['target'] != OFFICES or meta.get('table_sha256') != ref.sha256
            or not meta.get('source_sha256') or meta.get('row_count') != count
            or meta.get('value_count', cells) != cells or meta.get('captured_on') != captured.isoformat()
            or meta.get('issue') and utc_instant(meta['issue']) != observed):
        raise ValueError('records.capture_mismatch')
    official = date.fromisoformat(meta['official_as_of']) if meta.get('official_as_of') else None
    if official and official > captured:
        raise ValueError('office.publisher_date_after_capture')
    parsed = decoded_csv(data, max_rows=MAX_ROWS)
    header = next(parsed)
    for record in parsed:
        for observation in _observations((header, record), captured, official):
            row = observation_row(observation)
            row.update(measure_kind='count', evidence_ref=f"{meta['source_sha256']}:{row['evidence_ref']}")
            yield _cell(row)


def _rows(data, ref, schema, use, max_rows):
    meta = ref.metadata
    if meta.get('writer') == 'statistical_csv':
        # The physical row reader cannot grant a use reserved to a typed profile.
        if use != 'source':
            raise ValueError('records.profile_required')
        from stratbox.shared.data.space.statistical_csv import verify_rows
        from stratbox.shared.data.codecs.identity import fingerprint
        if fingerprint(meta['descriptor']) != meta['group_identity'] or meta['row_count'] > max_rows:
            raise ValueError('records.pin_mismatch')
        yield from verify_rows(data, meta['descriptor'])
    elif schema == SCHEMA:
        material, claim = _material(ref, data, max_rows)
        verify_claim(material, claim)
        yield from decode_rows(data, claim, lexical=use == 'universe')
    elif schema == 'cbr.forms.calculated':
        if use != 'source':
            raise ValueError('records.profile_required')
        from stratbox.sdk.analytical.forms.records import reopen
        yield from reopen(meta, data, max_rows=max_rows).rows
    elif schema == 'minfin.calculated':
        if use != 'source':
            raise ValueError('records.profile_required')
        from ..execution.fiscal import reopen
        yield from reopen(meta, data).rows
    elif schema == 'statistical.matrix' and meta.get('writer') == 'compact_matrix':
        if use != 'source':
            raise ValueError('records.profile_required')
        from stratbox.domains.russia.minfin.records import decode
        yield from decode(meta['target'], data, issue=meta['issue']).rows
    elif schema and schema.startswith('rosstat.population.') and schema.endswith('.compact'):
        from stratbox.domains.russia.rosstat.common.population.records import COLUMNS, observations, rows, table_metadata
        role, target = ref.member.partition('/')[0], meta['target']
        for row in rows(data, role, target, meta['issue'], metadata=table_metadata(ref),
                        source_hash=meta['source_sha256']):
            if use == 'universe':
                yield from observations(row, role, target)
            else:
                yield {name: row[name] for name in COLUMNS[role]}
    elif schema == 'regional.office-density.annual.v1' and use == 'source':
        from stratbox.sdk.space.execution.density import decoded_rows
        yield from decoded_rows(data, ref)
    elif schema == 'cbr.bank-offices.wide.v1':
        yield from _offices(data, ref)
    elif schema == 'external' and use == 'universe':
        parsed = decoded_csv(data, max_rows=max_rows)
        fields = next(parsed)
        for record in parsed:
            yield dict(zip(fields, record))
    else:
        # Regional archives require the regional admission adapter; DBF pairs require N01.
        raise ValueError('qualification.authority_required')


def iter_records(space, ref, *, use='source', max_rows=MAX_ROWS, box=None):
    """Stream into a transaction. The consuming transaction must drain this iterator."""
    if type(max_rows) is not int or max_rows <= 0 or use not in {'source', 'universe'}:
        raise ValueError('records.invalid_request')
    schema = record_profile(ref)
    store = getattr(space, 'store', space)
    data = store.read(ref)
    if len(data) != ref.size or sha256(data).hexdigest() != ref.sha256:
        raise ValueError('records.pin_mismatch')
    for count, row in enumerate(_rows(data, ref, schema, use, max_rows), 1):
        if count > max_rows:
            raise ValueError('universe.row_limit')
        yield row


def read_records(space, ref, *, use='source', max_rows=MAX_ROWS, box=None, offset=0, limit=None):
    """Never acknowledge a page until the last row of its table was checked."""
    if type(offset) is not int or offset < 0 or limit is not None and (type(limit) is not int or limit <= 0):
        raise ValueError('records.invalid_range')
    if use == 'source' and record_profile(ref) == SCHEMA and ref.metadata.get('writer') == WRITER and box is not None:
        store = getattr(space, 'store', space)
        material, claim = _material(ref, store.read(ref), max_rows)
        claim.update(offset=offset, limit=limit or claim['max_rows'])
        result = invoke(box, 'operation.records.open', {'material': material, 'claim': claim})
        return tuple(result['rows'])
    stream = iter_records(space, ref, use=use, max_rows=max_rows, box=box)
    return tuple(row for index, row in enumerate(stream)
                 if offset <= index and (limit is None or index < offset + limit))


def records_dataset(space, ref, box=None):
    if box is None:
        with space.box() as selected:
            return records_dataset(space, ref, box=selected)
    meta = ref.metadata
    if meta.get('schema') == 'cbr.bank-offices.wide.v1':
        from stratbox.sdk.space.acquisition.tables import office_dataset
        return office_dataset(box, space.read(ref), meta)
    if meta.get('schema') == 'cbr.forms.calculated':
        from stratbox.sdk.analytical.forms.records import reopen
        if not space.store.check_members((ref,)):
            raise ValueError('records.pin_mismatch')
        return reopen(meta, space.read(ref))
    if meta.get('schema') == 'minfin.calculated':
        from ..execution.fiscal import reopen
        return reopen(meta, space.read(ref))
    if meta.get('writer') == 'compact_matrix':
        from stratbox.domains.russia.minfin.records import decode
        return decode(meta['target'], space.read(ref), issue=meta['issue'])
    if not meta.get('dataset_shell'):
        raise ValueError('records.basis_required')
    if not space.store.check_members((ref,)):
        raise ValueError('records.pin_mismatch')
    return reconstruct_source(meta, read_records(space, ref, box=box))
