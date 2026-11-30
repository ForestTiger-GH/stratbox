"""Compact diagnostic identities preserve root and nested template admission."""
from dataclasses import replace

import pytest

from stratbox.actions.model import MethodRef, PortContract
from stratbox.actions.plan.models import (BoundCommand, CommandTask, MapTask, PreparedPlan,
    TemplateInput, ValueRef)
from stratbox.actions.plan.seal import seal_plan, verify_plan, verify_seal
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.core.execution.service import ExecutionService
from stratbox.shared.errors import DiagnosticContract, ErrorRef


NAMES = ("direct_errors", "transitive_errors", "system_errors", "dynamic_actions")


def prepared(*, nested=False):
    contract = DiagnosticContract(
        direct_errors=(ErrorRef("fixture.direct_a"), ErrorRef("fixture.direct_b")),
        transitive_errors=(ErrorRef("fixture.child_a"), ErrorRef("fixture.child_b")),
        system_errors=(ErrorRef("fixture.system_a"), ErrorRef("fixture.system_b")),
        dynamic_actions=("command.fixture.a", "command.fixture.b"))
    command = BoundCommand("command.fixture.diagnostic_seal", MethodRef("operator:neg"), None,
        {"value": PortContract("integer", int)}, {"value": PortContract("integer", int)},
        diagnostic_contract=contract)
    task = CommandTask("work", command, {"value": TemplateInput("value") if nested else 1})
    plan = PreparedPlan(command.id, (task,), (), {"value": ValueRef("work")}, "", "test")
    if nested:
        task = MapTask("map", plan, (1, 2), item_input="value", item_output="value", window=1, max_items=2)
        plan = PreparedPlan("operation.fixture.diagnostic_seal", (task,), (),
            {"items": ValueRef("map", "items")}, "", "test")
    return seal_plan(plan), contract


@pytest.mark.parametrize("nested", (False, True), ids=("root", "nested"))
@pytest.mark.parametrize("change", ("member", "partition", "dynamic", "held_ref",
    *("reverse_" + name for name in NAMES), *("list_" + name for name in NAMES)))
def test_changed_contract_cannot_reuse_root_or_template_seal(nested, change):
    plan, contract = prepared(nested=nested)
    assert verify_plan(plan) == plan
    if change == "member":
        object.__setattr__(contract, "system_errors", (*contract.system_errors, ErrorRef("fixture.extra")))
    elif change == "partition":
        allowed = contract.allowed_codes
        object.__setattr__(contract, "transitive_errors", (*contract.transitive_errors, *contract.direct_errors))
        object.__setattr__(contract, "direct_errors", ())
        assert contract.allowed_codes == allowed
    elif change == "dynamic":
        object.__setattr__(contract, "dynamic_actions", ("command.fixture.changed",))
    elif change == "held_ref":
        object.__setattr__(contract.direct_errors[0], "code", "fixture.changed")
    elif change.startswith("reverse_"):
        name = change.removeprefix("reverse_")
        object.__setattr__(contract, name, tuple(reversed(getattr(contract, name))))
    else:
        name = change.removeprefix("list_")
        object.__setattr__(contract, name, list(getattr(contract, name)))
    for verify in (verify_seal, verify_plan):
        with pytest.raises(ValueError, match="plan.identity_mismatch"):
            verify(plan)


def test_revised_contract_requires_resealing_and_old_seal_fails_before_admission():
    plan, contract = prepared()
    command = replace(plan.tasks[0].command,
        diagnostic_contract=replace(contract, dynamic_actions=("command.fixture.changed",)))
    modified = replace(plan, tasks=(replace(plan.tasks[0], command=command),))
    with ExecutionService(build_identity="test") as service:
        with pytest.raises(ExecutionFailure, match="plan.identity_mismatch"):
            service.submit(modified)
        assert not service.journal.read()
    updated = seal_plan(modified)
    assert updated.fingerprint != plan.fingerprint
    assert verify_plan(updated) == updated
