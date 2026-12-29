"""Select, seal and revalidate the exact alternative that the compiler retained."""
from collections.abc import Mapping
from datetime import date

from stratbox.actions.catalog.closure import graph_calls
from stratbox.actions.catalog.resolution import target_id
from stratbox.actions.catalog.transitions import matches_asset
from stratbox.actions.model.contracts import canonical_input_refs
from stratbox.actions.model.immutable import fingerprint
from stratbox.actions.model.transitions import check_value, material_asset, record_profile_port
from stratbox.actions.plan.models import PreparedTransition, TemplateInput, ValueRef
from stratbox.shared.errors import StratboxValueError


def _fail(operation):
    raise StratboxValueError('definition.transition_unavailable', context={'subject': operation})


def resolve_profile(snapshot, definition, values, parameters, target=None):
    """Only registered IDs may stand in for typed, caller-owned profiles."""
    if not record_profile_port(definition.inputs.get('profile')):
        return values
    supplied = values.get('profile')
    selected = parameters.get('record_profile')
    if selected is None and supplied is None:
        return values
    from stratbox.shared.data.space.statistical_csv import supports_profile
    from stratbox.shared.data.datasets.statistical import StatisticalTable

    identifier = selected if selected is not None else getattr(supplied, 'id', supplied)
    if not isinstance(identifier, str):
        _fail(definition.id)
    registered = snapshot.statistics.record_profiles.get(identifier)
    profile = registered if selected is not None or isinstance(supplied, str) else supplied
    if (not supports_profile(profile) or registered is not None and profile.identity != registered.identity
            or supplied is not None and (supplied != identifier if isinstance(supplied, str)
                                         else getattr(supplied, 'identity', None) != profile.identity)):
        _fail(definition.id)
    use = values.get('purpose', 'source')
    selection = values.get('selection')
    if isinstance(use, str) and use not in profile.eligible_uses:
        _fail(definition.id)
    dataset = values.get('dataset')
    owner = target_id(target)
    if isinstance(dataset, StatisticalTable):
        if (profile.kind != dataset.kind or profile.key != dataset.key
                or owner and owner != dataset.series
                or isinstance(selection, str) and selection != dataset.coverage.scope):
            _fail(definition.id)
        owner = dataset.series
    group = values.get('group')
    descriptor = group.get('descriptor') if isinstance(group, Mapping) else values.get('claim')
    if isinstance(descriptor, Mapping):
        if (descriptor.get('profile_identity') != profile.identity
                or owner and owner != descriptor.get('target')
                or isinstance(selection, str) and selection != descriptor.get('selection_id')):
            _fail(definition.id)
        owner = descriptor.get('target')
    if owner:
        try:
            allowed = getattr(snapshot.domains.get(owner), 'record_profile_ids', ())
        except (ValueError, KeyError):
            if registered is not None or target is not None:
                _fail(definition.id)
        else:
            if (allowed or registered is not None) and identifier not in allowed:
                _fail(definition.id)
    return {**values, 'profile': profile}


def _day(value):
    if type(value) is date:
        return value
    if isinstance(value, str) and len(value) == 10:
        try:
            return date.fromisoformat(value)
        except ValueError:
            pass
    return None


