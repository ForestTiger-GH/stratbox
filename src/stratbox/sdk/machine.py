"""Bounded data projections and invocation through the ordinary SDK service."""
from __future__ import annotations
from stratbox.shared.errors import StratboxTypeError, StratboxValueError

from collections.abc import Mapping
from dataclasses import asdict, fields, is_dataclass
from datetime import date, datetime
from decimal import Decimal
from enum import Enum
from hashlib import sha256
from math import isfinite
import json

from stratbox.sdk.machine_evidence import (acceptance_page_view, dependency_page_view,
    evidence_summary_view, fulfillment_page_view, journal_page_view, maintenance_report_view, result_view, source_state_page_view)


def project(value, *, max_items=100, max_depth=10, max_text=2048, max_bytes=65536):
    """Project finite public values with independent item, depth, text and wire bounds.

    The byte bound covers the UTF-8 JSON representation with ASCII escapes.
    A capacity marker is explicit; raw bytes and method locators never appear.
    """
    if (type(max_items) is not int or max_items < 1 or type(max_depth) is not int or max_depth < 1
            or type(max_text) is not int or max_text < 1
            or type(max_bytes) is not int or max_bytes < 128):
        raise StratboxValueError('machine.invalid_projection_limit')
    budget, remaining = [max_items], [max_bytes - 64]
    def wire_size(item):
        return len(json.dumps(item, ensure_ascii=True, separators=(',', ':'), allow_nan=False).encode())
    def leaf(item):
        size = wire_size(item)
        if size > remaining[0]:
            remaining[0] = 0
            return {'truncated': 'bytes'}
        remaining[0] -= size
        return item
    def convert(item, depth):
        if depth > max_depth:
            return leaf({'truncated': 'depth', 'type': type(item).__name__})
        if isinstance(item, Enum):
            return convert(item.value, depth)
        if type(item) is str:
            bound = min(max_text, max_bytes)
            if len(item) <= bound:
                return leaf(item)
            return leaf({'text': item[:bound], 'truncated': 'text', 'length': len(item)})
        if type(item) is int and item.bit_length() > min(max_bytes, 4096):
            return leaf({'truncated': 'integer', 'bits': item.bit_length()})
        if item is None or type(item) in (int, bool):
            return leaf(item)
        if isinstance(item, float):
            if not isfinite(item):
                raise StratboxValueError('machine.nonfinite')
            return leaf(item)
        if isinstance(item, Decimal):
            if not item.is_finite():
                raise StratboxValueError('machine.nonfinite')
            return leaf({'decimal': str(item)})
        if isinstance(item, bytes):
            return leaf({'sha256': sha256(item).hexdigest(), 'size': len(item)})
        if isinstance(item, (date, datetime)):
            return leaf(item.isoformat())
        if isinstance(item, type):
            return leaf({'python_type': item.__module__ + ':' + item.__qualname__})
        if type(item).__name__ == 'MethodRef' and type(item).__module__.startswith('stratbox.actions.'):
            return leaf({'kind': 'method_reference'})
        if is_dataclass(item):
            item = {field.name: getattr(item, field.name) for field in fields(item) if not field.name.startswith('_')}
        if isinstance(item, Mapping):
            result = {}
            remaining[0] -= 2
            for key, member in item.items():
                if budget[0] <= 0 or remaining[0] < 32:
                    result['__truncated__'] = 'items' if budget[0] <= 0 else 'bytes'
                    break
                if not isinstance(key, str):
                    raise StratboxTypeError('machine.string_keys_required')
                if len(key) > max_text or wire_size(key) + 2 > remaining[0]:
                    result['__truncated__'] = 'text' if len(key) > max_text else 'bytes'
                    break
                remaining[0] -= wire_size(key) + 2
                budget[0] -= 1
                result[key] = convert(member, depth + 1)
            return result
        if isinstance(item, (tuple, list, set, frozenset)):
            source = sorted(item, key=repr) if isinstance(item, (set, frozenset)) else item
            result = []
            remaining[0] -= 2
            for member in source:
                if budget[0] <= 0 or remaining[0] < 32:
                    result.append({'truncated': 'items' if budget[0] <= 0 else 'bytes'})
                    break
                budget[0] -= 1
                remaining[0] -= 1
                result.append(convert(member, depth + 1))
            return result
        raise StratboxTypeError('machine.unsupported_projection', context={'subject': type(item).__name__})
    result = convert(value, 0)
    if wire_size(result) > max_bytes:
        return {'truncated': 'bytes', 'limit': max_bytes}
    return result


