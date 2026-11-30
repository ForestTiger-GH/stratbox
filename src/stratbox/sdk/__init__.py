"""Portable discovery, explicit authoring and one invocation facade."""
from stratbox.sdk.client import StrategyBox, CatalogPage
from stratbox.sdk.readiness import PreflightReport, ReadinessCheck
from stratbox.sdk.profile import LocalProfile, PersistentLimits
from stratbox.sdk.formatting import format_diagnostic, format_result
from stratbox.actions.preparation.requests import InvocationRequest
from stratbox.actions.preparation.intent import ActionIntent
from stratbox.actions.model.invocation import ExecutionConstraints
from stratbox.actions.model import (
    CommandDefinition, OperationDefinition, ScenarioDefinition, CascadeDefinition,
    GraphBody, Call, InputRef, OutputRef, ParameterRef, TargetRef, MapCall, RepeatUntil,
)

__all__ = (
    'format_diagnostic', 'format_result', 'StrategyBox', 'CatalogPage', 'InvocationRequest', 'ActionIntent', 'ExecutionConstraints', 'PreflightReport', 'ReadinessCheck', 'LocalProfile', 'PersistentLimits',
    'CommandDefinition', 'OperationDefinition',
    'ScenarioDefinition', 'CascadeDefinition', 'GraphBody', 'Call', 'InputRef',
    'OutputRef', 'ParameterRef', 'TargetRef', 'MapCall', 'RepeatUntil',
)
