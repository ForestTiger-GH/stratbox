"""Canonical identities for validated plans, including every logical obligation."""
from __future__ import annotations
from stratbox.shared.errors import StratboxTypeError, StratboxValueError

from dataclasses import fields
from types import MappingProxyType

from stratbox.actions.model.immutable import fingerprint
from stratbox.actions.plan.models import PreparedPlan
from stratbox.actions.plan.validation import validate_plan

PLAN_SCHEMA_EPOCH = 2
PLAN_IDENTITY_ALGORITHM = 'stratbox.plan.sha256/1'


def _replace(record, **changes):
    result = object.__new__(type(record))
    for field in fields(record):
        object.__setattr__(result, field.name, changes.get(field.name, getattr(record, field.name)))
    return result


def _payload(plan):
    return {'identity_algorithm': PLAN_IDENTITY_ALGORITHM,
            **{field.name: getattr(plan, field.name) for field in fields(plan)
               if field.name != 'fingerprint'}}


def plan_identity(plan, *, runtime_descriptor=None):
    if not isinstance(plan, PreparedPlan):
        raise StratboxTypeError('plan.prepared_plan_required')
    return fingerprint(_payload(plan), runtime_descriptor=runtime_descriptor)


def _seal_validated(plan, *, runtime_descriptor=None):
    tasks = []
    for task in plan.tasks:
        updates = {}
        if getattr(task, 'template', None) is not None:
            updates['template'] = _seal_validated(task.template, runtime_descriptor=runtime_descriptor)
        if getattr(task, 'alternatives', None) is not None:
            updates['alternatives'] = MappingProxyType({name: _seal_validated(branch, runtime_descriptor=runtime_descriptor)
                for name, branch in task.alternatives.items()})
        tasks.append(_replace(task, **updates) if updates else task)
    result = _replace(plan, tasks=tuple(tasks), fingerprint='')
    return _replace(result, fingerprint=plan_identity(result, runtime_descriptor=runtime_descriptor))


def seal_plan(plan, *, runtime_descriptor=None, **validation_context):
    """Validate first, then seal the normalized root and nested templates.

    This authoring operation accepts a draft. Execution verifies the seal and
    never silently repairs a supplied fingerprint.
    """
    if not isinstance(plan, PreparedPlan):
        raise StratboxTypeError('plan.prepared_plan_required')
    if plan.schema_epoch != PLAN_SCHEMA_EPOCH:
        raise StratboxValueError('plan.schema_mismatch')
    return _seal_validated(validate_plan(plan, **validation_context), runtime_descriptor=runtime_descriptor)


def _verify_tree(plan, *, runtime_descriptor=None):
    if plan.schema_epoch != PLAN_SCHEMA_EPOCH:
        raise StratboxValueError('plan.schema_mismatch')
    for task in plan.tasks:
        if getattr(task, 'template', None) is not None:
            _verify_tree(task.template, runtime_descriptor=runtime_descriptor)
        for branch in getattr(task, 'alternatives', {}).values():
            _verify_tree(branch, runtime_descriptor=runtime_descriptor)
    if plan.fingerprint != plan_identity(plan, runtime_descriptor=runtime_descriptor):
        raise StratboxValueError('plan.identity_mismatch')


def verify_seal(plan, *, runtime_descriptor=None):
    """Verify a previously validated template without resolving its captures."""
    if not isinstance(plan, PreparedPlan):
        raise StratboxTypeError('plan.prepared_plan_required')
    _verify_tree(plan, runtime_descriptor=runtime_descriptor)
    return plan


def verify_plan(plan, *, expected_build=None, expected_catalog=None, **validation_context):
    """Reject altered, foreign or non-normalized plans before runtime ownership."""
    if not isinstance(plan, PreparedPlan):
        raise StratboxTypeError('plan.prepared_plan_required')
    validated = validate_plan(plan, **validation_context)
    _verify_tree(plan)
    _verify_tree(validated)
    if expected_build is not None and plan.build_identity != expected_build:
        raise StratboxValueError('plan.build_mismatch')
    if expected_catalog is not None and plan.catalog_identity != expected_catalog:
        raise StratboxValueError('plan.catalog_mismatch')
    return validated
