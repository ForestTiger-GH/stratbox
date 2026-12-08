"""Cold exact authority queries verify a small canonical witness path."""
from collections import Counter
from dataclasses import replace

import pytest

from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.core.storage.evidence import objects as object_module
from stratbox.core.storage.evidence.objects import encode
from stratbox.core.storage.evidence.proofs import AUTHORITY_FIELD, ProofReadCache, proof_item
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.source_context import SourceCoordinate, SourceUse
from stratbox.shared.data.state_evidence import AcceptedUseRef, AuthorityQuery


def fixture(count=1000):
    uses = tuple(SourceUse(SourceCoordinate('source.' + str(index)), 'input', 'verified')
        for index in range(count))
    return uses, Assessment(observed=tuple('coverage.' + str(index) for index in range(10000)))


def commit(journal, name, uses, assessment, ports=1):
    return journal.acceptance.commit_acceptance(commit_id=name, run_id='run', records=tuple({
        'accepted_value_id':name + '.' + str(index), 'value_identity':'value',
        'producer_action_id':'fixture', 'source_uses':tuple(list(uses)),
        'trusted_source_uses':tuple(list(uses)), 'assessment':assessment,
    } for index in range(ports)))


def query(journal, name, use):
    return AuthorityQuery('source_use', fingerprint(use),
        AcceptedUseRef(journal.journal.stream_id, name + '.0', 'value'), use.coordinate)


def record_ref(journal, name):
    return journal.evidence.accepted_summary(AcceptedUseRef(journal.journal.stream_id, name + '.0', 'value'))['record_ref']


def test_cold_positive_queries_do_not_hydrate_rich_proofs_or_recompute_all_authority(tmp_path, monkeypatch):
    directory = tmp_path / 'ledger'
    uses, assessment = fixture(4000)
    with StateEvidenceStore.open(directory) as journal:
        commit(journal, 'one', uses, assessment)
        compact = journal.evidence.read_object(record_ref(journal, 'one'))
        unrelated = {part.digest for field in ('source_uses', 'trusted_source_uses', 'assessment')
            for part in journal._backend.objects.closure((compact['proof_refs'][field],))}
    with StateEvidenceStore.open(directory) as journal:
        reads, original = [], journal._backend.objects.get
        def read(ref, **options):
            reads.append(ref)
            return original(ref, **options)
        def forbidden(*args, **kwargs):
            raise AssertionError('An exact authority query expanded the rich accepted record')
        monkeypatch.setattr(journal._backend.objects, 'get', read)
        monkeypatch.setattr(journal._backend, '_record_body', forbidden)
        monkeypatch.setattr(journal._backend, '_authority_rows', forbidden)
        for use in (uses[0], uses[-1]):
            assert journal.evidence.authority(query(journal, 'one', use)).authorized
        assert len(reads) == 6
        assert sum(ref.size for ref in reads) < 300000
        assert unrelated.isdisjoint(ref.digest for ref in reads)


@pytest.mark.parametrize('tamper', ('ordinal', 'forged-row', 'coordinate', 'record-swap'))
def test_exact_witness_rejects_corrupted_index_bindings(tmp_path, tamper):
    uses, assessment = fixture(129)
    with StateEvidenceStore.open(tmp_path / 'ledger') as journal:
        commit(journal, 'one', uses, assessment)
        wanted = query(journal, 'one', uses[0])
        assert journal.evidence.authority(wanted).authorized
        if tamper == 'ordinal':
            journal._backend._db.execute('UPDATE authority SET witness=100000 WHERE accepted_id=? AND subject=?',
                ('one.0', wanted.subject_identity))
        elif tamper == 'forged-row':
            journal._backend._db.execute('INSERT INTO authority VALUES(?,?,?,?,?,?)',
                ('one.0', 'source_use', 'forged', fingerprint(uses[0].coordinate), 'value', 100000))
            wanted = replace(wanted, subject_identity='forged')
        elif tamper == 'coordinate':
            journal._backend._db.execute('UPDATE authority SET coordinate=? WHERE accepted_id=? AND subject=?',
                ('forged-coordinate', 'one.0', wanted.subject_identity))
            wanted = replace(wanted, source_coordinate=None)
        else:
            commit(journal, 'another', uses, assessment)
            journal._backend._db.execute('UPDATE accepted_uses SET record_ref=? WHERE accepted_id=?',
                (encode(record_ref(journal, 'another')), 'one.0'))
        with pytest.raises(ValueError, match='evidence.ledger_corrupt'):
            journal.evidence.authority(wanted)
        with pytest.raises(ValueError, match='evidence.ledger_corrupt'):
            journal.validate_integrity()


def test_query_reverifies_witness_bytes_after_an_earlier_success(tmp_path):
    uses, assessment = fixture(129)
    with StateEvidenceStore.open(tmp_path / 'ledger') as journal:
        commit(journal, 'one', uses, assessment)
        wanted = query(journal, 'one', uses[0])
        assert journal.evidence.authority(wanted).authorized
        compact = journal.evidence.read_object(record_ref(journal, 'one'))
        root = compact['proof_refs'][AUTHORITY_FIELD]
        part = next(ref for ref in journal._backend.objects.closure((root,)) if ref.kind == 'proof.value')
        # Select a query whose exact ordinal is in the corrupted first leaf.
        subject = journal._backend._db.execute('SELECT subject,coordinate FROM authority WHERE accepted_id=? AND witness=0',
            ('one.0',)).fetchone()[0]
        wanted = replace(wanted, subject_identity=subject, source_coordinate=None)
        (journal.directory / 'objects' / part.digest).write_bytes(b'x' * part.size)
        with pytest.raises(ValueError, match='evidence.object_corrupt'):
            journal.evidence.authority(wanted)


