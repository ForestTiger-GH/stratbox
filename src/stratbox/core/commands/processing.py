"""Bound source-state reading and pure processing assessment adapters."""
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.data.processing import ProcessingBasis, ProcessingPolicy
from stratbox.core.processing.assessment import assess_processing
from stratbox.shared.data.configuration import parameter


def source_state_read(inputs, settings, context):
    store = context.provider('source_state')
    keys = inputs.get('keys', parameter(context.parameters, settings, 'keys'))
    stream_id = inputs.get('stream_id', parameter(context.parameters, settings, 'stream_id'))
    if keys is None or not stream_id:
        raise StratboxValueError('source_state.explicit_keys_and_stream_required')
    state = store.read(keys, stream_id=stream_id,
        minimum_applied_through=inputs.get('minimum_applied_through', parameter(context.parameters, settings, 'minimum_applied_through', 0)),
        limit=parameter(context.parameters, settings, 'limit', 1000),
        max_bytes=inputs.get('max_bytes', 4 * 1024 * 1024), scan_limit=inputs.get('scan_limit', 10000),
        cursor=inputs.get('cursor'), view=parameter(context.parameters, settings, 'view', 'current'))
    return {'state': state, 'checkpoint': state.checkpoint}


def processing_assess(inputs, settings, context):
    if 'evaluation_time' not in inputs:
        raise StratboxValueError('processing.evaluation_time_required')
    result = assess_processing(inputs['goal'], inputs.get('candidate'), inputs['state'],
        inputs.get('basis', ProcessingBasis()), inputs.get('policy', ProcessingPolicy()),
        evaluation_time=inputs['evaluation_time'], observation_cutoff=inputs.get('observation_cutoff'))
    return {'assessment': result, 'decisions': result.decisions}
