"""Eligibility for sharing physical execution across logical consumers."""
from __future__ import annotations

from stratbox.actions.model import Applicability, MethodRef, SemanticPredicate


_OBSERVED_READS = frozenset({'network.read', 'network.receive'})


def is_reuse_eligible(command):
    reuse = command.reuse
    applicability = command.applicability
    # A stable secret-provider selection does not version the resolved secret.
    provider_roles = command.required_providers | command.optional_providers
    return (reuse.inflight_eligible and not command.scientific_limitations
        and 'secrets' not in provider_roles
        and isinstance(command.method, MethodRef) and command.method.work_dependencies is not None
        and (not command.effects or reuse.observation_scoped and command.effects <= _OBSERVED_READS)
        and (not reuse.observation_scoped or command.logical_output.kind == 'acquisition')
        and (applicability is None or type(applicability) is Applicability
            and all(type(predicate) is SemanticPredicate for predicate in applicability.predicates)))


def qualification_neutral(command, inputs):
    """Physical representations bind logical evidence after shared work."""
    if command.qualified_method:
        return False
    policy = command.logical_output
    return policy.kind == 'material_binding' or (
        policy.kind == 'acquisition' and set(inputs) <= {policy.input_name})
