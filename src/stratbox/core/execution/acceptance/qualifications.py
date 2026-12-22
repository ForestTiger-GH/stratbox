"""Bind competent method claims and actual semantic basis to one output."""
from __future__ import annotations

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.processing.basis import BasisKey, BasisUse, BasisManifest
from stratbox.shared.data.qualifications import QualificationClaim, QualificationSubject, ScopeRef, RuleDefinition, RuleRef
from stratbox.shared.data.datasets.statistical import StatisticalTable
from stratbox.shared.data.datasets.models import SourceDataset, IntegratedDataset, DerivedDataset
from stratbox.shared.data.materials.attribution import IdentifiedMaterial
from stratbox.shared.data.physical import WorkbookEvidence, JsonEvidence, DocumentEvidence, TableEvidenceSet
from stratbox.shared.data.dbf import DbfEvidence
from stratbox.shared.data.products import EncodedProduct, View
from stratbox.shared.errors import StratboxValueError


def _eligible(kind, value, record, consumed_basis, scientific_inputs_qualified):
    assessment = getattr(value, 'assessment', None)
    status = getattr(assessment, 'status', 'unknown')
    if kind == 'source_attribution':
        return isinstance(value, IdentifiedMaterial) and bool(record['trusted_source_uses'])
    if kind == 'compatible_layout':
        return isinstance(value, (WorkbookEvidence, JsonEvidence, DocumentEvidence, TableEvidenceSet, DbfEvidence)) and status in {'complete', 'partial'}
    if kind == 'valid_observations':
        if not isinstance(value, SourceDataset) or not record.get('trusted_validation_certificates'):
            return False
        if record.get('authority') == 'validation' and record.get('validation_certificates'):
            # accepted_record verified these exact witnesses against the same
            # sealed output and input acceptance snapshot in this preparation.
            return True
        from stratbox.shared.data.history import verify_history_certificates
        trusted = frozenset(record['trusted_validation_certificates'])
        return verify_history_certificates(value, lambda certificate: fingerprint(certificate) in trusted)
    if kind == 'integrated_mapping':
        return (isinstance(value, IntegratedDataset) and status in {'complete', 'partial'}
            and any(use.kind == 'reference' for use in consumed_basis))
    if kind in {'scientific_derivation', 'calculation_applicability'}:
        from stratbox.shared.data.qualifications import QualificationAssessment
        if not isinstance(value, DerivedDataset) or value.semantics.get('applicability_profile') != 'scientific':
            return False
        evaluations = value.semantics.get('applicability', ())
        return (scientific_inputs_qualified and bool(evaluations) and all(
            isinstance(item, QualificationAssessment) and item.outcome in {'pass', 'conditional'}
            for item in evaluations))
    if kind == 'artifact_representation':
        return isinstance(value, EncodedProduct)
    return False


def _coverage_candidate(command, run, value, inputs):
    if not ({'expected_coverage', 'coverage_evaluated'} & command.qualification_producers) or not isinstance(value, SourceDataset):
        return None
    from stratbox.shared.data.selection import observation_query, observation_member_key
    from stratbox.shared.data.expectations import evaluate_coverage
    query = inputs.get('query')
    if query is None:
        return None
    query = observation_query(query)
    expectation = query.expectation
    if expectation is None or not expectation.closed:
        return None
    actual = tuple(observation_member_key(row, expectation.scope, query.expectation_grain) for row in value.rows)
    evaluation = evaluate_coverage(expectation, actual, phase='accepted', observation_closed=True)
    if evaluation.status not in {'complete', 'partial'}:
        return None
    rules = tuple(RuleDefinition(RuleRef(command.id + '.' + kind,
        fingerprint(('finite_expected_membership', command.method.locator, run.plan.build_identity))),
        kind, ScopeRef('expectation', expectation.identity),
        (command.method.locator,), ('value.canonical', 'value.manifest'))
        for kind in ('coverage_evaluated', 'expected_coverage') if kind in command.qualification_producers
        and (kind == 'coverage_evaluated' or evaluation.status == 'complete'))
    return rules, expectation, actual, query.expectation_grain, evaluation