def _facts(snapshot, definition, values, parameters):
    profile = values.get('profile') if record_profile_port(definition.inputs.get('profile')) else None
    identifier = parameters.get('record_profile')
    actual = getattr(profile, 'id', profile if isinstance(profile, str) else None)
    if identifier and actual and identifier != actual:
        _fail(definition.id)
    identifier = identifier or actual
    identity = getattr(profile, 'identity', None)
    if identifier is not None:
        if not isinstance(identifier, str):
            _fail(definition.id)
        known = snapshot.statistics.record_profiles.get(identifier)
        if known is None and identity is None or known is not None and identity and known.identity != identity:
            _fail(definition.id)
        identity = known.identity if known is not None else identity
    asset = parameters.get('asset_id')
    supplied = values.get('asset_id')
    if isinstance(supplied, str):
        if asset and asset != supplied:
            _fail(definition.id)
        asset = supplied
    if asset is None and any(case.selector and case.allowed_effects is not None
                             for case in definition.transitions):
        for name, value in values.items():
            asset = material_asset(name, value)
            if asset:
                break
    issue = values.get('issue')
    candidates = (parameters.get('period'), parameters.get('as_of'), parameters.get('issue_id'), issue)
    if isinstance(issue, Mapping):
        candidates += (issue.get('as_of'), issue.get('date'), issue.get('issue_id'))
    period = next((day for value in candidates if (day := _day(value))), None)
    fmt = parameters.get('format', parameters.get('representation'))
    purpose = parameters.get('purpose')
    if record_profile_port(definition.inputs.get('profile')) and isinstance(values.get('purpose'), str):
        if purpose and purpose != values['purpose']:
            _fail(definition.id)
        purpose = values['purpose']
    return dict(asset_id=asset if isinstance(asset, str) else None,
                source_profile=parameters.get('source_profile'), profile=identifier, profile_identity=identity,
                format=fmt.lower() if isinstance(fmt, str) else None,
                period=period if type(period) is date else None, purpose=purpose)


def _fits(item, facts):
    binding = item.binding
    case = item.transition
    if item.record_profiles and facts['profile'] not in item.record_profiles:
        return False
    if case.profiles and facts['profile'] not in case.profiles:
        return False
    if facts['source_profile'] and facts['source_profile'] != item.source_profile:
        return False
    if item.route and facts['asset_id'] and not matches_asset(item, facts['asset_id']):
        return False
    if item.route and item.route.digits and not facts['asset_id']:
        return False
    formats = binding.formats if binding and binding.formats else case.formats
    if facts['format'] and formats and facts['format'] not in formats:
        return False
    if binding and facts['purpose'] and binding.uses and facts['purpose'] not in binding.uses:
        return False
    period = facts['period']
    return not (binding and period and (binding.date_from and period < binding.date_from
                                      or binding.date_until and period > binding.date_until))


def choose(snapshot, definition, target, supplied, *, values=None, parameters=None, facts=None):
    if not getattr(definition, 'transitions', ()):
        return None
    unknown = set(supplied) - definition.inputs.keys() - definition.entrances.keys()
    if unknown:
        raise StratboxValueError('invocation.unknown_input', context={'subject': sorted(unknown)[0]})
    parameters = parameters or {}
    facts = facts or _facts(snapshot, definition, values or {}, parameters)
    if facts['profile'] and target is not None:
        allowed = getattr(snapshot.domains.get(target_id(target)), 'record_profile_ids', ())
        if allowed and facts['profile'] not in allowed:
            _fail(definition.id)
    candidates = snapshot.transitions.find(operation=definition.id, target=target)
    if not candidates and target is not None:
        record = snapshot.domains.get(target_id(target))
        if (getattr(record, 'purpose', 'data') != 'data'
                or any(binding.operation == definition.id for binding in record.transition_bindings)
                or any(case.selector and (case.selector.needs_reader or case.selector.specialized)
                       and case.allowed_effects is not None for case in definition.transitions)):
            _fail(definition.id)
        # A nested operation can inherit a product or calculation target.
        # Its direct value case conveys no managed binding to that target.
        candidates = snapshot.transitions.find(operation=definition.id)
    case = parameters.get('transition_case')
    digest = parameters.get('transition_digest')
    matches = [item for item in candidates if item.transition.fits(set(supplied))
               and (case is None or case == item.case) and (digest is None or digest == item.digest)
               and _fits(item, facts)]
    if len(matches) != 1:
        _fail(definition.id)
    return matches[0]


def check_input(need, port, value, claim=None):
    if isinstance(value, (TemplateInput, ValueRef)) or canonical_input_refs(value, port):
        return  # The same guard runs against the concrete value in GraphEngine.
    check_value(need, port, value, claim)


