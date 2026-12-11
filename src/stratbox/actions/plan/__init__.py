"""Execution-neutral plan handoff."""
from stratbox.actions.plan.models import OutputGuard, InputGuard, BoundCommand, CommandTask, ValueRef, CanonicalValueRef, TemplateInput, ControlSource, PreparedCondition, PreparedFulfillmentRule, PreparedScope, PreparedPlan, MapTask, RepeatTask, CollectTask, DispatchTask
from stratbox.actions.plan.seal import seal_plan, verify_plan, plan_identity