@pytest.mark.parametrize('malformation', ('record', 'proof-map'))
def test_query_refuses_nonmapping_canonical_envelopes_with_typed_failure(malformation):
    uses, assessment = fixture(1)
    with StateEvidenceStore.memory() as journal:
        commit(journal, 'one', uses, assessment)
        compact = journal.evidence.read_object(record_ref(journal, 'one'))
        malformed = ('not a mapping',) if malformation == 'record' else {**compact, 'proof_refs':()}
        ref = journal._backend.objects.put('accepted.record', malformed)
        journal._backend._db.execute('UPDATE accepted_uses SET record_ref=? WHERE accepted_id=?', (encode(ref), 'one.0'))
        with pytest.raises(ValueError, match='evidence.ledger_corrupt'):
            journal.evidence.authority(query(journal, 'one', uses[0]))


@pytest.mark.parametrize('ports', (3, 10))
def test_nonempty_shared_authority_vectors_encode_once_across_ports_and_consumers(monkeypatch, ports):
    uses, assessment = fixture(129)
    encodes, hashes = Counter(), Counter()
    original_encode, original_hash = object_module._object_bytes, object_module.sha256
    def encoded(kind, value):
        raw = original_encode(kind, value)
        if kind.startswith('proof.') and b'"source_use"' in raw:
            encodes[raw] += 1
        return raw
    def hashed(raw=b''):
        if b'["kind","proof.' in raw[:160] and b'"source_use"' in raw:
            hashes[raw] += 1
        return original_hash(raw)
    monkeypatch.setattr(object_module, '_object_bytes', encoded)
    monkeypatch.setattr(object_module, 'sha256', hashed)
    with StateEvidenceStore.memory() as journal:
        commit(journal, 'first', uses, assessment, ports)
        commit(journal, 'second', uses, assessment, ports)
        assert journal.usage()['accepted_uses'] == 2 * ports
        assert len(encodes) == 2 and set(encodes.values()) == {1}
        assert set(hashes.values()) == {3}
        assert journal.evidence.authority(query(journal, 'first', uses[0])).authorized
        assert journal.evidence.authority(query(journal, 'second', uses[0])).authorized


@pytest.mark.parametrize('ports', (3, 10))
def test_group_hydration_shares_verified_decode_only_within_one_call(monkeypatch, ports):
    uses, assessment = fixture(129)
    with StateEvidenceStore.memory() as journal:
        fact = commit(journal, 'group', uses, assessment, ports)
        reads, original = Counter(), journal._backend.objects.get
        def read(ref, **options):
            if ref.kind.startswith('proof.'):
                reads[ref] += 1
            return original(ref, **options)
        monkeypatch.setattr(journal._backend.objects, 'get', read)
        first = tuple(journal.evidence.acceptance_records(fact))
        assert len(first) == ports and set(reads.values()) == {1}
        assert all(AUTHORITY_FIELD not in item for item in first)
        assert all(AUTHORITY_FIELD not in journal.evidence.accepted_summary(item['accepted_use_ref']).get('proof_refs', {})
            for item in first)
        second = tuple(journal.evidence.acceptance_records(fact))
        assert first == second and set(reads.values()) == {2}
        # A warm physical cache cannot satisfy an insufficient logical budget.
        cache = ProofReadCache(journal._backend.objects)
        ref = first[0]['record_ref']
        journal._backend._record_body(ref, proof_objects=cache)
        with pytest.raises(ValueError, match='evidence.object_limit'):
            journal._backend._record_body(ref, max_bytes=ref.size + 1, proof_objects=cache)


def test_group_read_cache_never_shares_mutable_assessment_state_between_yields():
    uses, _ = fixture(1)
    with StateEvidenceStore.memory() as journal:
        fact = commit(journal, 'group', uses, Assessment(coverage={'value':'original'}), 2)
        records = journal.evidence.acceptance_records(fact)
        first = next(records)
        first['assessment'].coverage['value'] = 'caller mutation'
        assert next(records)['assessment'].coverage == {'value':'original'}


def test_group_read_cache_rechecks_stamps_between_yields(tmp_path):
    uses, assessment = fixture(1)
    with StateEvidenceStore.open(tmp_path / 'ledger') as journal:
        fact = commit(journal, 'group', uses, assessment, 2)
        records = journal.evidence.acceptance_records(fact)
        first = next(records)
        proof = journal.evidence.read_object(first['record_ref'])['proof_refs']['assessment']
        (journal.directory / 'objects' / proof.digest).write_bytes(b'x' * proof.size)
        with pytest.raises(ValueError, match='evidence.object_corrupt'):
            next(records)


def test_indexed_proof_path_checks_branch_geometry_and_logical_budget():
    with StateEvidenceStore.memory() as journal:
        planner = journal._backend._proof_planner
        root, bodies = planner.describe(tuple(str(index) for index in range(20000)))
        planner.publish(bodies)
        for ordinal in (0, 127, 128, 16383, 16384, 19999):
            assert proof_item(root, ordinal, journal._backend.objects, max_bytes=1024**2) == str(ordinal)
        with pytest.raises(ValueError, match='evidence.object_limit'):
            proof_item(root, 0, journal._backend.objects, max_bytes=root.size)
        with pytest.raises(ValueError, match='evidence.manifest_invalid'):
            proof_item(root, 20000, journal._backend.objects, max_bytes=1024**2)