def invoke(box, request):
    if not isinstance(request, Mapping):
        raise StratboxTypeError('machine.invocation_required')
    allowed = {'action_id', 'inputs', 'parameters', 'target', 'outputs', 'constraints', 'anchor', 'timeout'}
    if request.keys() - allowed:
        raise StratboxValueError('machine.unknown_request_fields')
    if not isinstance(request.get('action_id'), str) or not request['action_id']:
        raise StratboxTypeError('machine.invocation_required')
    for name in ('inputs', 'parameters', 'constraints'):
        if name in request and request[name] is not None and not isinstance(request[name], Mapping):
            raise StratboxTypeError('machine.request_field_type')
    action = request['action_id']
    if action in ('metrics.list', 'metrics.search', 'metrics.resolve', 'metrics.explain'):
        if request.keys() - {'action_id', 'parameters'}:
            raise StratboxValueError('machine.unknown_request_fields')
        call = getattr(box.metrics, action.split('.')[1])
        return project(call(**(request.get('parameters') or {})), max_items=10000, max_bytes=1024**2)
    outputs = request.get('outputs')
    if outputs is not None and (not isinstance(outputs, (tuple, list))
            or any(not isinstance(name, str) for name in outputs)):
        raise StratboxTypeError('machine.request_field_type')
    return box.invoke(request['action_id'], inputs=request.get('inputs'), parameters=request.get('parameters'),
        target=request.get('target'), outputs=outputs, constraints=request.get('constraints'),
        anchor=request.get('anchor'), timeout=request.get('timeout'))


def _logical_progress(known, completed, total_status, states, **metadata):
    return {'known': known, 'completed': completed, 'settled': completed,
        'planned': known if total_status == 'exact' else None, 'total_status': total_status,
        'states': states, **metadata}


def _scope_progress_row(row):
    workload = row.counts.workload
    states = {**asdict(workload.outcomes), 'pending': workload.pending, 'active': workload.active}
    return {'scope_id': row.scope_id, 'parent_id': row.parent_id, 'kind': row.kind, 'action_id': row.action_id,
        'required': row.required, 'task_id': row.task_id, 'task_state': row.task_state,
        'children_known': row.children_known, 'open_horizon': row.open_horizon, 'phase': row.phase,
        'confirmed_outcome': row.confirmed_outcome, 'logical': _logical_progress(
            workload.known_commands, workload.settled, workload.total_status, states)}


def _progress_page(revision, items, *, offset=0, next_offset=None, **metadata):
    return {'revision': revision, 'offset': offset, 'next_offset': next_offset,
        'items': items, **metadata}


def _progress_document(*, run_kind, run_id, action_id, revision, phase, state, cancel_requested,
                       logical, hierarchy, obligations, physical, timing, activity, delivery, **metadata):
    return {'schema': 'stratbox.progress/2', 'run_kind': run_kind, 'run_id': run_id, 'action_id': action_id,
        'revision': revision, 'phase': phase, 'execution_outcome': state, 'cancel_requested': cancel_requested,
        'logical': logical, 'outcome': {'phase': phase, 'state': state, 'cancellation_requested': cancel_requested},
        'timing': timing, 'delivery': delivery, 'physical': physical, 'obligations': obligations,
        'hierarchy': hierarchy, 'activity': activity, **metadata}


