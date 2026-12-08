"""Commit-time scientific checks, cancellation and unavailable canonical journal."""
from datetime import datetime, timezone
from threading import Event

import pytest

from stratbox.sdk.profile import LocalProfile
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.product_lifecycle import ProductPublicationIntent
from product_lifecycle_helpers import build_product
from tests.integration.standard_routes.test_lifecycle_current_work import acquired_product
from tests.integration.standard_routes.test_product_reliance import _managed_acquired
from tests.integration.standard_routes.test_required_qualification_reliance import negative_qualification


def _intent(box, edition, slot):
    return ProductPublicationIntent('commit-boundary', 'publish', slot,
        box.products.current(slot), edition, 'Controlled canonical commit boundary.', datetime.now(timezone.utc))


def test_science_invalidated_after_effect_preflight_is_refused_by_actual_commit(acquired_product, monkeypatch):
    box, _, source, _, rendered, _ = acquired_product
    edition, scope = _managed_acquired(box, source, rendered, publish=False)
    intent = _intent(box, edition, scope.slot)
    journal = box.session.store
    claim = next(claim for claim in box.evidence.qualifications(source.accepted_use('dataset')).claims
        if claim.kind == 'valid_observations')
    commit, entered = journal._backend.commit_product_transition, []
    def invalidate_then_commit(*args, **options):
        entered.append(True)
        negative_qualification(journal, claim, 'fail')
        return commit(*args, **options)
    monkeypatch.setattr(journal._backend, 'commit_product_transition', invalidate_then_commit)
    plan = box.prepare('command.release.publish', inputs={'intent': intent})
    with box.run(plan) as result:
        assert result.outcome == 'failed', result.diagnostics
    assert entered == [True]
    assert box.products.current(scope.slot) == intent.expected
    assert journal.products.resolve_product_transition(intent) is None
    assert journal.usage()['product_transitions'] == 0
    journal.validate_integrity()


@pytest.mark.parametrize('window', ('before-effect', 'after-commit'))
def test_cancellation_respects_publication_reservation_and_preserves_committed_fact(tmp_path, monkeypatch, window):
    import stratbox.core.publication.qualification as qualification
    entered, release = Event(), Event()
    with LocalProfile(tmp_path/'profile', artifact_root=tmp_path/'files') as profile:
        product = build_product(profile.box)
        intent = _intent(profile.box, product.reference, product.scope.slot)
        if window == 'before-effect':
            original = qualification.validate_product_edition
            def gate(*args, **options):
                result = original(*args, **options)
                entered.set(); assert release.wait(10)
                return result
            monkeypatch.setattr(qualification, 'validate_product_edition', gate)
        else:
            original = profile.box.session.store._backend.commit_product_transition
            def gate(*args, **options):
                result = original(*args, **options)
                entered.set(); assert release.wait(10)
                return result
            monkeypatch.setattr(profile.box.session.store._backend, 'commit_product_transition', gate)
        handle = profile.box.submit('command.release.publish', inputs={'intent': intent})
        try:
            assert entered.wait(10)
            handle.cancel()
        finally:
            release.set()
        with handle.result(10) as result:
            assert result.outcome == 'cancelled', result.diagnostics
        canonical = profile.box.session.store.products.resolve_product_transition(intent)
        assert (canonical is None) == (window == 'before-effect')
        assert profile.box.products.current(product.scope.slot).generation == (canonical is not None)
        effect_id = 'product:' + fingerprint((profile.journal.stream_id, intent))
        effect = profile.providers['effect_state'].get(effect_id)
        if canonical is not None:
            assert effect.status == 'confirmed'
            assert effect.value == canonical
        else:
            assert effect is None
        profile.box.session.store.validate_integrity()


