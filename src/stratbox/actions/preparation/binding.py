"""Monotone semantic binding, independent of standard action identifiers."""
from stratbox.shared.errors import StratboxValueError
from collections.abc import Mapping
from dataclasses import replace

from stratbox.actions.model import ReuseContract, SourceRequirement, SourceBindingPolicy
from stratbox.actions.model.domains import SeriesSpec
from stratbox.actions.model.parameters import normalize_parameters, merge_parameter_contracts
from stratbox.actions.plan.models import BoundCommand
from stratbox.actions.catalog.resolution import resolve_specialization, target_id


def _combine(left, right):
    if left is None:
        return right
    if right is None:
        return left
    sets = {}
    for name in ('series_ids', 'family_ids', 'source_group_ids', 'qualifications'):
        first, second = getattr(left, name), getattr(right, name)
        selected = first & second if first and second else first or second
        if first and second and not selected:
            raise StratboxValueError('binding.conflicting_source')
        sets[name] = selected
    rank = {'optional': 0, 'asserted': 1, 'identified': 2}
    exact = {}
    for name in ('issue_id', 'input_role', 'asset_id', 'material_identity', 'layout_identity', 'semantic_identity', 'evidence_ref'):
        first, second = getattr(left, name), getattr(right, name)
        if first is not None and second is not None and first != second:
            raise StratboxValueError('binding.conflicting_issue' if name == 'issue_id' else 'binding.conflicting_evidence')
        exact[name] = first if first is not None else second
    # Relation declarations are allowed exceptions to the source restriction.
    # A new binding may add one only if the other side had no source restriction.
    if left.series_ids and right.series_ids:
        relations = tuple(item for item in left.declared_relations if item in right.declared_relations)
    else:
        relations = left.declared_relations if left.series_ids else right.declared_relations
    return replace(left, **sets, **exact,
        attribution=max((left.attribution, right.attribution), key=rank.get),
        require_evidence=left.require_evidence or right.require_evidence,
        allow_additional_sources=left.allow_additional_sources and right.allow_additional_sources,
        declared_relations=relations)


def _policies(definition, specification):
    policies = (definition.source_binding,)
    if specification is not None and specification.source_binding is not None:
        policies += (specification.source_binding,)
    return policies


def preserve_port_contract(authored, selected):
    """A selected recipe can narrow a passport, never erase its restrictions."""
    admitted_ids = {authored.type_id, *authored.alternatives}
    if selected.type_id not in admitted_ids:
        raise StratboxValueError('recipe.contract_conflict')
    from stratbox.actions.model.parameters import ParameterContract
    accepted = merge_parameter_contracts(ParameterContract(authored.value_type), ParameterContract(selected.value_type))
    if authored.role is not None and selected.role is not None and authored.role != selected.role:
        raise StratboxValueError('recipe.contract_conflict')
    outcomes = authored.outcomes & selected.outcomes
    if not outcomes:
        raise StratboxValueError('recipe.contract_conflict')
    predicates = list(authored.predicates)
    predicates.extend(item for item in selected.predicates if item not in predicates)
    coordinates = list(authored.expected_coordinates)
    coordinates.extend(item for item in selected.expected_coordinates if item not in coordinates)
    elements = authored.element_types or selected.element_types
    if authored.element_types and selected.element_types:
        contract = merge_parameter_contracts(ParameterContract(authored.element_types), ParameterContract(selected.element_types))
        elements = contract.value_type if isinstance(contract.value_type, tuple) else (contract.value_type,)
    return replace(selected, value_type=accepted.value_type,
        source=_combine(authored.source, selected.source), required=authored.required or selected.required,
        role=authored.role if authored.role is not None else selected.role,
        predicates=tuple(predicates), outcomes=outcomes,
        alternatives=frozenset((admitted_ids & {selected.type_id, *selected.alternatives}) - {selected.type_id}),
        qualifications=authored.qualifications | selected.qualifications,
        expected_coverage=authored.expected_coverage | selected.expected_coverage,
        collection=authored.collection or selected.collection, element_types=elements,
        expected_coordinates=tuple(coordinates),
        qualification_requirements=tuple(dict.fromkeys((*authored.qualification_requirements, *selected.qualification_requirements))))