def _source_asset_uses(value, record, rules):
    """Capture an observed byte edition only under exact qualified attribution."""
    if not isinstance(value, IdentifiedMaterial):
        return ()
    from stratbox.shared.data.materials.attribution import resolve_material_semantics
    from stratbox.shared.data.processing.basis import source_asset_basis
    semantic = resolve_material_semantics(value)
    representation = getattr(semantic.carrier, 'media_type', None)
    representation = representation.split(';', 1)[0].strip().lower() if isinstance(representation, str) else ''
    if representation in {'', '*/*', 'unknown', 'binary/octet-stream'}:
        representation = 'application/octet-stream'
    uses = []
    for rule in rules:
        if rule.kind != 'source_attribution' or rule.scope.kind != 'source':
            continue
        for use in record.get('trusted_source_uses', ()):
            coordinate = use.coordinate
            if (coordinate.source_id != rule.scope.key or not coordinate.asset_id
                    or coordinate.material_identity != semantic.physical_identity):
                continue
            try:
                observed = source_asset_basis(use, representation=representation, scope=rule.scope)
            except StratboxValueError as error:
                if error.code != 'source.asset_representation_unqualified':
                    raise
                # Unusable transport metadata still permits an explicitly
                # unknown byte representation; it supplies no format proof.
                observed = source_asset_basis(use, representation='application/octet-stream', scope=rule.scope)
            uses.append(observed)
    return tuple({use.identity: use for use in uses}.values())


def _explicit_evaluations(command, name, accepted_inputs, *, evaluations, scientific_inputs_qualified, inputs):
    """Resolve native method evaluations through the admitted rule contract.

    An evaluation identifies exact already accepted operands. Its numerical
    meaning belongs to the domain method; canonical source suitability remains
    an independently traversed requirement of every relying managed product.
    """
    from stratbox.shared.data.state_evidence import AcceptedUseRef
    from stratbox.shared.data.qualifications import QualificationRequirement
    from stratbox.core.execution.values.owned import input_values
    declared, obligations = [], []
    identities = {}
    for previous in accepted_inputs.evidence.records:
        reference = previous.get('accepted_use_ref')
        if isinstance(reference, AcceptedUseRef):
            identities.setdefault(previous.get('component_identity', previous['value_identity']), []).append(previous)
    for pending in evaluations:
        if pending.output_name != name:
            continue
        evaluation = pending.evaluation
        rules = tuple(rule for rule in command.semantic_rules
            if rule.kind == pending.kind and rule.scope.contains(evaluation.scope)
            and command.method.locator in rule.producer_ids)
        if len(rules) != 1 or evaluation.method != command.method.locator:
            raise StratboxValueError('qualification.producer_not_competent')
        if any(identity not in identities for identity in evaluation.operand_identities):
            raise StratboxValueError('qualification.authority_required')
        if any(previous[0].ref == rules[0].ref for previous in declared):
            raise StratboxValueError('qualification.assessment_invalid')
        positive = evaluation.outcome in {'pass', 'conditional'}
        if positive:
            if any(finding.outcome not in {'pass', 'conditional'} for finding in evaluation.findings):
                raise StratboxValueError('qualification.assessment_invalid')
            if (pending.kind in {'scientific_derivation', 'calculation_applicability'}
                    and any(isinstance(item, SourceDataset) for item in input_values(inputs.values()))
                    and not scientific_inputs_qualified):
                raise StratboxValueError('qualification.authority_required')
            for identity in evaluation.operand_identities:
                for previous in identities[identity]:
                    reference = previous['accepted_use_ref']
                    for claim in previous.get('qualification_claims', ()):
                        if (claim.kind in {'valid_observations', 'integrated_mapping',
                                'scientific_derivation', 'calculation_applicability'}
                                and claim.subject.accepted_use == reference
                                and claim.outcome in {'pass', 'conditional'}
                                and set(claim.assumptions) <= set(evaluation.assumptions)):
                            requirement = QualificationRequirement(claim.kind, claim.scope,
                                claim.rule, allowed_outcomes=(claim.outcome,),
                                permitted_assumptions=claim.assumptions)
                            obligations.append((reference, requirement, requirement.permitted_assumptions))
        declared.append((rules[0], pending))
    return tuple(declared), tuple(dict.fromkeys(obligations))


