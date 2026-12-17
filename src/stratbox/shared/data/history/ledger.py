"""History ledger semantic contracts."""
from __future__ import annotations
from stratbox.shared.errors import StratboxTypeError, StratboxValueError

from dataclasses import dataclass, field, fields, is_dataclass, replace
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.history.membership import HistoryMembership
from stratbox.shared.data.history.models import HistoryCandidate
from stratbox.shared.data.history.models import HistoryExpectation
from stratbox.shared.data.history.models import HistoryLimits
from stratbox.shared.data.history.models import HistoryMember
from stratbox.shared.data.history.models import HistoryRow
from stratbox.shared.data.history.models import PublicationRevision
from stratbox.shared.data.history.models import RevisionDecision
from stratbox.shared.data.history.models import ValidationCertificate
from stratbox.shared.data.history.models import _tokens
from stratbox.shared.data.history.models import dataset_content_identity
from stratbox.shared.data.history.models import history_value_identity
from stratbox.shared.data.history.membership import HISTORY_SCHEMA
from stratbox.shared.data.selection import observation_key


def stable_semantics(dataset):
    return {key: value for key, value in dataset.semantics.items() if key != "source_issues"}


def history_grain(dataset, override=()):
    """Use the admitted history grain or the original's declared semantic grain."""
    if override:
        return _tokens(override, "history.grain_invalid")
    if isinstance(dataset.history_membership, HistoryMembership):
        return dataset.history_membership.grain
    return _tokens(dataset.semantics.get("grain", ()), "history.grain_invalid")


def member_for(dataset, revision=None):
    certificates = tuple(getattr(dataset, "validation_certificates", ()))
    content = dataset_content_identity(dataset)
    assets = tuple(sorted({use.coordinate.asset_id for use in dataset.source_uses
        if use.coordinate.asset_id and use.coordinate.source_id == dataset.source_id
        and use.coordinate.issue_id in {None, dataset.issue_id}}))
    if revision is not None and revision.asset_id:
        if revision.asset_id not in assets:
            raise StratboxValueError("history.revision_asset_mismatch")
    return HistoryMember(content, dataset.source_id, dataset.issue_id,
        tuple(dict.fromkeys(observation_key(row) for row in dataset.rows)),
        tuple(cert.identity for cert in certificates if isinstance(cert, ValidationCertificate)
              and cert.dataset_identity == content and cert.source_id == dataset.source_id and cert.issue_id == dataset.issue_id),
        assets, revision, dataset.assessment)


def _member_union(members):
    result = {}
    for member in members:
        key = member.identity
        previous = result.get(key)
        if previous is not None:
            if (previous.content_identity, previous.source_id, previous.issue_id, previous.coordinates,
                    previous.asset_ids, previous.revision) != (member.content_identity, member.source_id,
                    member.issue_id, member.coordinates, member.asset_ids, member.revision):
                raise StratboxValueError("history.member_conflict")
            assessment = previous.assessment
            if assessment != member.assessment:
                assessment = _combine_assessments((assessment, member.assessment))
            member = replace(previous, certificate_ids=tuple(sorted(set((*previous.certificate_ids, *member.certificate_ids)))),
                assessment=assessment)
        result[key] = member
    return tuple(result[key] for key in sorted(result))


def history_members(datasets):
    return _member_union(member for dataset in datasets for member in
        (history_for(dataset).members if dataset.history_membership is not None else (member_for(dataset),)))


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


def _combine_assessments(assessments, *, complete=True, qualifications=(), expected=(), observed=(), coverage=None):
    assessments = tuple(assessments)
    qualified = (frozenset.intersection(*(value.qualifications for value in assessments)) if assessments else frozenset())
    statuses = {value.status for value in assessments}
    status = ('conflicted' if 'conflicted' in statuses else 'partial' if not complete else
        'unknown' if statuses & {'unknown', 'indeterminate'} else
        'complete' if all(value.complete for value in assessments) else 'partial')
    return Assessment(status,
        tuple(dict.fromkeys(finding for value in assessments for finding in value.findings)),
        tuple(expected), tuple(observed), qualified | frozenset(qualifications), coverage)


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


