"""Real files, durable exact-edition intents and independent delivery evidence."""
from dataclasses import replace
from datetime import datetime, timezone
from types import SimpleNamespace

import pytest

from stratbox.core.materials.references import provider_scope
from stratbox.core.publication.marker import marker_material
from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.core.recovery.owner_validation import validate_products
from stratbox.core.recovery.verification import validate_recovery_package
from stratbox.sdk.profile import LocalProfile
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.expectations import ExpectationSet, MemberKey
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.product_lifecycle import (
    DeliveryIntent, DeliveryMember, DeliveryMemberOutcome, ProductContract,
    ProductDeliveryReceipt, ProductMemberRule, ProductPublicationPolicy, ProductScope,
    ProductPublicationIntent, RepresentationProfile,
)
from stratbox.shared.data.qualifications import ScopeRef
from product_lifecycle_helpers import build_product


def _call(box, action, inputs, port):
    with box.invoke(action, inputs=inputs) as result:
        assert result.outcome == 'succeeded', result.diagnostics
        return result.output(port)


def _publish(box, product, transition='publish-fixture', *, operation='publish'):
    token = box.products.current(product.scope.slot)
    if operation != 'publish':
        intent = ProductPublicationIntent(transition, operation, product.scope.slot, token,
            product.reference, 'Apply the controlled lifecycle transition.', datetime.now(timezone.utc),
            token.current if operation == 'replace' else None)
        return _call(box, 'command.release.' + operation, {'intent': intent}, 'publication')
    return _call(box, 'operation.release.' + operation, {
        'edition': box.evidence.bind(product.reference), 'expected_token': token,
        'transition_id': transition, 'reason': 'Publish the controlled delivery fixture.',
        'evaluated_at': datetime.now(timezone.utc),
    }, 'publication')


def _intent(profile, product, identity='delivery-fixture', *, marker=None, **options):
    store = profile.providers['filestore']
    members = tuple(DeliveryMember(member.key, member.artifact,
        f'deliveries/{identity}/member-{index}.bin',
        provider_scope(store, f'deliveries/{identity}/member-{index}.bin'))
        for index, member in enumerate(product.edition.manifest.members))
    return DeliveryIntent(identity, product.reference, product.requirements.expectation, members,
        provider_scope(store, 'deliveries'), 'deliveries',
        marker_destination=marker, marker_provider_scope=provider_scope(store, marker) if marker else None,
        expected=profile.box.products.current(product.scope.slot),
        evaluated_at=datetime.now(timezone.utc), knowledge_cut=profile.box.session.evidence.knowledge_cut(), **options)


def _multiple_product(box, *, count=2):
    product_id = 'adhoc:delivery.originals'
    representation = RepresentationProfile('fixture.originals', 'bin', 'application/octet-stream',
        'command.artifact.commit', intended_use='originals')
    rules = tuple(ProductMemberRule(MemberKey('product_content', product_id,
        (('role', f'original-{index}'),)), f'original-{index}', ('data.immutable_material_ref',),
        representation_profile_id=representation.profile_id) for index in range(count))
    contract = ProductContract(product_id, '1', 'fixed_scope', rules, (representation,),
        ProductPublicationPolicy(require_current=False, required_profiles=(representation.profile_id,)),
        required_roles=tuple(rule.role for rule in rules))
    scope = ProductScope(product_id, 'fixed_scope', (), 'selected', ScopeRef('originals', 'fixture'),
        knowledge_policy='pinned', evaluated_at=datetime.now(timezone.utc))
    requirements = contract.requirements(scope, box.snapshot.identity)
    members = []
    for index, rule in enumerate(requirements.member_rules):
        with box.invoke('command.artifact.commit', inputs={
                'material': Material(f'original bytes {index}'.encode()), 'destination': 'originals'}) as retained:
            assert retained.outcome == 'succeeded', retained.diagnostics
            accepted, reference = retained.accepted_use('reference'), retained.output('reference')
        members.append(_call(box, 'command.product.bind', {
            'content': box.evidence.bind(accepted), 'representation': box.evidence.bind(accepted),
            'reference': reference, 'key': rule.key, 'profile': representation,
        }, 'member'))
    with box.invoke('operation.product.build', inputs={
            'requirements': requirements, 'members': tuple(members)}) as built:
        assert built.outcome == 'succeeded', built.diagnostics
        accepted, edition = built.accepted_use('edition'), built.output('edition')
    return SimpleNamespace(reference=accepted, edition=edition, requirements=requirements, scope=scope)


