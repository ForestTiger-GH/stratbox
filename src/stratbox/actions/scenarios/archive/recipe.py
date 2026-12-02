"""Finite entry variants for the original-material archive scenario."""
from dataclasses import replace

from stratbox.actions.model import Call, CollectCall, GraphBody, InputRef, OutputRef


def originals(definition, values, parameters, record, catalog=None):
    steps = []
    outputs = {}
    if 'members' in values:
        members = InputRef('members')
    else:
        if 'selection' in values:
            selection = InputRef('selection')
            steps.append(Call('acquire', 'operation.series.acquire', {'selection': selection}))
            members = OutputRef('acquire', 'materials')
            outputs['outcomes'] = OutputRef('acquire', 'outcomes')
        else:
            steps.append(Call('check', 'operation.source.check', {
                name: InputRef(name) for name in ('index', 'listing', 'location', 'query', 'locator', 'baseline')
            }))
            publication = getattr(record, 'publication', record)
            descriptor = getattr(publication, 'descriptor', None)
            direct = (getattr(descriptor, 'delivery_mode', None) == 'fixed_url'
                      and not {'index', 'listing', 'location'} & values.keys())
            if direct:
                steps.append(CollectCall('originals', (OutputRef('check', 'evidence'),)))
                members = OutputRef('originals', 'items')
                outputs['outcomes'] = OutputRef('originals', 'outcomes')
            else:
                steps.append(Call('acquire', 'operation.series.acquire', {
                    'selection': OutputRef('check', 'selection'),
                }))
                members = OutputRef('acquire', 'materials')
                outputs['outcomes'] = OutputRef('acquire', 'outcomes')
    args = {name: InputRef(name) for name in (
        'expected', 'destination', 'named_destination', 'expected_destination',
    )}
    args['members'] = members
    steps.append(Call('archive', 'operation.archive.retain', args))
    outputs.update({name: OutputRef('archive', name) for name in (
        'reference', 'manifest', 'assessment', 'coverage', 'receipt',
    )})
    if 'named_destination' in values:
        outputs['delivery_receipt'] = OutputRef('archive', 'delivery_receipt')
    return replace(definition, outputs={name: definition.outputs[name] for name in outputs},
        body=GraphBody(tuple(steps), outputs, required_completions=('archive',)))
