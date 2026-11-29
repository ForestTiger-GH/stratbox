"""Bounded data projections and invocation through the ordinary SDK service."""
from __future__ import annotations
from stratbox.shared.errors import StratboxTypeError, StratboxValueError

from collections.abc import Mapping
from dataclasses import fields, is_dataclass
from datetime import date, datetime
from decimal import Decimal
from enum import Enum
from hashlib import sha256
from math import isfinite


def project(value, *, max_items=100, max_depth=10, max_text=2048):
    if (type(max_items) is not int or max_items < 1 or type(max_depth) is not int or max_depth < 1
            or type(max_text) is not int or max_text < 1):
        raise StratboxValueError('machine.invalid_projection_limit')
    budget = [max_items]
    def convert(item, depth):
        if depth > max_depth:
            return {'truncated': 'depth', 'type': type(item).__name__}
        if isinstance(item, Enum):
            return convert(item.value, depth)
        if type(item) is str:
            if len(item) <= max_text:
                return item
            return {'text': item[:max_text], 'truncated': 'text', 'length': len(item)}
        if item is None or type(item) in (int, bool):
            return item
        if isinstance(item, float):
            if not isfinite(item):
                raise StratboxValueError('machine.nonfinite')
            return item
        if isinstance(item, Decimal):
            if not item.is_finite():
                raise StratboxValueError('machine.nonfinite')
            return {'decimal': str(item)}
        if isinstance(item, bytes):
            return {'sha256': sha256(item).hexdigest(), 'size': len(item)}
        if isinstance(item, (date, datetime)):
            return item.isoformat()
        if isinstance(item, type):
            return {'python_type': item.__module__ + ':' + item.__qualname__}
        if type(item).__name__ == 'MethodRef' and type(item).__module__.startswith('stratbox.actions.'):
            return {'kind': 'method_reference'}
        if is_dataclass(item):
            item = {field.name: getattr(item, field.name) for field in fields(item) if not field.name.startswith('_')}
        if isinstance(item, Mapping):
            result = {}
            for key, member in item.items():
                if budget[0] <= 0:
                    result['__truncated__'] = True
                    break
                if not isinstance(key, str):
                    raise StratboxTypeError('machine.string_keys_required')
                budget[0] -= 1
                result[key] = convert(member, depth + 1)
            return result
        if isinstance(item, (tuple, list, set, frozenset)):
            source = sorted(item, key=repr) if isinstance(item, (set, frozenset)) else item
            result = []
            for member in source:
                if budget[0] <= 0:
                    result.append({'truncated': 'items'})
                    break
                budget[0] -= 1
                result.append(convert(member, depth + 1))
            return result
        raise StratboxTypeError('machine.unsupported_projection', context={"subject": type(item).__name__})
    return convert(value, 0)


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
    outputs = request.get('outputs')
    if outputs is not None and (not isinstance(outputs, (tuple, list))
            or any(not isinstance(name, str) for name in outputs)):
        raise StratboxTypeError('machine.request_field_type')
    return box.invoke(request['action_id'], inputs=request.get('inputs'), parameters=request.get('parameters'),
        target=request.get('target'), outputs=outputs, constraints=request.get('constraints'),
        anchor=request.get('anchor'), timeout=request.get('timeout'))


