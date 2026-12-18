"""Runtime bindings for admitted local inputs and verified representations."""

import csv
from zipfile import BadZipFile

from stratbox.actions.products.regional_mart.pilot.excel import render_book, verify_bundle
from stratbox.actions.products.regional_mart.pilot.matrix import assemble
from stratbox.actions.products.regional_mart.contracts import PROFILE_ID, ROLES
from stratbox.actions.products.regional_mart.pilot.sources import native_rows
from stratbox.core.materials.references import read_bytes
from stratbox.core.storage.filestore.paths import child_path
from stratbox.shared.data.prepared_inputs.layout import DataLayout
from stratbox.shared.data.prepared_inputs.models import InputSnapshot, read_document
from stratbox.shared.errors import StratboxError
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.shared.identity import ByteIdentity

_MAX_MANIFEST = 8 * 1024**2
_MAX_ASSET = 16 * 1024**2
_MAX_INPUT = 512 * 1024**2


def _read(store, context, root, relative, limit):
    for part in relative.split('/'):
        root = child_path(root, part)
    context.checkpoint()
    remaining = context.budget.remaining('input_bytes')
    data = read_bytes(store, root, min(limit, remaining) if remaining is not None else limit)
    context.budget.charge('input_bytes', len(data))
    return data


def admit_inputs(inputs, settings, context):
    root = inputs['data_root']
    store = context.provider('filestore')
    try:
        layout = read_document(_read(store, context, root, DataLayout.declaration, 8192))
        if type(layout.get('layout_version')) is not int or layout['layout_version'] != DataLayout.version:
            raise ValueError('Unsupported layout version.')
        snapshot_id = inputs.get('snapshot_id')
        expected = None
        if snapshot_id is None:
            pointer = read_document(_read(store, context, root, DataLayout.current, 8192))
            snapshot_id = pointer['snapshot_id']
            expected = ByteIdentity(pointer['sha256'], pointer['size'])
        body = _read(store, context, root, DataLayout.snapshot_path(snapshot_id), _MAX_MANIFEST)
        snapshot = InputSnapshot.from_bytes(body, snapshot_id=snapshot_id, expected=expected)
    except StratboxError:
        raise
    except (OSError, ValueError, TypeError, KeyError) as error:
        raise ExecutionFailure('regional_mart.input_invalid', context={'reason': str(error)[:400]}) from error
    return {'snapshot': {'root': root, 'snapshot_id': snapshot_id, 'body': body, 'identity': snapshot.identity}}


def assemble_matrix(inputs, settings, context):
    pinned = inputs['snapshot']
    store = context.provider('filestore')
    remaining = _MAX_INPUT

    def read(asset):
        nonlocal remaining
        try:
            if asset.identity.size > min(_MAX_ASSET, remaining):
                raise ValueError('Selected inputs exceed the pilot byte budget.')
            body = _read(store, context, pinned['root'], asset.relative_path, asset.identity.size)
            if ByteIdentity.of(body) != asset.identity:
                raise ValueError('Size or SHA-256 differs from the pinned inventory.')
            remaining -= len(body)
            return body
        except (OSError, ValueError, StratboxError) as error:
            raise ExecutionFailure('regional_mart.input_invalid', context={'subject': asset.series_id,
                'reason': f'{asset.relative_path}: {error}'[:400]}) from error

    try:
        snapshot = InputSnapshot.from_bytes(pinned['body'], snapshot_id=pinned['snapshot_id'],
                                             expected=pinned['identity'])
        if inputs['profile_id'] != PROFILE_ID:
            raise ValueError('The selected regional mart profile is unavailable.')
        dataset, observation = assemble(snapshot, lower=inputs['date_from'], upper=inputs['date_to'],
                           members=inputs['geography'], read=read, checkpoint=context.checkpoint,
                           expectation=inputs['expectation'],
                           native_rows=lambda asset, data, geography: native_rows(asset, data, geography, context))
    except StratboxError:
        raise
    except (ValueError, TypeError, KeyError, csv.Error) as error:
        raise ExecutionFailure('regional_mart.input_invalid', context={'reason': str(error)[:400]}) from error
    return {'dataset': dataset, 'assessment': dataset.assessment, 'observed_coordinates': observation}


def render(inputs, settings, context):
    role = inputs['role']
    if role not in ROLES:
        raise ExecutionFailure('regional_mart.workbook_invalid', context={'reason': 'Unsupported workbook role.'})
    try:
        return {'product': render_book(inputs['dataset'], role, context=context)}
    except (ImportError, ValueError, KeyError) as error:
        if isinstance(error, StratboxError):
            raise
        raise ExecutionFailure('regional_mart.workbook_invalid', context={'reason': str(error)[:400]}) from error


def verify(inputs, settings, context):
    matrix = inputs['dataset']
    if matrix.assessment.status != 'complete' and not (
            inputs['allow_partial'] and matrix.assessment.status == 'partial'):
        raise ExecutionFailure('regional_mart.coverage_incomplete', context={'subject': matrix.assessment.status})
    try:
        return verify_bundle(matrix, inputs, context=context)
    except (ImportError, ValueError, OSError, KeyError, BadZipFile) as error:
        if isinstance(error, StratboxError):
            raise
        raise ExecutionFailure('regional_mart.workbook_invalid', context={'reason': str(error)[:400]}) from error
