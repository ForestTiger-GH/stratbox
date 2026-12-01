"""Finite processing routes derived from the selected authored action catalog.

This index describes possible entrances. It grants no availability, scientific
qualification or accepted-use authority; the processing assessment checks those
against the exact retained occurrence before selecting a route.
"""
from __future__ import annotations

from stratbox.shared.data.processing.contracts import ProcessingRoute
from stratbox.shared.errors import StratboxValueError


def processing_routes(catalog, *, max_definitions=10000, max_edges=100000):
    """Project typed command ports and composite outputs without running recipes.

    Compatible command output declarations establish possible input stages.
    Concrete recipe branches are compiled later against the selected target;
    their static and deferred checks remain ordinary action checks.
    """
    actions = getattr(catalog, 'actions', catalog)
    if (type(max_definitions) is not int or type(max_edges) is not int
            or min(max_definitions, max_edges) < 1 or len(actions.definitions) > max_definitions):
        raise StratboxValueError('processing.route_limit')
    rule_kinds, declaration_scans = {}, 0
    for domain in getattr(getattr(catalog, 'domains', None), 'domains', {}).values():
        records = (*domain.series.values(), *domain.calculations.values(), *domain.products.values(),
            *domain.common.get('publications', {}).values())
        for record in records:
            for owner in (record, getattr(record, 'publication', None)):
                for action_id, specification in getattr(owner, 'commands', {}).items():
                    declaration_scans += 1
                    if declaration_scans > max_edges:
                        raise StratboxValueError('processing.route_limit')
                    for ref in specification.semantic_rules:
                        declaration_scans += 1
                        if declaration_scans > max_edges:
                            raise StratboxValueError('processing.route_limit')
                        rule = domain.rules.get(ref.rule_id)
                        if rule is not None:
                            rule_kinds.setdefault(action_id, set()).add(rule.kind)
    definitions = tuple(actions.list())
    producers = []
    for definition in definitions:
        for name, stage in definition.data_stages.items():
            producers.append((definition.outputs[name], stage))
    scanned, result = 0, []
    for definition in definitions:
        if definition.kind != 'command':
            continue
        for name, output_stage in definition.data_stages.items():
            stages, ports = set(), []
            for input_name, consumer in definition.inputs.items():
                matched = set()
                for producer, stage in producers:
                    scanned += 1
                    if scanned > max_edges:
                        raise StratboxValueError('processing.route_limit')
                    # A wildcard needs an explicit semantic type edge;
                    # generic object equality is never an entrance.
                    semantic = bool({consumer.type_id, *consumer.alternatives} &
                        {producer.type_id, *producer.alternatives})
                    if producer.value_type is object:
                        continue
                    if consumer.value_type is object:
                        if semantic:
                            matched.add(stage)
                        continue
                    producer_types = producer.value_type if isinstance(producer.value_type, tuple) else (producer.value_type,)
                    element = bool(consumer.element_types) and all(any(issubclass(part, accepted)
                        for accepted in consumer.element_types) for part in producer_types)
                    if consumer.compatible_with(producer) or element:
                        matched.add(stage)
                if matched:
                    ports.append(input_name)
                    stages.update(matched)
            if not stages and definition.action_stage != 'acquire':
                continue  # An undeclared scientific entrance is not a root.
            result.append(ProcessingRoute(definition.id, output_stage, name,
                tuple(ports), tuple(sorted(stages)), tuple(sorted(definition.effects)),
                ports[0] if len(ports) == 1 else None,
                len(ports) + (100 if definition.effects else 0), definition.action_stage,
                tuple(sorted(set(definition.qualification_producers) | rule_kinds.get(definition.id, set())))))
    return tuple(sorted(result, key=lambda route: (route.output_stage, route.cost, route.action_id, route.output_port)))
