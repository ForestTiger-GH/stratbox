"""Large exact claim pages preserve authority within unchanged finite budgets."""
from collections import Counter
from contextlib import nullcontext
from datetime import datetime, timezone
from types import SimpleNamespace

import pytest

from stratbox.core.execution.inputs import canonical
from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.core.publication.authority import ProductReadBudget
from stratbox.core.publication.qualification import _member
from stratbox.core.storage.evidence import lifecycle
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.processing.basis import BasisKey, BasisManifest, BasisUse
from stratbox.shared.data.qualifications import QualificationClaim, QualificationRequirement, QualificationSubject, RuleRef, ScopeRef
from stratbox.shared.data.state_evidence import AcceptedUseRef
from stratbox.shared.errors import StratboxValueError


class ClaimProvider:
    """Finite canonical page protocol; the consumer cannot invent its suffix."""
    def __init__(self, count):
        self.owner = StateEvidenceStore.memory()
        self.value_body = SourceDataset('fixture', ({'value': 7},), assessment=Assessment('complete'))
        self.reference = AcceptedUseRef(self.owner.journal.stream_id, 'value', fingerprint(self.value_body))
        proof = self.owner._backend.objects.put('proof.fixture', ('exact',))
        self.claims = tuple(QualificationClaim('valid_observations',
            QualificationSubject(self.reference.value_identity, accepted_use=self.reference),
            ScopeRef('source', 'fixture'), RuleRef('fixture.rule.' + str(i), '1'),
            'exact-basis', 'pass', proof) for i in range(count))
        self.payload = self.owner.acceptance.prepare_value(self.value_body, lease_id='fixture')
        self.record_ref = self.owner._backend.objects.put('acceptance.record', {'fixture': 'value'})
        self.requests = []

    def accepted_record(self, reference, **options):
        assert reference == self.reference
        return {'accepted_use_ref': reference, 'value_identity': reference.value_identity,
            'payload_status': 'retained', 'value_payload_ref': self.payload,
            'record_ref': self.record_ref, 'value_kind': 'data.source_dataset'}

    def value_size(self, reference, **options):
        return 128

    def value(self, reference, **options):
        assert reference == self.reference
        return self.value_body

    def qualifications(self, reference, *, limit, scan_limit, max_bytes, **options):
        assert reference == self.reference
        if max_bytes > 1024**3:
            raise StratboxValueError('evidence.query_invalid')
        count = min(len(self.claims), limit, scan_limit, max_bytes // 64)
        self.requests.append((limit, scan_limit, max_bytes, count))
        return SimpleNamespace(claims=self.claims[:count], complete=count == len(self.claims),
            bytes_used=count * 64, scanned=count)

    def authority(self, query):
        raise AssertionError('The fixture has no independent source/certificate authority.')

    def currentness(self, request):
        assert all(any(requirement.matches(claim) for claim in self.claims)
            for requirement in request.required_qualifications)
        return SimpleNamespace(complete=True, status='historical', bytes_used=0, scanned=0)

    def pin(self, references):
        return nullcontext()


@pytest.mark.parametrize('count, complete, maximum', (
    (1001, True, 1024**2), (10001, False, 1024**2), (1001, True, 2*1024**3)))
def test_canonical_input_retains_complete_large_claim_window_without_partial_authority(monkeypatch, count, complete, maximum):
    provider = ClaimProvider(count)
    try:
        monkeypatch.setattr(canonical, 'canonical_references', lambda *args: (provider.reference,))
        task = SimpleNamespace(spec=SimpleNamespace(command=SimpleNamespace(inputs={})))
        meter = SimpleNamespace(remaining=lambda name: None, charge=lambda *args: None)
        _, records, values, pins = canonical.restore_canonical_inputs(provider, task, {}, None,
            pin=provider.pin, max_bytes=maximum, meter=meter)
        try:
            claims = records[provider.reference]['qualification_claims']
            assert claims == (provider.claims if complete else ())
            assert values[provider.reference] == provider.value_body
            assert all(claim.subject.accepted_use == provider.reference for claim in claims)
            assert provider.requests[0][3] == min(count, 10000)
            assert provider.requests[0][2] <= min(maximum, 1024**3)
        finally:
            pins.close()
    finally:
        provider.owner.close()


def member_fixture(provider):
    policy = SimpleNamespace(require_current=False, allow_known_partial=False)
    scope = SimpleNamespace(evaluated_at=datetime(2026, 12, 2, tzinfo=timezone.utc), measurement_window=None)
    manifest = SimpleNamespace(requirements=SimpleNamespace(policy=policy, cross_member_rules=()), scope=scope)
    member = SimpleNamespace(content=provider.reference, artifact=None, representation=None)
    rule = SimpleNamespace(allowed_types=('data.source_dataset',), producer_ids=(), target_ids=(),
        required_semantics=(), native_type_id=None, completeness='complete',
        qualifications=(QualificationRequirement('valid_observations', provider.claims[-1].scope,
            provider.claims[-1].rule),), required_qualification_kinds=(), required_metrics=(), required_perimeter=None,
        representation_profile_id=None)
    return SimpleNamespace(manifest=manifest), member, rule


@pytest.mark.parametrize('count, maximum, scans, succeeds', (
    (1001, 1024**2, 10000, True), (10001, 1024**2, 10000, False),
    (1001, 2000, 10000, False), (1001, 1024**2, 1000, False)))
def test_product_claim_window_preserves_exact_count_byte_and_scan_bounds(count, maximum, scans, succeeds):
    provider = ClaimProvider(count)
    try:
        candidate, member, rule = member_fixture(provider)
        budget = ProductReadBudget(provider, maximum, scans)
        if succeeds:
            result = _member(candidate, member, rule, budget, provider.owner.evidence.knowledge_cut(),
                policy='pinned', assumptions=(), context=None, physical=False)
            assert provider.requests[0][3] == count
            assert result[2] == (provider.claims[-1],)
        else:
            with pytest.raises(ValueError, match='evidence.(scan|page|object)_limit'):
                _member(candidate, member, rule, budget, None, policy='pinned', assumptions=(),
                    context=None, physical=False)
        assert budget.used <= maximum and budget.scanned <= scans
    finally:
        provider.owner.close()


def accepted_claims(journal, count=16):
    scope = ScopeRef('source', 'fixture')
    basis = BasisManifest((BasisUse('method', BasisKey('method', 'fixture.validator'),
        'v1', 'validate', scope),), 'fixture')
    proof = journal._backend.objects.put('proof.fixture', ('exact',))
    claims = tuple(QualificationClaim('valid_observations',
        QualificationSubject('scientific', pending_member='value'),
        scope, RuleRef('fixture.rule.' + str(i), '1'), basis.identity, 'pass', proof)
        for i in range(count))
    journal.acceptance.commit_acceptance(commit_id='value', run_id='fixture', records=({
        'accepted_value_id': 'value', 'value_identity': 'scientific', 'output_name': 'value',
        'producer_action_id': 'command.fixture', 'producer_authority': 'validation',
        'basis_manifest': basis, 'basis_complete': True, 'qualification_claims': claims},))
    return AcceptedUseRef(journal.journal.stream_id, 'value', 'scientific')


def test_indexed_query_avoids_repeated_paths_but_preserves_exact_claim_authority(monkeypatch):
    with StateEvidenceStore.memory() as journal:
        reference = accepted_claims(journal)
        reads = Counter()
        original = journal._backend.objects.get
        def counted(ref, **options):
            reads[ref] += 1
            return original(ref, **options)
        monkeypatch.setattr(journal._backend.objects, 'get', counted)
        cache, indexed = lifecycle.ProofReadCache, lifecycle.IndexedProofReader
        class LegacyReader:
            def __init__(self, ref, objects, **options):
                self.ref, self.objects = ref, objects
            def item(self, ordinal):
                return lifecycle.proof_item(self.ref, ordinal, self.objects, max_bytes=self.objects.remaining)
        monkeypatch.setattr(lifecycle, 'IndexedProofReader', LegacyReader)
        monkeypatch.setattr(lifecycle, 'ProofReadCache', lambda objects: objects)
        before = journal.evidence.qualifications(reference, limit=16, scan_limit=16, max_bytes=16*1024**2)
        uncached = sum(reads.values())
        reads.clear()
        monkeypatch.setattr(lifecycle, 'ProofReadCache', cache)
        monkeypatch.setattr(lifecycle, 'IndexedProofReader', indexed)
        after = journal.evidence.qualifications(reference, limit=16, scan_limit=16, max_bytes=16*1024**2)
        assert after.complete and len(after.claims) == 16
        assert (after.accepted_use, after.claims, after.knowledge_cut, after.cursor, after.scanned) == (
            before.accepted_use, before.claims, before.knowledge_cut, before.cursor, before.scanned)
        assert after.bytes_used < before.bytes_used
        assert sum(reads.values()) < uncached // 4
        with pytest.raises(ValueError, match='evidence.object_limit'):
            journal.evidence.qualifications(reference, limit=16, scan_limit=16, max_bytes=1)


def test_query_local_decode_cache_observes_missing_exact_immutable_object(monkeypatch):
    with StateEvidenceStore.memory() as journal:
        reference = accepted_claims(journal)
        original = journal._backend._lifecycle_authority
        changed = False
        def remove_after_first_authority(compact, *args, **options):
            nonlocal changed
            result = original(compact, *args, **options)
            if not changed:
                changed = True
                proof = compact['proof_refs']['qualification_claims']
                journal._backend.objects._memory.pop(proof.digest)
            return result
        monkeypatch.setattr(journal._backend, '_lifecycle_authority', remove_after_first_authority)
        with pytest.raises(ValueError, match='evidence.object_missing'):
            journal.evidence.qualifications(reference, limit=16, scan_limit=16, max_bytes=16*1024**2)
