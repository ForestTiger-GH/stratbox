"""Normalize and bound managed questions before touching the inventory."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import asdict

from stratbox.domains.russia.rosstat.common.population.editions import CHANNELS, LAYOUTS
from stratbox.actions.products.office_density import TABLE_ID
from stratbox.shared.data.datasets.comparison import DENSITY_ID as DENSITY
from stratbox.sdk._requests import logical, request_digest
from stratbox.sdk.space.intake.recognition import issue_key, partition
from stratbox.sdk.space.planning.requirements import ESCROW, normalize_series
from stratbox.shared.data.space.goals import GoalSpec, ScopeSpec, RunPolicy
from stratbox.shared.data.space.refs import FileRef

FAMILY = 'rosstat.population'
PAIR = 'operation.records.extract_group'
REFRESH = 'scenario.series.refresh'
CONVERT = 'operation.dbf.export_csv'
ACQUIRE = 'operation.series.acquire'
EXTRACT = 'operation.series.extract_any'
OPERATIONS = frozenset((TABLE_ID, DENSITY, 'universe.integrate', 'operation.universe.integrate',
    'operation.universe.slice', 'operation.universe.derive', 'operation.comparison.prepare',
    'operation.technical.restore_dbf', 'operation.records.open', 'operation.records.encode',
    'operation.records.retain'))
GOAL_TASKS = frozenset(('build', PAIR))
FIXED_TASKS = {EXTRACT: 'records', CONVERT: 'technical', ACQUIRE: 'originals'}
EXPLICIT = frozenset(('select', 'retain', 'coverage', 'forbid', 'execution', 'selection', 'case',
                      'output', 'issues', 'targets', 'years', 'restore', 'use', 'goal_id'))
MAX_UNITS = 10000
_ALLOWED = frozenset(('target', 'targets', 'output', 'goal_id', 'issue', 'issues', 'years',
    'asset_id', 'selection', 'select', 'retain', 'retain_original', 'use', 'operation', 'case',
    'known_at', 'published_by', 'pinned', 'revisions', 'parameters', 'representation',
    'view_parameters', 'product', 'product_format', 'align', 'scope', 'force', 'policy',
    'material', 'filename', 'format', 'records_only', 'profile', 'record_scope', 'observed_at', 'official_as_of', 'captured_on'))


def bounded(values, *, scalar=False):
    if scalar and isinstance(values, str):
        return (values,)
    if not isinstance(values, (tuple, list, range)) or len(values) > MAX_UNITS:
        raise ValueError('space.bounded_sequence_required')
    return tuple(values)


def normalize_operation(space, task, options):
    """Distinguish named members, scalar references and ordered reference sets."""
    if task == TABLE_ID:
        if TABLE_ID not in space.routes.products:
            raise ValueError('space.density_product_required')
        if set(options) == {'snapshot_id'} and type(options['snapshot_id']) is str and options['snapshot_id']:
            return
        if set(options) == {'reference'} and isinstance(options['reference'], FileRef):
            if options['reference'].space_id != space.space_id or options['reference'].role != 'records':
                raise ValueError('space.density_records_required')
            return
        if options.keys() - {'offices', 'population', 'scope', 'correspondence'}:
            raise ValueError('space.density_snapshot_required')
        return normalize_operation(space, DENSITY, options)
    if task == DENSITY:
        if options.keys() - {'offices', 'population', 'scope', 'correspondence', 'snapshot', 'retain_records'}:
            raise ValueError('space.invalid_comparison_input')
        if type(options.get('retain_records', False)) is not bool:
            raise ValueError('space.invalid_comparison_input')
    if task in {'universe.integrate', 'operation.universe.integrate'} and 'refs' not in options:
        raise ValueError('universe.record_set_required')
    if task.startswith(('operation.universe.', 'universe.')):
        from inspect import Parameter, signature
        from stratbox.sdk.space.universe import Universe
        from stratbox.core.storage.universe.staging import Limits
        from stratbox.shared.data.space.universe import SliceQuery
        name = task.rsplit('.', 1)[-1]
        spec = signature(getattr(Universe, name))
        allowed = {key for key, param in spec.parameters.items() if not key.startswith('_')
                   and key not in {'self', 'checkpoint'} and param.kind != Parameter.VAR_KEYWORD}
        if name == 'integrate':
            allowed.update(Limits.__dataclass_fields__)
            Limits(**{key: options[key] for key in Limits.__dataclass_fields__ if key in options})
        if options.keys() - allowed:
            raise ValueError('universe.invalid_policy')
        try:
            spec.bind(None, **options)
        except TypeError as exc:
            raise ValueError('universe.missing_input') from exc
        if name == 'slice':
            options['query'] = SliceQuery.parse(options.get('query')).to_dict()
        if 'strict' in options and type(options['strict']) is not bool:
            raise ValueError('universe.invalid_policy')
    if task in (DENSITY, 'operation.comparison.prepare'):
        scoped = options.get('scope')
        if not isinstance(scoped, Mapping) or not bounded(scoped.get('coordinates', ())):
            raise ValueError('space.coordinates_required')
        direct = ('offices', 'population', 'correspondence')
        supplied = tuple(name for name in direct if options.get(name) is not None)
        integrated = options.get('snapshot' if task == DENSITY else 'slice') is not None
        complete = supplied == direct or task == DENSITY and supplied == direct[:2]
        if (integrated and supplied) or (not integrated and not complete):
            raise ValueError('space.complete_comparison_required')
        if task != DENSITY and supplied:
            for name in ('offices', 'population'):
                if (not isinstance(options[name], (tuple, list)) or len(options[name]) > 5000000
                        or not all(isinstance(row, Mapping) for row in options[name])):
                    raise ValueError('space.invalid_comparison_input')
    if task == 'operation.technical.restore_dbf' and not {'csv', 'companion', 'claim'} <= options.keys():
        raise ValueError('space.complete_technical_pair_required')
    if task == 'operation.records.open':
        if 'reference' in options:
            if (not isinstance(options['reference'], FileRef) or options['reference'].role != 'records'
                    or ('profile' in options) != ('selection' in options)
                    or 'profile' not in options and options.get('purpose', 'source') != 'source'
                    or options.keys() - {'reference', 'profile', 'selection', 'purpose'}):
                raise ValueError('space.record_claim_required')
        elif not {'material', 'claim'} <= options.keys():
            raise ValueError('space.record_claim_required')
    if task in ('operation.records.encode', 'operation.records.retain'):
        allowed = {'dataset', 'profile', 'selection', 'purpose'}
        if task == 'operation.records.retain':
            allowed.update(('group', 'asset_id', 'expected_generation'))
        if (options.keys() - allowed or not {'profile', 'selection'} <= options.keys()
                or ('group' in options) == ('dataset' in options)):
            raise ValueError('records.one_entrance_required')
    for key in ('refs', 'mappings', 'dictionaries'):
        if key not in options:
            continue
        values = options[key]
        cls = FileRef if key == 'refs' else str
        if isinstance(values, Mapping):
            if (len(values) > MAX_UNITS or not all(type(name) is str and name for name in values)):
                raise ValueError('space.invalid_reference_mapping')
            values = tuple(values[name] for name in sorted(values))
        values = (values,) if isinstance(values, cls) else bounded(values)
        if not all(isinstance(item, cls) for item in values):
            raise ValueError('space.invalid_reference')
        if cls is FileRef:
            if not values or any(r.space_id != space.space_id or r.role != 'records' for r in values):
                raise ValueError('universe.records_required')
            identities = [r.key for r in values]
        else:
            identities = values
        if len(set(identities)) != len(identities):
            raise ValueError('space.duplicate_reference')
        options[key] = tuple(values)
    for value in options.values():
        if isinstance(value, FileRef) and value.space_id != space.space_id:
            raise ValueError('space.foreign_reference')


def _issues(item):
    keys = [name for name in ('issue', 'issues', 'years') if item.get(name) is not None]
    if len(keys) > 1:
        raise ValueError('space.conflicting_issue_selection')
    if not keys:
        return ()
    key, = keys
    raw = (item[key],) if key == 'issue' else bounded(item[key])
    if not raw:
        raise ValueError('space.empty_selection')
    values = tuple(issue_key(str(value) if type(value) is int else value) for value in raw)
    if any(not value or key == 'years' and (not value.isdigit() or len(value) != 4) for value in values):
        raise ValueError('space.invalid_issue')
    return values


def _expand(item):
    targets = bounded(item['targets']) if 'targets' in item else (item.get('target'),)
    if not all(type(name) is str and name for name in targets):
        raise ValueError('space.target_required')
    if 'targets' in item and 'target' in item or not targets or len(set(targets)) != len(targets):
        raise ValueError('space.conflicting_targets')
    issues = _issues(item)
    if len(targets) * max(1, len(issues)) > MAX_UNITS:
        raise ValueError('space.unit_limit')
    for target in targets:
        if not isinstance(target, str) or not target:
            raise ValueError('space.target_required')
        selection = item.get('selection', 'preferred_family' if target == FAMILY else 'strict')
        if target != FAMILY and selection != 'strict' or target == FAMILY and selection == 'strict':
            raise ValueError('space.channel_scope_conflict')
        if target == FAMILY and selection == 'all_channels':
            if not issues:
                raise ValueError('population.years_required')
            for year in issues:
                eligible = [channel for channel in CHANNELS if (channel, year) in LAYOUTS]
                for channel in eligible or (target,):
                    yield channel, (year,), 'strict' if eligible else 'preferred_family'
        else:
            yield target, issues, selection


def _declaration(space, task, item, target, issues, selection, policy, ordinal):
    population = target in CHANNELS or target == FAMILY
    output = item.get('output', 'wiki' if item.get('product') else 'records')
    if output not in {'originals', 'technical', 'records', 'wiki'}:
        raise ValueError('space.source_goal_required')
    select = bounded(item.get('select', ()), scalar=True)
    retain = bounded(item.get('retain', ()), scalar=True)
    if not all(type(name) is str and name for name in (*select, *retain)):
        raise ValueError('space.invalid_selection')
    if output != 'records' and select:
        raise ValueError('space.select_requires_records')
    if item.get('retain_original') and 'originals' not in retain:
        retain = (*retain, 'originals')
    if item.get('retain_original') is False and 'originals' in retain:
        raise ValueError('space.retention_conflict')
    if set(policy.forbid).intersection((*retain, output)):
        raise ValueError('space.retention_conflict')
    possible = {'originals': (), 'technical': ('originals',), 'records': ('originals', 'technical'),
                'wiki': ('originals', 'technical', 'records')}
    if set(retain) - set(possible[output]) - {output}:
        raise ValueError('space.inapplicable_retention')
    typed = 'profile' in item or 'record_scope' in item
    if typed:
        from stratbox.sdk.space.acquisition.groups import _profile
        if (output != 'records' or not item.get('records_only') or not item.get('profile')
                or type(item.get('record_scope')) is not str or not item['record_scope'].strip()
                or len(select) > 1 or target == FAMILY or any(key in item for key in (
                    'parameters', 'representation', 'policy', 'align', 'scope', 'view_parameters',
                    'product', 'product_format', 'pinned', 'revisions', 'known_at', 'published_by'))):
            raise ValueError('space.inapplicable_record_entrance')
        _profile(space, target, item['profile'])
    if population and output == 'records' and not typed:
        if set(select) - {'regions', 'municipalities', 'averages', 'localities'}:
            raise ValueError('population.invalid_member')
    if target == FAMILY and (not issues or output != 'records' or item.get('material') is not None):
        raise ValueError('population.family_scope_required')
    if item.get('material') is not None and (len(issues) > 1 or 'targets' in item):
        raise ValueError('space.ambiguous_material')
    historical = any(item.get(name) is not None for name in ('known_at', 'published_by', 'revisions', 'pinned'))
    if historical and (not population or output != 'records' or item.get('material') is not None or not issues):
        raise ValueError('population.historical_scope_required')
    if historical and (item.get('force') or item.get('pinned') and (item.get('revisions') or
            policy.execution == 'required' or policy.mode == 'rebuild')):
        raise ValueError('space.conflicting_replay')
    if target != FAMILY:
        route = space.routes.resolve(target, item.get('asset_id'))
        if route.partition == 'capture':
            from stratbox.sdk.space.intake.offices import requested_capture
            instants = tuple(requested_capture(dict(item, issue=issue)) for issue in issues)
            if not instants and item.get('observed_at'):
                instants = (requested_capture(item),)
            issues = instants
            if item.get('material') is not None and not issues:
                raise ValueError('A supplied capture requires observed_at or a dated issue.')
            if issues and item.get('force'):
                raise ValueError('space.historical_capture_cannot_refresh')
        for issue in issues:
            partition(route, issue)
        if ('technical' in retain or output == 'technical') and 'dbf-to-csv' not in dict(route.purposes):
            raise ValueError('space.inapplicable_retention')
        if output in ('originals', 'technical') and any(item.get(k) is not None for k in (
                'align', 'parameters', 'product', 'scope', 'view_parameters', 'product_format')):
            raise ValueError('space.interpretation_not_requested')
    if 'parameters' in item and not isinstance(item['parameters'], Mapping):
        raise ValueError('space.invalid_parameters')
    if item.get('case') == 'material' and 'technical' in retain and output == 'records':
        raise ValueError('space.conflicting_representation')
    operation = item.get('operation')
    expected = {'originals': ACQUIRE, 'technical': CONVERT, 'records': PAIR if population else EXTRACT,
                'wiki': REFRESH}[output]
    if task in FIXED_TASKS:
        if expected != task or operation not in (None, task):
            raise ValueError('space.inapplicable_operation')
        operation = task
    if task == PAIR:
        if not population or output != 'records' or operation not in (None, PAIR):
            raise ValueError('population.channel_required')
        operation = PAIR
    if item.get('records_only') and (output not in ('records', 'wiki') or (population and not typed) or not issues
            or set(retain) - {'records'} or operation or item.get('case') or item.get('force')
            or item.get('material') is not None or policy.mode == 'rebuild' or policy.execution == 'required'):
        raise ValueError('space.inapplicable_record_entrance')
    if operation is not None and operation != expected:
        raise ValueError('space.inapplicable_operation')
    scope = ScopeSpec(issues, item.get('asset_id'), selection, item.get('known_at'),
                      item.get('published_by'), item.get('pinned'))
    return GoalSpec(item.get('goal_id', f'goal-{ordinal}'), target, output, scope, operation,
                    item.get('case'), select, retain, item.get('use', 'source'))


def normalize_goals(space, task, options):
    options = dict(options)
    policy = RunPolicy(space.mode, space.network, space.reuse, options.pop('execution', 'allow_reuse'),
        options.pop('coverage', 'complete'), bounded(options.pop('forbid', ()), scalar=True),
        options.pop('restore', True))
    if task in FIXED_TASKS:
        options.setdefault('output', FIXED_TASKS[task])
    if 'goals' in options:
        if set(options) != {'goals'}:
            raise ValueError('space.ambiguous_goals')
        requests = bounded(options['goals'])
    else:
        requests = (options,)
    if not requests:
        raise ValueError('space.empty_selection')
    goals, items, ids, count = [], [], set(), 0
    for request in requests:
        if not isinstance(request, Mapping) or request.keys() - _ALLOWED:
            raise ValueError('space.invalid_goal')
        item = dict(request)
        for key in ('force', 'retain_original', 'align', 'records_only'):
            if key in item and type(item[key]) is not bool:
                raise ValueError('space.invalid_policy')
        if 'revisions' in item:
            if not isinstance(item['revisions'], Mapping) or len(item['revisions']) > MAX_UNITS:
                raise ValueError('population.invalid_revisions')
            item['revisions'] = {str(year): digest for year, digest in item['revisions'].items()}
        for target, issues, selection in _expand(item):
            count += max(1, len(issues))
            if count > MAX_UNITS:
                raise ValueError('space.unit_limit')
            goal = _declaration(space, task, item, target, issues, selection, policy, len(goals))
            if goal.goal_id in ids:
                raise ValueError('space.duplicate_goal')
            ids.add(goal.goal_id)
            values = {k: v for k, v in item.items() if k not in {
                'goal_id', 'select', 'retain', 'target', 'targets', 'issue', 'issues', 'years', 'operation',
                'selection', 'output', 'case', 'use', 'known_at', 'published_by', 'pinned'}}
            goals.append(goal)
            items.append(values)
    return {'inputs': tuple(items)}, tuple(goals), policy


def plan_digest(task, args, goals, policy):
    payload = [task, args]
    if goals:
        payload.extend(([asdict(goal) for goal in goals], asdict(policy)))
    return request_digest(logical(payload))


def series_request(space, goal, options, target, issue, policy):
    """Bind the final method to its existing managed entrance and writer."""
    args = dict(options, target=target)
    if issue:
        args['issue'] = issue
    args.pop('revisions', None)
    if 'profile' in args:
        return 'operation.records.open', args
    if 'originals' in goal.retain:
        args['retain_original'] = True
    if goal.output == 'wiki':
        args.setdefault('product', True)
        if not args['product']:
            raise ValueError('space.product_required')
    elif args.get('product'):
        raise ValueError('space.unrequested_product')
    if 'technical' in goal.retain:
        args['representation'] = 'technical'
    elif goal.case == 'material' and goal.output == 'records':
        args['representation'] = 'originals'
    if goal.output == 'originals':
        args['representation'] = 'originals'
    task = {'originals': ACQUIRE, 'technical': CONVERT,
            'records': PAIR if target in CHANNELS else EXTRACT, 'wiki': REFRESH}[goal.output]
    normalize_series(task, args, space.routes)
    if task == PAIR and goal.select:
        args['_population_roles'] = goal.select
    transient = (target == ESCROW or target in CHANNELS) and goal.output == 'records' and 'originals' in policy.forbid
    if transient:
        args['retain_original'] = False
    if ((args['representation'] in policy.forbid and not args.get('records_only') and not transient)
            or goal.output == 'wiki' and 'records' in policy.forbid):
        raise ValueError('space.retention_conflict')
    return task, args
