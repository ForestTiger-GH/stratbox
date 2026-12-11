"""Authored command.regional_mart.admit_inputs contract."""

from stratbox.actions.commands._contracts import C, P, RETAINED_FILE_ACCESS
from stratbox.actions.commands.regional_mart._contracts import INPUT_ERROR, NO_TARGET, RUNTIME, SNAPSHOT

DEFINITION = C('command.regional_mart.admit_inputs',
    {'data_root': P('data_root', str), 'snapshot_id': P('snapshot_id', str, required=False)},
    {'snapshot': SNAPSHOT}, handler=RUNTIME + 'admit_inputs', resource='storage_read',
    providers=('filestore',), access_requirements=RETAINED_FILE_ACCESS,
    source_binding=NO_TARGET, observes_mutable_state=True, direct_errors=(INPUT_ERROR,),
    action_stage='acquire',
    summary='Pin one completed prepared-input snapshot against its exact declared identity.')