def bind_ports(definition, record, parameters, *, inputs=None, specification=None):
    """Apply all declared restrictions without replacing an existing requirement."""
    ins, outs = dict(definition.inputs if inputs is None else inputs), dict(definition.outputs)
    requirements = []
    for policy in _policies(definition, specification):
        if isinstance(record, SeriesSpec):
            publication = record.publication
            permitted = {record.id}
            permitted.update(value for value in (getattr(publication, 'id', None),
                getattr(publication, 'series_id', None)) if value)
            relations = ((publication.feed_id, publication.feed_asset_id, record.id),) if (
                getattr(publication, 'feed_id', None) and getattr(publication, 'feed_asset_id', None)) else ()
            requirement = SourceRequirement(frozenset(permitted), parameters.get('issue_id'),
                'identified', declared_relations=relations)
            for name, port in tuple(ins.items()):
                if name in policy.asserted_inputs or name in policy.identified_inputs:
                    bound = replace(requirement, attribution='asserted') if name in policy.asserted_inputs else requirement
                    ins[name] = replace(port, source=_combine(port.source, bound))
            for name in policy.identified_outputs:
                if name in outs:
                    bound = SourceRequirement(frozenset({record.id}), parameters.get('issue_id'), 'identified')
                    outs[name] = replace(outs[name], source=_combine(outs[name].source, bound))
            if policy.asserted_inputs or policy.identified_inputs or policy.identified_outputs:
                requirements.append(requirement)
        elif specification is not None and specification.applicability.source_ids:
            requirement = SourceRequirement(specification.applicability.source_ids)
            for name in policy.specialization_inputs:
                if name in ins:
                    ins[name] = replace(ins[name], source=_combine(ins[name].source, requirement))
    return ins, outs, tuple(dict.fromkeys(requirements))


def bind_command(definition, record, target, parameters, values, *, diagnostic_contract=None, rule_definitions=None):
    specification, owner = resolve_specialization(definition, record)
    schemas = dict(definition.parameters)
    for name, contract in (specification.parameters.items() if specification else ()):
        schemas[name] = merge_parameter_contracts(schemas[name], contract) if name in schemas else contract
    effective = dict(normalize_parameters(schemas, parameters, reject_unknown=False))
    if target is not None and definition.source_binding.bind_target:
        resolved = target_id(target)
        if 'source_id' in effective and effective['source_id'] != resolved:
            raise StratboxValueError('binding.target_mismatch')
        effective['source_id'] = resolved
    if specification is not None:
        source_id = getattr(owner, 'id', getattr(owner, 'series_id', record.id)) if isinstance(record, SeriesSpec) else None
        sources = {getattr(value, 'source_id', None) for value in values.values()} - {None, ''}
        if source_id is not None:
            sources = {source_id}
        fmt = effective.get('format')
        if type(fmt).__name__ in {'ValueRef', 'TemplateInput'}:
            fmt = None
        for identifier in sorted(sources) if sources else (None,):
            specification.applicability.assess({'source_id': identifier, 'format': fmt})
        method, settings = specification.method, specification.settings
        reuse = specification.reuse or ReuseContract()
        if definition.reuse.mutation == 'exclusive':
            reuse = definition.reuse
        providers = definition.required_providers | specification.applicability.required_providers
        optional = definition.optional_providers | specification.applicability.optional_providers
    else:
        if definition.specification_required:
            raise StratboxValueError('command.specification_required')
        method, settings = definition.method, getattr(record, 'settings', None)
        reuse = definition.reuse
        providers, optional = definition.required_providers, definition.optional_providers
    if method is None:
        raise StratboxValueError('command.method_required')
    ins, outs, requirements = bind_ports(definition, record, effective, specification=specification)
    carrier = definition.carrier_output
    if carrier is not None:
        fallback = settings.get(carrier.placement_parameter, 'buffered') if isinstance(settings, Mapping) else getattr(settings, carrier.placement_parameter, 'buffered')
        if effective.get(carrier.placement_parameter, fallback) == 'buffered' and carrier.retained_input not in values:
            outs[carrier.port] = replace(outs[carrier.port], value_type=carrier.buffered_value_types)
    semantics = getattr(record, 'semantics', None)
    readiness = semantics.get('readiness') if isinstance(semantics, Mapping) else None
    limitations = (str(readiness),) if readiness and readiness not in {'ready', 'reviewed'} else ()
    selected_rules = []
    for ref in getattr(specification, 'semantic_rules', ()):
        rule = (rule_definitions or {}).get(ref.rule_id)
        if rule is None or rule.ref != ref or method.locator not in rule.producer_ids:
            raise StratboxValueError('qualification.rule_unresolved')
        selected_rules.append(rule)
    extras = {'diagnostic_contract': diagnostic_contract} if diagnostic_contract is not None else {}
    return BoundCommand(id=definition.id, method=method, settings=settings, inputs=ins, outputs=outs,
        fulfillment=definition.fulfillment,
        parameters=effective, resources=definition.resources, effects=definition.effects,
        settlement_only=definition.settlement_only,
        required_providers=providers, optional_providers=optional - providers, reuse=reuse,
        access_requirements=definition.access_requirements, evidence_requirements=definition.evidence_requirements,
        source_requirements=requirements, acceptance=definition.acceptance, target=target,
        scientific_limitations=limitations, parameter_contracts=schemas,
        action_stage=definition.action_stage, data_stages=definition.data_stages,
        applicability=specification.applicability if specification is not None else None,
        logical_output=definition.logical_output, qualified_method=specification is not None,
        semantic_rules=tuple(selected_rules), qualification_producers=definition.qualification_producers, **extras)
