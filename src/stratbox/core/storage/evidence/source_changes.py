"""Exact, bounded witnesses for observed source byte editions.

These proofs establish an observed content edition in a representation namespace.
They supply no official publication date or publisher revision ordering.
"""
from __future__ import annotations

from collections import deque
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime

from stratbox.core.storage.evidence.objects import decode
from stratbox.core.storage.evidence.proofs import AUTHORITY_FIELD, expand_record
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.materials.acquisition import FetchEvidence, ReadEvidence
from stratbox.shared.data.processing.basis import source_asset_basis, source_asset_representation
from stratbox.shared.data.source_context import SourceUse
from stratbox.shared.data.state_evidence import AcceptedUseRef, ObjectRef
from stratbox.shared.errors import StratboxValueError


_FIELDS = {'basis_uses', 'trusted_source_uses', 'qualification_claims', 'change_receipts', 'dependency_uses'}


@dataclass(frozen=True, slots=True)
class SourceChangeWitness:
    roots: tuple = ()
    use: object = None
    candidate_clock: datetime | None = None


def _record(journal, reference, meter, *, historical=False):
    row = journal._accepted_row(reference, allow_retired=historical)
    root = decode(row[4])
    compact = meter.get(root)
    if compact.get('accepted_use_ref') != reference:
        raise StratboxValueError('evidence.ledger_corrupt')
    selected = {name: part for name, part in compact.get('proof_refs', {}).items() if name in _FIELDS}
    record = {**compact, **expand_record({'proof_refs': selected}, meter, max_bytes=meter.remaining)}
    return row, compact, record, root


def _authority(journal, reference, compact, kind, subject, meter, *, retired=False):
    if not retired:
        return journal._lifecycle_authority(compact, reference, kind, subject, meter)
    proof = compact.get('proof_refs', {}).get(AUTHORITY_FIELD)
    if proof is None:
        return False
    witnesses = expand_record({'proof_refs': {AUTHORITY_FIELD: proof}}, meter,
        max_bytes=meter.remaining).get(AUTHORITY_FIELD, ())
    return any(item[0] == kind and item[1] == subject and item[3] == reference.value_identity
        for item in witnesses)


def historical_acquisition_witness(journal, record, *, sequence, evaluated_at, meter):
    """Verify the observed bytes through an exact acquisition sibling."""
    observation = record.get('observation')
    proof_ref = record.get('observation_proof_ref')
    if (record.get('data_stage') != 'raw' or not isinstance(observation, Mapping)
            or not isinstance(proof_ref, ObjectRef) or proof_ref.kind != 'source.observation'):
        return False
    acquired = observation.get('acquisition_evidence')
    if (not isinstance(acquired, (FetchEvidence, ReadEvidence)) or acquired.material_identity is None
            or observation.get('material_identity') != acquired.material_identity
            or not isinstance(acquired.observed_at, datetime) or acquired.observed_at.utcoffset() is None
            or observation.get('observed_at') != acquired.observed_at or acquired.observed_at > evaluated_at):
        return False
    evidence_identity = fingerprint(acquired)
    if observation.get('evidence_identity') != evidence_identity:
        return False
    proof = meter.get(proof_ref)
    if not isinstance(proof, Mapping):
        raise StratboxValueError('evidence.ledger_corrupt')
    witness = proof.get('accepted_use_ref')
    if (not isinstance(witness, AcceptedUseRef) or witness.value_identity != evidence_identity
            or proof.get('producer_use_ref') != witness
            or proof.get('observation') != {
                name: value for name, value in observation.items() if name != 'retained_reference'
            }):
        return False
    meter.scan(1)
    try:
        row = journal._accepted_row(witness)
    except StratboxValueError as error:
        if error.code == 'evidence.accepted_use_missing':
            return False
        raise
    if row[3] != sequence or row[2] not in {'acquisition', 'delivered_acquisition'}:
        return False
    compact = meter.get(decode(row[4]))
    if compact.get('accepted_use_ref') != witness:
        raise StratboxValueError('evidence.ledger_corrupt')
    return (compact.get('producer_action_id') == record.get('producer_action_id')
        and _authority(journal, witness, compact, 'acquisition', evidence_identity, meter))