def check_body(variant, definition, supplied, requested, authored):
    case = variant.transition
    names = {item.port for item in case.produces}
    required = {item.port for item in case.produces if item.required}
    if (set(case.required_calls) - graph_calls(definition.body)
            or set(requested) - names or required - definition.body.outputs.keys()
            or case.closure(requested) - definition.body.outputs.keys()):
        _fail(definition.id)
    for declaration in (*case.needs, *case.produces):
        if declaration in case.needs:
            if declaration.port not in supplied:
                continue
            port = definition.inputs.get(declaration.port)
            if port is not None:
                check_input(declaration, port, supplied[declaration.port])
        else:
            if declaration.port not in definition.body.outputs and not declaration.required:
                continue
            port = definition.outputs.get(declaration.port)
        if port is None or declaration.kind not in {port.type_id, *port.alternatives}:
            # A recipe may narrow an authored union, never widen it.
            original = (authored.inputs if declaration in case.needs else authored.outputs)[declaration.port]
            if port is None or port.type_id not in original.alternatives:
                _fail(definition.id)


def check_cut(definition, claim, steps, active):
    if claim is None:
        return
    case = next(item for item in definition.transitions if item.id == claim.case)
    if case.required_checks:
        for name in active:
            step = steps[name]
            if getattr(step, 'action_id', None) in case.required_checks and (
                    not step.required or step.condition is not None
                    or name not in {*definition.body.required_checks, *definition.acceptance.required_checks}):
                _fail(definition.id)
    actual = {getattr(steps[name], 'action_id', None) for name in active}
    if set(case.required_calls) - actual:
        _fail(definition.id)


def claim_for(variant, target, supplied, closed, requested, *, facts):
    case = variant.transition
    facts = {**facts, 'asset_id': facts['asset_id'] or variant.asset_id,
             'source_profile': variant.source_profile}
    identity = fingerprint((variant.digest, target_id(target), facts, tuple(sorted(supplied)),
                            tuple(sorted(closed)), tuple(requested)))
    return PreparedTransition(variant.case, variant.digest, variant.function, target_id(target),
        variant.binding.method if variant.binding else None,
        tuple(item for item in case.needs if item.port in supplied),
        tuple(item for item in case.produces if item.port in closed),
        tuple(item for item in case.obligations if item.port in closed), tuple(requested),
        asset_aliases=((variant.route.asset_id, *variant.route.aliases)
                       if variant.route and not variant.route.digits else ()),
        binding_digest=identity, **facts)


def _evidence(tasks, scopes, target):
    """Effects are a union. A dispatch guarantee must hold in every retained branch."""
    effects, methods, checks, rules = set(), set(), set(), set()
    mandatory = {name for scope in scopes for name in scope.required_checks}
    for task in tasks:
        if hasattr(task, 'command'):
            command = task.command
            effects.update(command.effects)
            if target_id(command.target) == target:
                methods.add(command.id)
                if task.task_id in mandatory:
                    checks.add(command.id)
                    rules.update(rule.ref for rule in command.semantic_rules)
            continue
        branches = tuple(getattr(task, 'alternatives', {}).values())
        if hasattr(task, 'template'):
            branches = (task.template,)
        if branches:
            paths = [_evidence(plan.tasks, plan.scopes, target) for plan in branches]
            effects.update(*(path[0] for path in paths))
            methods.update(set.intersection(*(path[1] for path in paths)))
            if task.kind == 'dispatch':
                checks.update(set.intersection(*(path[2] for path in paths)))
                rules.update(set.intersection(*(path[3] for path in paths)))
    return effects, methods, checks, rules


def _witness(scope, tasks, scopes, validator):
    """Both ports must come from the validator of this exact dataset."""
    dataset = scope.outputs.get('dataset')
    assessment = scope.outputs.get('assessment')
    if not isinstance(dataset, ValueRef) or not isinstance(assessment, ValueRef):
        return False
    task = next((item for item in tasks if item.task_id == dataset.task_id), None)
    if task is None or dataset != ValueRef(task.task_id, 'dataset'):
        return False
    if task.kind == 'dispatch':
        return (assessment == ValueRef(task.task_id, 'dataset', 'assessment')
                and all(_witness(next(child for child in plan.scopes if child.parent_id is None),
                                  plan.tasks, plan.scopes, validator) for plan in task.alternatives.values()))
    return (task.kind == 'command' and task.command.id == validator
            and task.condition == scope.condition
            and assessment == ValueRef(task.task_id, 'assessment')
            and any(task.task_id in owner.required_checks for owner in scopes))


