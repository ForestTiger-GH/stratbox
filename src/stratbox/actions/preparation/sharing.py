"""Solve each common source partition once. Only accepted native predicates may be unioned."""
from collections import defaultdict
from dataclasses import dataclass, replace

from .solver import Choice, Work, solve


@dataclass(frozen=True, slots=True)
class Entrance:
    case: str
    identity: str = ''
    reference: object = None
    size: int = 0
    rejection: str = ''
    pending: tuple = ()

    def choice(self, demand, write):
        key = self.identity or demand.partition
        remote = self.case == 'external'
        work = [Work('read:' + key, requests=int(remote), size=self.size)]
        if demand.fields and self.case not in {'records', 'dataset'}:
            work.append(Work('parse:' + key, decodes=1))
        if write and self.case != 'records':
            work.append(Work('retain:' + demand.key, writes=1))
        return Choice(self.case, work=tuple(work), rejection=self.rejection, pending=self.pending)


@dataclass(frozen=True, slots=True)
class Route:
    demand: object
    entrance: Entrance | None = None
    rejection: str = ''
    eliminated: tuple = ()
    mask: tuple = ()


def choose(request, demands, inventory):
    """Prune infeasible roots before joining alternatives so a missing sibling remains local."""
    results, parts, joins = {}, defaultdict(list), 0
    goals = {g.key: g for g in request.goals}
    for d in demands:
        if d.problem or not d.series:
            results[d.key] = Route(d, rejection=d.problem)
        else:
            parts[d.partition].append(d)
    for demands_in_part in parts.values():
        graph, same, families = {}, {}, {}
        for d in demands_in_part:
            choices = tuple(entry.choice(d, 'records' in goals[d.key].retain)
                            for entry in inventory[d.key])
            if not any(not choice.rejection for choice in choices):
                results[d.key] = Route(d, rejection='missing', eliminated=tuple(
                    (d.key, choice.case, choice.rejection) for choice in choices))
                continue
            root = same.setdefault(choices, 'source.' + d.key)
            graph[root] = choices
            families[d.key] = root
        if not graph:
            continue
        graph['roots'] = (Choice('combined', requires=tuple(graph)),)
        answer = solve('roots', graph, limits=replace(request.limits,
                       joins=max(1, request.limits.joins - joins)))
        exhausted = joins >= request.limits.joins
        joins += answer.joins
        selected = dict(answer.binding.steps) if answer.binding and not exhausted else {}
        masks, all_masks = defaultdict(dict), defaultdict(dict)
        for d in demands_in_part:
            if d.key not in families:
                continue
            if not selected:
                results[d.key] = Route(d, rejection='budget_exhausted' if exhausted else answer.status,
                                       eliminated=answer.rejected)
                continue
            case = selected[families[d.key]]
            entry = next(item for item in inventory[d.key] if item.case == case and not item.rejection)
            results[d.key] = Route(d, entry, eliminated=answer.rejected)
            # Different mandatory checks can fail independently. Share physical evidence
            # while keeping incompatible semantic passes separate.
            required = dict.fromkeys((*d.fields, *d.controls))
            masks[entry.identity, d.checks].update(required)
            all_masks[entry.identity].update(required)
        for d in demands_in_part:
            route = results[d.key]
            if route.entrance:
                source = route.entrance.identity
                mask = masks[source, d.checks] if d.fields else all_masks[source]
                results[d.key] = replace(route, mask=tuple(mask))
    return tuple(results[g.key] for g in request.goals), joins