def history_for(dataset, *, grain=None, limits=None):
    """Admit an original exact dataset or reuse its complete normalized ledger."""
    from stratbox.shared.data.history.validation import validate_history_view
    if not isinstance(dataset, SourceDataset):
        raise StratboxTypeError("history.dataset_required")
    grain = history_grain(dataset, grain)
    if dataset.history_membership is not None:
        validate_history_view(dataset)
        membership = dataset.history_membership
        if grain and grain != membership.grain:
            raise StratboxValueError("history.grain_mismatch")
        return membership if limits is None or membership.limits == limits else replace(membership, limits=limits)
    limits = limits or HistoryLimits()
    member = member_for(dataset)
    member_identity = member.identity
    # The member already holds the ordered distinct coordinates. At the
    # default grain, any shorter set proves an input duplicate.
    if not grain and len(member.coordinates) != len(dataset.rows):
        raise StratboxValueError("observations.duplicate_grain")
    rows, candidates, decisions = {}, [], []
    active, seen = [], set()
    for ordinal, value in enumerate(dataset.rows):
        row = HistoryRow(value)
        coordinate = observation_key(value, grain) if grain else member.coordinates[ordinal]
        if coordinate in seen:
            raise StratboxValueError("observations.duplicate_grain")
        seen.add(coordinate)
        rows.setdefault(row.identity, row)
        candidate = HistoryCandidate(member_identity, coordinate, row.identity, ordinal)
        candidates.append(candidate)
        active.append(coordinate)
        decisions.append(RevisionDecision(coordinate, (candidate.identity,), representative=candidate.identity))
        if len(candidates) > limits.max_candidates:
            raise StratboxValueError("history.candidate_limit")
    return HistoryMembership(HISTORY_SCHEMA, (member,), tuple(rows.values()), tuple(candidates), tuple(active),
        tuple(decisions), fingerprint(stable_semantics(dataset)), grain=grain,
        eligible_candidates=tuple(candidate.identity for candidate in candidates), limits=limits)


def bind_publication_revision(dataset, revision):
    """Bind one original dataset to an explicitly qualified revision occurrence.

    This does not assert publisher chronology or validation authority. Supply the
    qualified order through ``RevisionPolicy.ordered_revisions`` when resolving.
    """
    if not isinstance(revision, PublicationRevision):
        raise StratboxValueError("history.typed_revision_required")
    if dataset.history_membership is not None:
        raise StratboxValueError("history.original_revision_binding_required")
    original = history_for(dataset)
    member = member_for(dataset, revision)
    member_identity = member.identity
    candidates = tuple(HistoryCandidate(member_identity, item.coordinate, item.row_identity, item.ordinal)
                       for item in original.candidates)
    decisions = tuple(RevisionDecision(item.coordinate, (item.identity,), representative=item.identity) for item in candidates)
    membership = replace(original, members=(member,), candidates=candidates, revisions=decisions,
        eligible_candidates=tuple(item.identity for item in candidates))
    return replace(dataset, history_membership=membership, native=None)


def _expectations(members, issues):
    scopes = {(member.source_id, asset) for member in members for asset in member.asset_ids or ("",)}
    return tuple(HistoryExpectation(source, issue, asset) for source, asset in sorted(scopes) for issue in issues)


