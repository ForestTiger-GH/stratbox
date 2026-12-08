"""Read-only construction of source-content changes from exact accepted uses."""
from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime, timezone

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.lifecycle import ChangeObservation, CurrentnessRequest
from stratbox.shared.data.processing.basis import source_asset_basis, source_asset_representation
from stratbox.shared.data.processing.state import utc_instant
from stratbox.shared.data.qualifications import QualificationRequirement
from stratbox.shared.data.source_context import SourceUse
from stratbox.shared.data.state_evidence import AcceptedUseRef
from stratbox.shared.errors import StratboxValueError


class _Reads:
    """Reserve full per-call allowances so total canonical reads stay finite."""
    def __init__(self, maximum):
        if type(maximum) is not int or not 4096 <= maximum <= 1024**3:
            raise StratboxValueError('source.change_budget_invalid')
        self.unit, self.remaining = maximum // 64, maximum

    def take(self, units=1):
        allowance = self.unit * units
        if allowance > self.remaining:
            raise StratboxValueError('source.change_budget_exhausted')
        self.remaining -= allowance
        return allowance


def _qualified_asset(evidence, reference, cut, budget, evaluated_at):
    if not isinstance(reference, AcceptedUseRef) or reference.stream_id != cut.stream_id:
        raise StratboxValueError('source.change_reference_invalid')
    record = evidence.accepted_record(reference, max_bytes=budget.take())
    page = evidence.qualifications(reference, limit=128, scan_limit=128, max_bytes=budget.take(), cut=cut)
    if not page.complete:
        raise StratboxValueError('source.change_qualification_unproved')
    claims = tuple(claim for claim in page.claims if claim.kind == 'source_attribution'
        and claim.subject.accepted_use == reference and claim.subject.value_identity == reference.value_identity)
    trusted = tuple(use for use in record.get('trusted_source_uses', ()) if isinstance(use, SourceUse))
    trusted_by_source = {}
    for use in trusted:
        if use.coordinate.asset_id and use.coordinate.material_identity is not None:
            trusted_by_source.setdefault(use.coordinate.source_id, []).append(use)
    receipts = record.get('change_receipts', ())
    candidates, verified_bases = {}, {}
    for basis in record.get('basis_uses', ()):
        if basis.kind != 'source_asset':
            continue
        representation = source_asset_representation(basis)
        membership = representation, basis.relevant_scope
        if membership not in verified_bases:
            verified_bases[membership] = {source_asset_basis(use, representation=representation,
                scope=basis.relevant_scope) for use in trusted_by_source.get(basis.relevant_scope.key, ())}
        if basis not in verified_bases[membership]:
            raise StratboxValueError('source.change_asset_unproved')
        applicable = tuple(claim for claim in claims if claim.outcome == 'pass'
            and claim.scope == basis.relevant_scope and claim.proof_ref is not None
            and (basis.subject_key, basis.relevant_scope, claim.rule.identity) in receipts)
        if any(claim.outcome in {'fail', 'conflicted'} and claim.scope.overlaps(basis.relevant_scope) for claim in claims):
            raise StratboxValueError('source.change_qualification_unproved')
        if applicable:
            selected = min(applicable, key=lambda claim: (claim.rule.rule_id, claim.rule.identity))
            candidates[(basis.subject_key, basis.relevant_scope, basis.exact_identity)] = (basis, selected)
            if len(candidates) > 1:
                raise StratboxValueError('source.change_asset_ambiguous')
    if len(candidates) != 1:
        raise StratboxValueError('source.change_asset_ambiguous' if candidates else 'source.change_asset_unproved')
    basis, claim = next(iter(candidates.values()))
    needed = QualificationRequirement('source_attribution', claim.scope, rule=claim.rule)
    suitability = evidence.currentness(CurrentnessRequest(reference, claim.scope, cut, evaluated_at,
        qualification_only=True, required_qualifications=(needed,), max_bytes=budget.take(16), max_scan=10000))
    if not suitability.complete or suitability.status != 'current':
        raise StratboxValueError('source.change_qualification_unproved')
    return record, basis, claim


