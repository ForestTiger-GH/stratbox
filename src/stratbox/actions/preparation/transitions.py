"""Select the entrance once, then bind and verify the actual accepted projection."""
from stratbox.actions.catalog.closure import graph_calls
from stratbox.actions.catalog.resolution import target_id
from stratbox.actions.plan.models import PreparedTransition
from stratbox.shared.errors import StratboxValueError


def _fail(operation):
    raise StratboxValueError('definition.transition_unavailable', context={'subject': operation})


def choose(snapshot, definition, target, supplied):
    if not getattr(definition, 'transitions', ()):
        return None
    unknown = set(supplied) - definition.inputs.keys() - definition.entrances.keys()
    if unknown:
        raise StratboxValueError('invocation.unknown_input', context={'subject': sorted(unknown)[0]})
    candidates = snapshot.transitions.find(operation=definition.id, target=target)
    if not candidates and target is not None:
        record = snapshot.domains.get(target_id(target))
        if any(binding.operation == definition.id for binding in record.transition_bindings):
            _fail(definition.id)
        # A nested operation can inherit a product or calculation target.
        # Its direct value case conveys no managed binding to that target.
        candidates = snapshot.transitions.find(operation=definition.id)
    matches = [item for item in candidates if item.transition.fits(set(supplied))]
    if len(matches) != 1:
        _fail(definition.id)
    return matches[0]


def check_input(need, port, value, operation):
    if port.collection and isinstance(value, (tuple, list)):
        if not need.cardinality.minimum <= len(value) <= need.cardinality.maximum:
            _fail(operation)
    if need.targets:
        actual = getattr(value, 'source_id', None)
        if actual and actual not in need.targets:
            _fail(operation)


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
                check_input(declaration, port, supplied[declaration.port], definition.id)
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
    if not case.required_calls:
        return
    actual = {getattr(steps[name], 'action_id', None) for name in active}
    if set(case.required_calls) - actual:
        _fail(definition.id)


def claim_for(variant, target, supplied, closed, requested):
    case = variant.transition
    return PreparedTransition(variant.case, variant.digest, variant.function, target_id(target),
        variant.binding.method if variant.binding else None,
        tuple(item for item in case.needs if item.port in supplied),
        tuple(item for item in case.produces if item.port in closed),
        tuple(item for item in case.obligations if item.port in closed), tuple(requested))


def verify_claim(scope, definition, snapshot, tasks):
    claim = scope.transition
    if not getattr(definition, 'transitions', ()):
        if claim is not None:
            raise StratboxValueError('plan.catalog_mismatch')
        return
    if claim is None:
        raise StratboxValueError('plan.catalog_mismatch')
    needs = {need.port: need for need in claim.inputs}
    supplied = set(needs)
    for task in tasks.values():
        if not task.task_id.startswith(scope.scope_id + '/'):
            continue
        guards = [guard for guard in task.input_guards if guard.owner == scope.scope_id]
        if (len(guards) != len(supplied) or {guard.port for guard in guards} != supplied
                or any(guard.contract.type_id not in {definition.inputs[guard.port].type_id,
                    *definition.inputs[guard.port].alternatives}
                    for guard in guards if guard.port in definition.inputs)):
            raise StratboxValueError('plan.catalog_mismatch')
        for guard in guards:
            check_input(needs[guard.port], guard.contract, guard.value, definition.id)
    selected = choose(snapshot, definition, scope.target, supplied)
    if (selected is None or claim != claim_for(selected, scope.target, supplied, scope.outputs, claim.requested)
            or selected.transition.closure(scope.outputs) - scope.outputs.keys()
            or set(scope.acceptance.coherent_outputs) - scope.outputs.keys()):
        raise StratboxValueError('plan.catalog_mismatch')
