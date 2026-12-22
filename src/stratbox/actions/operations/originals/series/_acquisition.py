"""Pure recipes owned by the adjacent action family."""
from dataclasses import replace
from stratbox.actions.model import Call, CollectCall, DispatchCall, GraphBody, InputRef, MapCall, OutputRef
from stratbox.actions.operations._transfer import transfer, transfer_key
from stratbox.shared.errors import StratboxValueError


def _selected(definition, values, parameters):
    """Bind the selected entries by exact coordinates, never by validator position."""
    entries = getattr(values.get('selection'), 'entries', ())
    # Even explicitly bound transports require complete occurrence evidence.
    if not getattr(getattr(values.get('selection'), 'assessment', None), 'complete', False):
        raise StratboxValueError('source.selection_incomplete')
    transfers = values['transfers']
    keys = tuple(transfer_key(entry) for entry in entries)
    if (not keys or len(keys) > 10 or len(set(keys)) != len(keys) or set(transfers) != set(keys)):
        raise StratboxValueError('source.selection_incomplete')
    steps, materials, observations, effects, checks = [], [], [], [], []
    for i, (entry, key) in enumerate(zip(entries, keys, strict=True)):
        prefix = f'asset_{i}_'
        binding = transfers[key]
        steps.append(Call(prefix + 'request', 'command.request.prepare', {'locator': entry}, {'role': 'asset'}))
        carrier, request, evidence, effect = transfer(
            steps, prefix, OutputRef(prefix + 'request', 'request'),
            destination=binding.get('destination'), retained=binding.get('retained'),
            streamed=parameters.get('placement') == 'staged')
        if effect:
            effects.append(effect)
        steps.append(Call(prefix + 'inspect', 'command.material.inspect', {'material': carrier}))
        steps.append(Call(prefix + 'identify', 'command.material.identify', {
            'asset': entry, 'material': carrier, 'request': request, 'evidence': evidence,
            'inspection': OutputRef(prefix + 'inspect', 'inspection')}))
        checks.append(prefix + 'identify')
        materials.append(OutputRef(prefix + 'identify', 'material'))
        observations.append(evidence)
    steps.extend((CollectCall('assets', tuple(materials)), CollectCall('evidence', tuple(observations))))
    return replace(definition, body=GraphBody(tuple(steps), {
        'materials': OutputRef('assets', 'items'), 'outcomes': OutputRef('assets', 'outcomes'),
        'observations': OutputRef('evidence', 'items')},
        required_effects=tuple(effects), required_checks=tuple(checks)))


def series(definition, values, parameters, record, catalog=None):
    if 'transfers' in values:
        return _selected(definition, values, parameters)
    if 'selection' in values:
        return replace(definition, body=GraphBody((MapCall('assets', 'operation.material.acquire', InputRef('selection', path='entries'), item_input='locator', output_port='material'),), {'materials': OutputRef('assets', 'items'), 'outcomes': OutputRef('assets', 'outcomes')}))
    return replace(definition, body=GraphBody((Call('asset', 'operation.material.acquire', {'locator': InputRef('locator'), 'query': InputRef('query')}), CollectCall('collect', (OutputRef('asset', 'material'),))), {'materials': OutputRef('collect', 'items'), 'outcomes': OutputRef('collect', 'outcomes')}))
