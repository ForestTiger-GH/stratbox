"""Close statistical requests against services explicitly registered by their owners."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date
from importlib import import_module

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.space.occurrences import partition as issue_partition, after_cutoff
from .goals import DELIVERY, Ref, references
from .composition import COMPUTE, check_composition


@dataclass(frozen=True, slots=True)
class Demand:
    key: str
    series: str = ''
    issue: str = ''
    profile: str = ''
    fields: tuple = ()
    controls: tuple = ()
    checks: tuple = ()
    product: str = ''
    partition: str = ''
    problem: str = ''
    properties: tuple[str, ...] = ()
    regions: tuple[str, ...] = ()
    table: str = ''
    periods: tuple[str, ...] = ()
    edition: str = ''
    codec: str = ''
    landing: str = ''
    calculation: str = ''


def service(catalog, series):
    module = getattr(catalog.domains.get(series, kind='series'), 'statistical_service', None)
    if not module:
        raise ValueError('goals.unregistered_statistical_service')
    return import_module(module)


def product_for(catalog, series):
    names = [record.id for record in catalog.domains.products()
             if record.id in catalog.routes.products and isinstance(record.settings, Mapping)
             and record.settings.get('default_for') == series]
    if len(names) != 1:
        raise ValueError('goals.unique_product_required')
    return names[0]


def _properties(catalog, goal, day, product):
    requested = goal.parameters.get('properties', ())
    if product:
        settings = catalog.domains.get(product, kind='product').settings
        view = goal.parameters.get('view_profile', goal.profile or settings.get('view_profile'))
        if (view not in settings['view_profiles'] or goal.profile and goal.profile != view
                or requested):
            raise ValueError('goals.invalid_view_profile')
        requested = settings['view_profiles'][view]
    elif goal.result == 'aligned':
        requested = tuple(dict.fromkeys((*requested, 'comparable')))
    elif goal.result == 'standardised':
        if not requested or 'comparable' in requested:
            raise ValueError('goals.individual_properties_required')
    elif requested or goal.parameters:
        raise ValueError('goals.inapplicable_parameters')
    if not requested:
        return ()
    rules = catalog.statistics.dependencies(goal.target, requested, day=date.min if day == 'rolling' else date.fromisoformat(day))
    return tuple(rule.property_id for rule in rules)


def property_parameters(goal, demand):
    options = {k: v for k, v in goal.parameters.items() if k in ('languages', 'use')}
    return {'use': 'regional', **options, 'properties': demand.properties}


def _readable(catalog, request, goal):
    """Select one of draft generation, reviewed input, or exact offline replay."""
    from stratbox.shared.data.transcription import validate_claim, validate_profile

    if (not goal.issue or goal.parameters.keys() - {'transcription'} or goal.select or goal.profile
            or goal.table or goal.regions or goal.periods or goal.aligned_date or goal.edition
            or any(references(goal.inputs))):
        raise ValueError('goals.invalid_transcription')
    catalog.domains.get(goal.target, kind='series')
    if 'publication' in goal.inputs:
        if (set(goal.inputs) != {'publication', 'claim', 'review'} or goal.parameters
                or set(goal.retain) - {'readables'} or request.known_at):
            raise ValueError('goals.review_required')
        claim = goal.inputs['claim']
        validate_claim(claim)
        if (claim['target'], claim['issue_id']) != (goal.target, goal.issue):
            raise ValueError('goals.transcription_mismatch')
        slot = catalog.routes.resolve(goal.target, claim['asset_id'])
        issue_partition(slot, goal.issue)
        return Demand(goal.key, issue=goal.issue)
    pin = goal.inputs.get('reference')
    if getattr(pin, 'role', None) == 'readables':
        if (set(goal.inputs) != {'reference'} or goal.parameters or set(goal.retain) - {'readables'}
                or 'readables' not in goal.read_from):
            raise ValueError('goals.invalid_readable_pin')
    else:
        validate_profile(goal.parameters.get('transcription'))
        entrance = {'material', 'reference', 'listing', 'selection'}.intersection(goal.inputs)
        if (set(goal.retain) - {'originals'} or len(entrance) > 1
                or set(goal.inputs) - entrance - {'format', 'filename', 'sha256'}
                or any(goal.inputs[k] is None for k in entrance)
                or request.known_at and 'material' in entrance):
            raise ValueError('goals.invalid_transcription')
    slot = catalog.routes.resolve(goal.target, purpose='originals')
    issue_partition(slot, goal.issue)
    if after_cutoff(slot, goal.issue, request.known_at):
        return Demand(goal.key, problem='historical_input_required')
    partition = fingerprint((goal.target, goal.issue, goal.inputs, goal.read_from,
                             request.network, request.known_at, goal.edition))
    return Demand(goal.key, goal.target, goal.issue, partition=partition)


def close(catalog, request, goal):
    if goal.action:
        definition = catalog.actions.get(goal.action)
        if set(goal.inputs) - definition.inputs.keys():
            raise ValueError('goals.unknown_input')
        if goal.action in COMPUTE:
            check_composition(goal, request.limits)
            return Demand(goal.key)
        if goal.action not in DELIVERY and goal.action not in {
                'operation.observations.align', 'operation.observations.standardise',
                'operation.series.extract_any', 'operation.product.render', 'operation.calculate.formula',
                'command.publication.scan', 'command.issue.select', 'command.material.inspect',
                'command.product.verify', 'operation.series.extract_workbook', 'operation.observations.validate',
                'operation.records.open', 'operation.calculate.flow',
                'operation.calculate.change', 'operation.calculate.ratio', 'operation.records.extract_group'}:
            raise ValueError('goals.explicit_action_requires_bound_authority')
        if goal.action in DELIVERY:
            if set(goal.parameters) - {'compression', 'max_bytes', 'max_members', 'max_output_bytes',
                                       'max_scratch_bytes', 'lifetime'}:
                raise ValueError('goals.unbound_transfer_option')
        return Demand(goal.key)
    if goal.result == 'readables':
        return _readable(catalog, request, goal)
    if 'readables' in goal.retain or 'wiki' in goal.retain and goal.result != 'wiki':
        raise ValueError('space.inapplicable_retention')
    if goal.result == 'records' and goal.target in {
            'minfin.budget.period_flows', 'minfin.nwf.liquid_assets', 'minfin.budget.changes',
            'minfin.nwf.changes', 'minfin.budget.ratios'}:
        definition = catalog.domains.get(goal.target, kind='calculation')
        command, = (name for name in definition.commands if name.startswith('command.calculate.'))
        action = command.replace('command.', 'operation.', 1)
        ports = {'numerator', 'denominator'} if command.endswith('.ratio') else {'dataset'}
        if set(goal.inputs) == {'reference'} and 'records' in goal.read_from:
            action, ports = 'reopen', {'reference'}
        if (set(goal.inputs) != ports or goal.select or goal.regions or goal.issue or goal.parameters
                or goal.profile or goal.aligned_date or goal.table or goal.edition or goal.periods
                or set(goal.retain) - {'records'} or action == 'reopen' and goal.retain):
            raise ValueError('goals.calculation_inputs')
        return Demand(goal.key, calculation=action)
    if goal.result == 'wiki' and 'reported' in goal.inputs:
        catalog.domains.get(goal.target, kind='product')
        ports = {'minfin.budget.overview': {'reported', 'flows'}, 'minfin.nwf.overview': {'reported', 'residual'}}
        if (set(goal.inputs) != ports.get(goal.target)
                or set(goal.retain) - {'wiki'} or goal.select or goal.regions or goal.profile
                or goal.parameters or goal.table or goal.issue or goal.periods):
            raise ValueError('goals.product_input_conflict')
        return Demand(goal.key, product=goal.target)
    if goal.result == 'wiki' and ('columns' in goal.inputs or 'dataset' in goal.inputs):
        catalog.domains.get(goal.target, kind='product')
        if len(goal.inputs) != 1 or set(goal.retain) - {'wiki'} or goal.select or goal.regions:
            raise ValueError('goals.product_input_conflict')
        return Demand(goal.key, product=goal.target)
    if 'languages' in goal.parameters and (not isinstance(goal.parameters['languages'], tuple)
            or not goal.parameters['languages'] or set(goal.parameters['languages']) - {'en', 'ru'}):
        raise ValueError('goals.invalid_languages')
    if 'use' in goal.parameters and not isinstance(goal.parameters['use'], str):
        raise ValueError('goals.invalid_use')
    if goal.result in ('aligned', 'standardised') and set(goal.parameters) - {'properties', 'languages', 'use'}:
        raise ValueError('goals.inapplicable_parameters')
    if goal.result == 'originals' and goal.parameters:
        raise ValueError('goals.inapplicable_parameters')
    record = catalog.domains.get(goal.target, kind='series')
    owner = service(catalog, goal.target) if goal.result != 'originals' or record.statistical_service else None
    day = goal.issue
    if goal.aligned_date:
        if owner is None:
            raise ValueError('goals.exact_issue_required')
        value = owner.candidate(goal.target, date.fromisoformat(goal.aligned_date))
        if not value or day and day != value.isoformat():
            return Demand(goal.key, problem='incompatible_evidence')
        day = value.isoformat()
    if not day and hasattr(owner, 'default_issue'):
        day = owner.default_issue(goal.target)
    if not day:
        raise ValueError('goals.exact_issue_required')
    codec = getattr(owner, 'COMPACT', '')
    if hasattr(owner, 'check_issue'):
        owner.check_issue(goal.target, day)
    elif not codec and (goal.table or goal.periods or goal.edition or day == 'rolling'):
        if goal.result != 'originals' or day != 'rolling' or goal.edition:
            raise ValueError('goals.invalid_table')
    slot = catalog.routes.resolve(goal.target, purpose='originals')
    issue_partition(slot, day)
    if after_cutoff(slot, day, request.known_at):
        return Demand(goal.key, problem='historical_input_required')
    entrance = {'material', 'reference', 'listing', 'selection', 'dataset'}.intersection(goal.inputs)
    linked = isinstance(goal.inputs.get('material'), Ref)
    if linked:
        ref = goal.inputs['material']
        source = next((g for g in request.goals if g.key == ref.goal), None)
        if (not codec or goal.result == 'originals' or ref.port != 'material' or not source
                or source.target != goal.target or source.result != 'originals'
                or (source.issue or day) != day):
            raise ValueError('goals.material_reference_mismatch')
    if (len(entrance) > 1 or set(goal.inputs) - entrance - {'format', 'filename', 'sha256'}
            or (any(references(goal.inputs)) and (not linked or set(goal.inputs) != {'material'})) or any(goal.inputs[k] is None for k in entrance)):
        raise ValueError('goals.ambiguous_entrance')
    if (goal.result == 'originals' and (set(goal.retain) - {'originals'} or goal.select or goal.profile)
            or 'dataset' in entrance and ('originals' in goal.retain or goal.result == 'originals')):
        raise ValueError('space.inapplicable_retention')
    product = product_for(catalog, goal.target) if goal.result == 'wiki' and not codec else ''
    # The source occurrence, supplied pins and read authority form one access partition.
    partition = fingerprint((goal.target, day, goal.inputs, goal.read_from,
                             request.network, request.known_at, goal.edition))
    landing = getattr(getattr(record.publication, 'settings', None), 'index_url', '') if codec in ('matrix', 'statement') else ''
    if goal.result == 'originals':
        return Demand(goal.key, goal.target, day, partition=partition, edition=goal.edition or '',
                      codec=codec, landing=landing)
    if codec:
        roles = owner.table_roles(goal.target)
        role = goal.table or roles[0]
        if (role not in roles or goal.profile or goal.parameters or goal.aligned_date
                or goal.result not in ('records', 'aligned')
                or goal.result == 'aligned' and not hasattr(owner, 'align')
                or codec == 'group' and (goal.select and goal.result != 'aligned' or goal.periods)
                or codec in ('matrix', 'statement') and goal.regions
                or 'records' in goal.retain and (goal.regions or goal.periods or goal.select)
                or 'dataset' in entrance):
            raise ValueError('goals.invalid_compact_selection')
        if codec == 'group':
            try:
                owner.filename(goal.target, day, role)
            except ValueError:
                return Demand(goal.key, problem='unavailable_table')
        return Demand(goal.key, goal.target, day, profile=role, fields=(role,), table=role,
                      partition=partition, periods=goal.periods, regions=goal.regions or (),
                      properties=('comparable',) if goal.result == 'aligned' else (),
                      edition=goal.edition or '', codec=codec, landing=landing)
    if hasattr(owner, 'plan_table'):
        return Demand(goal.key, goal.target, day, partition=partition, **owner.plan_table(goal),
                      properties=_properties(catalog, goal, day, product))
    profile = (goal.profile if not product else None) or owner.default_profile(goal.target)
    if profile not in owner.profiles(goal.target):
        return Demand(goal.key, problem='unsupported_profile')
    if goal.regions:
        if not hasattr(owner, 'project_regions'):
            return Demand(goal.key, problem='unsupported_regions')
        owner.validate_regions(goal.regions)
    if goal.select:
        codes = owner.codes(goal.target)
        if any(name in codes and codes[name].calculation for name in goal.select):
            return Demand(goal.key, problem='explicit_formula_required')
    properties = _properties(catalog, goal, day, product)
    plan = owner.plan_fields(goal.target, day, members=goal.select or (), profile=profile)
    return Demand(goal.key, goal.target, day, profile, tuple(plan['fields']), tuple(plan['controls']),
                  tuple(plan['checks']), product, partition,
                  'unsupported_member' if plan['gaps'] or not plan['fields'] else '',
                  properties, goal.regions or ())
