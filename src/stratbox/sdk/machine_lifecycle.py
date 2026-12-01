"""Bounded public lifecycle views; scientific bodies and method locators stay out."""
from stratbox.sdk.machine_evidence import _pack, _reference
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.lifecycle import (BasisPage, ChangePage, CurrentnessAssessment,
    ImpactAssessment, QualificationPage)
from stratbox.shared.time.calendars import CalendarExpectation
from stratbox.shared.errors import StratboxTypeError


def _scope(value):
    return {'kind': value.kind, 'key': value.key, 'identity': value.identity,
            'member_count': len(value.members)}


def _cut(value):
    return {'stream_id': value.stream_id, 'sequence': value.sequence,
            'generation': value.generation, 'retained_floor': value.retained_floor}


def lifecycle_view(value, *, offset=0, limit=100, max_bytes=65536):
    """Project one already bounded page, retaining query and display truncation."""
    metadata = {'source_complete': getattr(value, 'complete', getattr(value, 'closed', False))}
    if hasattr(value, 'knowledge_cut'):
        metadata['knowledge_cut'] = _cut(value.knowledge_cut)
    metadata['query_cursor'] = getattr(value, 'cursor', None)
    if isinstance(value, CurrentnessAssessment):
        metadata.update(accepted_use=_reference(value.accepted_use), status=value.status,
            scope=_scope(value.scope), policy=value.policy, evaluated_at=value.evaluated_at.isoformat(),
            scanned=value.scanned, bytes_read=value.bytes_used,
            qualification_only=value.qualification_only, successor=_reference(value.successor),
            assumption_count=len(value.assumptions))
        groups = (('reasons', value.reasons, len(value.reasons), lambda item: item),
                  ('changes', value.changes, len(value.changes), lambda item: item))
    elif isinstance(value, ImpactAssessment):
        metadata.update(change_id=value.change_id, scanned=value.scanned, reason=value.reason)
        groups = (('affected', value.affected, len(value.affected), lambda item: {
            'accepted_use': _reference(item.accepted_use), 'category': item.category,
            'depth': item.depth, 'reason': item.reason}),)
    elif isinstance(value, QualificationPage):
        metadata.update(accepted_use=_reference(value.accepted_use), scanned=value.scanned)
        groups = (('claims', value.claims, len(value.claims), lambda item: {
            'identity': item.identity, 'kind': item.kind, 'outcome': item.outcome,
            'scope': _scope(item.scope), 'rule_identity': item.rule.identity,
            'basis_identity': item.basis_identity, 'proof_ref': _reference(item.proof_ref),
            'assumption_count': len(item.assumptions)}),)
    elif isinstance(value, BasisPage):
        metadata.update(scanned=value.scanned)
        groups = (('basis', value.records, len(value.records), lambda item: {
            'accepted_use': _reference(item.accepted_use), 'kind': item.use.kind,
            'key_identity': fingerprint(item.use.subject_key), 'exact_identity': item.use.exact_identity,
            'scope': _scope(item.use.relevant_scope), 'role': item.use.role}),)
    elif isinstance(value, ChangePage):
        metadata.update(scanned=value.scanned)
        groups = (('changes', value.records, len(value.records), lambda item: {
            'change_id': item.change.change_id, 'kind': item.change.kind,
            'key_identity': fingerprint(item.change.subject_key), 'scope': _scope(item.change.scope),
            'previous_identity': item.change.previous_identity, 'candidate_identity': item.change.candidate_identity,
            'evidence': _reference(item.change.evidence), 'proof_ref': _reference(item.proof_ref),
            'sequence': item.sequence}),)
    elif isinstance(value, CalendarExpectation):
        metadata.update(source_id=value.source_id, rule_identity=value.rule_identity,
            date_from=value.date_from.isoformat(), date_to=value.date_to.isoformat(),
            evaluated_at=value.evaluated_at.isoformat(), axis=value.axis)
        groups = (('issues', value.issues, len(value.issues), lambda item: {
            'issue_key': item.issue_key, 'issue_date': item.issue_date.isoformat(),
            'due_at': item.due_at.isoformat() if item.due_at else None, 'state': item.state}),
            ('limitations', value.limitations, len(value.limitations), lambda item: item))
    else:
        raise StratboxTypeError('machine.unsupported_projection', context={'subject': type(value).__name__})
    return _pack('stratbox.lifecycle/1', metadata, groups, offset=offset, limit=limit, max_bytes=max_bytes)
