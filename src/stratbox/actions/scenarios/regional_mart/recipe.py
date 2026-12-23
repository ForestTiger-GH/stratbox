"""Bind the requested edition obligations to the scenario's own logical scope."""

from dataclasses import replace
from datetime import date, timedelta

from stratbox.actions.model import Call, CollectCall, GraphBody, InputRef, OutputRef
from stratbox.actions.operations.wiki.product.build import DEFINITION as BUILD_EDITION
from stratbox.actions.operations.wiki.regional_mart.admit_inputs import DEFINITION as ADMIT_INPUTS
from stratbox.actions.operations.wiki.regional_mart.assemble import DEFINITION as ASSEMBLE_MATRIX
from stratbox.actions.operations.wiki.regional_mart.retain_bundle import DEFINITION as RETAIN_BUNDLE
from stratbox.actions.products.regional_mart.contracts import PRODUCT_ID
from stratbox.actions.products.regional_mart.pilot.profile import MEMBERS, representation_id
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.errors import StratboxValueError


def scope_axes(profile_id, lower, upper, geography):
    return (('profile', profile_id), ('dates', f'{lower.isoformat()}/{upper.isoformat()}'),
            ('geography', fingerprint(tuple(geography))))


def build(definition, values, parameters, record, catalog=None):
    requirements = values['requirements']
    scope = requirements.scope
    partial = values['allow_partial']
    axes = scope_axes(values['profile_id'], values['date_from'], values['date_to'], values['geography'])
    if (scope.product_id != PRODUCT_ID or dict(scope.slot_axes) != dict(axes)
            or scope.variant_id != ('pilot-partial' if partial else 'pilot-complete')):
        raise StratboxValueError('product.requirements_invalid')
    rules = {rule.role: rule for rule in requirements.member_rules}
    representations = {profile.profile_id: profile for profile in requirements.profiles}
    if set(rules) != set(MEMBERS) or any(representation_id(role) not in representations for role in MEMBERS):
        raise StratboxValueError('product.requirements_invalid')
    retain = {'dataset': OutputRef('assemble', 'dataset'), 'allow_partial': InputRef('allow_partial')}
    for role in MEMBERS:
        retain[f'{role}_key'] = rules[role].key
        retain[f'{role}_profile'] = representations[representation_id(role)]
    body = GraphBody((
        Call('admit', ADMIT_INPUTS.id, {name: InputRef(name) for name in ADMIT_INPUTS.inputs if name in values}),
        Call('assemble', ASSEMBLE_MATRIX.id, {'snapshot': OutputRef('admit', 'snapshot'),
            **{name: InputRef(name) for name in ASSEMBLE_MATRIX.inputs if name != 'snapshot'}}),
        Call('retain', RETAIN_BUNDLE.id, retain),
        CollectCall('collect', tuple(OutputRef('retain', f'{role}_member') for role in MEMBERS)),
        Call('build', BUILD_EDITION.id, {'requirements': InputRef('requirements'),
            'members': OutputRef('collect', 'items')}),
    ), {'assessment': OutputRef('assemble', 'assessment'), 'dataset': OutputRef('assemble', 'dataset'),
        'observed_coordinates': OutputRef('assemble', 'observed_coordinates'),
        'edition': OutputRef('build', 'edition'), **{role: OutputRef('retain', role) for role in MEMBERS}},
        required_completions=('admit', 'assemble', 'retain', 'build'))
    return replace(definition, body=body)


_OPTIONS = {'profile', 'as_of', 'date_from', 'date_to', 'allow_partial', 'archive_folder',
            'prepare', 'snapshot_id', 'network_targets'}


def _date(value):
    if type(value) is date:
        return value
    if isinstance(value, str) and len(value) == 10:
        return date.fromisoformat(value)
    raise ValueError('Specify a calendar date in YYYY-MM-DD format.')


def period_settings(options, pinned, *, today):
    """The host supplies the calendar date and exact pin, never a business rule."""
    from stratbox.actions.products.regional_mart.contracts import DEFAULT_PROFILE, regional_route
    from stratbox.actions.products.regional_mart.periods.catalog import OPENING, START
    from stratbox.shared.reference.geography import registry_digest
    from stratbox.shared.time.reporting_dates import month_end

    if extra := set(options) - _OPTIONS:
        raise ValueError(f'Unsupported regional options: {sorted(extra)}')
    if 'date_from' in options and _date(options['date_from']) not in {OPENING, START}:
        raise ValueError('Standard regional profiles always include the December 2019 comparison.')
    profile = options.get('profile', pinned.get('profile', DEFAULT_PROFILE))
    if regional_route(profile) != 'periods':
        raise ValueError('The regional action pilot requires its separate input plan.')
    if pinned and options.get('archive_folder') is not None:
        raise ValueError('A pinned replay cannot import an external archive.')
    if options.get('prepare', 'missing') not in {'missing', 'refresh', 'local'}:
        raise ValueError('Expected missing/refresh/local preparation.')
    if type(options.get('allow_partial', True)) is not bool:
        raise ValueError('allow_partial must be boolean.')
    cutoff = _date(options.get('as_of', pinned.get('as_of', today)))
    closed = cutoff.replace(day=1) - timedelta(days=1)
    end = _date(options.get('date_to', pinned.get('end', closed)))
    if end > closed or end < OPENING or end > date(2199, 12, 31) or month_end(end) != end:
        raise ValueError('date_to must be a closed month end on or after December 2019.')
    settings = dict(schema='regional-inputs.v1', registry_sha256=registry_digest(),
                    profile=profile, as_of=cutoff.isoformat(), end=end.isoformat())
    if pinned and any(pinned[k] != v for k, v in settings.items()):
        raise ValueError('Cannot change calendar or profile on a pinned regional replay.')
    return settings, cutoff, end