def test_real_delivery_verifies_files_marker_replay_and_recovery(tmp_path):
    root, files = tmp_path / 'profile', tmp_path / 'files'
    with LocalProfile(root, artifact_root=files, provider_discovery=False) as profile:
        product = build_product(profile.box)
        _publish(profile.box, product)
        token = profile.box.products.current(product.scope.slot)
        intent = _intent(profile, product, marker='deliveries/complete.json')
        receipt = _call(profile.box, 'operation.delivery.deliver', {'intent': intent}, 'delivery')
        assert receipt.outcome == 'confirmed'
        assert all(member.status == 'confirmed' for member in receipt.members)
        store = profile.providers['filestore']
        for member in intent.members:
            assert store.inspect_file(member.destination).identity == member.artifact.byte_identity
        assert store.inspect_file(intent.marker_destination).identity == marker_material(intent, product.edition).identity
        assert profile.box.products.current(product.scope.slot) == token
        before = profile.box.session.store.usage()
        assert _call(profile.box, 'operation.delivery.deliver', {'intent': intent}, 'delivery') == receipt
        assert profile.box.session.store.usage()['product_delivery_intents'] == before['product_delivery_intents'] == 1
        assert profile.box.session.store.usage()['product_delivery_outcomes'] == before['product_delivery_outcomes'] == 1
        assert profile.box.products.delivery(intent.delivery_id).receipt == receipt
        stream_id = profile.journal.stream_id
        previous_admissions = tuple(fact for fact in profile.journal.read_page().facts
            if fact.kind == 'run.admitted')
        activation_id = previous_admissions[0].data['runtime_activation_id']
        profile.box.session.store.validate_integrity()
        manifest = profile.export_recovery(tmp_path/'package')
        assert validate_recovery_package(tmp_path/'package') == manifest
        effects = profile.providers['effect_state']
        with StateEvidenceStore.checkpoint_view(tmp_path / 'package' / 'journal') as store:
            products = store.product_recovery_snapshot()
            for missing in ('product.delivery', 'storage.write'):
                class MissingEvidence:
                    def get(self, identity):
                        result = effects.get(identity)
                        return None if result is not None and result.kind == missing else result
                    def page(self, **query):
                        return effects.page(**query)
                with pytest.raises(ValueError, match='product_delivery_conflict'):
                    validate_products(products, MissingEvidence())

    with LocalProfile(root, artifact_root=files, provider_discovery=False) as reopened:
        assert reopened.journal.stream_id == stream_id
        assert reopened.box.products.current(product.scope.slot) == token
        assert reopened.box.products.value(product.reference).manifest == product.edition.manifest
        assert reopened.box.products.delivery(intent.delivery_id).receipt == receipt
        for member in intent.members:
            assert reopened.providers['filestore'].inspect_file(member.destination).identity == member.artifact.byte_identity
        with reopened.box.invoke('operation.delivery.deliver', inputs={'intent': intent}) as replayed:
            assert replayed.outcome == 'succeeded', replayed.diagnostics
            assert replayed.output('delivery') == receipt
            assert replayed.binding.runtime_activation_id != activation_id
            admitted = tuple(fact for fact in reopened.journal.read_page().facts if fact.kind == 'run.admitted')
            assert admitted[:-1] == previous_admissions
            assert admitted[-1].data['runtime_activation_id'] == replayed.binding.runtime_activation_id