def _union_ledgers(datasets, *, grain=(), limits=HistoryLimits()):
    memberships = tuple(history_for(dataset, grain=grain, limits=limits) for dataset in datasets)
    grains = {item.grain for item in memberships}
    if len(grains) != 1:
        raise StratboxValueError("history.grain_mismatch")
    members = _member_union(member for item in memberships for member in item.members)
    rows, candidates, expectations = {}, {}, {}
    active, seen = [], set()
    for membership in memberships:
        for row in membership.rows:
            previous = rows.setdefault(row.identity, row)
            if previous != row:
                raise StratboxValueError("history.row_identity_mismatch")
        for candidate in membership.candidates:
            previous = candidates.setdefault(candidate.identity, candidate)
            if previous != candidate:
                raise StratboxValueError("history.candidate_identity_mismatch")
        for expected in membership.expectations:
            expectations[expected.identity] = expected
        for coordinate in membership.active_scope:
            if coordinate not in seen:
                active.append(coordinate)
                seen.add(coordinate)
        if len(candidates) > limits.max_candidates or len(members) > limits.max_members:
            raise StratboxValueError("history.candidate_limit" if len(candidates) > limits.max_candidates else "history.member_limit")
    return (members, tuple(rows[key] for key in sorted(rows)), tuple(candidates[key] for key in sorted(candidates)),
            tuple(active), tuple(expectations[key] for key in sorted(expectations)), memberships[0].grain, memberships)


def _assess_history(membership, *, qualification):
    eligible = set(membership.eligible_candidates)
    member_ids = {item.member_id for item in membership.candidates if item.identity in eligible}
    members = tuple(member for member in membership.members if member.identity in member_ids or not member.coordinates)
    missing = {item.identity for item in membership.missing_expectations}
    expected = tuple(item.identity for item in membership.all_expectations)
    coverage = membership.selection_coverage
    if coverage is not None:
        observed_coordinates = tuple(decision.coordinate for decision in membership.revisions if decision.selected_candidates)
        observed_set = set(observed_coordinates)
        coverage = replace(coverage, selected=observed_coordinates,
            missing=tuple(coordinate for coordinate in coverage.requested if coordinate not in observed_set))
    elif expected:
        from stratbox.shared.data.expectations import ExpectationSet, evaluate_coverage, member_key
        scope = fingerprint(('history_expected_scope', membership.semantics_identity, membership.policy_identity))
        expectation = ExpectationSet(scope, membership.policy_identity or membership.semantics_identity,
            tuple(member_key('issue', scope, value) for value in expected), closed=True)
        coverage = evaluate_coverage(expectation,
            tuple(member_key('issue', scope, value) for value in expected if value not in missing),
            phase='selected', observation_closed=True, max_members=min(1000000, membership.limits.max_coordinates))
    return _combine_assessments((member.assessment for member in members),
        complete=not missing and not membership.missing_coordinates,
        qualifications=(qualification,), expected=expected,
        observed=tuple(value for value in expected if value not in missing), coverage=coverage)


def _result(datasets, membership, *, qualification, rows=None):
    if rows is None:
        payloads = {row.identity: row.value for row in membership.rows}
        candidates = {item.identity: item for item in membership.candidates}
        rows = tuple(payloads[candidates[decision.representative].row_identity]
            for decision in membership.revisions if decision.representative is not None)
    source, issue = history_view_labels(membership)
    return SourceDataset(source, tuple(rows), stable_semantics(datasets[0]), issue,
        tuple(history_value_identity(dataset) for dataset in datasets), _assess_history(membership, qualification=qualification),
        source_uses=tuple(dict.fromkeys(use for dataset in datasets for use in dataset.source_uses)),
        validation_certificates=history_certificates(datasets), history_membership=membership)


def _compatible(datasets, allow_cross_source):
    if not datasets or len(datasets) > 10000 or any(not isinstance(value, SourceDataset) for value in datasets):
        raise StratboxValueError("history.datasets_required")
    sources = {member.source_id for dataset in datasets for member in
        (dataset.history_membership.members if isinstance(dataset.history_membership, HistoryMembership) else (member_for(dataset),))}
    if len(sources) > 1 and not allow_cross_source:
        raise StratboxValueError("observations.source_mismatch")
    semantics = stable_semantics(datasets[0])
    if any(stable_semantics(dataset) != semantics for dataset in datasets[1:]):
        raise StratboxValueError("observations.semantic_mismatch")


def _observation_payload(row, policy):
    """Known provenance is projected away; unknown qualifiers remain economic."""
    return fingerprint({key: value for key, value in row.items() if key not in policy.provenance_fields})
