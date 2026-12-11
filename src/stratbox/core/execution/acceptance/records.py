"""Immutable acceptance manifests and exact input-use dependency bindings."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError

from dataclasses import replace

from stratbox.shared.data.source_context import SourceCoordinate, SourceUse
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.products import EncodedProduct
from stratbox.shared.data.materials.acquisition import FetchEvidence, ReadEvidence, RetainedRepresentation
from stratbox.shared.data.materials.attribution import IdentifiedMaterial
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
from stratbox.shared.data.datasets.models import SnapshotRef
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.state_evidence import AuthorityQuery
from stratbox.core.materials.references import evidence_reference


def _unique(values):
    return tuple(dict.fromkeys(values))


def accepted_record(values, persistent_authority, run, task, name, value, inputs, *, value_identity, basis, accepted_index):
    from stratbox.core.execution.values.owned import input_values
    command = task.spec.command
    inherited, dependencies = [], set()
    for previous in accepted_index.records:
        inherited.extend(previous['source_uses'])
        dependencies.update(previous.get('certificate_dependencies', ()))
    scope = accepted_index.evidence.select(value_identity) or accepted_index.evidence
    trusted = [use for use, qualified in scope.sources.values() if qualified]
    trusted_certificates = {key for key, qualified in scope.certificates.items() if qualified}
    certificates = tuple(getattr(value, 'validation_certificates', ()))
    certificate_ids = tuple(fingerprint(certificate) for certificate in certificates)
    certificate_identities = {id(certificate): identity for certificate, identity in zip(certificates, certificate_ids)}
    inherited_certificates = set(accepted_index.evidence.certificates)
    described_certificates = set()
    for item in input_values(inputs.values()):
        inherited.extend(getattr(item,'source_uses',()))
        if command.logical_output.authority == 'validation' and certificates:
            for certificate in getattr(item, 'validation_certificates', ()):
                if id(certificate) not in described_certificates:
                    described_certificates.add(id(certificate))
                    identity = certificate_identities.get(id(certificate))
                    inherited_certificates.add(fingerprint(certificate) if identity is None else identity)
    uses = list(getattr(value, 'source_uses', ()))
    physical = value.material if isinstance(value, IdentifiedMaterial) else value
    if isinstance(value, IdentifiedMaterial):
        uses.append(SourceUse(SourceCoordinate(value.claim.source_id,
            issue_id=value.claim.issue_id or None, asset_id=value.claim.asset_id,
            material_identity=value.identity), 'material', value.claim.attribution))
        if command.logical_output.authority == 'identification':
            evidence = inputs.get('evidence')
            provenance = accepted_index.single('evidence', values.identity(evidence)) if evidence is not None else None
            acquired = provenance and provenance.get('authority') in {'acquisition', 'delivered_acquisition'}
            retained = inputs.get('retained')
            replayed_acquisition = (isinstance(retained, RetainedRepresentation)
                and isinstance(retained.evidence, FetchEvidence) and retained.evidence_use is not None
                and retained.reference == physical and physical.effect_id is not None
                and retained.evidence.material_identity == physical.identity
                and any(query.kind == 'acquisition' and query.accepted_use == retained.evidence_use
                    and query.subject_identity == fingerprint(retained.evidence)
                    for query in getattr(task, 'authority_queries', {}).values()))
            competent = command.qualified_method
            if (acquired or replayed_acquisition) and competent:
                # Identification can preserve caller-supplied uses. Grant new
                # authority only to the exact claim the competent method has
                # checked; an unrelated "verified" use remains caller data.
                coordinate = SourceCoordinate(value.claim.source_id,
                    issue_id=value.claim.issue_id or None, asset_id=value.claim.asset_id,
                    material_identity=value.identity)
                qualifications = value.assessment.qualifications
                verified = value.claim.attribution == 'verified' and 'verified_source' in qualifications
                delivered = (provenance is not None and provenance.get('authority') == 'delivered_acquisition'
                    and value.claim.attribution == 'recognized' and 'filename_attribution' in qualifications)
                trusted.extend(use for use in uses if use.coordinate == coordinate
                    and use.evidence_ref in {None, 'sha256:' + value.identity.sha256}
                    and (verified and use.qualification == 'verified'
                         and use.input_role in {'publication_acquisition', 'material'}
                         or delivered and use.qualification == 'filename_attribution'
                         and use.input_role == 'delivered_material'))
    if not uses:
        uses.extend(inherited)
    source_id = getattr(value, 'source_id', None)
    acquisition = command.logical_output.authority in {'acquisition', 'delivered_acquisition'}
    if source_id and (acquisition or not uses):
        metadata = getattr(physical, 'metadata', {})
        identity = getattr(physical, 'identity', None)
        coordinate = SourceCoordinate(source_id,
            issue_id=getattr(value, 'issue_id', None) or metadata.get('issue_id') or None,
            asset_id=metadata.get('asset_id'), material_identity=identity if hasattr(identity, 'sha256') else None)
        # An accepted request can supply the source coordinate before there
        # are bytes. Its inherited use does not cover the acquired body.
        if not uses or (acquisition and coordinate.material_identity is not None
                        and not any(use.coordinate == coordinate for use in uses)):
            uses.append(SourceUse(coordinate, 'acquisition' if acquisition else 'result', 'observed'))
    uses, trusted = _unique(uses), _unique(trusted)
    if len(uses) > 10000 or len(trusted) > 10000:
        raise StratboxValueError('value.source_metadata_limit')
    from stratbox.shared.data.datasets.models import SourceDataset
    if isinstance(value, SourceDataset):
        from stratbox.shared.data.history import history_certificate_dependencies
        dependencies.update(history_certificate_dependencies(value))
    if command.logical_output.authority == 'validation' and certificates:
        from stratbox.shared.data.history import verify_history_certificates
        def authority(certificate):
            certificate_id = certificate_identities[id(certificate)]
            if certificate_id not in inherited_certificates:
                return True
            return accepted_index.verify(certificate, field='validation_certificates',
                persistent=lambda subject, ref: persistent_authority(AuthorityQuery(
                    'validation_certificate', certificate_id, accepted_use=ref)).authorized)
        if not all(authority(certificate) for certificate in certificates) or not verify_history_certificates(value, authority):
            raise StratboxValueError('validation.certificate_authority_or_binding_required')
        trusted_certificates.update(certificate_ids)
    record = {'id': fingerprint((run.run_id, task.spec.task_id, name, value_identity)),
            'value_identity': value_identity,
            'origin': (run.run_id, task.spec.scope_id, task.spec.task_id, name),
            'basis': basis, 'source_uses': uses, 'trusted_source_uses': trusted,
            'source_use_ids': tuple(fingerprint(use) for use in uses),
            'trusted_source_use_ids': tuple(fingerprint(use) for use in trusted),
            'produced_by': command.id, 'authority': command.logical_output.authority,
            'certificate_dependencies': tuple(sorted(dependencies)),
            'certificate_ids': certificate_ids,
            'trusted_validation_certificates': tuple(sorted(trusted_certificates.intersection(certificate_ids))),
            'validation_certificates': certificate_ids
                if command.logical_output.authority == 'validation' else (),
            'dependency_uses': tuple(dict.fromkeys((*(previous['accepted_use_ref']
                for previous in accepted_index.records if 'accepted_use_ref' in previous),
                *(query.accepted_use for query in getattr(task, 'authority_queries', {}).values())))),
            'authority_queries': tuple(query for _, query in sorted(getattr(task, 'authority_queries', {}).items())),
            'input_bindings': tuple({'input_name': input_name, 'accepted_use_ref': previous['accepted_use_ref'],
                'value_identity': previous.get('component_identity', previous['value_identity']),
                'field_path': previous.get('input_path', '')}
                for input_name, previous_records in accepted_index.inputs.items()
                for previous in previous_records if 'accepted_use_ref' in previous),
            'effect_ids': tuple(sorted(getattr(task, 'effect_ids', ())))}
    policy = command.logical_output
    record['producer_policy'] = {'kind': policy.kind, 'authority': policy.authority,
        'qualified_method': bool(command.qualified_method), 'input_name': policy.input_name,
        'output_names': policy.output_names, 'request_output': policy.request_output,
        'ignore_settings': policy.ignore_settings, 'ignore_target': policy.ignore_target,
        'neutral_parameters': policy.neutral_parameters,
        'qualification_producers': tuple(sorted(command.qualification_producers))}
    method = getattr(command, 'method', None)
    record['producer_method_identity'] = fingerprint(getattr(method, 'locator', str(method))) if method is not None else None
    target = getattr(command, 'target', None)
    if target is None:
        target = getattr(getattr(run, 'plan', None), 'target', None)
    record['producer_target_identity'] = fingerprint(target) if target is not None else None
    represented = (value.descriptor.get('value_identity') if isinstance(value, EncodedProduct)
        else value.identity if isinstance(value, SnapshotRef) else None)
    candidates = tuple(previous for previous in accepted_index.records
        if represented is not None and previous['value_identity'] == represented)
    if len(candidates) == 1:
        record['represents_accepted_id'] = candidates[0]['id']
        record['represents_value_identity'] = represented
    from stratbox.core.execution.acceptance.components import describe_components
    record['components'] = describe_components(values, value, record, scope)
    return record


def accepted_metadata(record, value, *, inputs, outputs):
    physical = value.material if isinstance(value, IdentifiedMaterial) else value
    reference = evidence_reference(physical)
    if isinstance(value,IdentifiedMaterial) and isinstance(reference,ImmutableMaterialRef):
        reference = replace(reference,source_uses=_unique((*reference.source_uses,*value.source_uses)),
            metadata={**dict(reference.metadata),'source_id':reference.source_id or value.claim.source_id,
                      'issue_id':value.claim.issue_id,'asset_id':value.claim.asset_id})
    evidence = outputs.get('evidence')
    request = outputs.get('request') or inputs.get('request')
    metadata = getattr(physical, 'metadata', {})
    source_id = getattr(value, 'source_id', None) or getattr(request, 'source_id', None)
    issue_id = getattr(value, 'issue_id', None) or metadata.get('issue_id')
    asset_id = metadata.get('asset_id')
    if record['source_uses']:
        first = record['source_uses'][0].coordinate
        source_id, issue_id, asset_id = source_id or first.source_id, issue_id or first.issue_id, asset_id or first.asset_id
    assessment = value if isinstance(value, Assessment) else getattr(value, 'assessment', None)
    if not isinstance(assessment, Assessment):
        assessment = outputs.get('assessment') if isinstance(outputs.get('assessment'), Assessment) else None
    if record.get('authority') == 'retention':
        # A content-addressed receipt retains its original logical provenance.
        # A new accepted consumer can carry a different qualification over the
        # same bytes; record that consumer's coverage without rewriting receipt.
        inherited_assessment = getattr(inputs.get('material'), 'assessment', None)
        if isinstance(inherited_assessment, Assessment):
            assessment = inherited_assessment
    effect_ids = tuple(dict.fromkeys(filter(None, (*record.get('effect_ids', ()),
        getattr(physical, 'effect_id', None), getattr(value, 'effect_id', None)))))
    result = {'accepted_value_id':record['id'], 'value_identity':record['value_identity'],
        'output_authority_epoch':2, 'producer_authority':record['authority'],
        'producer_action_id':record['produced_by'],
        'producer_policy':record.get('producer_policy'),
        'producer_method_identity':record.get('producer_method_identity'),
        'producer_target_identity':record.get('producer_target_identity'),
        'value_kind':type(value).__module__ + ':' + type(value).__qualname__,
        'basis_manifest':record.get('basis_manifest'),
        'basis_complete':record.get('basis_complete', False),
        'basis_cut':record.get('basis_cut'),
        'basis_role':record.get('basis_role', 'data'),
        'qualification_claims':record.get('qualification_claims', ()),
        'required_input_qualifications':record.get('required_input_qualifications', ()),
        'change_receipts':record.get('change_receipts', ()),
        'processing_basis':record['basis'], 'source_uses':record['source_uses'],
        'trusted_source_uses':record['trusted_source_uses'],
        'trusted_validation_certificates':record.get('trusted_validation_certificates', ()),
        'certificate_ids':record['validation_certificates'], 'assessment':assessment,
        'certificate_dependencies':record.get('certificate_dependencies', ()),
        'dependency_uses':record.get('dependency_uses', ()),
        'authority_queries':record.get('authority_queries', ()),
        'input_bindings':record.get('input_bindings', ()),
        'component_bindings':tuple({'value_identity': identity,
            'source_use_ids': component['source_use_ids'],
            'trusted_source_use_ids': component['trusted_source_use_ids'],
            'trusted_source_uses': component['trusted_source_uses'],
            'certificate_ids': component['certificate_ids'],
            'trusted_validation_certificates': component['trusted_validation_certificates']}
            for identity, component in record.get('components', {}).items()),
        'retained_reference':reference, 'persistent':reference is not None,
        'effect_ids':effect_ids, 'source_id':source_id, 'issue_id':issue_id, 'asset_id':asset_id,
        'selection_identity':fingerprint(inputs['query']) if 'query' in inputs else None}
    if isinstance(value, EncodedProduct):
        result['represents_value_identity'] = value.descriptor.get('value_identity')
    from stratbox.shared.data.product_lifecycle import ProductEdition
    if isinstance(value, ProductEdition):
        from stratbox.core.storage.evidence.products import edition_selectors
        result['product_edition'] = edition_selectors(value)
    if 'represents_accepted_id' in record:
        result.update(represents_accepted_id=record['represents_accepted_id'],
            represents_value_identity=record['represents_value_identity'])
    if isinstance(value,(FetchEvidence,ReadEvidence)) and record.get('authority') in {'acquisition', 'delivered_acquisition'}:
        result['acquisition_evidence_id'] = record['value_identity']
    receipt_value = getattr(value, 'value', None)
    destination = getattr(receipt_value, 'destination', None)
    if destination is not None:
        result['destination_identity'] = fingerprint((getattr(receipt_value, 'provider_scope', None), destination))
    if source_id and isinstance(evidence, (FetchEvidence, ReadEvidence)):
        result['observation'] = {'source_id':source_id,'issue_id':issue_id,'asset_id':asset_id,
            'observation_id':getattr(evidence,'observation_id',None) or fingerprint(evidence),
            'observed_at':evidence.observed_at,
            'comparison_scope':fingerprint((source_id,issue_id,asset_id)),
            'evidence_identity':fingerprint(evidence),'material_identity':evidence.material_identity,
            'representation_identity':getattr(evidence,'representation_identity',None),
            'retained_reference':reference,'acquisition_evidence':evidence}
        result['observation_ref'] = result['observation']['observation_id']
    return result
