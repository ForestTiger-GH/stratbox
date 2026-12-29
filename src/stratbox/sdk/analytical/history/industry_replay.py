"""Reopen a single admitted industry grid without reconstructing the full workbook model."""

import csv
from dataclasses import asdict
from decimal import InvalidOperation
from io import BytesIO, TextIOWrapper
from time import monotonic

from stratbox.domains.russia.cbr.calculations.industry.records import PROFILE, SHEETS, derive
from stratbox.domains.russia.cbr.methods.records.workbooks import PROFILE as NATIVE
from stratbox.domains.russia.cbr.methods.views.issue_books import industry_records
from stratbox.domains.russia.cbr.methods.views import industry_records as views
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.identity import ByteIdentity

from stratbox.sdk.analytical.history.replay import _CACHE_ERRORS, _EXTRACT_WORKBOOK, _replay, _saved_reference
from stratbox.sdk.analytical.execution.parallel import _BATCH_BYTES


def replay_columns(context, selection, issue, prepared, published_codes):
    """Trust only a matched acceptance, publication and verified CSV, never a filename."""
    started = monotonic()
    target, parent = selection.target, prepared.parent
    identity = ByteIdentity(parent.sha256, parent.size)
    basis = _EXTRACT_WORKBOOK, target, issue, identity, prepared.filename
    try:
        accepted = _saved_reference(context, basis)
        entry = context.box.evidence.accepted(accepted, proof_fields=('source_uses', 'assessment'))
        assessment = entry.get('assessment')
        uses = tuple(use for use in entry.get('source_uses', ())
                     if use.coordinate.source_id == target and use.coordinate.issue_id == issue
                     and use.coordinate.material_identity == identity)
        if (not uses or not isinstance(assessment, Assessment) or entry['value_identity'] != accepted.value_identity
                or entry.get('value_payload_ref') is None):
            return
        ref = context.capture.verified_records(target, issue, accepted, parent)
        if ref is None or ref.size > _BATCH_BYTES:
            return
        columns = {}
        if published_codes:
            data = context.capture.space.read(ref)
            with TextIOWrapper(BytesIO(data), encoding='utf-8', newline='') as stream:
                reader = csv.DictReader(stream)
                if tuple(reader.fieldnames) != tuple(ref.metadata['columns']):
                    return
                columns = industry_records(reader, issue=issue, reference=accepted, uses=uses,
                    assessment=assessment, codes=published_codes, expected_rows=ref.metadata['row_count'],
                    check=context._progress.check if context._progress is not None else lambda: None)
    except (*_CACHE_ERRORS, KeyError, csv.Error, InvalidOperation):
        return  # Fall back to the full accepted body, then extraction as necessary.
    _replay(context, basis, 'records_hit', seconds=monotonic() - started)
    report = {'issue': issue, 'entrance': prepared.entrance, 'reused': True, 'records_reused': True,
              'accepted_use': asdict(accepted), 'findings': assessment.findings, 'sha256': (parent.sha256,)}
    if prepared.http_status is not None:
        report['http_status'] = prepared.http_status
    return accepted, report, columns, ref.size


def open_tables(space, series, issue, member='apk', *, selection='full', snapshot_id=None, edition=None):
    """Resolve an entire issue together, refusing ambiguous or silently mixed editions."""
    if series not in SHEETS or member is not None and member not in views.MEMBERS:
        raise ValueError('cbr.product_single_industry_required')
    if not issue or not selection:
        raise ValueError('records.selection_mismatch')
    allowed = None if snapshot_id is None else {r.key for r in space.store.load_snapshot(snapshot_id)}
    wanted = {sheet: NATIVE for sheet in SHEETS[series]}
    if member is not None:
        wanted.update((member + '.' + sheet, PROFILE) for sheet in SHEETS[series])
    eligible, editions = {}, set()
    for ref in space.inventory(series, role='records', issue=issue):
        if allowed is not None and ref.key not in allowed:
            continue
        descriptor = ref.metadata.get('descriptor') or {}
        role, source = descriptor.get('table'), descriptor.get('edition')
        if (role not in wanted or descriptor.get('profile_identity') != wanted[role].identity
                or ref.metadata.get('selection_id') != selection or edition is not None and edition != source):
            continue
        editions.add(source)
        if role in eligible and eligible[role].sha256 != ref.sha256:
            raise ValueError('cbr.product_industry_period_conflict')
        eligible[role] = ref
    if len(editions) > 1:
        raise ValueError('cbr.product_industry_period_conflict')
    result = []
    for sheet in SHEETS[series]:
        derived = member + '.' + sheet if member is not None else None
        role = derived if derived in eligible else sheet
        if role not in eligible:
            raise FileNotFoundError(f'records.no_qualified_occurrence {series} {issue} {role}')
        table = space.open_records(eligible[role], profile=wanted[role], selection=selection)['dataset']
        if member is None:
            views.check_native(table)
        else:
            if role == sheet:
                table = derive(table, member)
            views.check_derived(table)
        result.append(table)
    return tuple(result)