def asset_witness(journal, reference, expected, meter, *, historical=False, rule_identity=None):
    """Verify one exact source asset against its admitted attribution proof."""
    row, compact, record, root = _record(journal, reference, meter, historical=historical)
    actual = tuple(use for use in record.get('basis_uses', ()) if use == expected)
    if len(actual) != 1:
        return None
    representation = source_asset_representation(expected)
    trusted = tuple(use for use in record.get('trusted_source_uses', ()) if isinstance(use, SourceUse)
        and use.coordinate.source_id == expected.relevant_scope.key
        and use.coordinate.asset_id and use.coordinate.material_identity is not None)
    if not any(source_asset_basis(use, representation=representation, scope=expected.relevant_scope) == expected
            and _authority(journal,reference,compact,'source_use',fingerprint(use),meter,retired=bool(row[5]))
            for use in trusted):
        return None
    claims = tuple(claim for claim in record.get('qualification_claims', ())
        if claim.kind == 'source_attribution' and claim.subject.accepted_use == reference
        and claim.subject.value_identity == reference.value_identity and claim.scope == expected.relevant_scope)
    if any(claim.outcome in {'fail', 'conflicted'} for claim in claims):
        return None
    receipts = record.get('change_receipts', ())
    for claim in claims:
        if (claim.outcome != 'pass' or claim.proof_ref is None
                or rule_identity is not None and claim.rule.identity != rule_identity
                or (expected.subject_key, expected.relevant_scope, claim.rule.identity) not in receipts):
            continue
        if _authority(journal, reference, compact, 'qualification_claim', fingerprint(claim), meter,
                retired=bool(row[5])):
            return record, claim, root
    return None


def verify_asset_change(journal, change, meter, *, historical=False):
    """Return roots of both exact byte witnesses and the acquired clock proof."""
    if change.subject_key.kind != 'source_asset':
        if change.previous_evidence is not None:
            raise StratboxValueError('evidence.authority_query_invalid')
        return SourceChangeWitness()
    if (change.kind not in {'initial_observation', 'unchanged', 'source_revision_observed'}
            or change.effective_at is not None
            or (change.previous_identity is None) != (change.previous_evidence is None)):
        raise StratboxValueError('evidence.authority_query_invalid')
    _, _, candidate_record, _ = _record(journal, change.evidence, meter, historical=historical)
    uses = tuple(use for use in candidate_record.get('basis_uses', ())
        if use.kind == 'source_asset' and use.subject_key == change.subject_key
        and use.exact_identity == change.candidate_identity and use.relevant_scope == change.scope)
    if len(uses) != 1:
        raise StratboxValueError('evidence.authority_query_invalid')
    use = uses[0]
    candidate = asset_witness(journal, change.evidence, use, meter,
        historical=historical, rule_identity=change.rule_identity)
    if candidate is None:
        raise StratboxValueError('evidence.authority_query_invalid')
    roots = {candidate[2]}
    previous = None
    if change.previous_evidence is not None:
        from dataclasses import replace
        previous = asset_witness(journal, change.previous_evidence,
            replace(use, exact_identity=change.previous_identity), meter, historical=historical)
        if previous is None:
            raise StratboxValueError('evidence.authority_query_invalid')
        roots.add(previous[2])
    # A caller may observe the attested byte edition later, but cannot move its
    # observation before the exact canonical acquisition or assign release time.
    candidate_clock, clock_roots = _acquisition_clock(journal,change.evidence,candidate[0],use,meter,historical)
    roots.update(clock_roots)
    if change.observed_at < candidate_clock:
        raise StratboxValueError('evidence.authority_query_invalid')
    if previous is not None:
        earlier_clock, clock_roots = _acquisition_clock(journal,change.previous_evidence,previous[0],
            replace(use,exact_identity=change.previous_identity),meter,historical)
        roots.update(clock_roots)
        if change.kind=='source_revision_observed' and candidate_clock<=earlier_clock:
            raise StratboxValueError('evidence.authority_query_invalid')
    return SourceChangeWitness(tuple(roots),use,candidate_clock)


