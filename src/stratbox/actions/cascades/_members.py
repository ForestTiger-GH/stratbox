"""Validate nested requests before creating child calls."""
from collections.abc import Mapping
from dataclasses import dataclass

from stratbox.actions.commands._contracts import READABLE
from stratbox.actions.model.invocation import ExecutionConstraints
from stratbox.actions.model.references import CanonicalValueRef
from stratbox.actions.preparation.requests import InvocationRequest
from stratbox.shared.data.state_evidence import AcceptedUseRef
from stratbox.shared.errors import StratboxError, StratboxValueError
from stratbox.shared.errors.context import safe_reference


_FIELDS = frozenset({
    'action_id', 'inputs', 'parameters', 'target', 'required', 'outputs', 'constraints', 'anchor',
})


@dataclass(frozen=True, slots=True)
class SourceMember:
    action_id: str
    target: object
    inputs: Mapping
    parameters: Mapping
    required: bool
    output_port: str


def unsupported_policy(request):
    """Call has no independent time anchor or admission policy."""
    if request.anchor is not None:
        return 'anchor'
    if request.constraints != ExecutionConstraints():
        return 'constraints'
    return None


def _reject(index, field, code='cascade.member_invalid'):
    raise StratboxValueError(code, context={'index': index, 'field': field}) from None


def _request(item, index):
    if isinstance(item, InvocationRequest):
        return item, True
    if not isinstance(item, Mapping):
        _reject(index, 'members')
    for key in item:
        if key not in _FIELDS:
            _reject(index, safe_reference(key) or 'fields')
    required = item.get('required', True)
    if type(required) is not bool:
        _reject(index, 'required')
    for name in ('inputs', 'parameters'):
        value = item.get(name, {})
        if not isinstance(value, Mapping) or any(not isinstance(k, str) or not k for k in value):
            _reject(index, name)
    try:
        request = InvocationRequest(
            item.get('action_id', 'scenario.series.refresh'),
            inputs=item.get('inputs', {}), parameters=item.get('parameters', {}),
            target=item.get('target'), outputs=item.get('outputs'),
            constraints=item.get('constraints', ExecutionConstraints()), anchor=item.get('anchor'),
        )
    except StratboxError as error:
        if error.code == 'invocation.outputs_invalid':
            _reject(index, 'outputs', 'cascade.member_output_invalid')
        if error.code.startswith('intent.') or error.code == 'invocation.constraints_invalid':
            _reject(index, 'anchor' if error.code == 'intent.anchor_invalid' else 'constraints',
                    'cascade.member_policy_unsupported')
        if error.code == 'invocation.target_invalid':
            _reject(index, 'target')
        if error.code == 'invocation.action_required':
            _reject(index, 'action_id')
        raise
    return request, required


def normalize_member(item, catalog, *, default_port, index=0):
    """A source cascade collects exactly one declared output per member."""
    request, required = _request(item, index)
    unsupported = unsupported_policy(request)
    if unsupported is not None:
        _reject(index, unsupported, 'cascade.member_policy_unsupported')
    if request.action_id not in catalog.definitions:
        _reject(index, 'action_id')
    action = catalog.get(request.action_id)
    if action.kind != 'scenario':
        _reject(index, 'action_id', 'cascade.scenario_required')
    parameters = dict(request.parameters)
    port = parameters.pop('result_port', default_port)
    if not isinstance(port, str) or port not in action.outputs:
        _reject(index, 'result_port', 'cascade.member_output_invalid')
    if request.outputs is not None and request.outputs != (port,):
        _reject(index, 'outputs', 'cascade.member_output_invalid')
    return SourceMember(request.action_id, request.target, request.inputs, parameters, required, port)


def source_requests(members, catalog, *, default_port):
    """Material collections keep the declared map. A mix is always ambiguous."""
    def is_request(item):
        return isinstance(item, (InvocationRequest, Mapping))

    requests = is_request(members[0])
    for index, item in enumerate(members):
        if is_request(item) != requests:
            _reject(index, 'members', 'cascade.mixed_members')
    if not requests:
        for index, item in enumerate(members):
            if not isinstance(item, READABLE.value_type) and not isinstance(item, (CanonicalValueRef, AcceptedUseRef)):
                _reject(index, 'members')
        return None
    return tuple(normalize_member(item, catalog, default_port=default_port, index=index)
                 for index, item in enumerate(members))
