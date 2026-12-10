"""Real publication crash windows keep canonical truth separate from outputs."""
from datetime import datetime, timezone
import json
import subprocess
import sys

import pytest

from stratbox.sdk.profile import LocalProfile
from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.product_lifecycle import ProductPublicationIntent
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.errors import StratboxValueError
from product_lifecycle_helpers import build_product


def _intent(profile, product, transition='fault-fixture'):
    return ProductPublicationIntent(transition, 'publish', product.scope.slot,
        profile.box.products.current(product.scope.slot), product.reference,
        'Publication fault injection with exact accepted evidence.', datetime.now(timezone.utc))


def test_publication_receipt_acceptance_failure_preserves_canonical_and_effect_truth(tmp_path, monkeypatch):
    with LocalProfile(tmp_path/'profile', artifact_root=tmp_path/'files') as profile:
        product = build_product(profile.box)
        intent = _intent(profile, product)
        commit = profile.box.session.store._backend.commit_acceptance
        def refuse_receipt(**options):
            if options.get('command_id') == 'command.release.publish':
                raise StratboxValueError('journal.record_limit', context={
                    'actual_bytes': 2048, 'limit_bytes': 1024})
            return commit(**options)
        monkeypatch.setattr(profile.box.session.store._backend, 'commit_acceptance', refuse_receipt)
        with profile.box.invoke('command.release.publish', inputs={'intent': intent}) as result:
            assert result.outcome == 'failed', result.diagnostics
            assert not result.outputs
            assert any(item.code == 'journal.publication_failed' for item in result.diagnostics)
        publication = profile.box.session.store.products.resolve_product_transition(intent)
        assert publication.confirmation == 'confirmed'
        assert profile.box.products.current(product.scope.slot) == publication.current
        effect_id = 'product:' + fingerprint((profile.journal.stream_id, intent))
        assert profile.providers['effect_state'].get(effect_id).status == 'confirmed'
        monkeypatch.setattr(profile.box.session.store._backend, 'commit_acceptance', commit)
        with profile.box.invoke('command.release.publish', inputs={'intent': intent}) as replay:
            assert replay.outcome == 'succeeded', replay.diagnostics
            assert replay.output('publication') == publication
        assert profile.box.session.store.usage()['product_transitions'] == 1
        profile.box.session.store.validate_integrity()


def test_physical_retention_survives_failed_logical_acceptance_and_exact_retry(tmp_path, monkeypatch):
    with LocalProfile(tmp_path/'profile', artifact_root=tmp_path/'files') as profile:
        commit = profile.box.session.store._backend.commit_acceptance
        def refuse_retained_output(**options):
            if options.get('command_id') == 'command.artifact.commit':
                raise StratboxValueError('journal.record_limit', context={
                    'actual_bytes': 2048, 'limit_bytes': 1024})
            return commit(**options)
        monkeypatch.setattr(profile.box.session.store._backend, 'commit_acceptance', refuse_retained_output)
        request = {'material': Material(b'exact retained bytes before acceptance refusal'),
            'destination': 'retained-originals'}
        with profile.box.invoke('command.artifact.commit', inputs=request) as result:
            assert result.outcome == 'failed', result.diagnostics
            assert not result.outputs
            receipt, = result.effects.values()
            assert receipt.status == 'confirmed'
            retained = receipt.value
        assert profile.box.session.store.usage()['accepted_uses'] == 0
        assert profile.box.session.store.usage()['product_editions'] == 0
        assert profile.providers['filestore'].inspect_file(retained.location).identity == retained.identity
        monkeypatch.setattr(profile.box.session.store._backend, 'commit_acceptance', commit)
        with profile.box.invoke('command.artifact.commit', inputs=request) as retried:
            assert retried.outcome == 'succeeded', retried.diagnostics
            from stratbox.core.materials.references import same_physical_reference
            reference = retried.output('reference')
            assert same_physical_reference(reference, retained)
            assert reference.metadata == profile.providers['effect_state'].read_retention_basis(receipt.effect_id)['metadata']
            assert retried.accepted_use('reference') is not None
            assert retried.effects[receipt.effect_id] == receipt
        assert profile.box.session.store.usage()['product_editions'] == 0
        profile.box.session.store.validate_integrity()


def test_unavailable_required_journal_preserves_pending_effect_without_false_publication(tmp_path, monkeypatch):
    with LocalProfile(tmp_path/'profile', artifact_root=tmp_path/'files') as profile:
        product = build_product(profile.box)
        intent = _intent(profile, product)
        insert = profile.box.session.store._backend._insert_fact
        failed = False
        def lose_journal(fact, raw):
            nonlocal failed
            if fact.kind == 'product.published':
                failed = True
            if failed:
                raise OSError('Injected journal storage outage at the canonical boundary.')
            return insert(fact, raw)
        monkeypatch.setattr(profile.box.session.store._backend, '_insert_fact', lose_journal)
        with profile.box.invoke('command.release.publish', inputs={'intent': intent}) as result:
            assert result.outcome == 'unknown', result.diagnostics
            assert not result.outputs
            assert any(item.code == 'journal.publication_failed' for item in result.diagnostics)
            effect_id = 'product:' + fingerprint((profile.journal.stream_id, intent))
            assert result.effects[effect_id].status == 'unknown'
        monkeypatch.setattr(profile.box.session.store._backend, '_insert_fact', insert)
        assert profile.box.session.store.products.resolve_product_transition(intent) is None
        assert profile.box.products.current(product.scope.slot) == intent.expected
        assert profile.box.session.store.usage()['product_transitions'] == 0
        assert profile.providers['effect_state'].get(effect_id).status == 'unknown'
        profile.box.session.store.validate_integrity()


