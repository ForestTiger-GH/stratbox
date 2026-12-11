"""Frozen conditional maintenance with explicit retained prerequisites."""
from __future__ import annotations

from contextlib import contextmanager
from dataclasses import replace
from pathlib import Path
from typing import Mapping

from stratbox.core.execution.context import lookup_expected_effect
from stratbox.shared.errors.failures import error_code
from stratbox.core.execution.contracts import CommandCompletion
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.core.storage.filestore import MutationRejected
from stratbox.core.storage.streams import open_provider
from stratbox.shared.data.materials.effects import NamedEffectIntent, NamedMaterialReceipt
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.identity import ByteIdentity
from stratbox.shared.data.configuration import field_value, parameter
from stratbox.core.materials.references import compact_reference, provider_scope, require_file_read
from stratbox.core.materials.transfers import (
    copy_named, named_observation, prerequisite, require_named_copy, verified_ancestor, verify_prerequisites,
)


def material_maintenance_plan(inputs, settings, parameters, context):
    actions = tuple(parameter(parameters, settings, "actions", ()))
    if not actions:
        return {"plan": ()}
    if len(actions) > parameter(parameters, settings, "max_actions", 1000):
        raise ExecutionFailure("maintenance.action_limit")
    available = {str(item.get("path")) if isinstance(item, Mapping) else str(item) for item in inputs["inventory"]}
    if any(str(field_value(action, "source")) not in available for action in actions):
        raise ExecutionFailure("maintenance.inventory_mismatch")
    prerequisites = tuple(prerequisite(item) for item in inputs.get("prerequisites", parameter(parameters, settings, "prerequisites", ())))
    planned = _normalize_actions(actions, parameter(parameters, settings, "scope"), prerequisites)
    plan_identity = fingerprint((inputs["inventory"], planned))
    return {"plan": tuple({**action, "plan_identity": plan_identity} for action in planned)}

def _within(path, scope):
    if not isinstance(path, str) or not path or "\x00" in path:
        return False
    path, scope = Path(path.replace("\\", "/")), Path(str(scope).replace("\\", "/"))
    return ".." not in path.parts and ".." not in scope.parts and path.is_relative_to(scope)

def _normalize_actions(actions, scope, common=()):
    """Validate the complete finite order before any provider mutation."""
    if not isinstance(scope, str) or not scope or "\x00" in scope:
        raise ExecutionFailure("maintenance.explicit_scope_required")
    planned, known = [], set()
    for ordinal, action in enumerate(actions):
        action_id = field_value(action, "action_id", "action-" + str(ordinal + 1))
        if not isinstance(action_id, str) or not action_id or len(action_id) > 256 or "\x00" in action_id:
            raise ExecutionFailure("maintenance.action_id_required")
        if action_id in known:
            raise ExecutionFailure("maintenance.duplicate_action_id")
        depends_on = field_value(action, "depends_on", ())
        if (not isinstance(depends_on, (tuple, list)) or any(not isinstance(item, str) for item in depends_on)
                or len(set(depends_on)) != len(depends_on) or not set(depends_on) <= known):
            raise ExecutionFailure("maintenance.dependency_order_invalid")
        source, operation = field_value(action, "source"), field_value(action, "operation")
        if operation not in {"copy", "move", "delete"}:
            raise ExecutionFailure("maintenance.operation_invalid")
        if field_value(action, "scope", scope) != scope:
            raise ExecutionFailure("maintenance.scope_conflict")
        if not _within(source, scope):
            raise ExecutionFailure("maintenance.explicit_scope_required")
        destination = field_value(action, "destination") if operation in {"copy", "move"} else source
        if not _within(destination, scope):
            raise ExecutionFailure("maintenance.destination_outside_scope")
        if operation in {"copy", "move"} and Path(source) == Path(destination):
            raise ExecutionFailure("maintenance.source_destination_same")
        if operation == "move" and Path(source).parent != Path(destination).parent:
            raise ExecutionFailure("maintenance.same_directory_required")
        expected = field_value(action, "expected_identity")
        if not isinstance(expected, ByteIdentity):
            raise ExecutionFailure("maintenance.expected_identity_required")
        source_revision = field_value(action, "expected_source_revision")
        if source_revision is not None and (not isinstance(source_revision, str) or not source_revision):
            raise ExecutionFailure("maintenance.state_conflict")
        policy, expected_destination = field_value(action, "policy", "create_only"), field_value(action, "expected_destination")
        if (policy not in {"create_only", "replace_if_matches"}
                or policy == "replace_if_matches" and (operation != "copy" or not isinstance(expected_destination, ByteIdentity))
                or policy == "create_only" and expected_destination is not None):
            raise ExecutionFailure("maintenance.conditional_policy_required")
        expected_revision = field_value(action, "expected_destination_revision")
        if expected_revision is not None and (policy != "replace_if_matches" or not isinstance(expected_revision, str) or not expected_revision):
            raise ExecutionFailure("maintenance.destination_revision_invalid")
        ancestor = field_value(action, "retained_ancestor")
        if ancestor is not None:
            if operation != "copy" or not isinstance(ancestor, ImmutableMaterialRef) or ancestor.identity != expected:
                raise ExecutionFailure("maintenance.retained_ancestor_invalid")
            ancestor = compact_reference(ancestor)
        prerequisites = (*common, *(tuple(prerequisite(item) for item in field_value(action, "prerequisites", ()))))
        planned.append({"action_id": action_id, "depends_on": tuple(depends_on), "scope": scope,
            "source": source, "operation": operation, "destination": destination, "expected_identity": expected,
            **({"expected_source_revision": source_revision} if source_revision is not None else {}),
            "policy": policy, "expected_destination": expected_destination,
            "expected_destination_revision": expected_revision, "retained_ancestor": ancestor,
            "prerequisites": prerequisites, "plan_identity": field_value(action, "plan_identity")})
        known.add(action_id)
    return tuple(planned)

