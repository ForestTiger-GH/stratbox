"""Validate, encode, reconstitute or commit one sealed statistical group."""
import csv

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.space.statistical_csv import encode_group, reconstruct, validate_table, verify_group
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.errors.failures import ExecutionFailure


def _qualified(call, *args, **kwargs):
    try:
        return call(*args, **kwargs)
    except (ValueError, TypeError, KeyError, AttributeError, ArithmeticError, csv.Error) as error:
        if str(error) in ('records.basis_required', 'records.operand_basis_required'):
            raise StratboxValueError('statistics.native_basis_required') from error
        raise StratboxValueError('statistics.profile_invalid') from error


def _check_target(context, target):
    if context.parameters.get('source_id', target) != target:
        raise StratboxValueError('source.context_conflict')


def validate(inputs, settings, context):
    dataset = inputs['dataset']
    if not hasattr(dataset, 'series'):
        # Only a domain method can convert a parsed source into a typed record.
        raise StratboxValueError('statistics.profile_invalid')
    _check_target(context, dataset.series)
    try:
        return {'dataset': dataset, 'assessment': validate_table(dataset)}
    except (ValueError, KeyError, TypeError, AttributeError) as error:
        raise StratboxValueError('statistics.coverage_conflict') from error


def encode(inputs, settings, context):
    _check_target(context, inputs['dataset'].series)
    group = _qualified(encode_group, inputs['dataset'], inputs['profile'],
                       inputs.get('selection', inputs['dataset'].coverage.scope), purpose=inputs.get('purpose', 'source'))
    return {'group': group, 'descriptor': group['descriptor']}


def restore(inputs, settings, context):
    evidence = inputs['evidence']
    descriptor = evidence.get('descriptor')
    if not descriptor or not descriptor.get('basis'):
        raise StratboxValueError('statistics.native_basis_required')
    _check_target(context, descriptor.get('target'))
    rows = inputs['rows']
    if (fingerprint(descriptor) != evidence.get('group_identity')
            or descriptor.get('sha256') != evidence.get('sha256')
            or fingerprint(rows) != evidence.get('rows_identity')
            or len(rows) != evidence.get('verified_rows') or evidence.get('offset') != 0):
        raise StratboxValueError('statistics.profile_invalid')
    return _qualified(reconstruct, rows, descriptor, inputs['profile'], inputs['selection'],
                      purpose=inputs.get('purpose', 'source'))


def commit(inputs, settings, context):
    request, group = inputs['request'], inputs['group']
    _qualified(verify_group, group, inputs['profile'], inputs['selection'], purpose=inputs.get('purpose', 'source'))
    _check_target(context, group['descriptor']['target'])
    provider = context.provider('record_store')
    slot = provider.describe(request)
    meta = group['descriptor']
    if (slot.get('request') != request or not slot.get('provider_scope')
            or any(slot.get(k) != meta[k] for k in ('target', 'issue', 'table', 'profile_identity',
                                                     'selection_id', 'source_identity'))):
        raise ExecutionFailure('effect.identity_conflict')
    operation = 'records.commit'
    intent = dict(operation=operation, request=request, provider_scope=slot['provider_scope'],
                  slot=slot, group=group['identity'], sha256=meta['sha256'], payload=fingerprint(group))
    effect_id = fingerprint((operation, intent))
    receipt = context.effect(operation, effect_id, lambda: provider.commit(request, group),
                             reconcile=lambda previous: provider.reconcile(request),
                             resource=slot['provider_scope'], intent=intent)
    if receipt.status == 'rejected':
        raise ExecutionFailure('effect.rejected', context={'subject': operation})
    if receipt.status != 'confirmed':
        raise ExecutionFailure('dataset.unknown', outcome='unknown')
    return {'group': group, 'references': tuple(receipt.value['references']), 'receipt': receipt.value}