def test_multiple_members_keep_confirmed_prefix_on_destination_conflict(tmp_path):
    with LocalProfile(tmp_path/'profile', artifact_root=tmp_path/'files') as profile:
        product = _multiple_product(profile.box)
        _publish(profile.box, product)
        intent = _intent(profile, product, marker='deliveries/complete.json')
        store = profile.providers['filestore']
        blocked = intent.members[1]
        store.write_bytes(blocked.destination, b'previous independent content')
        receipt = _call(profile.box, 'operation.delivery.deliver', {'intent': intent}, 'delivery')
        outcomes = {member.key: member for member in receipt.members}
        assert receipt.outcome == 'partial'
        assert outcomes[intent.members[0].key].status == 'confirmed'
        assert outcomes[blocked.key].status == 'rejected'
        assert store.inspect_file(intent.members[0].destination).identity == intent.members[0].artifact.byte_identity
        assert not store.exists(intent.marker_destination)
        assert profile.box.products.delivery(intent.delivery_id).receipt == receipt
        _publish(profile.box, product, 'withdraw-fixture', operation='withdraw')
        profile.journal.register_consumer('delivery-test')
        profile.journal.acknowledge('delivery-test', profile.journal.read_page())
        with pytest.raises(ValueError, match='retention_protected'):
            profile.box.session.store.retire_accepted((product.reference,))
        before = profile.box.session.store.usage()['product_delivery_outcomes']
        assert _call(profile.box, 'command.delivery.aggregate', {
            'intent': intent, 'outcomes': receipt.members,
        }, 'delivery') == receipt
        assert profile.box.session.store.usage()['product_delivery_outcomes'] == before
        profile.box.session.store.validate_integrity()


def test_lost_physical_acknowledgement_reconciles_exact_bytes_after_withdrawal(tmp_path, monkeypatch):
    from stratbox.core.publication import delivery as mechanisms
    with LocalProfile(tmp_path/'profile', artifact_root=tmp_path/'files') as profile:
        product = build_product(profile.box)
        _publish(profile.box, product)
        intent = _intent(profile, product)
        copy = mechanisms.copy_named
        calls = []
        def lose_acknowledgement(value, named, context, **options):
            result = copy(value, named, context, **options)
            calls.append(named.destination)
            raise OSError('Injected loss after the real conditional writer completed.')
        monkeypatch.setattr(mechanisms, 'copy_named', lose_acknowledgement)
        with profile.box.invoke('operation.delivery.deliver', inputs={'intent': intent}) as result:
            assert result.outcome == 'unknown'
        uncertain = profile.box.products.delivery(intent.delivery_id).receipt
        assert uncertain is not None
        assert uncertain.outcome == 'unknown'
        assert uncertain.members[0].status == 'unknown'
        assert calls == [intent.members[0].destination]
        _publish(profile.box, product, 'withdraw-fixture', operation='withdraw')
        monkeypatch.setattr(mechanisms, 'copy_named', copy)
        reconciled = _call(profile.box, 'command.delivery.reconcile', {
            'intent': intent, 'member': intent.members[0],
        }, 'outcome')
        assert reconciled.status == 'confirmed'
        confirmed = _call(profile.box, 'command.delivery.aggregate', {
            'intent': intent, 'outcomes': (reconciled,),
        }, 'delivery')
        assert confirmed.outcome == 'confirmed'
        assert profile.box.products.current(product.scope.slot).current is None
        assert profile.box.session.store.products.resolve_product_delivery(intent, uncertain).receipt == uncertain
        assert profile.box.session.store.products.resolve_product_delivery(intent).receipt is None
        assert profile.box.products.delivery(intent.delivery_id).receipt == confirmed
        assert profile.box.session.store.usage()['product_delivery_outcomes'] == 2
        profile.box.session.store.validate_integrity()
        manifest = profile.export_recovery(tmp_path/'package')
        assert validate_recovery_package(tmp_path/'package') == manifest


