"""Prepared payload reuse preserves finite ownership and full read verification."""
from dataclasses import replace
from random import Random

import pytest

from stratbox.core.observability.journal import MemoryJournal, SQLiteJournal
from stratbox.core.storage.evidence.objects import ImmutableObjects
from stratbox.core.storage.evidence.payloads import read_payload
from stratbox.shared.data.codecs.identity import fingerprint


@pytest.fixture(params=(False, True), ids=('memory', 'disk'))
def journal(request, tmp_path):
    with (SQLiteJournal(tmp_path / 'ledger') if request.param else MemoryJournal()) as owner:
        yield owner


def large_value():
    return {'bytes':Random(17).randbytes(150000)}


def commit(owner, ref, value, name='one'):
    fact = owner.commit_acceptance(commit_id=name, run_id='run', records=({
        'accepted_value_id':name, 'value_identity':fingerprint(value),
        'producer_action_id':'command.fixture', 'producer_authority':'none',
        'output_name':'value', 'value_payload_ref':ref, 'payload_status':'retained',
    },))
    return next(owner.acceptance_records(fact))['accepted_use_ref']


def track_reads(monkeypatch, objects):
    reads, original = [], objects._read
    def read(ref):
        reads.append(ref.digest)
        return original(ref)
    monkeypatch.setattr(objects, '_read', read)
    return reads


def damage(owner, ref, *, missing=False):
    if owner.directory is None:
        if missing:
            owner.objects._memory.pop(ref.digest)
        else:
            owner.objects._memory[ref.digest] = b'x' * ref.size
    else:
        path = owner.directory / 'objects' / ref.digest
        if missing:
            path.unlink()
        else:
            path.write_bytes(b'x' * ref.size)


def test_fresh_consumers_and_commit_reuse_verified_bodies_but_public_reads_verify(journal, monkeypatch):
    value = large_value()
    ref = journal.prepare_value(value, lease_id='first')
    payload_digests = {part.digest for part in journal.objects.closure((ref,))}
    reads = track_reads(monkeypatch, journal.objects)
    assert journal.retain_prepared(ref, lease_id='second')
    assert not reads
    # A many-port logical acceptance already owns exactly this root.
    stamps, original = [], journal.objects._object_stamp
    def stamp(part):
        stamps.append(part.digest)
        return original(part)
    monkeypatch.setattr(journal.objects, '_object_stamp', stamp)
    for _ in range(10):
        assert journal.retain_prepared(ref, lease_id='second')
    assert not stamps and not reads
    accepted = commit(journal, ref, value)
    assert not payload_digests.intersection(reads)
    journal.release_prepared('first')
    journal.release_prepared('second')
    reads.clear()
    assert journal.value(accepted, max_bytes=1024**2) == value
    assert payload_digests.issubset(reads)
    reads.clear()
    journal.validate_integrity()
    assert payload_digests.issubset(reads)


def test_independent_prepared_leases_protect_until_the_last_consumer_releases(journal):
    ref = journal.prepare_value(42, lease_id='first')
    assert journal.retain_prepared(ref, lease_id='second')
    assert journal.release_prepared('first')
    assert journal.collect_objects()['objects_deleted'] == 0
    assert journal.release_prepared('second')
    assert journal.collect_objects()['objects_deleted'] == 1
    assert journal.objects.verification_usage()['entries'] == 0
    assert not journal.retain_prepared(ref, lease_id='third')
    assert not journal._prepared


def test_partial_authorized_collection_is_a_recoverable_cache_miss(journal):
    value = large_value()
    ref = journal.prepare_value(value, lease_id='first')
    journal.release_prepared('first')
    assert journal.collect_objects(limit=1)['objects_deleted'] == 1
    assert ref.digest in journal.objects._sizes
    assert not journal.retain_prepared(ref, lease_id='next')
    assert not journal._prepared
    assert journal.prepare_value(value, lease_id='next') == ref
    assert read_payload(ref, journal.objects, max_bytes=1024**2) == value
    assert journal.collect_objects()['objects_deleted'] == 0


@pytest.mark.parametrize('missing', (False, True), ids=('corrupt', 'missing'))
def test_external_damage_is_never_a_cache_miss(journal, missing):
    ref = journal.prepare_value(large_value(), lease_id='first')
    child = next(part for part in journal.objects.closure((ref,)) if part.kind == 'value.chunk')
    journal.release_prepared('first')
    damage(journal, child, missing=missing)
    with pytest.raises(ValueError, match='evidence.object_missing' if missing else 'evidence.object_corrupt'):
        journal.retain_prepared(ref, lease_id='next')
    assert not journal._prepared and journal.checkpoint().tail == 0


