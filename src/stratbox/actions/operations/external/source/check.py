"""operation.source.check: authored operation contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from dataclasses import replace
from stratbox.actions.model import Call, InputRef, MethodRef, OutputRef, PortContract
from stratbox.actions.commands._contracts import P, READABLE
from stratbox.actions.operations._builders import op
from stratbox.actions.commands.issue.select import DEFINITION as COMMAND_ISSUE_SELECT
from stratbox.actions.commands.material.fetch import DEFINITION as COMMAND_MATERIAL_FETCH
from stratbox.actions.commands.source.assess import DEFINITION as COMMAND_SOURCE_ASSESS

DEFINITION = op(
    'operation.source.check',
    {
        **{
            'locator': P('locator', required=False),
            'query': P('query', required=False),
            'baseline': P('baseline', required=False),
        },
        'index': P('index', required=False),
        'cached_pages': P('result_collection', tuple, required=False),
        'listing': P('listing', required=False),
        'location': P('location', required=False),
        'material': replace(READABLE, required=False),
        'retained': COMMAND_MATERIAL_FETCH.inputs['retained'],
        'destination': P('destination', required=False),
    },
    (
        Call(
            'request',
            'command.request.prepare',
            {'locator': InputRef('locator'), 'query': InputRef('query')},
            {'role': 'index'},
        ),
        Call('fetch', 'command.material.fetch', {'request': OutputRef('request', 'request')}),
        Call('scan', 'command.publication.scan', {'index': OutputRef('fetch', 'material')}),
        Call(
            'select',
            'command.issue.select',
            {'listing': OutputRef('scan', 'listing'), 'query': InputRef('query')},
        ),
        Call(
            'assess',
            'command.source.assess',
            {'evidence': OutputRef('scan', 'listing'), 'baseline': InputRef('baseline'), 'query': InputRef('query')},
        ),
    ),
    {
        'assessment': OutputRef('assess', 'assessment'),
        'evidence': OutputRef('fetch', 'material'),
        'selection': OutputRef('select', 'selection'),
    },
    recipe=MethodRef('stratbox.actions.operations.external.source._recipe:source'),
    contracts={
        **{
            'assessment': COMMAND_SOURCE_ASSESS.outputs['assessment'],
            'evidence': COMMAND_MATERIAL_FETCH.outputs['material'],
            'selection': replace(COMMAND_ISSUE_SELECT.outputs['selection'], required=False),
        },
        'evidence': PortContract('evidence', alternatives=frozenset({'material', 'listing', 'inventory'})),
        'material': replace(READABLE, required=False),
        'acquisition_evidence': COMMAND_MATERIAL_FETCH.outputs['evidence'],
        'listing': P('listing', required=False),
        'report': P('selection_report', required=False),
        'pages': P('result_collection', tuple, required=False),
    },
    summary='Observe a declared source and qualify the selected publication scope.',
    description='Observe a declared source and qualify the selected publication scope.',
    parameters=parameter_contracts(('placement',)),
    possible_calls=frozenset(
        (
            'command.issue.select',
            'command.artifact.commit',
            'command.material.receive',
            'command.material.fetch',
            'command.material.identify',
            'command.material.inspect',
            'command.material.list',
            'command.publication.scan',
            'command.request.prepare',
            'command.source.assess',
        ),
    ),
    source_binding=SourceBindingPolicy(
        asserted_inputs=('material', 'physical', 'tables'),
        identified_inputs=('dataset', 'view'),
        specialization_inputs=('dataset', 'view'),
    ),
    recipe_bounds={'graph_nodes': 64, 'map_items': 20, 'map_window': 4},
    direct_errors=(),
)