def check_prepared(variant, scope, tasks, scopes):
    case = variant.transition
    if (case.allowed_effects is None and not case.required_checks and not case.guards
            and not any(port.evidence for port in case.needs)
            and not any(port.checks for port in case.produces)):
        return
    effects, methods, checks, rules = _evidence(tasks, scopes, scope.transition.target)
    method = variant.binding.method if variant.binding else None
    if (case.allowed_effects is not None and effects - set(case.allowed_effects)
            or method and method != scope.action_id and method not in methods
            or set(case.required_checks) - checks or set(case.guards) - rules):
        _fail(scope.action_id)
    direct = {child.action_id for child in scopes if child.parent_id == scope.scope_id
              and child.condition == scope.condition
              and child.scope_id in (*scope.required_tasks, *scope.required_scopes)}
    direct.update(task.template.action_id for task in tasks if task.kind == 'map'
                  and task.task_id in scope.required_tasks and task.condition == scope.condition)
    if set(case.required_calls) - direct:
        _fail(scope.action_id)
    if {'dataset', 'assessment'} <= scope.outputs.keys():
        validators = {'command.observations.validate', 'command.records.validate'}
        for validator in validators.intersection(case.required_checks):
            if not _witness(scope, tasks, scopes, validator):
                _fail(scope.action_id)
    for output in scope.transition.outputs:
        if set(output.checks) - rules:
            _fail(scope.action_id)
    for need in scope.transition.inputs:
        if need.evidence:
            ports = [guard.contract for task in tasks for guard in task.input_guards
                     if guard.owner == scope.scope_id and guard.port == need.port]
            if not ports or any(set(need.evidence) - {req.rule for req in port.qualification_requirements}
                                for port in ports):
                _fail(scope.action_id)


def verify_claim(scope, definition, snapshot, tasks, scopes):
    claim = scope.transition
    if not getattr(definition, 'transitions', ()):
        if claim is not None:
            raise StratboxValueError('plan.catalog_mismatch')
        return
    if claim is None:
        raise StratboxValueError('plan.catalog_mismatch')
    needs = {need.port: need for need in claim.inputs}
    supplied = set(needs)
    nested = [task for task in tasks.values() if task.task_id.startswith(scope.scope_id + '/')]
    children = [child for child in scopes.values() if child.scope_id.startswith(scope.scope_id + '/')]
    for task in nested:
        guards = [guard for guard in task.input_guards if guard.owner == scope.scope_id]
        if (len(guards) != len(supplied) or {guard.port for guard in guards} != supplied
                or any(guard.contract.type_id not in {definition.inputs[guard.port].type_id,
                    *definition.inputs[guard.port].alternatives}
                    for guard in guards if guard.port in definition.inputs)):
            raise StratboxValueError('plan.catalog_mismatch')
        for guard in guards:
            check_input(needs[guard.port], guard.contract, guard.value, claim)
    facts = {name: getattr(claim, name) for name in (
        'asset_id', 'source_profile', 'profile', 'profile_identity', 'format', 'period', 'purpose')}
    try:
        selected = choose(snapshot, definition, scope.target, supplied, facts=facts,
                          parameters={'transition_case': claim.case, 'transition_digest': claim.digest})
        if claim.profile:
            known = snapshot.statistics.record_profiles.get(claim.profile)
            if known and known.identity != claim.profile_identity:
                _fail(definition.id)
        check_prepared(selected, scope, nested, (*children, scope))
    except StratboxValueError as error:
        raise StratboxValueError('plan.catalog_mismatch') from error
    if (claim != claim_for(selected, scope.target, supplied, scope.outputs, claim.requested, facts=facts)
            or selected.transition.closure(scope.outputs) - scope.outputs.keys()
            or set(scope.acceptance.coherent_outputs) - scope.outputs.keys()):
        raise StratboxValueError('plan.catalog_mismatch')
    return selected.transition
