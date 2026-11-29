"""Execution-neutral plan handoff."""
from .models import OutputGuard, InputGuard, BoundCommand, CommandTask, ValueRef, TemplateInput, PreparedScope, PreparedPlan, MapTask, RepeatTask, CollectTask, DispatchTask
from .seal import seal_plan, verify_plan, plan_identity
