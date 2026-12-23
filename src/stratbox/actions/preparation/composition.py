"""Bound, in-memory scenario entrances for a named request.

Acquisition, publication and file effects require their own space obligations.
The existing scenario recipe remains the sole owner of its computational steps.
"""
from collections.abc import Mapping

from .goals import Ref

REFRESH = 'scenario.series.refresh'
ANALYSIS = 'scenario.analysis.prepare'
SOURCES = 'cascade.sources.refresh'
COMPUTE = frozenset({REFRESH, ANALYSIS, SOURCES})
_ANALYTICS = frozenset({'operation.calculate.change', 'operation.calculate.ratio',
                        'operation.calculate.flow', 'operation.calculate.formula',
                        'operation.observations.align', 'operation.observations.validate'})


def _require(test):
    if not test:
        raise ValueError('goals.explicit_action_requires_bound_authority')


def _scenario(action, inputs, parameters):
    _require(isinstance(inputs, Mapping) and isinstance(parameters, Mapping))
    if action == REFRESH:
        ports = {'dataset', 'material', 'physical', 'tables'}
        _require(len(ports.intersection(inputs)) == 1 and not set(inputs) - ports - {'issue'}
                 and not set(parameters) - {'align', 'properties', 'languages', 'use'})
        name, = ports.intersection(inputs)
        _require(inputs[name] is not None)
        if isinstance(inputs[name], Ref):
            _require(inputs[name].port == name)
    elif action == ANALYSIS:
        child = parameters.get('calculation', 'operation.observations.validate')
        _require(not set(parameters) - {'calculation'} and child in _ANALYTICS)
        expected = {'numerator', 'denominator'} if child.endswith('.ratio') else {'dataset'}
        _require(set(inputs) == expected and all(item is not None for item in inputs.values()))
    else:
        _require(False)


def check_composition(goal, limits):
    if goal.action != SOURCES:
        return _scenario(goal.action, goal.inputs, goal.parameters)
    _require(set(goal.inputs) == {'members'} and not set(goal.parameters) -
             {'max_items', 'result_port', 'window', 'completion', 'allow_empty'})
    members = goal.inputs['members']
    limit = goal.parameters.get('max_items', 10000)
    _require(isinstance(members, tuple) and type(limit) is int and 0 < limit <= 10000
             and (members or goal.parameters.get('allow_empty') is True)
             and len(members) <= min(limit, limits.requirements))
    for member in members:
        _require(isinstance(member, Mapping) and not set(member) -
                 {'action_id', 'inputs', 'parameters', 'target', 'required', 'outputs'})
        _scenario(member.get('action_id', REFRESH), member.get('inputs'), member.get('parameters', {}))