def progress_view(handle, *, parent_id=None, offset=0, limit=50, max_bytes=65536, logical_snapshot=None):
    """Read bounded execution pages, with explicit revisions for separately captured sources."""
    logical = handle.progress(group_by=None) if logical_snapshot is None else logical_snapshot
    if logical.run_id != handle.run_id:
        raise ValueError('Progress belongs to a different run.')
    hierarchy = handle.scope_progress(parent_id, offset=offset, limit=limit)
    obligations = handle.obligation_progress(offset=offset, limit=limit)
    accounting = handle.work_accounting(group_by=None)
    report = handle.activity(offset=offset, limit=limit)
    activity = report.as_dict()
    activity_rows = activity.pop('rows')
    activity = _progress_page(report.activity_revision, activity_rows, offset=offset,
        next_offset=report.next_offset, state_revision=report.state_revision,
        execution_domain_id=handle.execution_domain_id, rows=activity_rows)
    workload = logical.total.workload
    states = {**asdict(workload.outcomes), 'pending': workload.pending, 'active': workload.active}
    fulfillment_rows = [asdict(row) for row in obligations.rows]
    recorded = [row for row in fulfillment_rows if row['status'] == 'recorded']
    delivery = handle.delivery_progress()
    revisions = (accounting.state_revision, hierarchy.state_revision, obligations.state_revision,
                 report.state_revision, delivery['revision'])
    estimate = handle.estimate()
    return project(_progress_document(
        run_kind='action', run_id=logical.run_id, action_id=handle.action_id, revision=logical.revision,
        phase=logical.phase, state=logical.run_outcome, cancel_requested=logical.cancel_requested,
        logical=_logical_progress(workload.known_commands, workload.settled, workload.total_status, states,
            revision=logical.revision, phase=logical.phase, run_outcome=logical.run_outcome,
            remaining_known_commands=logical.total.remaining_known_commands,
            finalization_status=logical.finalization_status, settled_fraction=logical.total.settled_fraction),
        hierarchy=_progress_page(hierarchy.state_revision, [_scope_progress_row(row) for row in hierarchy.rows],
            offset=offset, next_offset=hierarchy.next_offset, parent_id=parent_id),
        obligations=_progress_page(obligations.state_revision, fulfillment_rows, offset=offset,
            next_offset=obligations.next_offset),
        physical={'scope': 'run_producer', 'revision': accounting.revision,
            'state_revision': accounting.state_revision, **accounting.total.counts.as_dict()},
        timing={'elapsed_ns': accounting.elapsed_ns, 'estimate': estimate,
            'state_revision': accounting.state_revision},
        activity=activity, delivery=delivery,
        fulfillment={'availability': 'recorded' if recorded else 'not_recorded' if handle.done() else 'pending',
            'version': obligations.state_revision, 'next_offset': obligations.next_offset, 'records': recorded},
        same_state_revision=all(item == logical.revision for item in revisions),
    ), max_items=10000, max_bytes=max_bytes)



def _entries(values, *, offset=0, limit=100, transform=None):
    values = tuple(values)
    stop = min(offset + limit, len(values))
    selected = values[offset:stop]
    return {'entries': [transform(value) for value in selected] if transform else list(selected), 'offset': offset, 'total': len(values),
            'truncated': stop < len(values), 'next_offset': stop if stop < len(values) else None}


def _port_view(port):
    return {'type_id': port.type_id, 'role': port.role, 'required': port.required,
            'value_types': _type_names(port.value_type),
            'source': project(port.source, max_items=1000) if port.source is not None else None,
            'predicates': project(port.predicates, max_items=1000),
            'outcomes': sorted(port.outcomes), 'qualifications': sorted(port.qualifications),
            'alternatives': sorted(port.alternatives),
            'expected_coverage': sorted(port.expected_coverage),
            'expected_coordinates': project(port.expected_coordinates, max_items=1000),
            'collection': port.collection, 'element_types': _type_names(port.element_types)}


