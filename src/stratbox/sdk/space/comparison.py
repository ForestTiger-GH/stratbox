"""One dated comparison over exact source records or a verified Universe slice."""
from __future__ import annotations

from collections import defaultdict
from collections.abc import Mapping
from dataclasses import replace
from datetime import date
from itertools import chain, islice

from stratbox.actions.model.targets import CalculationTarget
from stratbox.shared.data.datasets.comparison import (
    DENSITY_ID, OFFICES, POPULATION, office_metric,
)
from stratbox.shared.data.datasets.models import DerivedDataset
from stratbox.shared.data.space.refs import FileRef
from stratbox.sdk.space.acquisition.records import iter_records
from stratbox.sdk.space.acquisition.sources import invoke, ref_issue

_LIMIT = 250_000


def _check(run):
    if run is not None:
        run.check_cancelled()


def _records(space, refs, *, offices, box, run):
    if isinstance(refs, FileRef):
        refs = (refs,)
    elif not isinstance(refs, (tuple, list)):
        raise ValueError('comparison.member_required')
    if not 1 <= len(refs) <= 10_000:
        raise ValueError('comparison.member_limit')
    seen = set()
    for ref in refs:
        _check(run)
        if (not isinstance(ref, FileRef) or ref.role != 'records' or ref.space_id != space.space_id
                or ref.key in seen or space.store.member(ref.key) != ref):
            raise ValueError('comparison.member_invalid')
        target = ref.metadata.get('target')
        if offices:
            if target != OFFICES or ref.metadata.get('schema') != 'source-observations.v1':
                raise ValueError('comparison.territorial_records_required')
        else:
            from stratbox.domains.russia.rosstat.common.population.records import MEMBERS
            if target not in POPULATION or ref.member != MEMBERS['regions']:
                raise ValueError('comparison.regions_required')
            # Validate the release cohort, then decode only the requested member.
            from stratbox.sdk.space.acquisition.population import qualified
            group = tuple(item for item in space.store.list(role='records', prefix=ref.prefix)
                          if (item.prefix, item.revision, item.build) == (ref.prefix, ref.revision, ref.build))
            if ref not in group or not qualified(group) or space.store.check_receipts(group):
                raise ValueError('comparison.qualified_release_required')
        seen.add(ref.key)
        rows = iter_records(space, ref, use='universe', max_rows=_LIMIT, box=box)
        for ordinal, row in enumerate(rows, 1):
            if ordinal % 256 == 0:
                _check(run)
            yield {'key': ref.key, 'sha256': ref.sha256, 'source': target,
                   'ordinal': ordinal, 'issue': ref_issue(ref), 'observation': row}


def _bounded(rows):
    items = tuple(islice(rows, _LIMIT + 1))
    if len(items) > _LIMIT:
        raise ValueError('comparison.observation_limit')
    return items


def _regional_links(items):
    """Use the verified regional registry and the layout's inclusive-area evidence."""
    from stratbox.shared.reference.geography.regional import (
        BY_ID, registry_digest, resolve_region,
    )
    from stratbox.shared.reference.geography.perimeters import territorial_roles

    by_member = defaultdict(set)
    resident_ids = set()
    for item in items:
        row = item['observation']
        if row.get('period_kind') != 'as_of':
            continue
        day = row['period']
        if item['source'] == OFFICES and row.get('subject_namespace') == 'cbr.published_territory':
            by_member[(day, item['key'])].add(row['subject'])
        elif item['source'] in POPULATION and row.get('subject_namespace') == 'stratbox.regional':
            resident_ids.add((day, row['subject']))
    links = {}
    for (day, key), labels in sorted(by_member.items()):
        observed = date.fromisoformat(day)
        roles = dict(territorial_roles(labels, observed, source=OFFICES))
        for label in sorted(labels):
            match = resolve_region(label, source=OFFICES, as_of=observed, role=roles.get(label, ''))
            if not match.row_id or BY_ID[match.row_id].kind != 'subject':
                continue
            link = {'namespace': 'cbr.published_territory', 'subject': label,
                    'entity': match.row_id, 'perimeter': match.perimeter_id,
                    'from': day, 'to': day, 'evidence': match.rule_id or match.row_id}
            if label in roles:
                link['role'] = roles[label]
                link['cohort'] = key
            old = links.setdefault((day, OFFICES, label), link)
            if old != link:
                raise ValueError('comparison.territory_ambiguous')
    for day, subject in sorted(resident_ids):
        row = BY_ID.get(subject)
        if row is not None and row.kind == 'subject':
            links[day, 'population', subject] = {
                'namespace': 'stratbox.regional', 'subject': subject, 'entity': subject,
                'perimeter': row.perimeter_id, 'from': day, 'to': day, 'evidence': subject}
    return {'edition': registry_digest(), 'entities': tuple(links[key] for key in sorted(links))}


def _resolve_links(space, correspondence, items):
    if correspondence is None:
        return _regional_links(items)
    if isinstance(correspondence, str):
        if not correspondence.startswith('mappings/'):
            raise ValueError('comparison.mapping_required')
        correspondence = space.universe.edition(correspondence)
    if not isinstance(correspondence, Mapping):
        raise ValueError('comparison.mapping_required')
    return correspondence