@contextmanager
def _open_copy_source(store, path, context):
    with open_provider(store, path) as stream:
        class AccountedReader:
            def read(self, size):
                data = stream.read(size)
                if getattr(context, "budget", None):
                    context.budget.charge("input_bytes", len(data))
                return data
        yield AccountedReader()

def _perform(intent, effect_id, context):
    store = context.provider("filestore")
    try:
        inspect = getattr(store, "inspect_file_budgeted", None)
        observed = inspect(intent.source, budget=getattr(context, "budget", None), checkpoint=context.checkpoint) \
            if callable(inspect) else store.inspect_file(intent.source)
    except FileNotFoundError:
        raise MutationRejected("Source is absent", code="maintenance.state_conflict") from None
    except Exception as error:
        raise MutationRejected("Source could not be verified", code=error_code(error)) from error
    if (observed.identity != intent.expected_source or
            intent.expected_source_revision is not None and observed.revision != intent.expected_source_revision):
        raise MutationRejected("Source changed", code="maintenance.state_conflict")
    enriched = replace(intent, expected_source_revision=observed.revision)
    context.update_effect_intent(effect_id, enriched)
    if intent.operation == "copy":
        return copy_named(None, enriched, context,
            source_opener=lambda: _open_copy_source(store, intent.source, context),
            update_intent=lambda updated: context.update_effect_intent(effect_id, updated), effect_id=effect_id)
    apply = getattr(store, "apply_named_mutation", None)
    if callable(apply):
        return apply(effect_id, enriched, checkpoint=context.checkpoint)
    # A provider with guarded mutations can confirm its synchronous result;
    # restart reconciliation needs its separate transition-evidence capability.
    with store.guard_directory(str(Path(intent.source).parent)):
        current = store.inspect_file(intent.source)
        if current != observed:
            raise MutationRejected("Source changed", code="maintenance.state_conflict")
        success = store.rename_expected(observed, intent.destination) if intent.operation == "move" else store.remove_expected(observed)
        if not success:
            raise MutationRejected("Conditional mutation rejected", code="maintenance.state_conflict")
    return NamedMaterialReceipt(intent.destination, intent.identity, intent.provider_scope,
        operation=intent.operation, guarantee="guarded_conditional_transition")


def _require_mutation(store, operation, policy):
    if operation == "copy":
        require_named_copy(store, policy)
    elif not callable(getattr(store, "apply_named_mutation", None)):
        mutate = "rename_expected" if operation == "move" else "remove_expected"
        if not (callable(getattr(store, "guard_directory", None)) and callable(getattr(store, mutate, None))):
            raise ExecutionFailure("maintenance.conditional_provider_required")


def _outcome(action, ordinal, outcome, *, receipt=None, findings=(), blocked_by=(), diagnostic_refs=()):
    return {"action_id": action["action_id"], "ordinal": ordinal, "operation": action["operation"],
        "source": action["source"], "destination": action["destination"], "depends_on": action["depends_on"],
        "outcome": outcome, "effect_id": getattr(receipt, "effect_id", None),
        "effect_state": getattr(receipt, "status", None), "findings": tuple(findings), "blocked_by": tuple(blocked_by),
        "diagnostic_refs":tuple(dict.fromkeys((*getattr(receipt,'diagnostic_refs',()),*diagnostic_refs)))}