def selection(settings, options, cutoff, as_of):
    """Project the same source closure for preview, preparation and execution."""
    from stratbox.actions.products.regional_mart.periods.catalog import calendar, sheets_for, targets_for
    from stratbox.actions.products.regional_mart.periods.evidence import _period

    months = calendar(cutoff - timedelta(days=1))['monthly']
    targets = targets_for(s for s in sheets_for(settings['profile'])
                          if any(_period(s, day, as_of=as_of) for day in months))
    requested = options.get('network_targets')
    if requested is not None:
        if (options.get('snapshot_id') or options.get('prepare') == 'local'
                or not isinstance(requested, (tuple, list)) or not requested
                or any(t not in targets for t in requested) or len(set(requested)) != len(requested)):
            raise ValueError('Specify unique network_targets from the active profile for an unpinned network plan.')
    return targets


def publication_decision(matrix, totals, failures, allow_partial):
    """Qualify the entire coordinated edition before the host may stage a member."""
    from stratbox.actions.products.regional_mart.periods.qualification import assess_edition, decide_publication
    from stratbox.actions.products.regional_mart.periods.catalog import sheets_for

    if tuple(matrix.sheets) != sheets_for(matrix.profile):
        raise ValueError('Regional input plan differs from the requested sheet catalogue.')
    assessment = assess_edition(matrix, totals, {'failed_targets': failures})
    return assessment, decide_publication(assessment, allow_partial)


def _acquisition(sources, missing, failures, policy, incoming_folder):
    """Describe the selected input snapshot, including earlier denied reads on replay."""
    selected = {role: sum(s.role == role for s in sources) for role in ('originals', 'records')}
    available = {s.target for s in sources}
    affected = set(failures).union(missing)
    folders = {incoming_folder(t) for t in affected}
    return dict(selected=selected, available_targets=sorted(available), policy=policy,
                missing_targets=sorted(missing), failed_targets=failures,
                denied_targets=sorted(t for t, codes in failures.items() if 'http.forbidden' in codes),
                paused_targets=sorted(t for t, codes in failures.items() if 'http.origin_suspended' in codes),
                fallback_targets=sorted(available.intersection(failures)),
                folders=sorted(folders))


def prepare_period_edition(matrix, matrix_inputs, failures, policy, *, allow_partial, incoming_folder):
    """Assemble a pinned set and qualify it before allocating workbook output."""
    from stratbox.actions.products.regional_mart.periods.assembly import assemble
    from stratbox.actions.products.regional_mart.periods.catalog import targets_for

    matrix_inputs = tuple(matrix_inputs)
    if any(source.role != 'records' for source in matrix_inputs):
        raise ValueError('Regional publication requires records.')
    totals = assemble(matrix, matrix_inputs)
    assessment, decision = publication_decision(matrix, totals, failures, allow_partial)
    missing = assessment.missing_sources
    access = totals['acquisition'] = _acquisition(matrix.sources, missing, failures, policy, incoming_folder)
    access['out_of_scope'] = sorted(set(targets_for(matrix.sheets)).difference(assessment.required_sources))
    if access['denied_targets']:
        matrix.warn(f"HTTP 403 on {len(access['denied_targets'])} regional source(s). "
                    "Inspect acquisition details and supply verified local inputs if needed.")
    if access['paused_targets']:
        matrix.warn(f"Requests paused locally for {len(access['paused_targets'])} regional source(s). "
                    "These requests did not reach the publisher.")
    if access['fallback_targets']:
        matrix.warn(f"Using available evidence for {len(access['fallback_targets'])} source(s) "
                    "with unconfirmed deliveries. Check issue coverage before use.")
    if not totals['values']:
        matrix.warn('Нет пригодных наблюдений за закрытые периоды. Проверьте перечень входных файлов.')
    elif not totals['satisfied']:
        matrix.warn('Есть только дополнительные значения. Ни одна плановая позиция не заполнена.')
    if missing:
        matrix.warn(f'Отсутствуют источники ({len(missing)}). Соответствующие ячейки пусты.')
    return totals, assessment, decision


def stage_period_edition(matrix, folder, totals, assessment, decision, *, recovered):
    """Only a publishable, previously uncommitted scope may request rendering."""
    if recovered or not decision.scope:
        return None
    from stratbox.actions.products.regional_mart.periods.assembly import delivery

    return delivery(matrix, folder, decision.outcome, totals, assessment=assessment)
