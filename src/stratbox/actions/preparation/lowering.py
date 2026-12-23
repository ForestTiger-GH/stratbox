"""One sealed producer DAG with independent named results and explicit writer edges."""
from __future__ import annotations

from dataclasses import dataclass

from stratbox.shared.data.codecs.identity import fingerprint
from .goals import DELIVERY, ordered, references
from .sharing import choose
from .selection import property_parameters


@dataclass(frozen=True, slots=True)
class Step:
    index: int
    kind: str
    owner: str
    requires: tuple[int, ...]
    action: str = ''


@dataclass(frozen=True, slots=True)
class Output:
    goal: str
    value: int
    writes: tuple[int, ...]


@dataclass(frozen=True, slots=True)
class Graph:
    routes: tuple
    steps: tuple[Step, ...]
    outputs: tuple[Output, ...]
    joins: int
    shared: int
    witness: str


def lower(request, demands, inventory, binding):
    routes, joins = choose(request, demands, inventory)
    by_key = {route.demand.key: route for route in routes}
    steps, outputs, memo = [], {}, {}
    shared = 0

    def add(kind, key, parents=(), *, action='', context=(), share=True):
        nonlocal shared
        parents = tuple(dict.fromkeys(parents))
        identity = (kind, parents, action, fingerprint(context))
        if share and identity in memo:
            shared += 1
            return memo[identity]
        if len(steps) >= request.limits.requirements:
            raise ValueError('goals.budget_exhausted')
        step = Step(len(steps), kind, key, parents, action)
        steps.append(step)
        if share:
            memo[identity] = step.index
        return step.index

    # Only independently bound sources move ahead of their consumers. Narrow property
    # calls precede supersets on the same projection even when requested in reverse order.
    logical = ordered(request)
    sources = [g for g in logical if by_key[g.key].demand.series]
    rest = [g for g in logical if not by_key[g.key].demand.series]
    chains = {}
    for goal in (*sorted(sources, key=lambda g: len(by_key[g.key].demand.properties)), *rest):
        key = goal.key
        route = by_key[key]
        d, entry = route.demand, route.entrance
        writes = []
        parents = []
        for ref in references(goal.inputs):
            source = outputs[ref.goal]
            if ref.port == 'group':
                parents.extend(source.writes or (source.value,))
            else:
                parents.append(source.value)
        if route.rejection:
            value = add('gap', key, share=False)
        elif goal.action:
            kind = 'deliver' if goal.action in DELIVERY else 'call'
            value = add(kind, key, parents, action=goal.action, share=False)
        else:
            if entry:
                context = d.partition, entry.identity
                if entry.case in ('records', 'dataset'):
                    native = add(entry.case, key, context=context)
                else:
                    if entry.case == 'external':
                        if 'selection' not in goal.inputs:
                            check = 'command.issue.select' if 'listing' in goal.inputs else 'operation.source.check'
                            parents.append(add('check', key, action=check, context=context))
                        fetch = add('fetch', key, parents, action='operation.series.acquire', context=context)
                        parents = [fetch]
                    source = add('original', key, parents, context=context)
                    if goal.result == 'originals':
                        value = source
                    else:
                        native = add('extract', key, (source,), action='operation.series.extract_any',
                                     context=route.mask)
                    if 'originals' in goal.retain:
                        writes.append(add('save_original', key, (source,)))
                if d.fields:
                    value = add('project', key, (native,), context=(d.profile, d.fields, d.controls, d.regions,
                                                                  d.table, d.periods, d.edition))
                    if 'records' in goal.retain:
                        writes.append(add('save_records', key, (value,), context=d.profile))
                    if d.properties:
                        action = ('operation.observations.align' if 'comparable' in d.properties
                                  else 'operation.observations.standardise')
                        options = property_parameters(goal, d)
                        chain = chains.setdefault((value, options['use'],
                                                   tuple(options.get('languages', ('ru', 'en')))), {})
                        requested = frozenset(d.properties)
                        prior = max((subset for subset in chain if subset < requested), key=len, default=None)
                        if prior:
                            value = chain[prior]
                            shared += 1
                        value = add('align', key, (value,), action=action, context=options)
                        chain[requested] = value
                    parents = [value]
            if goal.result == 'wiki':
                value = add('render', key, parents, action='operation.product.render',
                            context=(d.product, goal.inputs if not entry else (), goal.parameters, goal.profile))
                if 'wiki' in goal.retain:
                    writes.append(add('save_product', key, (value,), context=(goal.scope, d.product)))
        outputs[key] = Output(key, value, tuple(writes))
    final = tuple(outputs[g.key] for g in request.goals)
    proof = tuple((r.demand, r.rejection, r.mask, r.eliminated,
                   (r.entrance.case, r.entrance.identity, r.entrance.pending) if r.entrance else ())
                  for r in routes)
    witness = fingerprint((binding, proof, tuple((s.kind, s.owner, s.requires, s.action) for s in steps), final))
    return Graph(routes, tuple(steps), final, joins, shared, witness)