def test_aggregate_cannot_claim_physical_success_without_effect_owner_proof(tmp_path):
    with LocalProfile(tmp_path/'profile', artifact_root=tmp_path/'files') as profile:
        product = build_product(profile.box)
        _publish(profile.box, product)
        intent = _intent(profile, product)
        _call(profile.box, 'command.delivery.prepare', {'intent': intent}, 'intent')
        forged = tuple(DeliveryMemberOutcome(member.key, 'confirmed',
            fingerprint(('product.delivery.member', intent.identity, member.key.identity))) for member in intent.members)
        with profile.box.invoke('command.delivery.aggregate', inputs={
                'intent': intent, 'outcomes': forged}) as result:
            assert result.outcome == 'failed'
            assert any(item.code == 'product.delivery_invalid' for item in result.diagnostics)
        assert profile.box.products.delivery(intent.delivery_id).receipt is None
        assert profile.box.session.store.usage()['product_delivery_outcomes'] == 0
        assert not profile.providers['filestore'].exists(intent.members[0].destination)


def test_conditional_correction_preserves_old_delivery_and_verifies_new_bytes(tmp_path, monkeypatch):
    with LocalProfile(tmp_path/'profile', artifact_root=tmp_path/'files') as profile:
        first = build_product(profile.box, value=12)
        _publish(profile.box, first)
        original = _intent(profile, first)
        old_receipt = _call(profile.box, 'operation.delivery.deliver', {'intent': original}, 'delivery')
        corrected = build_product(profile.box, value=13)
        _publish(profile.box, corrected, 'replace-fixture', operation='replace')
        target = original.members[0]
        replacement = DeliveryMember(corrected.member.key, corrected.member.artifact, target.destination,
            target.destination_provider_scope, target.artifact.byte_identity)
        marker = 'deliveries/correction-complete.json'
        intent = replace(_intent(profile, corrected, 'delivery-correction', marker=marker), members=(replacement,),
            purpose='correction', prior_delivery_id=original.delivery_id, policy='replace_if_matches')
        store = profile.providers['filestore']
        validate = store.validate_delivery_layout
        policies = []

        def capture_layout(namespace, locations, *, policy):
            policies.append(policy)
            return validate(namespace, locations, policy=policy)

        monkeypatch.setattr(store, 'validate_delivery_layout', capture_layout)
        new_receipt = _call(profile.box, 'operation.delivery.deliver', {'intent': intent}, 'delivery')
        assert new_receipt.outcome == 'confirmed'
        assert store.inspect_file(target.destination).identity == corrected.member.artifact.byte_identity
        assert store.inspect_file(marker).identity == marker_material(intent, corrected.edition).identity
        assert policies == ['replace_if_matches', 'replace_if_matches', 'create_only']
        assert profile.box.products.delivery(original.delivery_id).receipt == old_receipt
        effect = profile.providers['effect_state'].get(new_receipt.members[0].effect_id)
        assert effect.value.guarantee == 'compare_and_replace_under_directory_guard'
        assert effect.intent.expected_destination_revision
        assert profile.box.products.current(corrected.scope.slot).current == corrected.reference
        profile.box.session.store.validate_integrity()


def test_optional_delivery_failure_keeps_independent_required_completion(tmp_path):
    with LocalProfile(tmp_path/'profile', artifact_root=tmp_path/'files') as profile:
        product = _multiple_product(profile.box)
        _publish(profile.box, product)
        intent = _intent(profile, product, marker='deliveries/complete.json')
        required, optional = intent.members
        expectation = ExpectationSet(intent.expectation.scope, 'separate-delivery-request',
            required=(required.key,), optional=(optional.key,), closed=True)
        intent = replace(intent, expectation=expectation)
        profile.providers['filestore'].write_bytes(optional.destination, b'preserve this independent file')
        receipt = _call(profile.box, 'operation.delivery.deliver', {'intent': intent}, 'delivery')
        assert receipt.outcome == 'confirmed'
        outcomes = {member.key: member for member in receipt.members}
        assert outcomes[required.key].status == 'confirmed'
        assert outcomes[optional.key].status == 'rejected'
        assert profile.providers['filestore'].exists(intent.marker_destination)
        profile.box.session.store.validate_integrity()


