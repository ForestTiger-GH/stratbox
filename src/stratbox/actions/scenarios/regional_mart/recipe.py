"""Bind the requested edition obligations to the scenario's own logical scope."""

from dataclasses import replace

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
