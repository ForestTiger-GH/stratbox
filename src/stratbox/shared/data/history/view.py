"""Read the semantic and evidence signatures of an existing history."""
from __future__ import annotations

from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.history.membership import HistoryMembership
from stratbox.shared.data.history.models import ValidationCertificate
from stratbox.shared.errors import StratboxTypeError, StratboxValueError


def stable_semantics(dataset):
    local = {'source_issues'}
    if dataset.semantics.get('release_schema'):
        local.update(('layout', 'source_fields', 'selected_fields', 'control_fields', 'control_rows',
                      'controls', 'gaps', 'coverage', 'archive_identity', 'archive_coverage'))
    return {key: value for key, value in dataset.semantics.items() if key not in local}


def release_semantics(datasets):
    """Retain release-local provenance by content, including competing editions."""
    result = stable_semantics(datasets[0])
    if result.get('release_schema'):
        from stratbox.shared.data.history.models import dataset_content_identity
        issues = {}
        for dataset in datasets:
            if dataset.history_membership is not None:
                issues.update(dataset.semantics.get('source_issues', {}))
            else:
                issues[dataset_content_identity(dataset)] = {
                    key: value for key, value in dataset.semantics.items() if key not in result}
        result['source_issues'] = issues
    return result


def history_certificates(datasets):
    certificates = {}
    for dataset in datasets:
        for certificate in dataset.validation_certificates:
            if not isinstance(certificate, ValidationCertificate):
                raise StratboxTypeError("validation.typed_certificate_required")
            certificates[certificate.identity] = certificate
    return tuple(certificates[key] for key in sorted(certificates))


def history_certificate_dependencies(dataset):
    """Return witness references needed by retained candidates, without authority.

    Only compact ledger metadata and attached certificate records are inspected;
    the coordinator need not scan observation payloads to retain these facts.
    """
    if not isinstance(dataset, SourceDataset):
        return ()
    attached = {certificate.identity for certificate in dataset.validation_certificates
                if isinstance(certificate, ValidationCertificate)}
    membership = dataset.history_membership
    if membership is None:
        return tuple(sorted(attached))
    if not isinstance(membership, HistoryMembership):
        raise StratboxValueError("history.unsupported_schema")
    needed = {candidate.member_id for candidate in membership.candidates}
    return tuple(sorted({identity for member in membership.members
        if not membership.candidates or member.identity in needed or not member.coordinates for identity in member.certificate_ids
        if identity in attached}))


def _view_members(membership):
    selected = {key for decision in membership.revisions for key in decision.selected_candidates}
    member_ids = {candidate.member_id for candidate in membership.candidates if candidate.identity in selected}
    return tuple(member for member in membership.members if member.identity in member_ids)


def history_view_labels(membership):
    members = _view_members(membership) or membership.members
    sources = {member.source_id for member in members}
    issues = {member.issue_id for member in members}
    return (next(iter(sources)) if len(sources) == 1 else "multi_source_history",
            next(iter(issues)) if len(issues) == 1 else "multi_issue_history")
