"""Pure recipes owned by the adjacent action family."""
from dataclasses import replace
from stratbox.actions.model import Call, CollectCall, DispatchCall, GraphBody, InputRef, MapCall, OutputRef
from stratbox.actions.commands._contracts import P


def series(definition, values, parameters, record, catalog=None):
    if 'selection' in values:
        return replace(definition, body=GraphBody((MapCall('assets', 'operation.material.acquire', InputRef('selection', path='entries'), item_input='locator', output_port='material'),), {'materials': OutputRef('assets', 'items'), 'outcomes': OutputRef('assets', 'outcomes')}))
    return replace(definition, body=GraphBody((Call('asset', 'operation.material.acquire', {'locator': InputRef('locator'), 'query': InputRef('query')}), CollectCall('collect', (OutputRef('asset', 'material'),))), {'materials': OutputRef('collect', 'items'), 'outcomes': OutputRef('collect', 'outcomes')}))
