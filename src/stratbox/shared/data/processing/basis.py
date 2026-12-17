"""Processing basis semantic contracts."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError

from collections.abc import Mapping
from dataclasses import dataclass, field, fields, is_dataclass, replace
import re
from decimal import Decimal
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
from stratbox.shared.data.qualifications.models import ScopeRef
from stratbox.shared.data.state_evidence import AcceptedUseRef, ObjectRef




def processing_input_identity(value, *, max_nodes=5000000, max_depth=64):
    """Content and semantic context, independent of a polling attempt.

    Only known carriers and scientific values receive this normalization.
    Unknown objects retain their complete canonical identity. This is a work
    comparison key, never a substitute for accepted provenance or availability.
    """
    return _processing_identity(value, max_nodes=max_nodes, max_depth=max_depth)


def _processing_identity(value, *, max_nodes=5000000, max_depth=64, sealed_identity=None):
    """Reuse a private sealed root's exact digest only for an unchanged basis."""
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
        if item is None or type(item) in (str, int, bool, float, bytes, Decimal):
            return item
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
    basis = normalized(value)
    if sealed_identity is not None and basis is value:
        return sealed_identity
    return fingerprint(basis)


def processing_basis(inputs, *, action_id, method, settings, parameters, build_identity,
                     _input_identity=processing_input_identity):
    """Return a three-part work-comparison key for one bound command.

    This key includes build provenance for conservative execution caching. It
    never establishes actual consumption, scientific authority or currentness;
    those decisions use the exact committed ``BasisManifest`` and proof.
    """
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


BASIS_KINDS = frozenset({
    'data', 'method', 'semantic_rule', 'calendar', 'reference', 'selection',
    'revision_policy', 'format_profile', 'rendering_profile', 'source_asset',
    'product_definition', 'product_composition',
})

_SOURCE_ASSET_ROLE = 'source_asset:'
_MEDIA_TYPE = re.compile(r'[a-z0-9][a-z0-9!#$&^_.+-]*/[a-z0-9][a-z0-9!#$&^_.+-]*\Z', re.ASCII)


def _source_representation(value):
    if type(value) is not str or len(value) > 256:
        raise StratboxValueError('source.asset_representation_unqualified')
    value = value.partition(';')[0].strip().lower()
    if value in {'', '*/*', 'unknown', 'binary/octet-stream'}:
        value = 'application/octet-stream'
    if not _MEDIA_TYPE.fullmatch(value):
        raise StratboxValueError('source.asset_representation_unqualified')
    return value


def source_asset_representation(use):
    """Read the declared physical representation from an exact asset basis."""
    if (not isinstance(use, BasisUse) or use.kind != 'source_asset'
            or not use.role.startswith(_SOURCE_ASSET_ROLE)):
        raise StratboxValueError('source.asset_basis_unqualified')
    representation = _source_representation(use.role[len(_SOURCE_ASSET_ROLE):])
    if use.role != _SOURCE_ASSET_ROLE + representation:
        raise StratboxValueError('source.asset_representation_unqualified')
    return representation


def source_asset_basis(use, *, representation, scope=None):
    """Describe observed source-asset content without asserting revision order.

    The logical coordinate and representation identify a source asset. Exact
    bytes identify its observed content. The original typed coordinate remains
    in the canonical trusted source-use witness. This pure helper supplies no
    attribution authority: admission verifies that witness and its competent
    source-attribution claim within the same accepted occurrence.

    A generic media type names an explicitly unknown representation namespace;
    it establishes neither format equivalence nor an official revision order.
    """
    from stratbox.shared.data.source_context import SourceCoordinate, SourceUse
    from stratbox.shared.identity import ByteIdentity
    if not isinstance(use, SourceUse):
        raise StratboxValueError('source.asset_basis_unqualified')
    coordinate = use.coordinate
    if (not coordinate.source_id or not coordinate.asset_id
            or not isinstance(coordinate.material_identity, ByteIdentity)):
        raise StratboxValueError('source.asset_basis_unqualified')
    representation = _source_representation(representation)
    scope = scope if scope is not None else ScopeRef('source', coordinate.source_id)
    if not isinstance(scope, ScopeRef) or scope.kind != 'source' or scope.key != coordinate.source_id:
        raise StratboxValueError('source.asset_scope_mismatch')
    logical = SourceCoordinate(source_id=coordinate.source_id, family_id=coordinate.family_id,
        source_group_id=coordinate.source_group_id, issue_id=coordinate.issue_id, asset_id=coordinate.asset_id)
    key = BasisKey('source_asset', fingerprint(('source_asset', logical, representation)))
    return BasisUse('source_asset', key, fingerprint(coordinate.material_identity),
        _SOURCE_ASSET_ROLE + representation, scope)