def _density_rows(items):
    """Keep the denominator and all office evidence, preserving original ordinals.

    The population release also contains unrelated breakdowns. Resolve territorial
    links on the full cohort, then project only the series consumed by the ratio.
    """
    return tuple(item for item in items if item['source'] not in POPULATION
                 or item['observation']['metric'] == 'population.total')


def _selection(space, snapshot, correspondence, run):
    universe = space.universe
    first = universe.slice(snapshot)
    if (first.basis.get('kind') != 'integration' or not first.basis.get('model')
            or not first.basis.get('readers')):
        raise ValueError('comparison.reviewed_model_required')
    pages = first
    issues = {entry[0]: entry[6] for entry in first.basis['readers']}
    rows = []
    seen = set()
    while True:
        _check(run)
        if ((pages.snapshot_id, pages.content_sha256) != (first.snapshot_id, first.content_sha256)
                or pages.basis != first.basis):
            raise ValueError('comparison.snapshot_changed')
        rows.extend(dict(item, issue=issues[item['key']]) for item in pages.rows
                    if item.get('status') != 'missing'
                    and (item['source'] in POPULATION or item['source'] == OFFICES))
        if len(rows) > _LIMIT:
            raise ValueError('comparison.observation_limit')
        cursor = pages.next_cursor
        if not cursor:
            break
        if cursor in seen or len(seen) >= 10_000:
            raise ValueError('comparison.cursor_invalid')
        seen.add(cursor)
        pages = universe.slice(first.snapshot_id, cursor=cursor)
    # A registered comparison mapping binds the precise edition used for U.
    if correspondence is None:
        candidates = [token for token in first.basis.get('mappings', ())
                      if token.startswith('mappings/office-density/')]
        if len(candidates) == 1:
            correspondence, = candidates
    return dict(snapshot_id=first.snapshot_id, content_sha256=first.content_sha256,
                model=first.basis['model'], complete=True, rows=_density_rows(rows),
                correspondence=_resolve_links(space, correspondence, rows))


def density_model(space, *, offices, population, correspondence=None):
    """Register a model for the selected R inputs. Unmapped rows remain attributable."""
    with space._gate, space.box() as box:
        items = _bounded(chain(_records(space, offices, offices=True, box=box, run=None),
                               _records(space, population, offices=False, box=box, run=None)))
        links = _resolve_links(space, correspondence, items)
        names = {link['entity']: link['entity'] for link in links['entities']}
        if not names:
            raise ValueError('comparison.mapping_required')
        measures = {}
        for item in items:
            target, metric = item['source'], item['observation']['metric']
            if target == OFFICES:
                name, unit = office_metric(metric), 'count'
                if name is None:
                    continue
                name = 'offices.' + name
            elif metric == 'population.total':
                name, unit = metric, 'person'
            else:
                continue
            measures[target, metric] = dict(target=target, metric=metric, measure=name,
                unit=unit, scale='1', measure_kind='count')
        if not any(key[0] == OFFICES for key in measures) or not any(key[0] in POPULATION for key in measures):
            raise ValueError('comparison.inputs_incomplete')
        universe = space.universe
        dictionary = universe.register('dictionaries', 'office-density', {'entities': names})
        mapping = universe.register('mappings', 'office-density',
                                    {'edition': links['edition'],
                                     'entities': [dict(link) for link in links['entities']]})
        model = universe.register('models', 'office-density',
                                  {'measures': [measures[key] for key in sorted(measures)]})
        return dict(model=model, mappings=(mapping,), dictionaries=(dictionary,))


def stationary_offices_per_100k(space, *, scope, offices=None, population=None,
                               correspondence=None, snapshot=None, run=None):
    """Calculate reporting-scope density. Every January coordinate is explicit.

    Supply scope={"coordinates": ({"date": "2024-01-01", "entity": row_id,
    "perimeter": perimeter_id},)} and either two sets of record pins or an
    integration snapshot. An optional expected_basis in scope requires exact
    semantic equivalence with a previous proof, including gaps and loss masks.
    """
    if not isinstance(scope, Mapping):
        raise ValueError('comparison.scope_required')
    with space._gate, (run.open_box() if run is not None else space.box()) as box:
        _check(run)
        selected = dict(scope)
        if 'correspondence' in selected:
            if correspondence is not None:
                raise ValueError('comparison.duplicate_mapping')
            correspondence = selected.pop('correspondence')
        if snapshot is not None:
            if offices is not None or population is not None:
                raise ValueError('comparison.mixed_inputs')
            inputs = {'scope': selected, 'slice': _selection(space, snapshot, correspondence, run)}
        else:
            left = _bounded(_records(space, offices, offices=True, box=box, run=run))
            right = _bounded(_records(space, population, offices=False, box=box, run=run))
            inputs = {'scope': selected, 'offices': left, 'population': _density_rows(right),
                      'correspondence': _resolve_links(space, correspondence, (*left, *right))}
        prepared = invoke(box, 'operation.comparison.prepare', inputs)
        proof = prepared['proof']
        assessment = proof['assessment']
        if proof['matched']:
            _check(run)
            operands = {name: prepared[name] for name in ('numerator', 'denominator')}
            calculated = invoke(box, 'operation.calculate.ratio', operands, CalculationTarget(DENSITY_ID))
            dataset = replace(calculated['dataset'], assessment=assessment)
        else:
            dataset = DerivedDataset(DENSITY_ID, (), {'comparison': proof}, assessment=assessment)
        return dict(dataset=dataset, assessment=assessment, proof=proof, gaps=prepared['gaps'])
