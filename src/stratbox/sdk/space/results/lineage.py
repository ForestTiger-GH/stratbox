"""Validate managed execution identities and any separate action inventory."""
from stratbox.shared.data.space.layout import coordinate
from stratbox.sdk._requests import request_digest
from stratbox.sdk.analytical.execution.run_state import read_json


def _validate_keys(task, run_id):
    for key in (task, run_id):
        if not isinstance(key, str) or '/' in key or not coordinate(key.lower()):
            raise ValueError('Invalid managed run key.')


def _action_path(store, task, run_id):
    _validate_keys(task, run_id)
    return store.checked(f'.stratbox/runs/{task}/{run_id}/actions.json')


def _action_rows(store, doc):
    lineage = doc.get('space_lineage')
    if lineage is None:
        return ()
    task = doc['task']
    if (lineage['task'] != task['name'] or lineage.get('run_id', task['run_id']) != task['run_id']):
        raise ValueError('Mismatched managed run identity.')
    if 'actions_sha256' in lineage:
        rows = read_json(_action_path(store, task['name'], task['run_id']))
        if 'actions' in lineage or request_digest(rows) != lineage['actions_sha256']:
            raise ValueError('Corrupt managed action inventory.')
    else:
        rows = lineage.get('actions', [])
    if not isinstance(rows, list) or len(rows) != lineage['action_count']:
        raise ValueError('Invalid managed action count.')
    return rows
