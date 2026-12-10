"""Bound adapters for independent composition and canonical publication."""
from __future__ import annotations

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.product_lifecycle import ProductPublicationIntent
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.core.runtime.products import publication_binding


def release_assemble(inputs, settings, context):
    from stratbox.core.publication.assembly import release_assemble as assemble
    return assemble(inputs, settings, context.parameters, context)


def release_prepare(inputs, settings, context):
    """Use the existing accepted occurrence; never manufacture one from bytes."""
    edition = inputs['edition']
    record = context.accepted_input('edition')
    reference = record.get('accepted_use_ref') if record else None
    if reference is None or reference.value_identity != fingerprint(edition):
        raise ExecutionFailure('product.edition_unqualified')
    provider = context.provider('products')
    provider.product_edition(reference, max_bytes=edition.manifest.requirements.limits.max_bytes)
    expected = inputs['expected_token']
    if expected.stream_id != provider.storage_scope() or expected.slot != edition.slot:
        raise ExecutionFailure('product.token_invalid')
    operation = inputs.get('operation', 'publish')
    intent = ProductPublicationIntent(
        transition_id=inputs['transition_id'], operation=operation, slot=edition.slot,
        expected=expected, edition=reference, reason=inputs['reason'],
        evaluated_at=inputs['evaluated_at'], predecessor=inputs.get('predecessor'),
    )
    return {'intent': intent}


def _publication_failure_context(transition):
    reference = transition.edition
    values = {
        'edition_stream_id': reference.stream_id,
        'edition_accepted_value_id': reference.accepted_value_id,
        'edition_value_identity': reference.value_identity,
        'transition_identity': transition.identity,
        'slot_identity': transition.slot.identity,
    }
    # The full typed identity always survives. The selected error catalog may
    # omit a supplied transition name that is too long or contains a locator.
    if len(transition.transition_id) <= 2048:
        values['transition_id'] = transition.transition_id
    return values


def _transition(inputs, context, operation):
    transition = inputs['intent']
    if transition.operation != operation:
        raise ExecutionFailure('product.transition_invalid')
    provider = context.provider('products')
    scope = provider.storage_scope()
    if transition.expected.stream_id != scope:
        raise ExecutionFailure('product.token_invalid')
    if operation in {'publish', 'replace'} and provider.resolve_product_transition(transition) is None:
        from stratbox.core.publication.qualification import validate_product_edition
        edition = provider.product_edition(transition.edition, max_bytes=64 * 1024**2)
        context.product_requirements(edition.manifest.requirements)
        validate_product_edition(provider, edition,
            verify_availability=edition.manifest.requirements.policy.require_available, context=context)
    binding = publication_binding(scope, transition)
    effect_id = 'product:' + fingerprint((scope, transition))
    receipt = context.effect('product.publication', effect_id,
        lambda: provider.commit_product_transition(transition,
            run_id=context.run_id, scope_id=context.task_id, action_id=context.action_id),
        reconcile=lambda previous: provider.resolve_product_transition(transition,
            effect_id=previous.effect_id, intent=previous.intent),
        resource=transition.slot.identity, intent=binding)
    if receipt.status != 'confirmed':
        raise ExecutionFailure('product.publication_rejected' if receipt.status == 'rejected'
            else 'product.publication_unknown', outcome=receipt.status if receipt.status == 'unknown' else 'failed',
            context=_publication_failure_context(transition), cause_refs=receipt.diagnostic_refs)
    return {'publication': receipt.value, 'receipt': receipt}


def release_publish(inputs, settings, context):
    return _transition(inputs, context, 'publish')


def release_replace(inputs, settings, context):
    return _transition(inputs, context, 'replace')


def release_withdraw(inputs, settings, context):
    return _transition(inputs, context, 'withdraw')


def release_reconcile(inputs, settings, context):
    transition = inputs['intent']
    provider = context.provider('products')
    scope = provider.storage_scope()
    if transition.expected.stream_id != scope:
        raise ExecutionFailure('product.token_invalid')
    effect_id = 'product:' + fingerprint((scope, transition))
    previous = context.lookup_effect(effect_id)
    record = provider.resolve_product_transition(transition)
    if previous is None:
        return {'resolution': 'confirmed' if record is not None else 'not_observed',
                **({'publication': record} if record is not None else {})}
    receipt = context.reconcile_effect(effect_id,
        lambda identity: provider.resolve_product_transition(transition,
            effect_id=identity, intent=previous.intent))
    output = {'receipt': receipt, 'resolution': 'confirmed' if record is not None else receipt.status}
    if record is not None:
        output['publication'] = record
    return output


def release_materialize_manifest(inputs, settings, context):
    from stratbox.core.publication.releases import release_materialize_manifest as materialize
    return materialize(inputs, settings, context.parameters, context)
