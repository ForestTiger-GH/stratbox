"""Processing basis semantic contracts."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError

from collections.abc import Mapping
from dataclasses import dataclass, field, fields, is_dataclass, replace
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.dbf import DbfEvidence
from stratbox.shared.data.history.models import ValidationCertificate
from stratbox.shared.data.materials.acquisition import FetchEvidence
from stratbox.shared.data.materials.acquisition import ReadEvidence
from stratbox.shared.data.materials.acquisition import RequestSpec
from stratbox.shared.data.materials.acquisition import RetainedRepresentation
from stratbox.shared.data.materials.acquisition import representation_identity
from stratbox.shared.data.materials.attribution import IdentifiedMaterial
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.materials.carriers import StagedMaterialRef
from stratbox.shared.data.materials.inspection import MaterialInspection
from stratbox.shared.data.physical import DocumentEvidence
from stratbox.shared.data.physical import JsonEvidence
from stratbox.shared.data.physical import TableEvidenceSet
from stratbox.shared.data.physical import WorkbookEvidence
from stratbox.shared.data.products import EncodedProduct
from stratbox.shared.data.products import View




def processing_input_identity(value, *, max_nodes=5000000, max_depth=64):
    """Content and semantic context, independent of a polling attempt.

    Only known carriers and scientific values receive this normalization.
    Unknown objects retain their complete canonical identity. This is a work
    comparison key, never a substitute for accepted provenance or availability.
    """
    from dataclasses import fields, replace
    from stratbox.shared.data.source_context import SourceUse
    from stratbox.shared.data.history import ValidationCertificate
    from stratbox.shared.data.materials.carriers import StagedMaterialRef
    from stratbox.shared.data.materials.inspection import MaterialInspection
    from stratbox.shared.data.materials.acquisition import RetainedRepresentation, representation_identity
    from stratbox.shared.data.materials.carriers import Material, ImmutableMaterialRef
    from stratbox.shared.data.materials.attribution import IdentifiedMaterial
    from stratbox.shared.data.materials.acquisition import RequestSpec, FetchEvidence, ReadEvidence
    from stratbox.shared.data.datasets.models import SourceDataset
    from stratbox.shared.data.physical import WorkbookEvidence, JsonEvidence, DocumentEvidence, TableEvidenceSet
    from stratbox.shared.data.dbf import DbfEvidence
    from stratbox.shared.data.products import View, EncodedProduct
    if (type(max_nodes) is not int or max_nodes < 1 or type(max_depth) is not int or max_depth < 1):
        raise StratboxValueError('processing.identity_limits_invalid')
    visited = 0
    physical_types = (WorkbookEvidence, JsonEvidence, DbfEvidence, DocumentEvidence, TableEvidenceSet)

    def normalized(item, depth=0):
        nonlocal visited
        visited += 1
        if visited > max_nodes or depth > max_depth:
            raise StratboxValueError('processing.identity_limit')
        def child(part):
            return normalized(part, depth + 1)
        if isinstance(item, SourceUse):
            return ('source_use', item.coordinate, item.input_role, item.qualification)
        def uses(values):
            normalized_uses = {fingerprint(child(use)): child(use) for use in values}
            return tuple(normalized_uses[key] for key in sorted(normalized_uses))
        if isinstance(item, IdentifiedMaterial):
            carrier = item.material
            all_uses = (*getattr(carrier, 'source_uses', ()), *item.source_uses)
            if isinstance(carrier, (Material, ImmutableMaterialRef, StagedMaterialRef)):
                carrier = replace(carrier, source_uses=())
            return ('identified_material', child(carrier), item.claim,
                    child(item.assessment), uses(all_uses))
        if isinstance(item, (Material, ImmutableMaterialRef, StagedMaterialRef)):
            metadata = {key: part for key, part in item.metadata.items()
                        if key not in {'url', 'role', 'discovery', 'media_type', 'charset', 'source_id'}}
            return ('material_content', item.identity, item.media_type, item.source_id,
                    item.charset, child(metadata), uses(item.source_uses), child(getattr(item, 'assessment', None)))
        if isinstance(item, FetchEvidence):
            headers = {str(key).lower(): part for key, part in item.headers.items()
                       if str(key).lower() in {'content-type', 'content-encoding'}}
            return ('fetch_qualification', item.material_identity, item.representation_identity,
                item.effective_locator, item.observed_origin_assurance, item.transport_assurance,
                item.actual_target_identity, item.logical_target_identity, child(headers))
        if isinstance(item, RequestSpec):
            return ('request_representation', representation_identity(item), item.source_id,
                    item.max_bytes, child(item.metadata))
        if isinstance(item, ReadEvidence):
            return ('read_qualification', item.material_identity, item.location,
                    item.provider_scope, item.assurance)
        if isinstance(item, RetainedRepresentation):
            return ('retained_representation', child(item.reference), item.representation_identity,
                    item.assurance, child(item.evidence))
        if isinstance(item, MaterialInspection):
            return ('material_inspection', item.material_identity, item.format, item.media_type,
                    item.qualifications, item.findings, child(item.metadata))
        if isinstance(item, ValidationCertificate):
            # Rows and semantic binding live in the normalized dataset itself;
            # the certificate additionally names the exact competent rules.
            return ('validation_certificate', item.rule_id, item.method_identity,
                item.build_identity, item.source_id, item.issue_id, item.material_identities,
                item.coordinates, child(item.assessment), item.row_identities, item.semantics_identity)
        if isinstance(item, SourceDataset):
            return ('source_dataset', type(item).__qualname__, item.source_id, item.issue_id,
                child(item.rows), child(item.semantics), child(item.assessment),
                uses(item.source_uses), child(item.validation_certificates), child(item.history_membership))
        if isinstance(item, physical_types):
            return (type(item).__qualname__, tuple((field.name, child(getattr(item, field.name)))
                for field in fields(item)))
        if isinstance(item, View):
            return ('view', child(item.value), child(item.settings), uses(item.source_uses), child(item.assessment))
        if isinstance(item, EncodedProduct):
            return ('encoded_product', item.identity, item.media_type,
                    child(item.descriptor), uses(item.source_uses), child(item.assessment))
        if (type(item).__module__.startswith('pandas')
                and hasattr(item, 'columns') and hasattr(item, 'itertuples')):
            # A work key is not a portable-frame codec. Admitted object cells
            # may contain owned lists/mappings; include their exact contents
            # recursively instead of requiring scalar-only serialization.
            from stratbox.shared.data.codecs.frames import _axis_value, _dtype_value
            rows = tuple(tuple(child(cell) for cell in row)
                         for row in item.itertuples(index=False, name=None)) if len(item.columns) else tuple(() for _ in item.index)
            return ('dataframe', _axis_value(item.columns), _axis_value(item.index),
                    tuple(_dtype_value(dtype) for dtype in item.dtypes), rows)
        if isinstance(item, Mapping):
            return {key: child(part) for key, part in item.items()}
        if isinstance(item, (tuple, list)):
            return tuple(child(part) for part in item)
        if isinstance(item, (set, frozenset)):
            return ('unordered', tuple(sorted(fingerprint(child(part)) for part in item)))
        # Canonical fingerprinting includes all fields of other typed values,
        # including explicit clocks for a pure time-dependent assessment.
        return item
    return fingerprint(normalized(value))


def processing_basis(inputs, *, action_id, method, settings, parameters, build_identity,
                     _input_identity=processing_input_identity):
    """Return the same three-part basis emitted for a bound command result."""
    locator = getattr(method, 'locator', method)
    if not all(isinstance(value, str) and value for value in (action_id, locator, build_identity)):
        raise StratboxValueError('processing.bound_command_required')
    if not isinstance(inputs, Mapping) or not isinstance(parameters, Mapping):
        raise StratboxValueError('processing.named_inputs_required')
    return (fingerprint(('named_processing_inputs', tuple(sorted(
                (name, _input_identity(value)) for name, value in inputs.items())))),
            fingerprint((action_id, locator, settings, parameters)), build_identity)


def retained_reference_identity(reference):
    """Physical reference matching excludes incidental lineage/metadata fields."""
    return fingerprint((type(reference).__name__, getattr(reference, 'provider_id', None),
        getattr(reference, 'provider_scope', None), getattr(reference, 'location', getattr(reference, 'snapshot_id', None)),
        getattr(reference, 'identity', None), getattr(reference, 'effect_id', None)))