def test_marker_lost_acknowledgement_preserves_members_and_reconciles_without_copy(tmp_path, monkeypatch):
    from stratbox.core.publication import delivery as mechanisms
    with LocalProfile(tmp_path/'profile', artifact_root=tmp_path/'files') as profile:
        product = build_product(profile.box)
        _publish(profile.box, product)
        intent = _intent(profile, product, marker='deliveries/complete.json')
        copy = mechanisms.copy_named
        calls = []
        def lose_marker_acknowledgement(value, named, context, **options):
            result = copy(value, named, context, **options)
            calls.append(named.destination)
            if named.destination == intent.marker_destination:
                raise OSError('Injected loss after the real marker write.')
            return result
        monkeypatch.setattr(mechanisms, 'copy_named', lose_marker_acknowledgement)
        with profile.box.invoke('operation.delivery.deliver', inputs={'intent': intent}) as result:
            assert result.outcome == 'unknown'
        uncertain = profile.box.products.delivery(intent.delivery_id).receipt
        assert uncertain is not None
        assert uncertain.outcome == 'unknown'
        assert all(member.status == 'confirmed' for member in uncertain.members)
        assert uncertain.marker_effect_id is not None
        written = tuple(calls)
        confirmed = _call(profile.box, 'command.delivery.aggregate', {
            'intent': intent, 'outcomes': uncertain.members,
        }, 'delivery')
        assert confirmed.outcome == 'confirmed'
        assert tuple(calls) == written
        assert profile.box.session.store.products.resolve_product_delivery(intent, uncertain).receipt == uncertain
        assert confirmed.members == uncertain.members
        profile.box.session.store.validate_integrity()


def test_canonical_delivery_lost_acknowledgement_replays_exact_committed_record(tmp_path, monkeypatch):
    with LocalProfile(tmp_path/'profile', artifact_root=tmp_path/'files') as profile:
        product = build_product(profile.box)
        _publish(profile.box, product)
        intent = _intent(profile, product)
        record = profile.box.session.store._backend.record_product_delivery
        def lose_canonical_acknowledgement(*args, **options):
            record(*args, **options)
            raise OSError('Injected loss after the canonical delivery transaction committed.')
        monkeypatch.setattr(profile.box.session.store._backend, 'record_product_delivery', lose_canonical_acknowledgement)
        with profile.box.invoke('operation.delivery.deliver', inputs={'intent': intent}) as result:
            assert result.outcome == 'unknown'
        committed = profile.box.products.delivery(intent.delivery_id)
        assert committed.receipt.outcome == 'confirmed'
        effect_id = fingerprint(('product.delivery.record', profile.journal.stream_id,
            intent.identity, committed.receipt.identity))
        assert profile.providers['effect_state'].get(effect_id).status == 'unknown'
        monkeypatch.setattr(profile.box.session.store._backend, 'record_product_delivery', record)
        confirmed = _call(profile.box, 'command.delivery.aggregate', {
            'intent': intent, 'outcomes': committed.receipt.members,
        }, 'delivery')
        assert confirmed == committed.receipt
        assert profile.box.session.store.usage()['product_delivery_outcomes'] == 1
        assert profile.providers['effect_state'].get(effect_id).status == 'confirmed'
        checkpoint = tmp_path / 'canonical-checkpoint'
        profile._runtime.store.export_checkpoint(checkpoint)
        with StateEvidenceStore.checkpoint_view(checkpoint) as snapshot:
            validate_products(snapshot.product_recovery_snapshot(), profile.providers['effect_state'])


