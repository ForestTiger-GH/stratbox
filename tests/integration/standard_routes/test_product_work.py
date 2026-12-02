"""Product reuse uses the existing finite compiler and exact canonical inputs."""
from dataclasses import replace
from datetime import datetime, timezone

from stratbox.actions.catalog import DomainCatalog
from stratbox.core.storage.filestore import LocalFileStore
from stratbox.sdk import StrategyBox
from stratbox.shared.data.product_lifecycle import (
    ProductAvailabilityRequest, ProductProcessingGoal, ProductProcessingKey, ProductCorrectionRequest,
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


def test_destination_only_processing_copies_exact_artifact_without_new_science_or_edition(tmp_path):
    from stratbox.sdk.profile import LocalProfile
    from tests.integration.standard_routes.test_product_delivery import _publish, _intent
    with LocalProfile(tmp_path/'profile', artifact_root=tmp_path/'files') as profile:
        box = profile.box
        product = build_product(box)
        _publish(box, product)
        intent = _intent(profile, product, identity='new-destination')
        goal = ProductProcessingGoal(product.requirements, stages=('delivery',),
            edition=product.reference, delivery=intent)
        cut = box.evidence.knowledge_cut()
        assessment = box.products.processing(goal, evaluated_at=datetime.now(timezone.utc))
        assert [decision.action_id for decision in assessment.decisions] == [
            'command.delivery.prepare', 'command.delivery.apply', 'command.delivery.aggregate']
        assert box.evidence.knowledge_cut() == cut
        requests = {
            0: {'inputs': {'intent': intent}, 'result_port': 'intent'},
            1: {'inputs': {'member': intent.members[0]}, 'decision_inputs': {'intent': 0}, 'result_port': 'outcome'},
            2: {'decision_inputs': {'intent': 0, 'outcomes': (1,)}, 'result_port': 'delivery'},
        }
        with box.run(box.prepare_processing(assessment, requests)) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            delivery = result.output('results')[-1]
            assert delivery.outcome == 'confirmed'
            started = {fact.command_id for fact in profile.journal.read(run_id=result.run_id)
                if fact.kind == 'work.started'}
            assert started == {'command.delivery.prepare', 'command.delivery.apply', 'command.delivery.aggregate'}
        assert len(box.products.editions().records) == 1
        assert box.products.current(product.scope.slot).current == product.reference
        assert profile.providers['filestore'].inspect_file(intent.members[0].destination).identity == product.member.artifact.byte_identity


def test_mixed_processing_reuses_one_exact_member_and_renders_only_changed_profile(tmp_path):
    from stratbox.shared.data.expectations import MemberKey
    with StrategyBox(domains=DomainCatalog({}), providers={'filestore': LocalFileStore(tmp_path)}) as box:
        left, right = build_product(box, value=12), build_product(box, value=13)
        json_profile = replace(left.profile, profile_id='fixture.json', format='json', media_type='application/json')
        old_rule = left.requirements.adhoc_contract.member_rules[0]
        rules = tuple(replace(old_rule, key=MemberKey('product_content', left.scope.product_id, (('role', role),)),
            role=role, representation_profile_id=selected.profile_id)
            for role, selected in (('left', left.profile), ('right', json_profile)))
        contract = replace(left.requirements.adhoc_contract, version='2', member_rules=rules,
            profiles=(left.profile, json_profile), required_roles=('left', 'right'),
            policy=replace(left.requirements.policy, required_profiles=(left.profile.profile_id, json_profile.profile_id)))
        requirements = contract.requirements(left.scope, box.snapshot.identity)
        keys = {rule.role: rule.key for rule in requirements.member_rules}
        members = (replace(left.member, key=keys['left']), replace(right.member, key=keys['right']))
        goal = ProductProcessingGoal(requirements, members)
        assessment = box.products.processing(goal, evaluated_at=datetime.now(timezone.utc))
        assert len(assessment.decisions) == 3
        reused_index = next(index for index, value in enumerate(assessment.decisions) if value.status == 'fulfilled')
        formed_index = next(index for index, value in enumerate(assessment.decisions) if value.stage == 'retained'
            and value.status == 'needs_work')
        assert assessment.decisions[reused_index].entrance == members[0]
        requests = {
            formed_index: {'steps': (
                {'entrance_input': 'dataset', 'result_port': 'view'},
                {'previous_input': 'view', 'parameters': {'format': 'json'}, 'result_port': 'product'},
                {'previous_input': 'material', 'inputs': {'destination': 'new-representations'}, 'result_port': 'reference'},
                {'inputs': {'content': box.evidence.bind(right.content), 'key': keys['right'], 'profile': json_profile},
                    'step_inputs': {'representation': 1, 'reference': 2}, 'result_port': 'member'},
            )},
            2: {'steps': (
                {'inputs': {'requirements': requirements}, 'decision_inputs': {'members': (0, 1)}, 'result_port': 'candidate'},
                {'previous_input': 'candidate', 'result_port': 'assessment'},
                {'step_inputs': {'candidate': 0, 'assessment': 1}, 'result_port': 'edition'},
            )},
        }
        with box.run(box.prepare_processing(assessment, requests)) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            edition = result.output('results')[-1]
            actual = {member.key: member for member in edition.manifest.members}
            assert actual[keys['left']] == members[0]
            assert actual[keys['right']].content == right.content
            assert actual[keys['right']].artifact.profile_identity == json_profile.identity
            started = [fact.command_id for fact in box.session.journal.read(run_id=result.run_id)
                if fact.kind == 'work.started']
            assert sorted(started) == sorted(('command.view.prepare', 'command.product.render', 'command.artifact.commit',
                'command.product.bind', 'command.release.assemble', 'command.product.qualify', 'command.product.seal'))
        assert box.products.current(left.scope.slot).current is None


def test_correction_preparation_has_one_global_budget_and_no_hidden_transition(tmp_path):
    with StrategyBox(domains=DomainCatalog({}), providers={'filestore': LocalFileStore(tmp_path)}) as box:
        product = build_product(box)
        cut = box.evidence.knowledge_cut()
        request = ProductCorrectionRequest((product.reference,), 'Review exact selected source.', product.content, cut)
        plan = box.products.plan_correction(request)
        assert plan['complete'] and len(plan['work']) == 1 and not plan['effects_performed']
        assert plan['work'][0]['expected_token'] == box.products.current(product.scope.slot)
        tiny = box.products.plan_correction(replace(request, max_bytes=128))
        assert not tiny['complete'] and tiny['next_offset'] == 0 and not tiny['effects_performed']
        assert tiny['bytes_used'] <= 128
        assert box.evidence.knowledge_cut() == cut


def test_explicit_exact_byte_repair_preserves_edition_and_original_receipt(tmp_path):
    with StrategyBox(domains=DomainCatalog({}), providers={'filestore': LocalFileStore(tmp_path)}) as box:
        product = build_product(box)
        original = product.member.artifact.reference
        (tmp_path/original.location).unlink()
        goal = ProductProcessingGoal(product.requirements, (product.member,), edition=product.reference)
        assessment = box.products.processing(goal, evaluated_at=datetime.now(timezone.utc))
        repair, reuse = assessment.decisions
        assert repair.action_id == 'command.artifact.commit' and not repair.prerequisites
        assert reuse.status == 'fulfilled' and reuse.accepted_use == product.reference
        requests = {0: {'entrance_input': 'material', 'inputs': {'destination': 'objects'},
            'parameters': {'repair_id': 'explicit-product-repair'}, 'result_port': 'reference'}}
        with box.run(box.prepare_processing(assessment, requests)) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            repaired, reused = result.output('results')
            assert reused == product.reference and repaired.identity == original.identity
            assert repaired.location == original.location and repaired.effect_id != original.effect_id
        assert box.products.value(product.reference) == product.edition
        assert len(box.products.editions().records) == 1
        assert box.products.availability(ProductAvailabilityRequest(product.reference,
            datetime.now(timezone.utc)))[0].status == 'available'
        assert box.products.processing(goal, evaluated_at=datetime.now(timezone.utc)).no_work