def _entries(values, *, offset=0, limit=100):
    values = tuple(values)
    stop = min(offset + limit, len(values))
    return {'entries': list(values[offset:stop]), 'offset': offset, 'total': len(values),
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


def action_view(definition, *, snapshot, offset=0, limit=100):
    """A deliberate public schema; no handler locator or arbitrary object walk."""
    if type(offset) is not int or offset < 0 or type(limit) is not int or not 1 <= limit <= 200:
        raise StratboxValueError('sdk.page_invalid')
    parameters = snapshot.parameters_for(definition.id, None)
    def members(values):
        return tuple(sorted(values.items()))[offset:offset + limit]
    def page(values):
        return _entries(values, offset=offset, limit=limit)
    result = {'id': definition.id, 'kind': definition.kind, 'summary': definition.summary,
        'description': definition.description, 'identity': definition.fingerprint,
        'inputs': {name: _port_view(port) for name, port in members(definition.inputs)},
        'outputs': {name: _port_view(port) for name, port in members(definition.outputs)},
        'parameters': {name: _parameter_view(contract) for name, contract in members(parameters)},
        'acceptance': project(definition.acceptance, max_items=1000),
        'entrances': project(definition.entrances, max_items=1000),
        'action_stage': definition.action_stage, 'data_stages': dict(definition.data_stages),
        'recipe': {'declared': definition.recipe is not None, 'bounds': dict(definition.recipe_bounds)},
        'possible_calls': page(sorted(definition.possible_calls)),
        'direct_errors': page(sorted(getattr(ref, 'code', ref) for ref in definition.direct_errors))}
    if definition.kind == 'command':
        result.update(resources=dict(definition.resources), effects=sorted(definition.effects),
            required_providers=sorted(definition.required_providers),
            optional_providers=sorted(definition.optional_providers),
            domain_binding_required=definition.specification_required,
            reuse=project(definition.reuse, max_items=1000))
    derived = snapshot.contract_for(definition.id)
    result['contract'] = {
        'direct_calls': page(derived.direct_calls),
        'possible_calls': page(derived.possible_calls),
        'effects': sorted(derived.effects),
        'required_providers': sorted(derived.required_providers),
        'optional_providers': sorted(derived.optional_providers),
        'dynamic_bounds': dict(derived.dynamic_bounds),
        'transitive_errors': page(ref.code for ref in derived.diagnostic_contract.transitive_errors),
        'system_errors': page(ref.code for ref in derived.diagnostic_contract.system_errors),
    }
    counts = {'inputs': len(definition.inputs), 'outputs': len(definition.outputs),
        'parameters': len(parameters), 'direct_errors': len(definition.direct_errors),
        'possible_calls': len(definition.possible_calls), 'direct_calls': len(derived.direct_calls),
        'derived_possible_calls': len(derived.possible_calls),
        'transitive_errors': len(derived.diagnostic_contract.transitive_errors),
        'system_errors': len(derived.diagnostic_contract.system_errors)}
    total = max(counts.values(), default=0)
    result['detail_page'] = {'offset': offset, 'limit': limit, 'counts': counts,
        'next_offset': offset + limit if offset + limit < total else None,
        'truncated': offset + limit < total}
    return result


def plan_view(plan, *, offset=0, limit=100):
    from stratbox.actions.plan.models import PreparedPlan
    if not isinstance(plan, PreparedPlan):
        raise StratboxTypeError('plan.prepared_plan_required')
    if type(offset) is not int or offset < 0 or type(limit) is not int or not 1 <= limit <= 200:
        raise StratboxValueError('sdk.page_invalid')
    tasks = []
    for task in plan.tasks[offset:offset + limit]:
        command = getattr(task, 'command', None)
        entry = {'task_id': task.task_id, 'scope_id': task.scope_id, 'kind': task.kind,
            'required': task.required, 'dependencies': list(task.deps),
            'conditional': task.condition is not None}
        if command is not None:
            entry.update(action_id=command.id, inputs=list(command.inputs), outputs=list(command.outputs),
                effects=sorted(command.effects), required_providers=sorted(command.required_providers),
                optional_providers=sorted(command.optional_providers), resources=dict(command.resources))
        if getattr(task, 'template', None) is not None:
            entry.update(template_identity=task.template.fingerprint,
                         template_action_id=task.template.action_id,
                         selection='deferred')
        if getattr(task, 'alternatives', None) is not None:
            entry.update(alternatives={name: {'action_id': branch.action_id, 'identity': branch.fingerprint}
                         for name, branch in task.alternatives.items()}, selection='deferred')
        tasks.append(entry)
    stop = min(offset + limit, len(plan.tasks))
    scopes = [{'scope_id': scope.scope_id, 'action_id': scope.action_id, 'kind': scope.kind,
        'parent_id': scope.parent_id, 'outputs': list(scope.outputs), 'required': scope.required,
        'checks': list(scope.required_checks), 'effects': list(scope.required_effects),
        'required_tasks': list(scope.required_tasks), 'required_scopes': list(scope.required_scopes)}
        for scope in plan.scopes[offset:offset + limit]]
    return {'action_id': plan.action_id, 'intent_id': plan.intent_id,
        'plan_identity': plan.fingerprint, 'catalog_identity': plan.catalog_identity,
        'build_identity': plan.build_identity, 'schema_epoch': plan.schema_epoch,
        'target': plan.target if isinstance(plan.target, str) else getattr(plan.target, 'id', None),
        'outputs': list(plan.outputs), 'constraints': project(plan.effect_constraints),
        'input_persistence': plan.input_persistence,
        'selection_anchor': plan.selection_anchor, 'deferred_selection': plan.deferred_selection,
        'tasks': {'entries': tasks, 'offset': offset, 'total': len(plan.tasks),
                  'next_offset': stop if stop < len(plan.tasks) else None,
                  'truncated': stop < len(plan.tasks)},
        'scopes': {'entries': scopes, 'offset': offset, 'total': len(plan.scopes),
                   'next_offset': offset + limit if offset + limit < len(plan.scopes) else None,
                   'truncated': offset + limit < len(plan.scopes)}}
