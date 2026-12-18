"""Reopen a single admitted industry grid without reconstructing the full workbook model."""

import csv
from dataclasses import asdict
from decimal import InvalidOperation
from io import BytesIO, TextIOWrapper
from time import monotonic

from stratbox.domains.cbr.methods.views.issue_books import industry_records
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
