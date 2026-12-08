"""Managed product Action routes preserve canonical truth and real local effects."""
from datetime import datetime, timezone

from stratbox.actions.catalog import DomainCatalog
from stratbox.core.storage.filestore import LocalFileStore
from stratbox.sdk import StrategyBox
from product_lifecycle_helpers import build_originals, build_product, table_requirements


def test_build_and_publish_are_separate_admitted_action_obligations(tmp_path):
    with StrategyBox(domains=DomainCatalog({}), providers={'filestore': LocalFileStore(tmp_path)}) as box:
        product = build_product(box)
        empty = box.products.current(product.scope.slot)
        assert empty.current is None and empty.generation == 0
        with box.invoke('operation.release.publish', inputs={
                'edition': box.evidence.bind(product.reference), 'expected_token': empty,
                'transition_id': 'publication-one', 'reason': 'Publish the selected finite table.',
                'evaluated_at': datetime.now(timezone.utc)}) as published:
            assert published.outcome == 'succeeded', published.diagnostics
            receipt = published.output('publication')
        assert receipt.current.current == product.reference
        assert box.products.current(product.scope.slot) == receipt.current
        assert box.products.edition(product.reference).manifest_identity == product.edition.manifest_identity
        assert box.products.manifest(product.reference)['complete']
        assert box.products.editions().records[0].accepted_use == product.reference


def test_originals_have_an_exact_product_occurrence_without_scientific_relabeling(tmp_path):
    from stratbox.shared.data.materials.carriers import Material
    with StrategyBox(domains=DomainCatalog({}), providers={'filestore': LocalFileStore(tmp_path)}) as box:
        product = build_originals(box, Material(b'raw source bytes'))
        assert product.member.content == product.member.representation
        assert product.edition.manifest.coverage.status == 'complete'
        assert box.products.current(product.scope.slot).current is None
        assert (tmp_path / product.member.artifact.reference.location).read_bytes() == b'raw source bytes'


def test_cascade_builds_requested_members_against_independent_obligations(tmp_path):
    from stratbox.actions.preparation.requests import InvocationRequest
    from stratbox.shared.data.assessment import Assessment
    from stratbox.shared.data.datasets.models import SourceDataset
    with StrategyBox(domains=DomainCatalog({}), providers={'filestore': LocalFileStore(tmp_path)}) as box:
        requirements, profile = table_requirements(box)
        dataset = SourceDataset('fixture', ({'period': '2026-11', 'metric': 'balance', 'value': 12},),
                                assessment=Assessment('complete'))
        request = InvocationRequest('scenario.analysis.prepare', inputs={'dataset': dataset})
        with box.invoke('cascade.analysis.release', inputs={
                'requirements': requirements, 'member_requests': ({
                    'key': requirements.member_rules[0].key, 'profile_id': profile.profile_id,
                    'request': request, 'destination': 'cascade-members'},),
                'expected_token': box.products.current(requirements.slot),
                'transition_id': 'cascade-one', 'reason': 'Publish a finite requested table.',
                'evaluated_at': datetime.now(timezone.utc)}) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            edition = result.output('edition')
            assert len(edition.manifest.members) == 1
            assert result.output('publication').current.current == result.accepted_use('edition')


def test_empty_execution_cannot_weaken_independently_required_members(tmp_path):
    with StrategyBox(domains=DomainCatalog({}), providers={'filestore': LocalFileStore(tmp_path)}) as box:
        requirements, _ = table_requirements(box)
        with box.invoke('operation.product.build', inputs={
                'requirements': requirements, 'members': ()}) as result:
            assert result.outcome == 'failed', result.diagnostics
            assert 'edition' not in result.outputs
            assert box.products.current(requirements.slot).generation == 0


