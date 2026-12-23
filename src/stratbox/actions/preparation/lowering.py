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
    groups = {}
    sources.sort(key=lambda g: len(by_key[g.key].demand.properties))
    last_source = sources[-1].key if sources else None
    for goal in (*sources, *rest):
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
        elif goal.result == 'readables' and (not entry or entry.case == 'readables'):
            if entry:
                value = add('readable_pin', key, context=entry.identity)
            else:
                value = add('review', key, action='operation.readables.open', context=goal.inputs)
            if 'readables' in goal.retain:
                writes.append(add('save_readable', key, (value,)))
        elif d.calculation:
            value = add('calculate', key, parents, action=d.calculation, context=(goal.target, goal.inputs))
            if 'records' in goal.retain:
                writes.append(add('save_calculation', key, (value,), context=goal.target))
        elif goal.action:
            kind = 'deliver' if goal.action in DELIVERY else 'call'
            value = add(kind, key, parents, action=goal.action,
                        context=(goal.target, goal.inputs, goal.parameters), share=kind == 'call')
        else:
            if entry:
                context = d.partition, entry.identity
                if entry.case in ('records', 'dataset'):
                    native = add(entry.case, key, context=context)
                else:
                    if entry.case == 'external':
                        if 'selection' not in goal.inputs:
                            if d.landing and 'listing' not in goal.inputs:
                                page = add('index', key, action='operation.source.check',
                                           context=(d.landing, request.known_at, request.network, goal.read_from))
                                parents.append(add('check', key, (page,), action='command.issue.select', context=context))
                            else:
                                check = 'command.issue.select' if 'listing' in goal.inputs else 'operation.source.check'
                                parents.append(add('check', key, action=check, context=context))
                        fetch = add('fetch', key, parents, action='operation.series.acquire', context=context)
                        parents = [fetch]
                    source = parents[0] if entry.case == 'linked' else add('original', key, parents, context=context)
                    if goal.result == 'originals':
                        value = source
                    elif goal.result == 'readables':
                        value = add('transcribe', key, (source,), action='operation.publication.transcribe',
                                    context=goal.parameters['transcription'])
                    else:
                        extraction = {'group': 'operation.records.extract_group',
                                      'statement': 'operation.series.extract_document',
                                      'delivery': 'operation.series.extract_workbook',
                                      'matrix': 'operation.series.extract_workbook'}.get(d.codec, 'operation.series.extract_any')
                        native = add('extract', key, (source,), action=extraction,
                                     context=route.mask)
                    if 'originals' in goal.retain:
                        writes.append(add('save_original', key, (source,)))
                if d.fields:
                    value = add('project', key, (native,), context=(d.profile, d.fields, d.controls, d.regions,
                                                                  d.table, d.periods, d.edition, goal.select if d.codec else ()))
                    if 'records' in goal.retain:
                        if d.codec == 'group' and entry.case not in ('records', 'dataset'):
                            # Save all requested siblings in one publication. A role requested
                            # only in memory never joins this writer.
                            groups.setdefault(native, []).append((key, value))
                        else:
                            writes.append(add('save_records', key, (value,), context=d.profile))
                    if d.properties and d.codec == 'group':
                        value = add('align_group', key, (value,), context=(d.series, d.table, goal.select, d.regions))
                    elif d.properties:
                        if d.codec in ('delivery', 'matrix', 'statement'):
                            value = add('validate_selection', key, (value,),
                                        action='command.observations.validate', context=d.series)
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
        # A downstream delivery can reference a group. Seal its writer before
        # processing the first non-source consumer.
        if sources and key == last_source:
            for native, members in groups.items():
                index = add('save_group', members[0][0], (native, *(v for _, v in members)),
                            context=tuple(k for k, _ in members))
                for member, _ in members:
                    old = outputs[member]
                    outputs[member] = Output(member, old.value, (*old.writes, index))
    final = tuple(outputs[g.key] for g in request.goals)
    proof = tuple((r.demand, r.rejection, r.mask, r.eliminated,
                   (r.entrance.case, r.entrance.identity, r.entrance.pending) if r.entrance else ())
                  for r in routes)
    witness = fingerprint((binding, proof, tuple((s.kind, s.owner, s.requires, s.action) for s in steps), final))
    return Graph(routes, tuple(steps), final, joins, shared, witness)