@pytest.mark.parametrize(('destination', 'marker'), [
    ('other-directory/escaped.bin', None),
    ('deliveries', None),
    ('deliveries/output', 'deliveries/output/marker.json'),
    ('deliveries/output', 'deliveries/./output'),
])
def test_delivery_namespace_refuses_invalid_layout_before_registration(tmp_path, destination, marker):
    with LocalProfile(tmp_path/'profile', artifact_root=tmp_path/'files') as profile:
        product = build_product(profile.box)
        _publish(profile.box, product)
        intent = _intent(profile, product, marker=marker)
        member = replace(intent.members[0], destination=destination,
            destination_provider_scope=provider_scope(profile.providers['filestore'], destination))
        intent = replace(intent, members=(member,))
        with profile.box.invoke('command.delivery.prepare', inputs={'intent': intent}) as result:
            assert result.outcome == 'failed'
            assert any(item.code == 'product.delivery_invalid' for item in result.diagnostics)
        assert profile.box.products.delivery(intent.delivery_id) is None
        assert not profile.providers['filestore'].exists(destination)


def test_delivery_registration_and_replay_use_only_selected_file_operations(tmp_path):
    with LocalProfile(tmp_path/'profile', artifact_root=tmp_path/'files') as profile:
        product = build_product(profile.box)
        _publish(profile.box, product)
        intent = _intent(profile, product)
        store = profile.providers['filestore']
        layouts, writes = [], []

        class LayoutStore:
            provider_id = store.provider_id

            def storage_scope(self, location):
                return store.storage_scope(location)

            def validate_delivery_layout(self, namespace, locations, *, policy):
                layouts.append((namespace, locations, policy))
                return store.validate_delivery_layout(namespace, locations, policy=policy)

            def stage_write(self, destination):
                writes.append(destination)
                return store.stage_write(destination)

        activation = profile._runtime._activation
        activation.unregister('filestore')
        activation.register('filestore', LayoutStore())
        member = intent.members[0]
        assert _call(profile.box, 'command.delivery.prepare', {'intent': intent}, 'members') == (member,)
        assert layouts == [(intent.destination_key, (member.destination,), intent.policy)]
        assert writes == []
        effect_id = fingerprint(('product.delivery.member', intent.identity, member.key.identity))
        with profile.box.invoke('command.delivery.apply', inputs={'intent': intent, 'member': member}) as result:
            assert result.outcome == 'failed'
            assert any(item.code == 'provider.capability_missing'
                and item.context.get('subject') == 'filestore.read' for item in result.diagnostics)
        assert profile.providers['effect_state'].get(effect_id) is None
        assert writes == []

        activation.unregister('filestore')
        activation.register('filestore', store)
        confirmed = _call(profile.box, 'command.delivery.apply', {'intent': intent, 'member': member}, 'outcome')
        assert confirmed.status == 'confirmed'
        activation.unregister('filestore')
        activation.register('filestore', object())
        receipt = _call(profile.box, 'command.delivery.aggregate', {
            'intent': intent, 'outcomes': (confirmed,),
        }, 'delivery')
        assert receipt.outcome == 'confirmed'
        assert _call(profile.box, 'operation.delivery.deliver', {'intent': intent}, 'delivery') == receipt


def test_withdrawal_between_member_writes_preserves_prefix_and_refuses_new_send(tmp_path):
    with LocalProfile(tmp_path/'profile', artifact_root=tmp_path/'files') as profile:
        product = _multiple_product(profile.box)
        _publish(profile.box, product)
        intent = _intent(profile, product, marker='deliveries/complete.json')
        _call(profile.box, 'command.delivery.prepare', {'intent': intent}, 'intent')
        first = _call(profile.box, 'command.delivery.apply', {
            'intent': intent, 'member': intent.members[0]}, 'outcome')
        assert first.status == 'confirmed'
        _publish(profile.box, product, 'withdraw-between-members', operation='withdraw')
        with profile.box.invoke('command.delivery.apply', inputs={
                'intent': intent, 'member': intent.members[1]}) as result:
            assert result.outcome == 'failed', result.diagnostics
            assert any(item.code == 'product.publication_conflict' for item in result.diagnostics)
        receipt = _call(profile.box, 'command.delivery.aggregate', {
            'intent': intent, 'outcomes': ()}, 'delivery')
        assert receipt.outcome == 'partial'
        assert receipt.members[0] == first
        assert receipt.members[1].status == 'not_attempted'
        store = profile.providers['filestore']
        assert store.inspect_file(intent.members[0].destination).identity == intent.members[0].artifact.byte_identity
        assert not store.exists(intent.members[1].destination)
        assert not store.exists(intent.marker_destination)
        assert profile.box.products.current(product.scope.slot).current is None
        profile.box.session.store.validate_integrity()


