"""Bounded accepted-value metadata for journal replay and authority checks.

The journal contains identities and qualified references, never native tables,
temporary tokens, request credentials, or complete input/output payloads.
"""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError

from dataclasses import replace

from stratbox.shared.data.source_context import SourceCoordinate, SourceUse
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.products import EncodedProduct
from stratbox.shared.data.materials.acquisition import FetchEvidence, ReadEvidence
from stratbox.shared.data.materials.attribution import IdentifiedMaterial
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
from stratbox.shared.data.datasets.models import SnapshotRef
from stratbox.shared.data.codecs.identity import fingerprint


def _unique(values):
    return tuple(dict.fromkeys(values))


def accepted_record(values, source_state, run, task, name, value, inputs, *, value_identity, basis, accepted_index):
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
    inherited_certificates = set(accepted_index.evidence.certificates)
    described_certificates = set()
    for item in input_values(inputs.values()):
        inherited.extend(getattr(item,'source_uses',()))
        if command.logical_output.authority == 'validation' and certificates:
            for certificate in getattr(item, 'validation_certificates', ()):
                if id(certificate) not in described_certificates:
                    described_certificates.add(id(certificate))
                    inherited_certificates.add(fingerprint(certificate))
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
            competent = command.qualified_method
            if acquired and competent:
                # Identification can preserve caller-supplied uses. Grant new
                # authority only to the exact claim the competent method has
                # checked; an unrelated "verified" use remains caller data.
                coordinate = SourceCoordinate(value.claim.source_id,
                    issue_id=value.claim.issue_id or None, asset_id=value.claim.asset_id,
                    material_identity=value.identity)
                qualifications = value.assessment.qualifications
                verified = value.claim.attribution == 'verified' and 'verified_source' in qualifications
                delivered = (provenance.get('authority') == 'delivered_acquisition'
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
    if source_id and not uses:
        metadata = getattr(physical, 'metadata', {})
        uses.append(SourceUse(SourceCoordinate(source_id,
            issue_id=getattr(value, 'issue_id', None) or metadata.get('issue_id') or None,
            asset_id=metadata.get('asset_id'), material_identity=getattr(physical, 'identity', None)
                if hasattr(getattr(physical, 'identity', None), 'sha256') else None),
            'acquisition' if command.logical_output.authority in {'acquisition', 'delivered_acquisition'} else 'result',
            'observed'))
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
            certificate_id = fingerprint(certificate)
            if certificate_id not in inherited_certificates:
                return True
            checker = getattr(source_state, 'has_validation_certificate', None)
            return accepted_index.verify(certificate, field='validation_certificates', persistent=checker)
        if not all(authority(certificate) for certificate in certificates) or not verify_history_certificates(value, authority):
            raise StratboxValueError('validation.certificate_authority_or_binding_required')
        trusted_certificates.update(fingerprint(certificate) for certificate in certificates)
    certificate_ids = tuple(fingerprint(certificate) for certificate in certificates)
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
                if command.logical_output.authority == 'validation' else ()}
    from stratbox.core.execution.acceptance.components import describe_components
    record['components'] = describe_components(values, value, record, scope)
    return record


def compact_reference(value):
    """Keep immutable physical authority while omitting arbitrary metadata."""
    if isinstance(value, ImmutableMaterialRef):
        admitted = {'source_id','issue_id','asset_id','filename','member','media_type','charset','format'}
        metadata = {key: item for key, item in value.metadata.items()
                    if key in admitted and (item is None or isinstance(item, (str, int, bool)))}
        from urllib.parse import urlsplit
        lineage = []
        for item in value.lineage:
            if isinstance(item, FetchEvidence):
                headers = {str(k).lower():v for k,v in item.headers.items()
                    if str(k).lower() in {'content-type','etag','last-modified','vary'}
                    and isinstance(v,str) and len(v) <= 8192 and not any(ord(c) < 32 for c in v)}
                parts = urlsplit(item.effective_locator or '')
                safe = 'https://' + parts.hostname + '/' if parts.scheme == 'https' and parts.hostname else None
                lineage.append(replace(item, headers=headers, effective_locator=safe))
            elif isinstance(item, ReadEvidence):
                lineage.append(item)
        return replace(value, metadata=metadata, lineage=tuple(lineage[-2:]))
    return value if isinstance(value, SnapshotRef) else None


def accepted_fact(record, value, *, inputs, outputs):
    physical = value.material if isinstance(value, IdentifiedMaterial) else value
    reference = compact_reference(physical)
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
    effect_ids = tuple(dict.fromkeys(filter(None, (
        getattr(physical, 'effect_id', None), getattr(value, 'effect_id', None)))))
    result = {'accepted_value_id':record['id'], 'value_identity':record['value_identity'],
        'output_authority_epoch':1, 'producer_authority':record['authority'],
        'producer_action_id':record['produced_by'],
        'value_kind':type(value).__module__ + ':' + type(value).__qualname__,
        'processing_basis':record['basis'], 'source_uses':record['source_uses'],
        'trusted_source_uses':record['trusted_source_uses'],
        'certificate_ids':record['validation_certificates'], 'assessment':assessment,
        'certificate_dependencies':record.get('certificate_dependencies', ()),
        'retained_reference':reference, 'persistent':reference is not None,
        'effect_ids':effect_ids, 'source_id':source_id, 'issue_id':issue_id, 'asset_id':asset_id,
        'selection_identity':fingerprint(inputs['query']) if 'query' in inputs else None}
    if isinstance(value, EncodedProduct):
        result['represents_value_identity'] = value.descriptor.get('value_identity')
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
