"""Pure normalization of goals, explicit input identities and discovery anchors."""
from __future__ import annotations
from stratbox.shared.errors import StratboxTypeError, StratboxValueError

from collections.abc import Mapping
from dataclasses import dataclass, fields, replace
from datetime import datetime, timezone
from types import MappingProxyType

from stratbox.actions.preparation.requests import InvocationRequest
from stratbox.actions.model.immutable import fingerprint, freeze, WeaklyReferencable
from stratbox.shared.data.codecs.identity import fingerprint as input_identity


def _record(record, **changes):
    # InvocationRequest already owns its frozen input snapshot. Normalization
    # changes metadata without copying scientific payloads a second time.
    result = object.__new__(type(record))
    for field in fields(record):
        object.__setattr__(result, field.name, changes.get(field.name, getattr(record, field.name)))
    return result


def _selection_is_relative(value):
    """Read a selected query contract, never search arbitrary user strings."""
    from stratbox.shared.data.selection import IssueQuery
    if isinstance(value, IssueQuery):
        return value.mode in {'latest', 'rolling'}
    if isinstance(value, str):
        return value.casefold() in {'latest', 'current', 'now'}
    if isinstance(value, Mapping):
        return value.get('mode') in {'latest', 'rolling', 'current', 'now'}
    return False


def _relative_selection(parameters, inputs, contracts):
    from stratbox.shared.data.selection import IssueQuery
    selected = (value for name, value in parameters.items()
        if isinstance(value, IssueQuery) or name in {'query', 'selection'}
        or contracts[name].role in {'selection', 'temporal_selection'})
    return any(_selection_is_relative(value) for value in selected) or any(
        _selection_is_relative(inputs.get(name)) for name in ('query', 'selection'))


def _anchored_query(query, anchor):
    from stratbox.shared.data.selection import IssueQuery, issue_query
    if not (isinstance(query, IssueQuery) or isinstance(query, Mapping) and query.get('mode') == 'latest'):
        return query
    query = issue_query(query)
    # A publisher's "dated" issue may be a month or a year. Its opaque ID and
    # issue ordering do not establish a calendar-day cutoff by themselves.
    date_axes = {'publication_date', 'reporting_date', 'measurement_date'}
    if query.mode != 'latest' or query.date_axis not in date_axes:
        return query
    try:
        instant = datetime.fromisoformat(anchor)
    except ValueError as error:
        raise StratboxValueError('intent.anchor_invalid') from error
    bound = instant.date()
    return replace(query, date_to=min(query.date_to, bound) if query.date_to is not None else bound)


@dataclass(frozen=True, slots=True)
class ActionIntent(WeaklyReferencable):
    """A content-addressed goal, distinct from a request token and a run ID."""
    intent_id: str
    action_id: str
    request: InvocationRequest
    input_identities: Mapping[str, str]
    catalog_identity: str
    anchor: str | None = None
    input_persistence: str = 'ephemeral'
    deferred_selection: bool = False

    def __post_init__(self):
        if not isinstance(self.request, InvocationRequest) or self.request.action_id != self.action_id:
            raise StratboxValueError('intent.request_mismatch')
        object.__setattr__(self, 'input_identities', MappingProxyType(dict(self.input_identities)))
        if self.input_persistence not in {'ephemeral', 'portable_candidate'}:
            raise StratboxValueError('intent.persistence_invalid')

    @property
    def constraints(self):
        return self.request.constraints


def _semantic_identity(request, input_identities, catalog_identity):
    return fingerprint({'schema': 'stratbox.intent/1', 'action_id': request.action_id,
        'target': request.target, 'inputs': input_identities, 'parameters': request.parameters,
        'outputs': request.outputs, 'constraints': request.constraints,
        'anchor': request.anchor, 'catalog': catalog_identity})


def normalize_intent(request, *, snapshot):
    """Resolve authored defaults and record a bounded discovery criterion.

    Catalog lookup and content identity are local operations. Relative selection
    receives one UTC anchor; preparing the resulting intent preserves it.
    Scientific discovery itself remains an ordinary action in the prepared plan.
    """
    if not isinstance(request, InvocationRequest):
        raise StratboxTypeError('invocation.request_required')
    definition = snapshot.actions.get(request.action_id)
    from stratbox.actions.model.parameters import normalize_parameters
    contracts = snapshot.parameters_for(request.action_id, request.target)
    parameters = normalize_parameters(contracts, request.parameters)
    target = request.target
    target_id = target if isinstance(target, str) else getattr(target, 'id', None)
    if target_id is not None:
        from stratbox.actions.preparation.resolution import target_record
        from stratbox.actions.model.targets import SeriesTarget, FeedTarget, CalculationTarget, ProductTarget
        record = target_record(snapshot.domains, target)
        target_type = {'SeriesSpec': SeriesTarget, 'PublicationSpec': FeedTarget,
                       'CalculationSpec': CalculationTarget, 'ProductSpec': ProductTarget}[type(record).__name__]
        target = target_type(target_id)
    if request.outputs is not None:
        unknown = set(request.outputs) - definition.outputs.keys()
        if unknown:
            raise StratboxValueError('prepare.unknown_outputs', context={"subject": ','.join(sorted(unknown))})
    anchor = request.anchor
    relative = _relative_selection(parameters, request.inputs, contracts)
    if anchor is None and relative:
        anchor = datetime.now(timezone.utc).isoformat(timespec='microseconds')
    inputs = request.inputs
    if relative and anchor is not None:
        if 'query' in inputs:
            inputs = MappingProxyType({**inputs, 'query': _anchored_query(inputs['query'], anchor)})
        if 'query' in parameters:
            parameters = {**parameters, 'query': _anchored_query(parameters['query'], anchor)}
    normalized = _record(request, inputs=inputs, parameters=freeze(parameters), target=target, anchor=anchor)
    input_ids = {name: input_identity(value) for name, value in inputs.items()}
    identity = _semantic_identity(normalized, input_ids, snapshot.identity)
    # Portability requires a separate codec admission. No persistent resumability
    # is promised merely because an in-process input has a competent identity.
    return ActionIntent(identity, request.action_id, normalized, input_ids,
                        snapshot.identity, anchor, 'ephemeral', relative)


def request_from_intent(intent, *, snapshot):
    if not isinstance(intent, ActionIntent):
        raise StratboxTypeError('invocation.intent_required')
    if intent.catalog_identity != snapshot.identity:
        raise StratboxValueError('intent.catalog_mismatch')
    input_ids = {name: input_identity(value) for name, value in intent.request.inputs.items()}
    relative = _relative_selection(intent.request.parameters, intent.request.inputs,
        snapshot.parameters_for(intent.action_id, intent.request.target))
    if (intent.anchor != intent.request.anchor or intent.deferred_selection != relative
            or input_ids != dict(intent.input_identities) or
            _semantic_identity(intent.request, input_ids, snapshot.identity) != intent.intent_id):
        raise StratboxValueError('intent.identity_mismatch')
    return intent.request