def test_partial_collection_does_not_hide_damage_in_a_surviving_sibling(journal):
    ref = journal.prepare_value(large_value(), lease_id='first')
    children = tuple(part for part in journal.objects.closure((ref,)) if part.kind == 'value.chunk')
    assert len(children) > 1
    journal.release_prepared('first')
    assert journal.collect_objects(limit=1)['objects_deleted'] == 1
    surviving = next(part for part in children if part.digest in journal.objects._sizes)
    damage(journal, surviving)
    with pytest.raises(ValueError, match='evidence.object_corrupt'):
        journal.retain_prepared(ref, lease_id='next')
    assert not journal._prepared


def test_same_lease_shortcut_cannot_hide_damage_at_the_acceptance_boundary(journal):
    value = large_value()
    ref = journal.prepare_value(value, lease_id='same')
    child = next(part for part in journal.objects.closure((ref,)) if part.kind == 'value.chunk')
    damage(journal, child)
    assert journal.retain_prepared(ref, lease_id='same')
    with pytest.raises(ValueError, match='evidence.object_corrupt'):
        commit(journal, ref, value)
    assert journal.checkpoint().tail == 0 and journal.usage()['accepted_uses'] == 0
    with pytest.raises(ValueError, match='evidence.object_corrupt'):
        journal.read_object(child)


def test_changed_file_stamp_requires_a_new_digest_check(tmp_path, monkeypatch):
    with SQLiteJournal(tmp_path / 'ledger') as owner:
        ref = owner.prepare_value(42, lease_id='first')
        path = owner.directory / 'objects' / ref.digest
        replacement = tmp_path / 'same-bytes'
        replacement.write_bytes(path.read_bytes())
        replacement.replace(path)
        reads = track_reads(monkeypatch, owner.objects)
        assert owner.retain_prepared(ref, lease_id='second')
        assert reads == [ref.digest]
        assert owner.retain_prepared(ref, lease_id='third')
        assert reads == [ref.digest]
        owner.read_object(ref)
        assert reads == [ref.digest, ref.digest]


def test_reopen_discards_verification_tickets(tmp_path, monkeypatch):
    directory = tmp_path / 'ledger'
    with SQLiteJournal(directory) as owner:
        ref = owner.prepare_value(large_value(), lease_id='first')
        closure = {part.digest for part in owner.objects.closure((ref,))}
        assert owner.objects.verification_usage()['entries'] > 0
    with SQLiteJournal(directory) as reopened:
        assert reopened.objects.verification_usage()['entries'] == 0
        reads = track_reads(monkeypatch, reopened.objects)
        assert reopened.retain_prepared(ref, lease_id='next')
        assert set(reads) == closure
        reads.clear()
        assert reopened.retain_prepared(ref, lease_id='another')
        assert not reads


def test_verification_metadata_and_entry_budgets_remain_finite():
    owner = ImmutableObjects(None, 'finite-test', max_verified_entries=3, max_verified_bytes=5000)
    children = tuple(owner.put('value.canonical', str(index).encode()) for index in range(20))
    root = owner.put('proof.refs', children)
    assert owner.verify_owned_closure((root,))
    usage = owner.verification_usage()
    assert usage['entries'] <= usage['max_entries'] == 3
    assert usage['metadata_bytes'] <= usage['max_metadata_bytes'] == 5000
    assert root.digest not in owner._verified
    assert owner.collect(set(), limit=100)['objects_deleted'] == 21
    assert owner.verification_usage()['entries'] == owner.verification_usage()['metadata_bytes'] == 0


def test_retainer_checks_reference_binding_and_finite_lease_capacity(journal):
    ref = journal.prepare_value(42, lease_id='first')
    with pytest.raises(ValueError, match='evidence.realm_mismatch'):
        journal.retain_prepared(replace(ref, realm='foreign'), lease_id='other')
    with pytest.raises(ValueError, match='evidence.manifest_invalid'):
        journal.retain_prepared(replace(ref, kind='proof.refs'), lease_id='other')
    for index in range(999):
        assert journal.retain_prepared(ref, lease_id=str(index))
    with pytest.raises(RuntimeError, match='evidence.capacity_exhausted'):
        journal.retain_prepared(ref, lease_id='over-budget')
    assert len(journal._prepared) == 1000
    assert journal.release_prepared('first')
    assert journal.retain_prepared(ref, lease_id='after-release')
