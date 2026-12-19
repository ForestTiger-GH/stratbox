"""Preserve originals independently of scientific layout competence."""
from stratbox.shared.execution import DEFAULT_PARALLELISM
from dataclasses import replace

from stratbox.actions.commands._contracts import P
from stratbox.actions.model import (
    Call, GraphBody, InputRef, MethodRef, OutputRef, ScenarioDefinition,
)
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.operations.delivery.archive.retain import DEFINITION as RETAIN
from stratbox.actions.operations.originals.series.acquire import DEFINITION as ACQUIRE


DEFINITION = ScenarioDefinition(
    'scenario.archive.originals',
    inputs={
        'members': P('materials', tuple, required=False),
        'selection': ACQUIRE.inputs['selection'],
        'expected': replace(RETAIN.inputs['expected'], required=True),
        **{name: P(name, required=False) for name in (
            'index', 'listing', 'location', 'query', 'locator', 'baseline',
        )},
        **{name: RETAIN.inputs[name] for name in (
            'destination', 'named_destination', 'expected_destination',
        )},
    },
    outputs={**RETAIN.outputs, 'outcomes': replace(ACQUIRE.outputs['outcomes'], required=False)},
    body=GraphBody((Call('archive', RETAIN.id, {
        name: InputRef(name) for name in RETAIN.inputs
    }),), {name: OutputRef('archive', name) for name in RETAIN.outputs
          if name != 'delivery_receipt'}, required_completions=('archive',)),
    recipe=MethodRef('stratbox.actions.scenarios.archive.recipe:originals'),
    possible_calls=frozenset({RETAIN.id, ACQUIRE.id, 'operation.source.check'}),
    recipe_bounds={'graph_nodes': 8, 'map_items': 10000, 'map_window': DEFAULT_PARALLELISM},
    parameters={**RETAIN.parameters, **parameter_contracts(('window', 'max_items', 'completion'))},
    summary='Acquire selected originals and retain a bounded archive against an independent inventory.',
    description='Preserve exact selected bytes, report independent member coverage and confirmed retention; '
                'scientific interpretation is outside this goal.',
)