def _type_names(value_type):
    types = value_type if isinstance(value_type, tuple) else (value_type,)
    kinds = {str: 'string', int: 'integer', float: 'number', bool: 'boolean', object: 'any',
             tuple: 'sequence', list: 'sequence', dict: 'mapping', type(None): 'null'}
    return [kinds.get(value, value.__name__) for value in types]


def _parameter_view(contract):
    from stratbox.actions.model.parameters import ABSENT
    result = {'types': _type_names(contract.value_type),
        'required': contract.required, 'nullable': contract.nullable,
        'sensitivity': contract.sensitivity, 'role': contract.role, 'description': contract.description,
        'minimum': contract.minimum, 'maximum': contract.maximum,
        'has_choices': bool(contract.choices), 'has_default': contract.default is not ABSENT}
    if contract.sensitivity == 'public':
        result['choices'] = project(contract.choices, max_items=200)
    if contract.default is not ABSENT and contract.sensitivity == 'public':
        result['default'] = project(contract.default, max_items=200)
    return result


def _page_arguments(offset, limit):
    if type(offset) is not int or offset < 0 or type(limit) is not int or not 1 <= limit <= 200:
        raise StratboxValueError('sdk.page_invalid')


def _contract_view(contract, *, offset=0, limit=25):
    return {'identity': contract.fingerprint,
        **{name: _entries((ref.code for ref in getattr(contract, name)), offset=offset, limit=limit)
           for name in ('direct_errors', 'transitive_errors', 'system_errors')},
        'dynamic_actions': _entries(contract.dynamic_actions, offset=offset, limit=limit)}


def _access_requirement_view(requirement):
    view = {'role': requirement.role, 'operation': requirement.operation, 'required': requirement.required}
    if requirement.input_name is not None:
        view['input_name'] = requirement.input_name
    if requirement.related_inputs:
        view['related_inputs'] = list(requirement.related_inputs)
    if requirement.when is not None:
        parameter, value, default = requirement.when
        view['when'] = {'parameter': parameter, 'equals': value, 'default': default}
    return view


def _fulfillment_rule_view(rule):
    expectation = ({'input': rule.expectation} if isinstance(rule.expectation, str)
                   else {'identity': rule.expectation.identity})
    return {'id': rule.id, 'phase': rule.phase, 'expectation': expectation,
        'witness_port': rule.witness_port, 'policy': rule.policy,
        'controlled_ports': rule.controlled_ports, 'allow_empty': rule.allow_empty}


def _evidence_requirement_view(requirement):
    return {'operation': requirement.operation, 'inputs': requirement.inputs}


def _bounded_view(value, max_bytes):
    return project(value, max_items=20000, max_depth=24, max_text=2048, max_bytes=max_bytes)


def _variant_view(entry):
    case, binding = entry.transition, entry.binding
    return {'case': case.id, 'identity': entry.digest, 'availability': entry.status,
        'target': entry.target, 'method': binding.method if binding else None,
        'asset_id': entry.asset_id, 'source_profile': entry.source_profile,
        'profiles': entry.record_profiles or case.profiles, 'required_calls': case.required_calls,
        'required_checks': case.required_checks, 'allowed_effects': case.allowed_effects,
        'inputs': case.needs, 'outputs': case.produces,
        'together': case.together, 'obligations': case.obligations,
        'checks': tuple(ref.rule_id for ref in case.guards), 'body_case': case.body_case,
        'formats': binding.formats if binding else case.formats,
        'requires_parent': binding.require_parent if binding else None,
        'reader': binding.reader if binding else None, 'writer': binding.writer if binding else None,
        'date_from': binding.date_from if binding else None, 'date_until': binding.date_until if binding else None,
        'potential_effects': sorted(entry.effects), 'potential_providers': sorted(entry.providers),
        'remaining': ('inventory', 'policy', 'preparation', 'accepted_evidence')}


