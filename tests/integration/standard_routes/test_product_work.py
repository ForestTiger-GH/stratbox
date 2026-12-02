"""Product reuse uses the existing finite compiler and exact canonical inputs."""
from dataclasses import replace
from datetime import datetime, timezone

from stratbox.actions.catalog import DomainCatalog
from stratbox.core.storage.filestore import LocalFileStore
from stratbox.sdk import StrategyBox
from stratbox.shared.data.product_lifecycle import (
    ProductAvailabilityRequest, ProductProcessingGoal, ProductProcessingKey,
)
from product_lifecycle_helpers import build_product


def test_unchanged_edition_is_fulfilled_without_another_command_or_publication(tmp_path):
    with StrategyBox(domains=DomainCatalog({}), providers={'filestore': LocalFileStore(tmp_path)}) as box:
        product = build_product(box)
        before = box.evidence.knowledge_cut()
        goal = ProductProcessingGoal(product.requirements, (product.member,), edition=product.reference)
        assessment = box.products.processing(goal, evaluated_at=datetime.now(timezone.utc))
        assert assessment.no_work
        assert isinstance(assessment.decisions[0].key, ProductProcessingKey)
        assert assessment.decisions[0].accepted_use == product.reference
        assert box.evidence.knowledge_cut() == before
        with box.run(box.prepare_processing(assessment, {})) as reused:
            assert reused.outcome == 'succeeded', reused.diagnostics
            assert reused.output('results') == (product.reference,)
        assert len(box.products.editions().records) == 1
        assert box.products.current(product.scope.slot).current is None


def test_profile_change_renders_from_exact_content_and_builds_through_common_processing(tmp_path):
    with StrategyBox(domains=DomainCatalog({}), providers={'filestore': LocalFileStore(tmp_path)}) as box:
        product = build_product(box)
        profile = replace(product.profile, format='json', media_type='application/json')
        contract = replace(product.requirements.adhoc_contract, version='2', profiles=(profile,))
        requirements = contract.requirements(product.scope, box.snapshot.identity)
        goal = ProductProcessingGoal(requirements, (product.member,), edition=product.reference)
        assessment = box.products.processing(goal, evaluated_at=datetime.now(timezone.utc))
        assert len(assessment.decisions) == 2
        formation, edition = assessment.decisions
        assert formation.accepted_use == product.content
        assert (formation.action_id, *formation.prerequisites) == (
            'command.view.prepare', 'command.product.render', 'command.artifact.commit', 'command.product.bind')
        assert (edition.action_id, *edition.prerequisites) == (
            'command.release.assemble', 'command.product.qualify', 'command.product.seal')
        requests = {
            0: {'steps': (
                {'entrance_input': 'dataset', 'result_port': 'view'},
                {'previous_input': 'view', 'parameters': {'format': 'json'}, 'result_port': 'product'},
                {'previous_input': 'material', 'inputs': {'destination': 'new-representations'}, 'result_port': 'reference'},
                {'inputs': {'content': box.evidence.bind(product.content), 'key': product.member.key,
                            'profile': profile}, 'step_inputs': {'representation': 1, 'reference': 2}, 'result_port': 'member'},
            )},
            1: {'steps': (
                {'inputs': {'requirements': requirements}, 'decision_inputs': {'members': (0,)}, 'result_port': 'candidate'},
                {'previous_input': 'candidate', 'result_port': 'assessment'},
                {'step_inputs': {'candidate': 0, 'assessment': 1}, 'result_port': 'edition'},
            )},
        }
        with box.run(box.prepare_processing(assessment, requests)) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            member, changed = result.output('results')
            assert member.content == product.content
            assert member.artifact.byte_identity != product.member.artifact.byte_identity
            assert changed.manifest.members == (member,)
            assert changed.manifest.requirements == requirements
        assert len(box.products.editions().records) == 2
        assert box.products.current(product.scope.slot).current is None


def test_availability_reports_changed_and_missing_without_rewriting_history(tmp_path):
    with StrategyBox(domains=DomainCatalog({}), providers={'filestore': LocalFileStore(tmp_path)}) as box:
        product = build_product(box)
        request = ProductAvailabilityRequest(product.reference, datetime.now(timezone.utc))
        assert box.products.availability(request)[0].status == 'available'
        physical = tmp_path / product.member.artifact.reference.location
        physical.write_bytes(b'changed retained body')
        changed = box.products.availability(request)[0]
        assert changed.status == 'changed' and changed.observed_identity != changed.expected_identity
        physical.unlink()
        assert box.products.availability(request)[0].status == 'missing'
        assert box.products.value(product.reference) == product.edition
