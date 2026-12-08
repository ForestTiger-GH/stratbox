"""Failed publication retains safe exact targets and its actual effect causes."""
from datetime import datetime, timezone
import json

import pytest

from product_lifecycle_helpers import build_product
from stratbox.actions.catalog import DomainCatalog
from stratbox.core.storage.filestore import LocalFileStore
from stratbox.sdk import StrategyBox
from stratbox.shared.data.product_lifecycle import ProductPublicationIntent


@pytest.mark.parametrize('failure,transition_id', (
    ('rejected', 'rejected-successor'),
    ('rejected', 'https://private.example/secret-transition'),
    ('unknown', 'unknown-successor'),
), ids=('rejected', 'unsafe-transition-name', 'unknown'))
def test_publication_failure_keeps_exact_edition_causal_effect_and_safe_machine_view(tmp_path, monkeypatch,
                                                                                   failure, transition_id):
    with StrategyBox(domains=DomainCatalog({}), providers={'filestore': LocalFileStore(tmp_path)}) as box:
        first, successor = build_product(box), build_product(box, value=13)
        empty = box.products.current(first.scope.slot)
        if failure == 'rejected':
            intent = ProductPublicationIntent('initial', 'publish', first.scope.slot, empty,
                first.reference, 'Controlled initial publication.', datetime.now(timezone.utc))
            with box.invoke('command.release.publish', inputs={'intent': intent}) as initial:
                assert initial.outcome == 'succeeded', initial.diagnostics
        else:
            journal = box.session.store
            commit = journal._backend.commit_product_transition
            def lost_acknowledgement(*args, **options):
                commit(*args, **options)
                raise OSError('private-provider-secret must never enter a public diagnostic')
            monkeypatch.setattr(journal._backend, 'commit_product_transition', lost_acknowledgement)
        intent = ProductPublicationIntent(transition_id, 'publish', successor.scope.slot, empty,
            successor.reference, 'private reason must remain outside diagnostic context', datetime.now(timezone.utc))
        with box.invoke('command.release.publish', inputs={'intent': intent}) as result:
            assert result.outcome == ('failed' if failure == 'rejected' else 'unknown'), result.diagnostics
            receipt, = result.effects.values()
            assert receipt.status == failure and receipt.diagnostic_refs
            consequence = next(item for item in result.diagnostics
                if item.code == 'product.publication_' + failure)
            assert consequence.cause_refs == receipt.diagnostic_refs
            assert all(result.diagnostic(identity) is not None for identity in consequence.cause_refs)
            view = box.describe_diagnostic(result, consequence.diagnostic_id, max_bytes=8192)
            expected = {
                'edition_stream_id': successor.reference.stream_id,
                'edition_accepted_value_id': successor.reference.accepted_value_id,
                'edition_value_identity': successor.reference.value_identity,
                'transition_identity': intent.identity,
                'slot_identity': intent.slot.identity,
            }
            for field, value in expected.items():
                assert view['context'][field] == value
            assert view['location']['action_id'] == 'command.release.publish'
            assert view['location']['run_id'] == result.run_id
            assert all(view['location'][field] for field in ('scope_id', 'task_id', 'attempt_id',
                                                            'physical_work_id', 'intent_id'))
            assert tuple(view['cause_refs']) == receipt.diagnostic_refs
            serialized = json.dumps(view)
            assert len(serialized.encode()) <= 8192
            assert str(tmp_path) not in serialized and 'private-provider-secret' not in serialized
            assert 'private reason' not in serialized and 'https://' not in serialized
            if transition_id.startswith('https://'):
                assert 'transition_id' not in view['context']
                assert view['omitted_context_fields'] == 1
            else:
                assert view['context']['transition_id'] == transition_id
                assert view['omitted_context_fields'] == 0
            assert 'diagnostic.contract_violation' not in result.diagnostic_codes
            causes = {item.diagnostic_id: item for item in result.diagnostics}
            pending, seen = list(consequence.cause_refs), set()
            while pending:
                identity = pending.pop()
                if identity in seen:
                    continue
                seen.add(identity)
                pending.extend(causes[identity].cause_refs)
            expected_cause = 'product.publication_conflict' if failure == 'rejected' else 'internal.error'
            assert any(causes[identity].code == expected_cause for identity in seen)
        assert box.products.current(first.scope.slot).current == (
            first.reference if failure == 'rejected' else successor.reference)
        assert len(box.products.history(slot=first.scope.slot).records) == 1
