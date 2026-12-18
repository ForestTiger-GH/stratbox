"""Compile the requested formats with independent retention and destination effects."""

from dataclasses import replace

from stratbox.actions.model import Call, CollectCall, GraphBody, InputRef, OutputRef
from stratbox.actions.model.references import CanonicalValueRef
from stratbox.shared.data.expectations import ExpectationSet
from stratbox.shared.errors import StratboxValueError

from .render import COVERAGE, DELIVER, FORMATS, PREPARE, PRODUCT, RETAIN, representation_key


def render(definition, values, parameters, record, catalog=None):
    expectation = values['expectation']
    dataset = values['dataset']
    if (not isinstance(expectation, ExpectationSet) or expectation.scope != PRODUCT
            or not expectation.required or not expectation.closed
            or expectation.optional or expectation.alternatives
            or not isinstance(dataset, CanonicalValueRef) or dataset.path
            or dataset.reference.value_identity != expectation.basis_identity):
        raise StratboxValueError('product.requirements_invalid')
    formats = tuple(format for format in FORMATS if representation_key(format) in expectation.required)
    if len(formats) != len(expectation.required) or any(
            f'{format}_destination' in values for format in FORMATS.keys() - set(formats)):
        raise StratboxValueError('product.requirements_invalid')

    steps = [Call('view', PREPARE.id, {'dataset': InputRef('dataset')}, target=PRODUCT)]
    outputs = {}
    for format in formats:
        steps.append(Call(format, RETAIN.id, {
            'view': OutputRef('view', 'view'), 'destination': InputRef('destination'),
        }, parameters={'format': format}, target=PRODUCT, required=False))
        outputs[format] = OutputRef(format, 'reference')

    steps.extend((
        CollectCall('retained', tuple(outputs.values()), optional_items=frozenset(range(len(formats))),
                    min_items=1, completion='eligible_subset'),
        Call('coverage', COVERAGE.id, {'expectation': InputRef('expectation'),
             'references': OutputRef('retained', 'items'), 'outcomes': OutputRef('retained', 'outcomes')}),
    ))
    for format in formats:
        destination = f'{format}_destination'
        if destination in values:
            step = f'deliver_{format}'
            steps.append(Call(step, DELIVER.id, {
                'reference': outputs[format], 'destination': InputRef(destination),
            }, required=False))
            outputs[f'{format}_receipt'] = OutputRef(step, 'receipt')
    outputs['coverage'] = OutputRef('coverage', 'coverage')
    return replace(definition, outputs={name: definition.outputs[name] for name in outputs},
        body=GraphBody(tuple(steps), outputs, required_completions=('view', 'coverage')))