def test_conditional_replacement_historical_withdrawal_and_replay_use_exact_occurrences(tmp_path):
    from stratbox.shared.data.product_lifecycle import ProductPublicationIntent
    with StrategyBox(domains=DomainCatalog({}), providers={'filestore': LocalFileStore(tmp_path)}) as box:
        first, second = build_product(box), build_product(box, value=13)
        empty = box.products.current(first.scope.slot)
        publication = ProductPublicationIntent('first', 'publish', first.scope.slot, empty,
            first.reference, 'Initial finite edition.', datetime.now(timezone.utc))
        with box.invoke('command.release.publish', inputs={'intent': publication}) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            one = result.output('publication')
        with box.invoke('command.release.publish', inputs={'intent': publication}) as replay:
            assert replay.outcome == 'succeeded', replay.diagnostics
            assert replay.output('publication') == one
        stale = ProductPublicationIntent('stale', 'publish', first.scope.slot, empty,
            second.reference, 'Stale current token.', datetime.now(timezone.utc))
        with box.invoke('command.release.publish', inputs={'intent': stale}) as conflict:
            assert conflict.outcome == 'failed', conflict.diagnostics
        assert box.products.current(first.scope.slot) == one.current
        replacement = ProductPublicationIntent('second', 'replace', first.scope.slot, one.current,
            second.reference, 'Replace with a corrected member.', datetime.now(timezone.utc), first.reference)
        with box.invoke('command.release.replace', inputs={'intent': replacement}) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            two = result.output('publication')
        historical = ProductPublicationIntent('withdraw-history', 'withdraw', first.scope.slot, two.current,
            first.reference, 'Withdraw the historical edition.', datetime.now(timezone.utc))
        with box.invoke('command.release.withdraw', inputs={'intent': historical}) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            withdrawn = result.output('publication')
        assert withdrawn.current.current == second.reference
        with box.invoke('command.release.reconcile', inputs={'intent': historical}) as reconciled:
            assert reconciled.outcome == 'succeeded', reconciled.diagnostics
            assert reconciled.output('publication') == withdrawn
        final = ProductPublicationIntent('withdraw-current', 'withdraw', first.scope.slot, withdrawn.current,
            second.reference, 'Withdraw the current edition.', datetime.now(timezone.utc))
        with box.invoke('command.release.withdraw', inputs={'intent': final}) as result:
            assert result.outcome == 'succeeded', result.diagnostics
        assert box.products.current(first.scope.slot).current is None
        history = box.products.history(slot=first.scope.slot)
        assert [record.operation for record in history.records] == ['publish', 'replace', 'withdraw', 'withdraw']
        assert box.products.value(first.reference) == first.edition


def test_machine_product_pages_are_bounded_and_keep_source_completeness(tmp_path):
    import json
    from dataclasses import replace
    from stratbox.shared.data.qualifications import QualificationFinding
    with StrategyBox(domains=DomainCatalog({}), providers={'filestore': LocalFileStore(tmp_path)}) as box:
        product = build_product(box)
        projection = box.describe_product(product.edition, max_bytes=16384)
        assert projection['schema'] == 'stratbox.product/1' and projection['complete']
        assert str(tmp_path) not in json.dumps(projection)
        assert product.member.artifact.reference.location not in json.dumps(projection)
        assert projection['members'][0]['content']['accepted_value_id'] == product.content.accepted_value_id
        findings = (QualificationFinding('coverage', 'pass', 'fixture.covered'),
                    QualificationFinding('availability', 'pass', 'fixture.available'))
        assessment = box.describe_product(replace(product.edition.qualification, findings=findings),
                                           limit=1, max_bytes=4096)
        assert assessment['source_complete']
        assert assessment['findings'][0]['dimension'] and assessment['findings'][0]['code']
        assert not assessment['complete'] and assessment['view_truncated']
        intent_view = box.describe_product(product.requirements, max_bytes=4096)
        assert intent_view['required_count'] == 1 and intent_view['complete']


def test_unknown_publication_reconciles_exact_commit_without_republishing(tmp_path, monkeypatch):
    from stratbox.shared.data.product_lifecycle import ProductPublicationIntent
    with StrategyBox(domains=DomainCatalog({}), providers={'filestore': LocalFileStore(tmp_path)}) as box:
        product = build_product(box)
        intent = ProductPublicationIntent('lost-ack', 'publish', product.scope.slot,
            box.products.current(product.scope.slot), product.reference, 'Controlled acknowledgement loss.',
            datetime.now(timezone.utc))
        journal = box.session.store
        original = journal._backend.commit_product_transition
        calls = []

        def lose_after_commit(*args, **options):
            value = original(*args, **options)
            calls.append(value)
            raise OSError('Canonical commit succeeded before acknowledgement loss')

        monkeypatch.setattr(journal._backend, 'commit_product_transition', lose_after_commit)
        with box.invoke('command.release.publish', inputs={'intent': intent}) as uncertain:
            assert uncertain.outcome == 'unknown'
        assert len(calls) == 1 and box.products.current(product.scope.slot) == calls[0].current
        monkeypatch.setattr(journal._backend, 'commit_product_transition', original)
        with box.invoke('command.release.reconcile', inputs={'intent': intent}) as resolved:
            assert resolved.outcome == 'succeeded', resolved.diagnostics
            assert resolved.output('resolution') == 'confirmed'
            assert resolved.output('publication') == calls[0]
            assert resolved.output('receipt').status == 'confirmed'
        assert len(box.products.history(slot=product.scope.slot).records) == 1