def qualify_record(record, *, run, task, name, value, inputs, outputs, accepted_inputs, values,
                   prepare_value, lease_id, consumed_basis, evaluations):
    """Seal actual execution choices and persist bounded scientific proof.

    The selected snapshot supplies competence. Input occurrences come from the
    accepted input snapshot; arbitrary manifest hashes in caller data are never
    imported as consumed basis. Historical facts and package build stay separate.
    """
    command = task.spec.command
    rules = tuple(command.semantic_rules)
    source_ids = tuple(sorted({use.coordinate.source_id for use in record['source_uses'] if use.coordinate.source_id}))
    scope = rules[0].scope if rules else ScopeRef('source', source_ids[0]) if source_ids else ScopeRef('action', command.id)
    method = command.method.locator
    uses = [BasisUse('method', BasisKey('method', method),
        fingerprint((method, command.settings, task.bound_parameters, run.plan.build_identity)), 'executed_method', scope)]
    for input_name, records in accepted_inputs.inputs.items():
        for previous in records:
            ref = previous.get('accepted_use_ref')
            if ref is not None:
                previous_scopes = tuple(dict.fromkeys(claim.scope for claim in previous.get('qualification_claims', ())
                    if claim.scope.kind == 'source'))
                previous_scopes = previous_scopes or tuple(dict.fromkeys(ScopeRef('source', use.coordinate.source_id)
                    for use in previous.get('source_uses', ()) if use.coordinate.source_id)) or (scope,)
                for input_scope in previous_scopes:
                    uses.append(BasisUse('data', BasisKey('data', ref.accepted_value_id),
                        ref.value_identity, input_name, input_scope, accepted_use=ref))
    actual = tuple(item for item in consumed_basis if isinstance(item, BasisUse))
    if isinstance(value, StatisticalTable):
        from stratbox.shared.data.space.statistical_csv import validate_table
        validate_table(value)
        if value.receipts:
            if 'applications' in outputs and tuple(outputs['applications']) != value.receipts:
                raise StratboxValueError('statistics.receipt_mismatch')
            actual += tuple(BasisUse('reference', BasisKey('reference', key), digest,
                receipt.property_id, ScopeRef('source', value.series))
                for receipt in value.receipts for key, digest in receipt.references.items())
    uses.extend(actual)
    if 'query' in inputs:
        uses.append(BasisUse('selection', BasisKey('selection', scope.key),
            fingerprint(inputs['query']), 'selected_query', scope))
    from stratbox.core.execution.values.owned import input_values
    by_identity = {}
    for previous in accepted_inputs.evidence.records:
        by_identity.setdefault(previous.get('component_identity', previous['value_identity']), []).append(previous)
    from stratbox.core.execution.admission.reliance import scientific_input_obligations
    scientific_inputs_qualified, scientific_obligations = scientific_input_obligations(
        inputs, accepted_inputs, values,
        permitted_assumptions=tuple(getattr(value, 'semantics', {}).get('assumptions', ())))
    explicit, native_obligations = _explicit_evaluations(command, name, accepted_inputs,
        evaluations=evaluations, scientific_inputs_qualified=scientific_inputs_qualified, inputs=inputs)
    explicit_by_rule = {rule.ref: pending for rule, pending in explicit}
    eligible = {kind: _eligible(kind, value, record, actual, scientific_inputs_qualified)
        for kind in dict.fromkeys(rule.kind for rule in rules)}
    applicable = tuple(rule for rule in rules if eligible[rule.kind])
    applicable = (*tuple(rule for rule in applicable if rule.ref not in explicit_by_rule),
        *(rule for rule, _ in explicit))
    if ('valid_observations' in command.qualification_producers
            and not any(rule.kind == 'valid_observations' for rule in applicable)
            and (eligible['valid_observations'] if 'valid_observations' in eligible
                else _eligible('valid_observations', value, record, actual, scientific_inputs_qualified))):
        applicable = (*applicable, RuleDefinition(RuleRef(command.id + '.valid_observations',
            fingerprint(('certificate_bound_membership', method, run.plan.build_identity))),
            'valid_observations', scope, (method,), ('value.canonical', 'value.manifest')))
    if 'artifact_representation' in command.qualification_producers and accepted_inputs.records:
        from stratbox.shared.data.materials.carriers import Material, StagedMaterialRef, ImmutableMaterialRef
        from stratbox.shared.data.datasets.models import SnapshotRef
        from stratbox.core.effects.contracts import EffectReceipt
        artifact = isinstance(value, (View, EncodedProduct, Material, StagedMaterialRef, ImmutableMaterialRef, SnapshotRef))
        artifact = artifact or isinstance(value, EffectReceipt) and value.status == 'confirmed'
        existing_scopes = {rule.scope for rule in applicable if rule.kind == 'artifact_representation'}
        if artifact:
            for artifact_scope in (tuple(ScopeRef('source', source_id) for source_id in source_ids) or (scope,)):
                if artifact_scope not in existing_scopes:
                    applicable = (*applicable, RuleDefinition(RuleRef(command.id + '.artifact_representation',
                        fingerprint(('exact_representation', method, run.plan.build_identity))),
                        'artifact_representation', artifact_scope, (method,), ('value.canonical', 'value.manifest')))
    coverage_candidate = _coverage_candidate(command, run, value, inputs)
    if coverage_candidate is not None:
        applicable = (*applicable, *coverage_candidate[0])
    source_assets = _source_asset_uses(value, record, applicable)
    uses.extend(source_assets)
    for rule in applicable:
        uses.append(BasisUse('semantic_rule', BasisKey('semantic_rule', rule.ref.rule_id),
            rule.ref.identity, 'qualified_output', rule.scope))
    manifest = BasisManifest(tuple({use.identity: use for use in uses}.values()), run.plan.build_identity)
    manifest_identity = manifest.identity
    record['basis_manifest'] = manifest
    record['basis_cut'] = getattr(task, 'basis_cut', None)
    from stratbox.shared.data.materials.acquisition import RequestSpec
    record['basis_role'] = 'control' if isinstance(value, RequestSpec) else 'data'
    # Opaque or unbound scientific input cannot be promoted merely because a
    # trusted method produced an output. Source-native material entrances are
    # physical facts; scientific inputs require exact accepted occurrences.
    from stratbox.shared.data.materials.carriers import Material, StagedMaterialRef, ImmutableMaterialRef
    data_types = (SourceDataset, StatisticalTable, View, EncodedProduct, Material, StagedMaterialRef,
        ImmutableMaterialRef, IdentifiedMaterial, WorkbookEvidence, JsonEvidence,
        DocumentEvidence, TableEvidenceSet, DbfEvidence)
    unbound = any(isinstance(item, data_types) and values.identity(item) not in by_identity
        for item in input_values(inputs.values()))
    record['basis_complete'] = not unbound and record['basis_cut'] is not None
    claims = []
    shared_proof = {
        'subject_identity': record['value_identity'], 'output_name': name,
        'producer': method, 'basis': manifest,
        'input_uses': tuple(record.get('dependency_uses', ())),
        'assessment': getattr(value, 'assessment', None),
        'certificate_ids': record.get('trusted_validation_certificates', ()),
    }
    shared_ref = prepare_value(shared_proof, lease_id=lease_id) if len(applicable) > 1 else None
    for rule in applicable:
        coverage_proof = {}
        pending = explicit_by_rule.get(rule.ref)
        if pending is not None:
            coverage_proof = {'evaluation': pending.evaluation, 'domain_proof': pending.proof}
        if rule.kind in {'expected_coverage', 'coverage_evaluated'}:
            _, expectation, actual_members, grain, evaluation = coverage_candidate
            coverage_proof = dict(expectation=expectation, actual=actual_members, grain=grain, evaluation=evaluation)
        specific_proof = {**coverage_proof, 'rule': rule.ref, 'scope': rule.scope}
        proof = (prepare_value(specific_proof, lease_id=lease_id, shared_ref=shared_ref)
            if shared_ref is not None else
            prepare_value({**shared_proof, **specific_proof}, lease_id=lease_id))
        if proof is None:
            continue
        assumptions = (pending.evaluation.assumptions if pending is not None else
            tuple(getattr(value, 'semantics', {}).get('assumptions', ())) if isinstance(value, SourceDataset) else ())
        outcome = pending.evaluation.outcome if pending is not None else 'conditional' if assumptions else 'pass'
        claim = QualificationClaim(rule.kind,
            QualificationSubject(record['value_identity'], pending_member=name),
            pending.evaluation.scope if pending is not None else rule.scope, rule.ref, manifest_identity,
            outcome, proof, assumptions)
        if not rule.permits(claim, method):
            raise StratboxValueError('qualification.producer_not_competent')
        claims.append(claim)
    record['qualification_claims'] = tuple(claims)
    if any(not any(claim.kind == 'source_attribution' and claim.scope == use.relevant_scope
            for claim in claims) for use in source_assets):
        raise StratboxValueError('qualification.producer_not_competent')
    if any(claim.kind in {'scientific_derivation', 'calculation_applicability'} for claim in claims):
        record['required_input_qualifications'] = tuple(dict.fromkeys((*scientific_obligations, *native_obligations)))
    receipts = []
    for rule in applicable:
        for use in manifest.uses:
            if use.kind != 'data' and use.relevant_scope == rule.scope:
                receipts.append((use.subject_key, use.relevant_scope, rule.ref.identity))
    record['change_receipts'] = tuple(dict.fromkeys(receipts))
    from stratbox.core.execution.acceptance.products import qualify_product_record
    qualify_product_record(record, run=run, task=task, name=name, value=value,
        inputs=inputs, prepare_value=prepare_value, lease_id=lease_id)
