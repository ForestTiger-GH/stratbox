"""Finite authored analysis composition with independent product membership."""
from collections.abc import Mapping
from dataclasses import replace

from stratbox.actions.model import Call, CollectCall, GraphBody, InputRef, OutputRef
from stratbox.actions.model.targets import ProductTarget
from stratbox.actions.cascades._members import unsupported_policy
from stratbox.actions.preparation.requests import InvocationRequest
from stratbox.shared.data.product_lifecycle import ProductMemberBinding, ProductRequirements
from stratbox.shared.errors import StratboxValueError


def analysis_release(definition, values, parameters, record, catalog=None):
    requirements = values.get('requirements')
    members = tuple(values.get('members', ()))
    requests = tuple(values.get('member_requests', ()))
    if not isinstance(requirements, ProductRequirements):
        raise StratboxValueError('product.requirements_invalid')
    limit = min(requirements.limits.max_members, definition.recipe_bounds['map_items'])
    if len(members) + len(requests) > limit:
        raise StratboxValueError('recipe.member_limit')
    if not members and not requests and not requirements.policy.allow_empty:
        raise StratboxValueError('cascade.members_required')
    rules = {rule.key: rule for rule in requirements.member_rules}
    profiles = {profile.profile_id: profile for profile in requirements.profiles}
    if any(not isinstance(member, ProductMemberBinding) or member.key not in rules for member in members):
        raise StratboxValueError('product.member_invalid')
    chosen = {member.key for member in members}
    if len(chosen) != len(members):
        raise StratboxValueError('product.member_invalid')
    steps, bindings, optional = [], list(members), set()
    for ordinal, item in enumerate(requests):
        if not isinstance(item, Mapping) or set(item) - {'key', 'request', 'profile_id', 'product_target', 'destination', 'output_port'}:
            raise StratboxValueError('product.member_invalid')
        key, request = item.get('key'), item.get('request')
        if key not in rules or key in chosen or not isinstance(request, InvocationRequest):
            raise StratboxValueError('product.member_invalid')
        chosen.add(key)
        rule = rules[key]
        profile_id = item.get('profile_id', rule.representation_profile_id)
        if profile_id not in profiles or rule.representation_profile_id not in {None, profile_id}:
            raise StratboxValueError('product.member_invalid')
        action = catalog.get(request.action_id)
        output_port = item.get('output_port', 'dataset')
        if action.kind != 'scenario':
            raise StratboxValueError('cascade.scenario_required')
        if (not isinstance(output_port, str) or output_port not in action.outputs
                or request.outputs is not None and output_port not in request.outputs
                or unsupported_policy(request) is not None):
            raise StratboxValueError('product.member_invalid')
        prepare, bind = 'analysis' + str(ordinal), 'member' + str(ordinal)
        steps.append(Call(prepare, request.action_id, request.inputs, request.parameters,
                          target=request.target, required=False))
        target = item.get('product_target')
        if target is None and not requirements.definition.product_id.startswith('adhoc:'):
            target = ProductTarget(requirements.definition.product_id)
        args = {'dataset': OutputRef(prepare, output_port), 'key': key, 'profile': profiles[profile_id]}
        if 'destination' in item:
            args['destination'] = item['destination']
        steps.append(Call(bind, 'scenario.product.member', args, target=target, required=False))
        optional.add(len(bindings))
        bindings.append(OutputRef(bind, 'member'))
    steps.append(CollectCall('members', tuple(bindings), optional_items=frozenset(optional),
                             min_items=0, completion='eligible_subset'))
    steps.append(Call('build', 'scenario.analysis.prepare',
        {'requirements': InputRef('requirements'), 'members': OutputRef('members', 'items'),
         'basis': InputRef('basis')}, parameters={'formation': 'managed'}))
    steps.append(Call('publish', 'scenario.release.publish',
        {'edition': OutputRef('build', 'edition'), 'expected_token': InputRef('expected_token'),
         'transition_id': InputRef('transition_id'), 'reason': InputRef('reason'),
         'evaluated_at': InputRef('evaluated_at'), 'predecessor': InputRef('predecessor')}))
    outputs = {'results': OutputRef('members', 'items'), 'outcomes': OutputRef('members', 'outcomes')}
    outputs.update({name: OutputRef('build', name) for name in ('candidate', 'assessment', 'manifest', 'edition')})
    outputs.update({name: OutputRef('publish', name) for name in ('intent', 'publication', 'receipt')})
    return replace(definition, body=GraphBody(tuple(steps), outputs,
        required_completions=('build', 'publish')))
