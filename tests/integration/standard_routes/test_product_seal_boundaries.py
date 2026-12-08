"""Exact candidate retention and acknowledgement boundaries of real sealing."""
from types import SimpleNamespace

import pytest

from stratbox.core.storage.evidence import payloads
from stratbox.sdk.profile import LocalProfile
from stratbox.shared.data.product_lifecycle import ProductCandidate
from product_lifecycle_helpers import build_product


def _assemble(profile, product):
    with profile.box.invoke('command.release.assemble', inputs={
            'requirements': product.requirements,
            'members': product.edition.manifest.members}) as result:
        assert result.outcome == 'succeeded', result.diagnostics
        return result.accepted_use('candidate'), result.output('candidate')


def _qualify(profile, reference):
    with profile.box.invoke('command.product.qualify', inputs={
            'candidate': profile.box.evidence.bind(reference)}) as result:
        assert result.outcome == 'succeeded', result.diagnostics
        assert result.output('assessment').eligible
        return result.accepted_use('assessment'), result.output('assessment')


def _seal_count(profile):
    return profile.box.session.store._backend._db.execute(
        "SELECT count(*) FROM accepted_uses WHERE producer='command.product.seal'").fetchone()[0]


def test_retired_candidate_cannot_be_substituted_by_an_equal_retained_occurrence_when_sealing(tmp_path):
    with LocalProfile(tmp_path/'profile', artifact_root=tmp_path/'files') as profile:
        product = build_product(profile.box)
        retired, original = _assemble(profile, product)
        retired_assessment, _ = _qualify(profile, retired)
        replacement, equal = _assemble(profile, product)
        replacement_assessment, _ = _qualify(profile, replacement)
        assert replacement != retired and replacement.value_identity == retired.value_identity
        assert equal == original
        profile.box.state.advance(max_pages=100)
        assert profile.box.session.store.retire_accepted((retired, retired_assessment)) == 2
        before = profile.box.session.store.usage()['product_editions'], _seal_count(profile)
        effects = tuple(profile.providers['effect_state'].page())
        with profile.box.invoke('command.product.seal', inputs={
                'candidate': profile.box.evidence.bind(retired),
                'assessment': profile.box.evidence.bind(retired_assessment)}) as refused:
            assert refused.outcome == 'failed' and not refused.outputs, refused.diagnostics
            assert any(item.code == 'evidence.accepted_use_missing' for item in refused.diagnostics), refused.diagnostics
        assert (profile.box.session.store.usage()['product_editions'], _seal_count(profile)) == before
        assert tuple(profile.providers['effect_state'].page()) == effects
        assert profile.box.products.current(product.scope.slot).generation == 0
        assert profile.box.evidence.value(replacement) == original
        with profile.box.invoke('command.product.seal', inputs={
                'candidate': profile.box.evidence.bind(replacement),
                'assessment': profile.box.evidence.bind(replacement_assessment)}) as admitted:
            assert admitted.outcome == 'succeeded', admitted.diagnostics
            assert admitted.output('edition').candidate == replacement
            assert admitted.output('edition').assessment == replacement_assessment
        assert profile.box.session.store.usage()['product_editions'] == before[0] + 1
        profile.box.session.store.validate_integrity()


@pytest.mark.parametrize('binding', ('live-input', 'canonical-input'))
def test_session_only_candidate_cannot_borrow_equal_retained_payload_when_sealing(tmp_path, monkeypatch, binding):
    directory, files = tmp_path/'profile', tmp_path/'files'
    with LocalProfile(directory, artifact_root=files) as profile:
        product = build_product(profile.box)
        retained, candidate = _assemble(profile, product)
        assessment, _ = _qualify(profile, retained)
    prepare = payloads.prepare_payload
    unsupported = []
    def leave_candidate_session_only(value, objects, *, max_value_bytes, shared_ref=None):
        if isinstance(value, ProductCandidate):
            unsupported.append(value)
            return None
        return prepare(value, objects, max_value_bytes=max_value_bytes, shared_ref=shared_ref)
    monkeypatch.setattr(payloads, 'prepare_payload', leave_candidate_session_only)
    with LocalProfile(directory, artifact_root=files) as profile:
        with profile.box.invoke('command.release.assemble', inputs={
                'requirements': product.requirements,
                'members': product.edition.manifest.members}) as assembled:
            assert assembled.outcome == 'succeeded', assembled.diagnostics
            reference, value = assembled.accepted_use('candidate'), assembled.output('candidate')
            assert unsupported == [value]
            assert reference != retained and reference.value_identity == retained.value_identity
            assert value == candidate
            record = profile.box.evidence.accepted(reference)
            assert record['payload_status'] == 'session_only' and record.get('value_payload_ref') is None
            assert profile.box.evidence.value(retained) == value
            before = profile.box.session.store.usage()['product_editions'], _seal_count(profile)
            with profile.box.invoke('command.product.qualify', inputs={'candidate': value}) as refused:
                assert refused.outcome == 'failed' and not refused.outputs, refused.diagnostics
                assert any(item.code == 'product.retention_required' for item in refused.diagnostics), refused.diagnostics
            selected = value if binding == 'live-input' else profile.box.evidence.bind(reference)
            with profile.box.invoke('command.product.seal', inputs={
                    'candidate': selected, 'assessment': profile.box.evidence.bind(assessment)}) as refused:
                assert refused.outcome == 'failed' and not refused.outputs, refused.diagnostics
                expected = 'product.retention_required' if binding == 'live-input' else 'evidence.payload_unavailable'
                assert any(item.code == expected for item in refused.diagnostics), refused.diagnostics
            assert (profile.box.session.store.usage()['product_editions'], _seal_count(profile)) == before
            assert profile.box.products.current(product.scope.slot).generation == 0
            assert profile.box.session.store.usage()['product_transitions'] == 0
            profile.box.session.store.validate_integrity()