def material_maintenance_apply(inputs, settings, parameters, context):
    store, receipts = context.provider("filestore"), []
    plan = tuple(inputs["plan"])
    if len(plan) > parameter(parameters, settings, "max_actions", 1000):
        raise ExecutionFailure("maintenance.action_limit")
    common = tuple(prerequisite(item) for item in inputs.get("prerequisites", parameter(parameters, settings, "prerequisites", ())))
    prepared = _normalize_actions(plan, parameter(parameters, settings, "scope"), common)
    plan_identity = fingerprint(prepared)
    if getattr(context, "budget", None):
        context.budget.charge("objects", len(prepared))
    outcomes, completed, verified, cancelled = [], {}, {}, False
    for ordinal, action in enumerate(prepared):
        blocked_by = tuple(key for key in action["depends_on"] if completed[key] != "succeeded")
        receipt = None
        if cancelled:
            report = _outcome(action, ordinal, "cancelled", findings=("maintenance.cancelled",))
        elif blocked_by:
            report = _outcome(action, ordinal, "blocked", blocked_by=blocked_by,
                findings=("maintenance.dependency_unsatisfied",))
        else:
            try:
                context.checkpoint()
                source, operation, destination, expected = (action[key] for key in (
                    "source", "operation", "destination", "expected_identity"))
                prerequisites, ancestor = action["prerequisites"], action["retained_ancestor"]
                if parameter(parameters, settings, "require_preservation", False) and not prerequisites:
                    raise ExecutionFailure("maintenance.preservation_prerequisite_required")
                if operation in {"copy", "move"} or prerequisites or ancestor is not None:
                    require_file_read(store, "read")
                if operation in {"move", "delete"}:
                    require_file_read(store, "stat")
                key = fingerprint(prerequisites)
                if key not in verified:
                    verified[key] = verify_prerequisites(prerequisites, context)
                if parameter(parameters, settings, "preserve_sources", False) and expected not in verified[key]:
                    raise ExecutionFailure("maintenance.source_not_preserved")
                if ancestor is not None:
                    verified_ancestor(ancestor, expected, context)
                intent = NamedEffectIntent(operation, provider_scope(store, destination), destination,
                    expected if operation in {"copy", "move"} else None, source, expected,
                    expected_destination=action["expected_destination"], policy=action["policy"], retained_ancestor=ancestor,
                    source_provider_scope=provider_scope(store, source),
                    expected_source_revision=action.get("expected_source_revision"),
                    expected_destination_revision=action["expected_destination_revision"], prerequisites=prerequisites)
                effect_id = fingerprint(("maintenance", action["plan_identity"] or plan_identity, action["action_id"], intent))
                resource = destination if operation == 'copy' else source
                previous = lookup_expected_effect(context, effect_id, resource=resource, intent=intent)
                if previous is None or previous.status not in {"confirmed", "unknown"}:
                    _require_mutation(store, operation, action["policy"])
                if operation == "copy" and getattr(context, "budget", None):
                    context.budget.account_output(effect_id, expected)
                receipt = context.effect("storage.write", effect_id,
                    lambda intent=intent, effect_id=effect_id: _perform(intent, effect_id, context),
                    reconcile=lambda previous: named_observation(previous.effect_id, previous.intent, context),
                    resource=resource, intent=intent)
                receipts.append(receipt)
                if receipt.status != "confirmed":
                    report = _outcome(action, ordinal, "unknown" if receipt.status == "unknown" else "failed",
                        receipt=receipt, findings=tuple(dict.fromkeys(("maintenance." + receipt.status,
                            *( (receipt.finding,) if receipt.finding else () )))))
                elif named_observation(effect_id, receipt.intent, context) is None:
                    report = _outcome(action, ordinal, "failed", receipt=receipt,
                        findings=("maintenance.postcondition_changed",))
                else:
                    report = _outcome(action, ordinal, "succeeded", receipt=receipt)
            except Exception as error:
                cancelled = getattr(error, "outcome", None) == "cancelled"
                occurrence = context.diagnostic(error,stage='maintenance')
                report = _outcome(action, ordinal, "cancelled" if cancelled else "failed",
                    receipt=receipt, findings=(occurrence.code,),diagnostic_refs=(occurrence.diagnostic_id,))
        outcomes.append(report)
        completed[action["action_id"]] = report["outcome"]
    states = set(completed.values())
    outcome = "unknown" if "unknown" in states else "cancelled" if cancelled else (
        "succeeded" if states <= {"succeeded"} else "partial" if "succeeded" in states else "failed")
    findings = tuple(dict.fromkeys(finding for report in outcomes for finding in report["findings"]))
    from stratbox.shared.errors import ErrorRef
    return CommandCompletion({"receipts": tuple(receipts), "outcomes": tuple(outcomes)},
        outcome=outcome, findings=tuple(ErrorRef(code) for code in findings))
