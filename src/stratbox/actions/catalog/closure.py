"""Cached conservative contracts derived from the authored action graph."""
from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from stratbox.shared.errors import DiagnosticContract, StratboxValueError
from ..model import Call, MapCall, DispatchCall, RepeatUntil, CommandDefinition


def graph_calls(body):
    result = set()
    for step in getattr(body, 'steps', ()):
        if isinstance(step, (Call, MapCall)):
            result.add(step.action_id)
        elif isinstance(step, DispatchCall):
            result.update(step.alternatives.values())
        elif isinstance(step, RepeatUntil):
            result.update(graph_calls(step.body))
    return frozenset(result)


def validate_graph_size(body, *, max_nodes, max_depth=32):
    """Count all nested authored nodes before recursive graph inspection."""
    pending, count = [(body, 0, frozenset())], 0
    while pending:
        current, depth, ancestors = pending.pop()
        if id(current) in ancestors:
            raise StratboxValueError('graph.cycle')
        if depth > max_depth:
            raise StratboxValueError('recipe.bound_exceeded')
        count += len(current.steps)
        if count > max_nodes:
            raise StratboxValueError('recipe.bound_exceeded')
        lineage = ancestors | {id(current)}
        pending.extend((step.body, depth + 1, lineage) for step in current.steps if isinstance(step, RepeatUntil))
    return count


def graph_bounds(body):
    result = {}
    for step in getattr(body, 'steps', ()):
        if isinstance(step, MapCall):
            result['map_items'] = max(result.get('map_items', 0), step.max_items)
            result['map_window'] = max(result.get('map_window', 0), step.window)
        elif isinstance(step, RepeatUntil):
            result['repeat_passes'] = max(result.get('repeat_passes', 0), step.max_passes)
            for key, value in graph_bounds(step.body).items():
                result[key] = max(result.get(key, 0), value)
        elif isinstance(step, DispatchCall):
            result['dispatch_alternatives'] = max(result.get('dispatch_alternatives', 0), len(step.alternatives))
    return result


@dataclass(frozen=True, slots=True)
class DerivedActionContract:
    action_id: str
    direct_calls: tuple[str, ...]
    possible_calls: tuple[str, ...]
    diagnostic_contract: DiagnosticContract
    effects: frozenset[str]
    required_providers: frozenset[str]
    optional_providers: frozenset[str]
    per_task_resources: Mapping[str, int]
    dynamic_bounds: Mapping[str, int]

    def __post_init__(self):
        for name in ('per_task_resources', 'dynamic_bounds'):
            object.__setattr__(self, name, MappingProxyType(dict(getattr(self, name))))


def derive_contracts(catalog, errors):
    """Each reachable action is visited once per root, never per dynamic item."""
    edges = {item.id: graph_calls(getattr(item, 'body', None)) | item.possible_calls
             for item in catalog.list()}
    system = tuple(definition.ref for definition in errors.values() if definition.owner.startswith((
        'stratbox.core.execution', 'stratbox.core.runtime', 'stratbox.shared.errors')) or
        definition.code.startswith(('execution.', 'admission.', 'binding.', 'diagnostic.', 'internal.',
            'journal.', 'resource.', 'provider.', 'plan.', 'result.', 'effect.', 'source.',
            'acceptance.', 'invocation.', 'parameter.', 'recipe.', 'graph.', 'intent.',
            'budget.', 'stage.', 'value.', 'input.', 'output.', 'completion.', 'observation.',
            'codec.', 'identity.', 'dataframe.')))
    result = {}
    for root in catalog.list():
        visited, pending = set(), list(edges[root.id])
        while pending:
            identifier = pending.pop()
            if identifier in visited:
                continue
            visited.add(identifier)
            pending.extend(edges[identifier] - visited)
        visited.discard(root.id)
        children = [catalog.get(identifier) for identifier in sorted(visited)]
        effects, providers, optional, resources, bounds = set(), set(), set(), {}, {}
        for item in (root, *children):
            if isinstance(item, CommandDefinition):
                effects.update(item.effects)
                providers.update(item.required_providers)
                optional.update(item.optional_providers)
                for resource, amount in item.resources.items():
                    resources[resource] = max(resources.get(resource, 0), amount)
            for key, value in {**graph_bounds(getattr(item, 'body', None)), **item.recipe_bounds}.items():
                bounds[key] = max(bounds.get(key, 0), value)
        transitive = tuple(ref for child in children for ref in child.direct_errors)
        diagnostic = DiagnosticContract(root.direct_errors, transitive, system,
            tuple(sorted(root.possible_calls)))
        result[root.id] = DerivedActionContract(root.id, tuple(sorted(graph_calls(getattr(root, 'body', None)))),
            tuple(sorted(visited)), diagnostic, frozenset(effects), frozenset(providers),
            frozenset(optional - providers), resources, bounds)
    return MappingProxyType(result)