def test_seal_commit_lost_acknowledgement_resolves_one_exact_edition_without_handler_reexecution(tmp_path, monkeypatch):
    from stratbox.core.publication import qualification
    directory, files = tmp_path/'profile', tmp_path/'files'
    with LocalProfile(directory, artifact_root=files) as profile:
        product = build_product(profile.box)
        candidate, _ = _assemble(profile, product)
        assessment, _ = _qualify(profile, candidate)
        before = profile.box.session.store.usage()
        handled, committed = [], []
        seal = qualification.product_seal
        def count_seal(*args, **kwargs):
            handled.append(True)
            return seal(*args, **kwargs)
        commit = profile.box.session.store._backend.commit_acceptance
        def lose_committed_seal_reply(**options):
            fact = commit(**options)
            if options.get('command_id') == 'command.product.seal':
                committed.append(SimpleNamespace(options=options, fact=fact))
                raise OSError('Injected response loss after the actual product seal acceptance transaction.')
            return fact
        monkeypatch.setattr(qualification, 'product_seal', count_seal)
        monkeypatch.setattr(profile.box.session.store._backend, 'commit_acceptance', lose_committed_seal_reply)
        with profile.box.invoke('command.product.seal', inputs={
                'candidate': profile.box.evidence.bind(candidate),
                'assessment': profile.box.evidence.bind(assessment)}) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            reference, edition = result.accepted_use('edition'), result.output('edition')
            facts = tuple(fact for fact in profile.journal.read(run_id=result.run_id)
                if fact.kind == 'acceptance.committed' and fact.command_id == 'command.product.seal')
            assert facts == (committed[0].fact,)
        assert handled == [True] and len(committed) == 1
        fact = committed[0].fact
        member, = profile.box.session.evidence.acceptance_records(fact)
        assert member['accepted_use_ref'] == reference
        assert edition.candidate == candidate and edition.assessment == assessment
        assert profile.box.session.store.products.product_edition(reference) == edition
        assert profile.box.session.store.products.product_edition_record(reference).sequence == fact.sequence
        assert profile.box.session.store.usage()['product_editions'] == before['product_editions'] + 1
        assert profile.box.session.store._backend._db.execute(
            "SELECT count(*) FROM roots WHERE owner_type='product.header' AND owner_id=?",
            (reference.accepted_value_id,)).fetchone() == (1,)
        assert not profile.box.session.store._backend._prepared
        monkeypatch.setattr(profile.box.session.store._backend, 'commit_acceptance', commit)
        exact = tuple(profile.box.session.store._backend._db.iterdump())
        replay = {name: value for name, value in committed[0].options.items() if name != 'reservation_id'}
        assert profile.box.session.store._backend.commit_acceptance(**replay) == fact
        assert profile.box.session.store.acceptance.resolve_commit(committed[0].options['commit_id']) == fact
        assert tuple(profile.box.session.store._backend._db.iterdump()) == exact
        assert profile.box.products.current(product.scope.slot).generation == 0
        assert profile.box.session.store.usage()['product_transitions'] == 0
        profile.box.session.store.validate_integrity()
    with LocalProfile(directory, artifact_root=files) as reopened:
        assert reopened.box.session.store.products.product_edition(reference) == edition
        assert reopened.box.session.store.products.product_edition_record(reference).sequence == fact.sequence
        assert reopened.box.session.store.acceptance.resolve_commit(committed[0].options['commit_id']) == fact
        assert reopened.box.session.store.usage()['product_editions'] == before['product_editions'] + 1
        assert reopened.box.products.current(product.scope.slot).generation == 0
        reopened.box.session.store.validate_integrity()