def _prepared_transition(claim, detail):
    if claim is None:
        return None
    return {'case': claim.case, 'identity': claim.digest, 'function': claim.function.value,
        'target': claim.target, 'method': claim.method, 'requested': detail(claim.requested),
        'asset_id': claim.asset_id, 'source_profile': claim.source_profile,
        'profile': claim.profile, 'profile_identity': claim.profile_identity,
        'binding_digest': claim.binding_digest, 'format': claim.format,
        'period': claim.period, 'purpose': claim.purpose,
        'inputs': detail(claim.inputs), 'outputs': detail(claim.outputs),
        'obligations': detail(claim.obligations)}


def action_view(definition, *, snapshot, target=None, offset=0, limit=100, max_bytes=262144,
                variants=None):
    """A deliberate public schema; no handler locator or arbitrary object walk."""
    _page_arguments(offset, limit)
    parameters = snapshot.parameters_for(definition.id, target)
    def members(values):
        return tuple(sorted(values.items()))[offset:offset + limit]
    def page(values):
        return _entries(values, offset=offset, limit=limit)
    result = {'id': definition.id, 'kind': definition.kind, 'summary': definition.summary,
        'description': definition.description, 'identity': definition.fingerprint,
        'catalog_identity': snapshot.identity, 'contract_scope': 'static_potential',
        'inputs': {name: _port_view(port) for name, port in members(definition.inputs)},
        'outputs': {name: _port_view(port) for name, port in members(definition.outputs)},
        'parameters': {name: _parameter_view(contract) for name, contract in members(parameters)},
        'acceptance': project(definition.acceptance, max_items=1000),
        'fulfillment': _entries(definition.fulfillment, offset=offset, limit=limit, transform=_fulfillment_rule_view),
        'entrances': project(definition.entrances, max_items=1000),
        'action_stage': definition.action_stage, 'data_stages': dict(members(definition.data_stages)),
        'source_binding': project(definition.source_binding, max_items=1000),
        'logical_output': project(definition.logical_output, max_items=1000),
        'recipe': {'declared': definition.recipe is not None, 'bounds': dict(definition.recipe_bounds)},
        'deferred_constraints': _entries(snapshot.deferred_constraints.get(definition.id, ()),
            offset=offset, limit=limit, transform=lambda item: {'location': item[0], 'reason': item[1]}),
        'possible_calls': page(sorted(definition.possible_calls)),
        'direct_errors': page(sorted(getattr(ref, 'code', ref) for ref in definition.direct_errors))}
    if definition.kind == 'command':
        result.update(resources=dict(definition.resources), effects=page(sorted(definition.effects)),
            settlement_only=definition.settlement_only,
            required_providers=page(sorted(definition.required_providers)),
            optional_providers=page(sorted(definition.optional_providers)),
            access_requirements=_entries(definition.access_requirements, offset=offset, limit=limit,
                transform=_access_requirement_view),
            evidence_requirements=_entries(definition.evidence_requirements, offset=offset, limit=limit,
                transform=_evidence_requirement_view),
            domain_binding_required=definition.specification_required,
            reuse=project(definition.reuse, max_items=1000))
    derived = snapshot.contract_for(definition.id)
    result['contract'] = {
        'identity': derived.diagnostic_contract.fingerprint,
        'direct_calls': page(derived.direct_calls),
        'possible_calls': page(derived.possible_calls),
        'effects': page(sorted(derived.effects)),
        'required_providers': page(sorted(derived.required_providers)),
        'optional_providers': page(sorted(derived.optional_providers)),
        'per_task_resources': dict(derived.per_task_resources),
        'total_resource_claim': None,
        'total_resource_status': 'requires_selected_cardinality_and_concurrency',
        'dynamic_bounds': dict(derived.dynamic_bounds),
        'transitive_errors': page(ref.code for ref in derived.diagnostic_contract.transitive_errors),
        'system_errors': page(ref.code for ref in derived.diagnostic_contract.system_errors),
    }
    counts = {'inputs': len(definition.inputs), 'outputs': len(definition.outputs),
        'parameters': len(parameters), 'direct_errors': len(definition.direct_errors),
        'possible_calls': len(definition.possible_calls), 'direct_calls': len(derived.direct_calls),
        'derived_possible_calls': len(derived.possible_calls),
        'transitive_errors': len(derived.diagnostic_contract.transitive_errors),
        'system_errors': len(derived.diagnostic_contract.system_errors),
        'data_stages': len(definition.data_stages),
        'deferred_constraints': len(snapshot.deferred_constraints.get(definition.id, ())),
        'effects': len(derived.effects), 'required_providers': len(derived.required_providers),
        'optional_providers': len(derived.optional_providers)}
    if definition.kind == 'operation':
        if variants is None:
            variants = snapshot.transitions.find(operation=definition.id, target=target)
        counts['transitions'] = len(variants)
        result['function'] = definition.function.value if definition.function else None
        result['transitions'] = _entries(variants, offset=offset, limit=limit, transform=_variant_view)
        result['transition_index'] = snapshot.transitions.digest
    if definition.kind == 'command':
        counts['access_requirements'] = len(definition.access_requirements)
        counts['evidence_requirements'] = len(definition.evidence_requirements)
    if target is not None:
        from stratbox.actions.catalog.resolution import target_record, resolve_specialization
        from stratbox.actions.preparation.binding import bind_ports
        record = target_record(snapshot.domains, target)
        identifiers = tuple(identifier for identifier in (definition.id, *derived.possible_calls)
            if snapshot.actions.get(identifier).kind == 'command')
        # A command has one selected binding. Its nested detail pages must stay
        # addressable when the parameter/error offset exceeds that single entry.
        target_offset = 0 if definition.kind == 'command' else offset
        selected = []
        for identifier in identifiers[target_offset:target_offset + limit]:
            child = snapshot.actions.get(identifier)
            specification, owner = resolve_specialization(child, record)
            required = child.specification_required
            entry = {'action_id': identifier, 'binding_owner': getattr(owner, 'id', None),
                'status': 'selected' if specification is not None else 'missing' if required else 'generic',
                'compatible': specification is not None or not required}
            if specification is not None:
                inputs, outputs, source_requirements = bind_ports(child, record, {}, specification=specification)
                entry.update(applicability=project(specification.applicability, max_items=1000),
                    parameters={name: _parameter_view(contract) for name, contract in members(specification.parameters)},
                    direct_errors=page(sorted(getattr(ref, 'code', ref) for ref in specification.direct_errors)),
                    source_requirements=project(source_requirements, max_items=1000),
                    inputs={name: _port_view(port) for name, port in members(inputs)},
                    outputs={name: _port_view(port) for name, port in members(outputs)})
            selected.append(entry)
        result['selected_target'] = {'target_id': record.id,
            'compatibility': 'potential_branches_require_preparation' if definition.kind != 'command'
                else 'compatible' if selected[0]['compatible'] else 'missing_specialization',
            'specializations': {**_entries(identifiers, offset=target_offset, limit=limit), 'entries': selected},
            'contract_scope': 'selected_target_potential', 'method_resolution': 'deferred'}
        counts['specializations'] = len(identifiers)
        counts['selected_errors'] = max((len(resolve_specialization(snapshot.actions.get(identifier), record)[0].direct_errors)
            for identifier in identifiers if resolve_specialization(snapshot.actions.get(identifier), record)[0] is not None), default=0)
    total = max(counts.values(), default=0)
    result['detail_page'] = {'offset': offset, 'limit': limit, 'counts': counts,
        'next_offset': offset + limit if offset + limit < total else None,
        'truncated': offset + limit < total}
    view = _bounded_view(result, max_bytes)
    if view.get('truncated') == 'bytes' or view.get('__truncated__') in {'items', 'bytes'}:
        summary = {'detail_id': definition.fingerprint, 'id': definition.id,
            'catalog_identity': snapshot.identity, 'kind': definition.kind,
            'function': result.get('function'), 'detail_page': result['detail_page'],
            'truncated': 'bytes'}
        for key in ('detail_page', 'function', 'kind', 'catalog_identity', 'id'):
            if len(json.dumps(summary, separators=(',', ':'), ensure_ascii=True).encode()) <= max_bytes:
                break
            summary.pop(key)
        return summary
    return view