def test_restore_product_suffix_keeps_replacement_withdrawal_and_pending_delivery_without_writes(tmp_path, monkeypatch):
    from stratbox.core.recovery import restore_recovery_package
    from stratbox.shared.data.product_lifecycle import ProductHistoryQuery
    with LocalProfile(tmp_path/'profile', artifact_root=tmp_path/'files') as profile:
        first = build_product(profile.box)
        initial = _publish(profile.box, first)
        profile.export_recovery(tmp_path/'package')
        second = _multiple_product(profile.box)
        # Use the same slot as the first fixture for an actual replacement.
        replacement = build_product(profile.box, value=13)
        replaced = _publish(profile.box, replacement, 'replace-after-backup', operation='replace')
        _publish(profile.box, first, 'withdraw-historical-after-backup', operation='withdraw')
        _publish(profile.box, second, 'publish-delivery-after-backup')
        intent = _intent(profile, second, identity='pending-after-backup')
        blocked = intent.members[1]
        store = profile.providers['filestore']
        store.write_bytes(blocked.destination, b'preserved independent destination')
        receipt = _call(profile.box, 'operation.delivery.deliver', {'intent': intent}, 'delivery')
        assert receipt.outcome == 'partial'
        final = _publish(profile.box, second, 'withdraw-pending-after-backup', operation='withdraw')
        history = profile.box.session.store.products.product_history(ProductHistoryQuery(first.scope.slot))
        pending = profile.box.session.store.products.product_delivery(intent.delivery_id)
        tail = profile.journal.checkpoint().tail
        effect_records = tuple((item['effect_id'], profile.providers['effect_state'].get(item['effect_id']))
            for item in profile.providers['effect_state'].page(limit=1000))
        providers = {'filestore': store, 'datasets': profile.providers['datasets']}
        codecs = profile.box.session.store.payload_codecs
    def refuse_physical_write(*args, **options):
        raise AssertionError('Recovery must not repeat a physical delivery.')
    monkeypatch.setattr(store, 'stage_write', refuse_physical_write)
    restored = restore_recovery_package(tmp_path/'package', tmp_path/'restored',
        providers=providers, payload_codecs=codecs)
    try:
        journal = restored['store']
        assert journal.journal.checkpoint().tail == tail
        assert journal.products.product_token(first.scope.slot).current == replacement.reference
        assert journal.products.product_token(first.scope.slot).generation == replaced.current.generation + 1
        assert journal.products.product_token(second.scope.slot) == final.current
        assert journal.products.product_history(ProductHistoryQuery(first.scope.slot)) == history
        assert journal.products.product_history(ProductHistoryQuery(first.scope.slot)).records[0] == initial
        assert journal.products.product_delivery(intent.delivery_id) == pending
        assert journal._backend._db.execute("SELECT 1 FROM roots WHERE owner_type='product.delivery.pending' AND owner_id=?",
            (intent.delivery_id,)).fetchone() is not None
        for identity, effect in effect_records:
            assert restored['providers']['effect_state'].get(identity) == effect
        assert store.inspect_file(intent.members[0].destination).identity == intent.members[0].artifact.byte_identity
        journal.validate_integrity()
        checkpoint = tmp_path / 'canonical-checkpoint'
        journal.export_checkpoint(checkpoint)
        with StateEvidenceStore.checkpoint_view(checkpoint) as snapshot:
            validate_products(snapshot.product_recovery_snapshot(), restored['providers']['effect_state'])
    finally:
        restored['providers']['source_state'].close()
        restored['store'].close()