def _acquisition_clock(journal,reference,record,use,meter,historical):
    pending = deque(((reference, record),))
    seen, clocks = set(), []
    roots=set()
    while pending and len(seen) < 10:
        reference, record = pending.popleft()
        if reference in seen:
            continue
        seen.add(reference)
        row, compact, loaded, root = _record(journal, reference, meter, historical=historical)
        record = loaded if record is None else record
        roots.add(root)
        observation = record.get('observation')
        if isinstance(observation, Mapping):
            evidence = observation.get('acquisition_evidence')
            identity, clock = observation.get('material_identity'), observation.get('observed_at')
            if (identity is not None and fingerprint(identity) == use.exact_identity
                    and isinstance(clock, datetime) and clock.tzinfo is not None
                    and isinstance(evidence,(FetchEvidence,ReadEvidence))
                    and evidence.observed_at==clock and evidence.material_identity==identity
                    and fingerprint(evidence) == reference.value_identity
                    and row[2] in {'acquisition', 'delivered_acquisition'}
                    and _authority(journal, reference, compact, 'acquisition', reference.value_identity,
                        meter, retired=bool(row[5]))):
                clocks.append(clock)
        for dependency in record.get('dependency_uses', ()):
            if dependency not in seen:
                if len(pending) >= 10:
                    raise StratboxValueError('evidence.authority_query_invalid')
                pending.append((dependency, None))
    if pending or not clocks:
        raise StratboxValueError('evidence.authority_query_invalid')
    return max(clocks),roots


def observed_asset_frontier(journal, use, cut, meter, maximum):
    """Scan indexed candidates, charging rejected and retired rows as work.

    Acceptance order alone never selects a publisher revision. Only exact
    attributed source witnesses participate in the competing-edition closure.
    """
    rows = journal._db.execute('SELECT b.* FROM basis_uses b WHERE subject_kind=? AND subject_key=? '
        'AND sequence<=? ORDER BY sequence,accepted_id,ordinal LIMIT ?',
        (use.subject_key.kind, use.subject_key.key, cut.sequence, maximum + 1))
    observations, scanned = [], 0
    for row in rows:
        if scanned == maximum:
            return tuple(observations), scanned, False
        scanned += 1
        accepted = journal._db.execute('SELECT value_identity,retired FROM accepted_uses WHERE accepted_id=?',
            (row[0],)).fetchone()
        if accepted is None:
            raise StratboxValueError('evidence.ledger_corrupt')
        reference = AcceptedUseRef(journal.stream_id, row[0], accepted[0])
        canonical, _, record, _ = _record(journal, reference, meter, historical=True)
        actual = record.get('basis_uses', ())
        if row[1] >= len(actual):
            raise StratboxValueError('evidence.ledger_corrupt')
        candidate = actual[row[1]]
        expected = (row[0], row[1], candidate.kind, candidate.subject_key.kind, candidate.subject_key.key,
            candidate.exact_identity, fingerprint(candidate.relevant_scope), candidate.role, canonical[3])
        if row != expected:
            raise StratboxValueError('evidence.ledger_corrupt')
        if candidate.relevant_scope.overlap_status(use.relevant_scope) == 'disjoint':
            continue
        witness=asset_witness(journal, reference, candidate, meter, historical=True)
        if witness is not None:
            clock,_=_acquisition_clock(journal,reference,witness[0],candidate,meter,True)
            observations.append((reference,candidate.exact_identity,clock))
    return tuple(observations), scanned, True