def test_sdk_transition_detail_preserves_withdrawal_reason_with_finite_read_and_projection(tmp_path):
    with LocalProfile(tmp_path/'profile', artifact_root=tmp_path/'files') as profile:
        product = build_product(profile.box)
        intent = _intent(profile, product)
        with profile.box.invoke('command.release.publish', inputs={'intent': intent}) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            current = result.output('publication').current
        withdrawal = ProductPublicationIntent('withdraw-with-reason', 'withdraw', product.scope.slot,
            current, product.reference, 'Withdraw the exact historical edition after review.',
            datetime.now(timezone.utc))
        with profile.box.invoke('command.release.withdraw', inputs={'intent': withdrawal}) as result:
            assert result.outcome == 'succeeded', result.diagnostics
        before = profile.box.session.evidence.knowledge_cut(), profile.box.session.store.usage()
        detail = profile.box.products.transition_detail('withdraw-with-reason', max_bytes=65536)
        assert detail['intent'] == withdrawal
        view = profile.box.describe_product(detail, max_bytes=16384)
        assert view['reason'] == withdrawal.reason and view['predecessor'] is None
        assert view['evaluated_at'] == withdrawal.evaluated_at.isoformat()
        assert view['proof_ref']['digest'] == detail['proof_ref'].digest
        assert view['complete'] and view['confirmation'] == 'confirmed'
        with pytest.raises(ValueError, match='page_limit'):
            profile.box.products.transition_detail('withdraw-with-reason', max_bytes=1)
        with pytest.raises(ValueError, match='page_limit'):
            profile.box.describe_product(detail, max_bytes=256)
        assert (profile.box.session.evidence.knowledge_cut(), profile.box.session.store.usage()) == before


_CRASH_PUBLICATION = '''
import json,os,sys
from pathlib import Path
from stratbox.sdk.profile import LocalProfile
from stratbox.shared.data.codecs.portable import restore_tree
directory,window=Path(sys.argv[1]),sys.argv[2]
intent=restore_tree(json.loads((directory/'intent.json').read_text()))
with LocalProfile(directory/'profile',artifact_root=directory/'files') as profile:
    backend=profile._runtime.store._backend
    commit=backend.commit_product_transition
    def crash(*args,**options):
        if window=='after-commit':
            commit(*args,**options)
        os._exit(73)
    backend.commit_product_transition=crash
    profile.box.invoke('command.release.publish',inputs={'intent':intent})
raise AssertionError('The declared crash window was not reached.')
'''


@pytest.mark.parametrize('window', ('before-commit', 'after-commit'))
def test_process_exit_preserves_pending_publication_and_reconciles_exact_commit(tmp_path, window, monkeypatch):
    with LocalProfile(tmp_path/'profile', artifact_root=tmp_path/'files') as profile:
        product = build_product(profile.box)
        intent = _intent(profile, product)
        effect_id = 'product:' + fingerprint((profile.journal.stream_id, intent))
    (tmp_path/'intent.json').write_text(json.dumps(canonical_tree(intent)))
    child = subprocess.run([sys.executable, '-c', _CRASH_PUBLICATION, str(tmp_path), window],
        capture_output=True, text=True, timeout=60)
    assert child.returncode == 73, child.stderr
    with LocalProfile(tmp_path/'profile', artifact_root=tmp_path/'files') as profile:
        assert profile.providers['effect_state'].get(effect_id).status == 'unknown'
        canonical = profile.box.session.store.products.resolve_product_transition(intent)
        assert (canonical is None) == (window == 'before-commit')
        attempts = []
        commit = profile.box.session.store._backend.commit_product_transition
        def count(*args, **options):
            attempts.append(True)
            return commit(*args, **options)
        monkeypatch.setattr(profile.box.session.store._backend, 'commit_product_transition', count)
        with profile.box.invoke('command.release.reconcile', inputs={'intent': intent}) as reconciled:
            assert reconciled.outcome == ('succeeded' if canonical else 'unknown'), reconciled.diagnostics
            if canonical:
                assert reconciled.output('resolution') == 'confirmed'
            else:
                assert any(item.code == 'effect.positive_evidence_required' for item in reconciled.diagnostics)
        with profile.box.invoke('command.release.publish', inputs={'intent': intent}) as replay:
            assert replay.outcome == ('succeeded' if canonical else 'unknown'), replay.diagnostics
            if canonical:
                assert replay.output('publication') == canonical
        assert not attempts
        assert profile.box.session.store.usage()['product_transitions'] == (1 if canonical else 0)
        assert profile.box.products.current(product.scope.slot).generation == (1 if canonical else 0)
        profile.box.session.store.validate_integrity()
