"""One local dependency index per expanded action body.

Compute the closure and output demand before any task is lowered. Nested
templates get their own analysis. Only their explicit captures belong here.
"""
from collections import defaultdict
from collections.abc import Mapping
from dataclasses import dataclass
from graphlib import CycleError, TopologicalSorter
from types import MappingProxyType

from stratbox.actions.model.graph import Condition, ControlInput, GraphBody, OutputRef
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.errors.context import reference_context


@dataclass(frozen=True, slots=True)
class GraphAnalysis:
    needed: frozenset[str]
    order: tuple[str, ...]
    used_ports: Mapping[str, frozenset[str]]
    dependencies: Mapping[str, frozenset[str]]


def output_refs(value):
    """Visit authored references, including all operands of qualified controls."""
    if isinstance(value, OutputRef):
        yield value
    elif isinstance(value, (Condition, ControlInput)):
        yield from output_refs(value.value)
    elif isinstance(value, Mapping):
        for item in value.values():
            yield from output_refs(item)
    elif isinstance(value, (tuple, list)):
        for item in value:
            yield from output_refs(item)


def _step_refs(step):
    for name in ('inputs', 'parameters', 'alternative_parameters', 'condition',
                 'items', 'initial', 'selector', 'forwarded', 'target'):
        value = getattr(step, name, None)
        if value is not None:
            yield from output_refs(value)


def _ordered(positions, dependencies, cut):
    """Reproduce repeated scans of authored steps without scanning per round.

    A prerequisite later in source order delays its dependent to the next
    pass. A prerequisite earlier in the body may finish in the same pass.
    Readiness order within graphlib therefore cannot change the plan order.
    """
    rounds = {}
    groups = defaultdict(list)
    try:
        for name in TopologicalSorter(dependencies).static_order():
            if name in cut:
                continue
            rounds[name] = max((rounds[dep] + (positions[dep] > positions[name])
                                for dep in dependencies[name] if dep not in cut), default=0)
    except CycleError:
        raise StratboxValueError('graph.cycle') from None
    for name in positions:
        if name in rounds:
            groups[rounds[name]].append(name)
    return tuple(name for index in range(max(rounds.values(), default=-1) + 1)
                 for name in groups[index])


def analyze_graph(body: GraphBody, selected, cut=(), *, obligations=()) -> GraphAnalysis:
    """Stop at provided entrances, retaining demands from reachable consumers only."""
    steps = {step.step_id: step for step in body.steps}
    positions = {name: index for index, name in enumerate(steps)}
    cut = frozenset(cut)
    pending = [*body.required_checks, *body.required_effects,
               *body.required_completions, *obligations]
    used_ports = defaultdict(set)
    dependencies = {}
    for key in selected:
        for ref in output_refs(body.outputs[key]):
            pending.append(ref.step)
            used_ports[ref.step].add(ref.port)
    while pending:
        name = pending.pop()
        if name in cut or name in dependencies:
            continue
        if name not in steps:
            raise StratboxValueError('graph.unknown_step', context=reference_context(subject=name))
        step = steps[name]
        parents = set(getattr(step, 'depends_on', ()))
        for ref in _step_refs(step):
            parents.add(ref.step)
            used_ports[ref.step].add(ref.port)
        dependencies[name] = frozenset(parents)
        pending.extend(parents)
    order = _ordered(positions, dependencies, cut)
    return GraphAnalysis(
        frozenset(dependencies), order,
        MappingProxyType({name: frozenset(ports) for name, ports in used_ports.items()}),
        MappingProxyType(dependencies),
    )
