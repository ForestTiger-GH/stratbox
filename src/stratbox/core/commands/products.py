"""Bound adapters for products mechanisms."""
import stratbox.core.rendering.products as mechanisms


def view_prepare(inputs, settings, context):
    return mechanisms.view_prepare(inputs, settings, context.parameters, context)


def product_render(inputs, settings, context):
    return mechanisms.product_render(inputs, settings, context.parameters, context)


def product_verify(inputs, settings, context):
    from stratbox.core.rendering.verification import verify
    return verify(inputs, settings, context.parameters)


def product_qualify(inputs, settings, context):
    from stratbox.core.publication.qualification import product_qualify as qualify
    return qualify(inputs, settings, context.parameters, context)


def product_seal(inputs, settings, context):
    from stratbox.core.publication.qualification import product_seal as seal
    return seal(inputs, settings, context.parameters, context)


def product_bind(inputs, settings, context):
    from stratbox.core.publication.assembly import product_bind as bind
    return bind(inputs, settings, context.parameters, context)


def representation_coverage(inputs, settings, context):
    from stratbox.core.materials.references import same_physical_reference
    from stratbox.shared.data.expectations import CoverageObservation, MemberKey
    from stratbox.shared.errors import StratboxValueError

    scope = inputs['expectation'].scope
    members = []
    for reference in inputs['references']:
        receipt = context.lookup_effect(reference.effect_id) if reference.effect_id else None
        if (receipt is None or receipt.status != 'confirmed' or receipt.kind != 'storage.write'
                or not same_physical_reference(receipt.value, reference) or receipt.retention_basis is None):
            raise StratboxValueError('qualification.authority_required')
        basis = context.read_retention_basis(reference.effect_id, max_bytes=receipt.retention_basis.size)
        media_type = basis['metadata'].get('media_type')
        if not isinstance(media_type, str) or media_type != reference.media_type:
            raise StratboxValueError('qualification.authority_required')
        members.append(MemberKey('product_representation', scope, (('media_type', media_type),)))
    closed = all(item.outcome not in {'unknown', 'cancelled'} for item in inputs['outcomes'])
    return {'coverage': CoverageObservation(tuple(members), closed=closed)}
