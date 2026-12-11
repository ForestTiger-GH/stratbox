"""Resolve product obligations against one actual admitted catalog snapshot.

A caller-created definition reference, policy or expectation never replaces the
authored ProductSpec. Finite ad hoc declarations may refer only to capabilities
and competent rules already present in the selected snapshot.
"""
from __future__ import annotations

from dataclasses import replace

from stratbox.shared.data.codecs.registry import standard_type_registry
from stratbox.shared.data.product_lifecycle import ProductContract, ProductRequirements
from stratbox.shared.errors import StratboxError, StratboxValueError


def _tightened_policy(authored, requested):
    permissions = ('allow_known_partial', 'allow_empty', 'allow_conditional', 'allow_partial_replacement')
    obligations = ('require_current', 'require_available')
    return (all(not getattr(requested, name) or getattr(authored, name) for name in permissions)
        and all(not getattr(authored, name) or getattr(requested, name) for name in obligations)
        and set(requested.permitted_assumptions) <= set(authored.permitted_assumptions)
        and set(authored.required_profiles) <= set(requested.required_profiles))


def _verify_adhoc(snapshot, contract):
    if not isinstance(contract, ProductContract) or not contract.product_id.startswith('adhoc:'):
        raise StratboxValueError('product.definition_mismatch')
    targets, methods, renderers, originals = set(snapshot.domains.neutral_products), set(), set(), set()
    for action in snapshot.actions.list():
        method = getattr(action, 'method', None)
        if method is not None:
            methods.add(method.locator)
            if action.id == 'command.product.render':
                renderers.add(method.locator)
            if action.id in {'command.artifact.commit', 'command.archive.pack'}:
                originals.update((action.id, method.locator))
        methods.add(action.id)
    for domain in snapshot.domains.domains.values():
        for records in (domain.series, domain.calculations, domain.products,
                        domain.common.get('publications', {})):
            for record in records.values():
                targets.add(record.id)
                for action_id, specification in record.commands.items():
                    methods.add(specification.method.locator)
                    if action_id == 'command.product.render':
                        renderers.add(specification.method.locator)
    admitted_types = set(standard_type_registry().by_id)
    for rule in contract.member_rules:
        if (set(rule.target_ids) - targets or set(rule.producer_ids) - methods
                or set(rule.allowed_types) - admitted_types):
            raise StratboxValueError('product.definition_unavailable')
        for requirement in rule.qualifications:
            if requirement.rule is None:
                continue
            competent = snapshot.rules.get(requirement.rule.rule_id)
            if (competent is None or competent.ref != requirement.rule or competent.kind != requirement.kind
                    or not competent.scope.contains(requirement.scope)):
                raise StratboxValueError('product.qualification_required')
    if any(profile.renderer_id not in (originals if profile.intended_use == 'originals' else renderers)
           for profile in contract.profiles):
        raise StratboxValueError('product.definition_unavailable')


def resolve_product_requirements(snapshot, requirements):
    """Return exact verified obligations, accepting only monotone tightening."""
    from stratbox.actions.catalog.assembly import CatalogSnapshot
    if not isinstance(snapshot, CatalogSnapshot) or not isinstance(requirements, ProductRequirements):
        raise StratboxValueError('product.requirements_invalid')
    if requirements.definition.catalog_snapshot_identity != snapshot.identity:
        raise StratboxValueError('product.definition_mismatch')
    if requirements.adhoc_contract is not None:
        contract = requirements.adhoc_contract
        _verify_adhoc(snapshot, contract)
    else:
        if requirements.definition.product_id.startswith('adhoc:'):
            raise StratboxValueError('product.definition_mismatch')
        try:
            record = snapshot.domains.get(requirements.definition.product_id, kind='product')
        except StratboxError as error:
            raise StratboxValueError('product.definition_unavailable') from error
        contract = record.product_contract
    if requirements.definition.definition_identity != contract.identity:
        raise StratboxValueError('product.definition_mismatch')
    expected = contract.requirements(requirements.scope, snapshot.identity)
    if not _tightened_policy(expected.policy, requirements.policy):
        raise StratboxValueError('product.definition_mismatch')
    for name in ('max_members', 'max_proof_bytes', 'max_scan', 'max_bytes'):
        if getattr(requirements.limits, name) > getattr(expected.limits, name):
            raise StratboxValueError('product.definition_mismatch')
    expected = replace(expected, policy=requirements.policy, limits=requirements.limits)
    if expected != requirements:
        raise StratboxValueError('product.definition_mismatch')
    return requirements
