"""History validation semantic contracts."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.history.view import history_certificates
from stratbox.shared.data.history.view import history_view_labels
from stratbox.shared.data.history.view import stable_semantics
from stratbox.shared.data.history.membership import HistoryMembership
from stratbox.shared.data.history.models import ValidationCertificate
from stratbox.shared.data.history.models import dataset_content_identity
from stratbox.shared.data.history.membership import HISTORY_SCHEMA
from stratbox.shared.data.observation_identity import observation_key


def make_validation_certificate(dataset, *, rule_id, method_identity, build_identity,
                                material_identities=(), assessment=None, evidence_reference=None):
    rows = tuple((observation_key(row), fingerprint(row)) for row in dataset.rows)
    return ValidationCertificate(dataset_content_identity(dataset), rule_id, method_identity,
        build_identity, dataset.source_id, dataset.issue_id, tuple(material_identities),
        tuple(dict.fromkeys(key for key, _ in rows)), dataset.assessment if assessment is None else assessment,
        evidence_reference, rows, fingerprint(stable_semantics(dataset)))


def validate_history_view(dataset):
    """Reject a forged materialized view or an unsupported old history schema."""
    membership = dataset.history_membership
    if membership is None:
        return
    if not isinstance(membership, HistoryMembership) or membership.schema != HISTORY_SCHEMA:
        raise StratboxValueError("history.unsupported_schema")
    rows = {value.identity: value.value for value in membership.rows}
    if any(fingerprint(value) != key for key, value in rows.items()):
        raise StratboxValueError("history.row_identity_mismatch")
    candidates = {value.identity: value for value in membership.candidates}
    expected = {decision.coordinate: candidates[decision.representative].row_identity
                for decision in membership.revisions if decision.representative is not None}
    actual = {}
    for row in dataset.rows:
        coordinate = observation_key(row, membership.grain or None)
        if coordinate in actual:
            raise StratboxValueError("observations.duplicate_grain")
        actual[coordinate] = fingerprint(row)
    if actual != expected or any(identity not in rows for identity in actual.values()):
        raise StratboxValueError("history.view_binding_mismatch")
    if (dataset.source_id, dataset.issue_id) != history_view_labels(membership):
        raise StratboxValueError("history.view_scope_mismatch")
    if fingerprint(stable_semantics(dataset)) != membership.semantics_identity:
        raise StratboxValueError("history.semantic_binding_mismatch")


def verify_history_certificates(dataset, verify_authority):
    """Verify exact source/member/candidate witnesses without creating authority."""
    try:
        validate_history_view(dataset)
    except (TypeError, ValueError, KeyError):
        return False
    certificates = {certificate.identity: certificate for certificate in history_certificates((dataset,))}
    membership = dataset.history_membership
    semantics = fingerprint(stable_semantics(dataset))
    if membership is None:
        content = dataset_content_identity(dataset)
        rows = {(observation_key(row), fingerprint(row)) for row in dataset.rows}
        return bool(certificates) and any(certificate.dataset_identity == content
            and certificate.source_id == dataset.source_id and certificate.issue_id == dataset.issue_id
            and certificate.semantics_identity == semantics and rows <= set(certificate.row_identities)
            and certificate.assessment.complete and verify_authority(certificate)
            for certificate in certificates.values())
    by_row = {row.identity: row.value for row in membership.rows}
    authority, admitted, competent_members = {}, {}, set()
    for member in membership.members:
        witnesses = set()
        for key in member.certificate_ids:
            certificate = certificates.get(key)
            if (certificate is None or certificate.dataset_identity != member.content_identity
                    or certificate.source_id != member.source_id or certificate.issue_id != member.issue_id
                    or certificate.semantics_identity != semantics or not certificate.assessment.complete):
                continue
            if key not in authority:
                authority[key] = bool(verify_authority(certificate))
            if authority[key]:
                competent_members.add(member.identity)
                witnesses.update(certificate.row_identities)
        admitted[member.identity] = witnesses
    if not membership.candidates:
        return bool(certificates) and all(member.identity in competent_members for member in membership.members)
    return bool(certificates) and all((observation_key(by_row[candidate.row_identity]), candidate.row_identity)
        in admitted[candidate.member_id] for candidate in membership.candidates)