def select_template(plan, identity):
    """Resolve an immutable nested template by content identity within one root."""
    pending, seen = [plan], set()
    while pending:
        current = pending.pop()
        if id(current) in seen:
            continue
        seen.add(id(current))
        if current.fingerprint == identity:
            return current
        for task in current.tasks:
            template = getattr(task, 'template', None)
            if template is not None:
                pending.append(template)
            pending.extend(getattr(task, 'alternatives', {}).values())
    # A lookup miss remains explicit; the supplied string need not be public.
    raise StratboxValueError('sdk.template_unknown')


def _plan_effects(plan):
    selected, possible, seen, pending = set(), set(), set(), [(plan, False)]
    while pending:
        current, deferred = pending.pop()
        key = (id(current), deferred)
        if key in seen:
            continue
        seen.add(key)
        for task in current.tasks:
            command = getattr(task, 'command', None)
            if command is not None:
                (possible if deferred or bool(task.condition) else selected).update(command.effects)
            if getattr(task, 'template', None) is not None:
                pending.append((task.template, True))
            pending.extend((branch, True) for branch in getattr(task, 'alternatives', {}).values())
    return selected, possible


def plan_view(plan, *, offset=0, limit=100, detail_offset=0, detail_limit=25,
              max_bytes=262144, trust=None, root_plan_identity=None):
    from stratbox.actions.plan.models import PreparedPlan
    if not isinstance(plan, PreparedPlan):
        raise StratboxTypeError('plan.prepared_plan_required')
    _page_arguments(offset, limit)
    _page_arguments(detail_offset, detail_limit)
    def detail(values, transform=None):
        return _entries(values, offset=detail_offset, limit=detail_limit, transform=transform)
    def members(values):
        return tuple(sorted(values.items()))[detail_offset:detail_offset + detail_limit]
    tasks = []
    for task in plan.tasks[offset:offset + limit]:
        command = getattr(task, 'command', None)
        entry = {'task_id': task.task_id, 'scope_id': task.scope_id, 'kind': task.kind,
            'required': task.required, 'dependencies': detail(task.deps),
            'conditional': bool(task.condition),
            'output_guards': detail(task.guards, lambda guard: {'scope_id': guard.scope_id, 'port': guard.port}),
            'input_guards': detail(task.input_guards, lambda guard: _port_view(guard.contract))}
        if command is not None:
            entry.update(action_id=command.id,
                target=getattr(command.target, 'id', command.target) if command.target is not None else None,
                inputs={name: _port_view(port) for name, port in members(command.inputs)},
                outputs={name: _port_view(port) for name, port in members(command.outputs)},
                input_count=len(command.inputs), output_count=len(command.outputs),
                parameters={name: _parameter_view(contract) for name, contract in members(command.parameter_contracts)},
                parameter_count=len(command.parameter_contracts),
                effects=detail(sorted(command.effects)),
                settlement_only=command.settlement_only,
                required_providers=detail(sorted(command.required_providers)),
                optional_providers=detail(sorted(command.optional_providers)), resources=dict(command.resources),
                access_requirements=detail(command.access_requirements, _access_requirement_view),
                evidence_requirements=detail(command.evidence_requirements, _evidence_requirement_view),
                diagnostic_contract=_contract_view(command.diagnostic_contract,
                    offset=detail_offset, limit=detail_limit),
                source_requirements=detail(command.source_requirements, lambda value: project(value, max_items=1000)),
                applicability=project(command.applicability, max_items=1000),
                action_stage=command.action_stage, data_stages=dict(members(command.data_stages)),
                logical_output=project(command.logical_output, max_items=1000), qualified_method=command.qualified_method,
                binding='selected', execution='not_observed')
        if getattr(task, 'template', None) is not None:
            entry.update(template_identity=task.template.fingerprint,
                         template_action_id=task.template.action_id, selection='deferred',
                         dynamic_bounds={name: getattr(task, name) for name in
                            ('window', 'max_items', 'max_passes', 'completion') if hasattr(task, name)})
        if getattr(task, 'alternatives', None) is not None:
            entry.update(alternatives=detail(sorted(task.alternatives.items()), lambda item: {'name': item[0],
                'action_id': item[1].action_id, 'identity': item[1].fingerprint}),
                selection='deferred')
        tasks.append(entry)
    scopes = [{'scope_id': scope.scope_id, 'action_id': scope.action_id, 'kind': scope.kind,
        'parent_id': scope.parent_id, 'outputs': detail(scope.outputs), 'required': scope.required,
        'target': scope.target if isinstance(scope.target, str) else getattr(scope.target, 'id', None),
        'action_stage': scope.action_stage, 'data_stages': dict(members(scope.data_stages)),
        'transition': _prepared_transition(scope.transition, detail),
        'output_contracts': {name: _port_view(port) for name, port in members(scope.output_contracts)},
        'checks': detail(scope.required_checks), 'effects': detail(scope.required_effects),
        'required_tasks': detail(scope.required_tasks), 'required_scopes': detail(scope.required_scopes),
        'acceptance': project(scope.acceptance, max_items=1000),
        'fulfillment': detail(scope.fulfillment, lambda item: _fulfillment_rule_view(item.rule)),
        'diagnostic_contract': _contract_view(scope.diagnostic_contract,
            offset=detail_offset, limit=detail_limit)}
        for scope in plan.scopes[offset:offset + limit]]
    selected_effects, possible_effects = _plan_effects(plan)
    result = {'action_id': plan.action_id, 'intent_id': plan.intent_id,
        'plan_identity': plan.fingerprint, 'catalog_identity': plan.catalog_identity,
        'root_plan_identity': root_plan_identity or plan.fingerprint,
        'build_identity': plan.build_identity, 'schema_epoch': plan.schema_epoch,
        'trust': trust or {'integrity': 'unverified', 'catalog': 'unverified',
                          'admission': 'pending', 'execution': 'not_observed'},
        'contract_scope': 'prepared',
        'effects': {'selected': detail(sorted(selected_effects)),
            'possible': detail(sorted(possible_effects)), 'actual': 'not_observed'},
        'target': plan.target if isinstance(plan.target, str) else getattr(plan.target, 'id', None),
        'outputs': detail(plan.outputs), 'constraints': project(plan.effect_constraints),
        'input_persistence': plan.input_persistence,
        'selection_anchor': plan.selection_anchor, 'deferred_selection': plan.deferred_selection,
        'detail_page': {'offset': detail_offset, 'limit': detail_limit},
        'tasks': {**_entries(plan.tasks, offset=offset, limit=limit), 'entries': tasks},
        'scopes': {**_entries(plan.scopes, offset=offset, limit=limit), 'entries': scopes}}
    return _bounded_view(result, max_bytes)


def diagnostic_view(value, *, catalog, outcome=None, omitted_count=0, max_bytes=32768):
    """Join one retained occurrence to its selected catalog metadata."""
    from stratbox.shared.errors.projection import diagnostic_view as occurrence_view
    definition = catalog.resolve(value.code)
    result = occurrence_view(value)
    result.update(category=definition.category.value, title=definition.title,
        description=definition.description, outcome=outcome,
        omitted_count=omitted_count, truncated=bool(omitted_count))
    return _bounded_view(result, max_bytes)