@dataclass(frozen=True, slots=True)
class BasisKey:
    """Logical family and scope owner, distinct from an immutable edition."""
    __semantic_type_id__ = 'data.basis_key'
    kind: str
    key: str

    def __post_init__(self):
        if self.kind not in BASIS_KINDS or not isinstance(self.key, str) or not 0 < len(self.key) <= 4096:
            raise StratboxValueError('processing.basis_key_invalid')


@dataclass(frozen=True, slots=True)
class BasisUse:
    """An exact consumed dependency; admission verifies its competence."""
    __semantic_type_id__ = 'data.basis_use'
    kind: str
    subject_key: BasisKey
    exact_identity: str
    role: str
    relevant_scope: ScopeRef
    accepted_use: AcceptedUseRef | None = None
    proof_ref: ObjectRef | None = None

    def __post_init__(self):
        from stratbox.shared.data.qualifications import ScopeRef
        from stratbox.shared.data.state_evidence import AcceptedUseRef, ObjectRef
        if (self.kind not in BASIS_KINDS or not isinstance(self.subject_key, BasisKey)
                or self.subject_key.kind != self.kind
                or any(not isinstance(value, str) or not 0 < len(value) <= 4096
                       for value in (self.exact_identity, self.role))
                or not isinstance(self.relevant_scope, ScopeRef)
                or self.accepted_use is not None and not isinstance(self.accepted_use, AcceptedUseRef)
                or self.proof_ref is not None and not isinstance(self.proof_ref, ObjectRef)
                or self.kind == 'data' and (self.accepted_use is None
                    or self.accepted_use.value_identity != self.exact_identity)
                or self.kind != 'data' and self.accepted_use is not None):
            raise StratboxValueError('processing.basis_use_invalid')

    @property
    def identity(self):
        return fingerprint(self)


MAX_BASIS_USES = 20000


@dataclass(frozen=True, slots=True)
class BasisManifest:
    """The selected exact basis vector, with build provenance kept separate.

    A caller-created manifest is a candidate. The executor seals static choices,
    records actual consumption, verifies data occurrences and commits it with
    the result. A manifest hash on its own grants no consumption authority.
    """
    __semantic_type_id__ = 'data.basis_manifest'
    uses: tuple[BasisUse, ...]
    build_identity: str | None = None

    def __post_init__(self):
        if not isinstance(self.uses, (tuple, list)) or len(self.uses) > MAX_BASIS_USES:
            raise StratboxValueError('processing.basis_manifest_invalid')
        uses = tuple(self.uses)
        if (len(uses) > MAX_BASIS_USES or any(not isinstance(item, BasisUse) for item in uses)
                or len({item.identity for item in uses}) != len(uses)
                or self.build_identity is not None and (not isinstance(self.build_identity, str)
                    or not 0 < len(self.build_identity) <= 4096)):
            raise StratboxValueError('processing.basis_manifest_invalid')
        # Equal logical keys with different identities are legitimate only when
        # role/scope are different; ambiguity within one consumed role is not.
        keys = [(item.subject_key, item.role, item.relevant_scope.identity) for item in uses]
        if len(set(keys)) != len(keys):
            raise StratboxValueError('processing.basis_manifest_conflict')
        object.__setattr__(self, 'uses', tuple(sorted(uses, key=lambda item: item.identity)))

    @property
    def identity(self):
        """Semantic identity excludes the unrelated package build."""
        return fingerprint(('consumed_semantic_basis', self.uses))

    @property
    def provenance_identity(self):
        return fingerprint(self)


def basis_types():
    return (BasisKey, BasisUse, BasisManifest)
