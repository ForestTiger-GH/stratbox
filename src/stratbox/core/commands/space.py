"""Execute model and transfer operations under command-scoped provider grants."""
from collections.abc import Mapping
import re

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.space.transfer import MAX_BYTES, MAX_MEMBERS
from stratbox.shared.errors.failures import ExecutionFailure


def _commit(operation, inputs, context):
    request = inputs['request']
    provider = context.provider('universe')
    intent = provider.describe(request)
    if (not isinstance(intent, Mapping) or intent.get('operation') != operation
            or intent.get('request') != request or not intent.get('provider_scope')):
        raise ExecutionFailure('effect.identity_conflict')
    effect_id = fingerprint((operation, intent))
    receipt = context.effect(operation, effect_id, lambda: provider.commit(request),
                             reconcile=lambda previous: provider.reconcile(request),
                             resource=intent['provider_scope'], intent=intent)
    if receipt.status == 'rejected':
        raise ExecutionFailure('effect.rejected', context={'subject': operation})
    if receipt.status != 'confirmed':
        raise ExecutionFailure('dataset.unknown', outcome='unknown')
    return {'snapshot': receipt.value['snapshot']}


def integrate(inputs, settings, context):
    return _commit('universe.integrate', inputs, context)


def derive(inputs, settings, context):
    return _commit('universe.derive', inputs, context)


def slice_universe(inputs, settings, context):
    return {'slice': context.provider('universe').slice(inputs['request'])}


def prepare_comparison(inputs, settings, context):
    from stratbox.shared.data.datasets.comparison import prepare_comparison as prepare
    return prepare(inputs, settings, context)


def _offer(inputs, context, mode):
    digest = inputs['selection']
    if not isinstance(digest, str) or re.fullmatch('[a-f0-9]{64}', digest) is None:
        raise ExecutionFailure('effect.identity_conflict')
    result = context.provider('transfer').prepare(digest, mode)
    if (not isinstance(result, Mapping) or result.get('selection_digest') != digest
            or result.get('mode') != mode or result.get('status') != 'ready'
            or set(result) != {'offer_id', 'selection_digest', 'package_digest', 'mode',
                                'count', 'input_bytes', 'output_bytes', 'status'}
            or not isinstance(result['offer_id'], str) or not 1 <= len(result['offer_id']) <= 128
            or not isinstance(result['package_digest'], str)
            or re.fullmatch('[a-f0-9]{64}', result['package_digest']) is None
            or any(type(result.get(key)) is not int or result[key] < 0
                   for key in ('count', 'input_bytes', 'output_bytes'))
            or not 1 <= result['count'] <= MAX_MEMBERS
            or result['input_bytes'] > MAX_BYTES
            or mode == 'zip' and not 0 < result['output_bytes'] <= MAX_BYTES
            or mode == 'files' and result['input_bytes'] != result['output_bytes']):
        raise ExecutionFailure('effect.identity_conflict')
    return {'offer': result}


def files(inputs, settings, context):
    return _offer(inputs, context, 'files')


def archive(inputs, settings, context):
    return _offer(inputs, context, 'zip')