def _observation_time(evidence, reference, record, basis, budget):
    """Reuse a canonical acquisition clock; acceptance order is not release time."""
    representation = source_asset_representation(basis)
    origins = {basis.relevant_scope.key}
    for use in record.get('trusted_source_uses', ()):
        if (isinstance(use, SourceUse) and use.coordinate.source_id == basis.relevant_scope.key
                and use.coordinate.asset_id and use.coordinate.material_identity is not None
                and source_asset_basis(use, representation=representation, scope=basis.relevant_scope) == basis):
            origins.update(value for value in (use.coordinate.source_id, use.coordinate.family_id,
                use.coordinate.source_group_id) if value)
    pending = [(reference, record)]
    seen, observations = set(), []
    for _ in range(10):
        if not pending:
            break
        current, current_record = pending.pop(0)
        if current in seen:
            continue
        seen.add(current)
        if current_record is None:
            current_record = evidence.accepted_record(current, max_bytes=budget.take())
        observation = current_record.get('observation')
        if isinstance(observation, Mapping):
            identity = observation.get('material_identity')
            clock = observation.get('observed_at')
            acquisition = observation.get('acquisition_evidence')
            if (observation.get('source_id') in origins and identity is not None
                    and fingerprint(identity) == basis.exact_identity
                    and current_record.get('producer_authority') in {'acquisition', 'delivered_acquisition'}
                    and current_record.get('acquisition_evidence_id') == current.value_identity
                    and acquisition is not None and fingerprint(acquisition) == current.value_identity
                    and isinstance(clock, datetime) and clock.tzinfo is not None and clock.utcoffset() is not None):
                observations.append(clock.astimezone(timezone.utc))
        for dependency in current_record.get('dependency_uses', ()):
            if not isinstance(dependency, AcceptedUseRef) or dependency in seen:
                continue
            if len(pending) >= 10:
                raise StratboxValueError('source.change_clock_unproved')
            pending.append((dependency, None))
    if not observations:
        raise StratboxValueError('source.change_clock_unproved')
    return max(observations)


def source_change(evidence, previous_reference, candidate_reference, *, observed_at=None, max_bytes=4*1024**2):
    """Compare qualified observations of the same logical source asset.

    This constructs a candidate event and performs no mutation. The event proves
    observed byte-content change within the selected representation namespace;
    it supplies no official publication date or publisher revision ordering.
    Commit it through ``command.lifecycle.observe_change``. Missing attribution,
    revoked claims, unrelated assets and incomplete proof reads are refused.
    """
    budget = _Reads(max_bytes)
    cut = evidence.knowledge_cut()
    evaluated_at = datetime.now(timezone.utc)
    candidate, actual, claim = _qualified_asset(evidence, candidate_reference, cut, budget, evaluated_at)
    previous_identity = None
    previous = None
    if previous_reference is not None:
        previous, earlier, _ = _qualified_asset(evidence, previous_reference, cut, budget, evaluated_at)
        if earlier.subject_key != actual.subject_key or earlier.relevant_scope != actual.relevant_scope:
            raise StratboxValueError('source.change_asset_mismatch')
        previous_identity = earlier.exact_identity
    acquired_at = _observation_time(evidence, candidate_reference, candidate, actual, budget)
    if previous is not None:
        earlier_clock = _observation_time(evidence, previous_reference, previous, earlier, budget)
        if acquired_at < earlier_clock or acquired_at == earlier_clock and previous_identity != actual.exact_identity:
            raise StratboxValueError('source.change_order_unproved')
    observed_at = utc_instant(observed_at) if observed_at is not None else acquired_at
    if observed_at < acquired_at:
        raise StratboxValueError('source.change_clock_unproved')
    if evidence.knowledge_cut() != cut:
        raise StratboxValueError('source.change_horizon_changed')
    kind = ('initial_observation' if previous_identity is None else
        'unchanged' if previous_identity == actual.exact_identity else 'source_revision_observed')
    identity = fingerprint(('observed_source_asset_change', previous_reference, candidate_reference,
        actual.subject_key, actual.relevant_scope, previous_identity, actual.exact_identity, observed_at))
    return ChangeObservation('source-change:' + identity, kind, actual.subject_key, actual.relevant_scope,
        previous_identity, actual.exact_identity, candidate_reference, observed_at, claim.rule.identity,
        previous_evidence=previous_reference)
