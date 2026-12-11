"""Strict semantic ports and factual source requirements, without schema releases."""
from stratbox.shared.errors import StratboxTypeError, StratboxValueError
from dataclasses import dataclass, field
from collections.abc import Mapping
from stratbox.actions.model.immutable import freeze
from stratbox.shared.errors.context import reference_context, safe_reference


def projection_path(path):
    """Validate named fields and canonical nonnegative sequence indices."""
    if not isinstance(path, str) or path and any(
            not ((part.isidentifier() and not part.startswith('_'))
                 or (part.isascii() and part.isdecimal() and (part == '0' or part[0] != '0')))
            for part in path.split('.')):
        raise StratboxValueError('predicate.invalid_path')
    return path


def field(value, path):
    for part in path.split('.') if path else ():
        if isinstance(value, Mapping):
            value = value[part]
        elif isinstance(value, (tuple, list)) and part.isascii() and part.isdecimal():
            value = value[int(part)]
        else:
            value = getattr(value, part)
    return value

@dataclass(frozen=True, slots=True)
class SemanticPredicate:
    path: str = ''
    operator: str = 'nonempty'
    expected: object = None
    code: str = 'acceptance.predicate'

    def __post_init__(self):
        if self.operator not in {'nonempty', 'equals', 'one_of', 'minimum', 'maximum', 'contains'}:
            raise StratboxValueError('predicate.invalid_operator')
        projection_path(self.path)
        object.__setattr__(self, 'expected', freeze(self.expected))

    def accepts(self, value):
        try:
            actual = field(value, self.path)
            if self.operator == 'nonempty': return actual is not None and bool(actual)
            if self.operator == 'equals': return actual == self.expected
            if self.operator == 'one_of': return actual in self.expected
            if self.operator == 'minimum': return actual >= self.expected
            if self.operator == 'maximum': return actual <= self.expected
            return self.expected in actual
        except (KeyError, AttributeError, IndexError, TypeError, ValueError):
            return False

@dataclass(frozen=True, slots=True)
class SourceRequirement:
    series_ids: frozenset[str] = frozenset()
    issue_id: str | None = None
    attribution: str = 'identified'
    family_ids: frozenset[str] = frozenset()
    source_group_ids: frozenset[str] = frozenset()
    input_role: str | None = None
    qualifications: frozenset[str] = frozenset()
    asset_id: str | None = None
    material_identity: object = None
    layout_identity: str | None = None
    semantic_identity: str | None = None
    evidence_ref: str | None = None
    require_evidence: bool = True
    allow_additional_sources: bool = True
    declared_relations: tuple[tuple[str, str, str], ...] = ()

    def __post_init__(self):
        for name in ('series_ids', 'family_ids', 'source_group_ids', 'qualifications'):
            object.__setattr__(self, name, frozenset(getattr(self, name)))
            if any(not isinstance(item,str) or not item for item in getattr(self,name)):
                raise StratboxTypeError('source.invalid_requirement')
        if self.attribution not in {'identified', 'asserted', 'optional'}:
            raise StratboxValueError('source.invalid_attribution')
        if any(type(getattr(self,name)) is not bool for name in ('require_evidence','allow_additional_sources')):
            raise StratboxTypeError('source.boolean_policy_required')
        relations = tuple(tuple(item) for item in self.declared_relations)
        if any(len(item) != 3 or any(not isinstance(x, str) or not x for x in item) for item in relations):
            raise StratboxValueError('source.invalid_declared_relation')
        object.__setattr__(self, 'declared_relations', relations)

    def validate(self, value):
        if isinstance(value, tuple):
            for item in value:
                self.validate(item)
            return value
        from stratbox.shared.data.products import View
        if isinstance(value, View):
            return self.validate(value.value)
        from stratbox.shared.data.materials.attribution import (
            IdentifiedMaterial, resolve_material_semantics,
        )
        semantic = resolve_material_semantics(value, required=False)
        source = getattr(value, 'source_id', getattr(value, 'series_id', None))
        issue = getattr(value, 'issue_id', None)
        claim = semantic.attribution if semantic is not None else None
        material = semantic.carrier if semantic is not None else None
        physical_source = material.source_id if material is not None else None
        metadata = semantic.metadata if semantic is not None else getattr(value, 'metadata', {})
        asset = metadata.get('container_asset_id') or (claim.asset_id if claim is not None else None) or metadata.get('asset_id')
        related = any(physical_source == feed and asset == member and series in self.series_ids
                      for feed, member, series in self.declared_relations)
        uses = semantic.source_uses if semantic is not None else tuple(getattr(value, 'source_uses', ()))
        def evidence_context(**extra):
            return {
                **reference_context(carrier_kind=type(value).__name__, source_ref=source,
                    physical_source_ref=physical_source, issue_ref=issue,
                    claim_issue_ref=claim.issue_id if claim is not None else None,
                    expected_issue_ref=self.issue_id, input_role=self.input_role),
                'expected_series': tuple(safe_reference(item) for item in sorted(self.series_ids)[:16]),
                'required_qualifications': tuple(safe_reference(item) for item in sorted(self.qualifications)[:16]),
                'qualification_count': len(self.qualifications), 'source_use_count': len(uses),
                **extra,
            }

        if claim is not None:
            if source is not None and source != claim.source_id and not related:
                raise StratboxValueError('source.context_conflict', context=evidence_context())
            if issue and claim.issue_id and issue != claim.issue_id:
                raise StratboxValueError('source.issue_conflict', context=evidence_context())
            source, issue = claim.source_id, claim.issue_id
        elif source is None and semantic is not None:
            source = semantic.source_id
        if not issue:
            issue = metadata.get('issue_id')
        if material is not None:
            if self.series_ids and physical_source is not None and physical_source not in self.series_ids and not related:
                raise StratboxValueError('source.context_conflict', context=evidence_context())
            if claim is not None and physical_source is not None and physical_source != claim.source_id and not related:
                raise StratboxValueError('source.context_conflict', context=evidence_context())
        if self.series_ids and source is not None and source not in self.series_ids and not related:
            raise StratboxValueError('source.context_conflict', context=evidence_context())
        if self.series_ids and source is None and self.attribution == 'identified' and not uses:
            raise StratboxValueError('source.attribution_required', context=evidence_context())
        if self.issue_id and issue != self.issue_id and (issue or not uses):
            raise StratboxValueError('source.issue_conflict', context=evidence_context())
        # Physical wrappers and semantic datasets use the same actual source
        # relations. An asserted label alone cannot establish qualified origin.
        if uses or semantic is None and hasattr(value, 'source_uses'):
            from stratbox.shared.data.source_context import SourceUse
            if any(not isinstance(use, SourceUse) for use in uses):
                raise StratboxTypeError('source.typed_uses_required')
            if not uses and self.attribution == 'optional':
                return value
            matches = [use for use in uses if self._matches(use)]
            if not matches:
                raise StratboxValueError('source.qualified_use_required', context=evidence_context())
            if not self.allow_additional_sources and any(not self._matches(use) for use in uses):
                raise StratboxValueError('source.undeclared_use', context=evidence_context())
            return value
        if claim is not None and self.attribution == 'identified' and claim.attribution not in {'recognized', 'verified', 'identified'}:
            raise StratboxValueError('source.identified_attribution_required', context=evidence_context())
        if self.require_evidence and semantic is None:
            raise StratboxValueError('source.evidence_required',
                context=evidence_context(missing_basis='typed_material_semantics'))
        if any((self.family_ids, self.source_group_ids, self.input_role,
                self.qualifications, self.material_identity, self.layout_identity,
                self.semantic_identity, self.evidence_ref, self.asset_id)):
            raise StratboxValueError('source.qualified_use_required', context=evidence_context())
        return value

    def _matches(self, use):
        coordinate = use.coordinate
        for names, actual in ((self.series_ids, coordinate.source_id),
                              (self.family_ids, coordinate.family_id),
                              (self.source_group_ids, coordinate.source_group_id)):
            if names and actual not in names:
                related = names is self.series_ids and any(
                    coordinate.source_id == feed and coordinate.asset_id == asset and series in names
                    for feed,asset,series in self.declared_relations)
                if not related: return False
        for name in ('issue_id', 'asset_id', 'material_identity', 'layout_identity', 'semantic_identity'):
            required = getattr(self, name)
            if required is not None and getattr(coordinate, name) != required: return False
        if self.input_role and use.input_role != self.input_role: return False
        if self.qualifications and use.qualification not in self.qualifications: return False
        if self.evidence_ref and use.evidence_ref != self.evidence_ref: return False
        if self.attribution == 'identified' and use.qualification not in {
                'identified', 'recognized', 'verified', 'domain_validated',
                'caller_supplied_exact_material_rules', 'reviewed_layout',
                'caller_reviewed_exact_original'}: return False
        if self.require_evidence and coordinate.material_identity is None and use.evidence_ref is None:
            return False
        return True

    def accepts_declaration(self, supplied):
        if supplied is None: return False
        if self.declared_relations and not set(supplied.declared_relations) <= set(self.declared_relations):
            return False
        for name in ('series_ids', 'family_ids', 'source_group_ids'):
            required, actual = getattr(self, name), getattr(supplied, name)
            if required and (not actual or not actual <= required): return False
        for name in ('issue_id', 'asset_id', 'input_role', 'material_identity',
                     'layout_identity', 'semantic_identity', 'evidence_ref'):
            required = getattr(self, name)
            if required is not None and getattr(supplied, name) != required: return False
        if self.qualifications and (not supplied.qualifications or not supplied.qualifications <= self.qualifications): return False
        if self.attribution == 'identified' and supplied.attribution != 'identified': return False
        if self.require_evidence and not supplied.require_evidence: return False
        if not self.allow_additional_sources and supplied.allow_additional_sources: return False
        return True

@dataclass(frozen=True, slots=True)
class PortContract:
    type_id: str
    value_type: type | tuple[type, ...] = object
    role: str | None = None
    required: bool = True
    source: SourceRequirement | None = None
    predicates: tuple[SemanticPredicate, ...] = ()
    outcomes: frozenset[str] = frozenset({'succeeded'})
    alternatives: frozenset[str] = frozenset()
    qualifications: frozenset[str] = frozenset()
    expected_coverage: frozenset[str] = frozenset()
    collection: bool = False
    element_types: tuple[type, ...] = ()
    expected_coordinates: tuple[object, ...] = ()
    qualification_requirements: tuple[object, ...] = ()

    def __post_init__(self):
        if not self.type_id or not isinstance(self.value_type, (type, tuple)):
            raise StratboxTypeError('port.invalid_type')
        if isinstance(self.value_type,tuple) and (not self.value_type or any(not isinstance(item,type) for item in self.value_type)):
            raise StratboxTypeError('port.invalid_type')
        for name in ('outcomes', 'alternatives', 'qualifications', 'expected_coverage'):
            object.__setattr__(self, name, frozenset(getattr(self, name)))
        if not self.outcomes or not self.outcomes <= {'succeeded', 'partial', 'failed', 'unknown', 'cancelled'}:
            raise StratboxValueError('port.invalid_outcomes')
        object.__setattr__(self, 'predicates', tuple(self.predicates))
        object.__setattr__(self, 'element_types', tuple(self.element_types))
        object.__setattr__(self, 'expected_coordinates', tuple(self.expected_coordinates))
        from stratbox.shared.data.qualifications import QualificationRequirement
        requirements = tuple(self.qualification_requirements)
        if len(requirements) > 100 or any(not isinstance(item, QualificationRequirement) for item in requirements):
            raise StratboxTypeError('port.invalid_qualification_requirement')
        object.__setattr__(self, 'qualification_requirements', requirements)
        if self.expected_coordinates:
            from stratbox.shared.data.assessment import CoverageCoordinate
            if any(not isinstance(item, CoverageCoordinate) for item in self.expected_coordinates):
                raise StratboxTypeError('port.invalid_coverage_coordinate')
            if len({item.identity for item in self.expected_coordinates}) != len(self.expected_coordinates):
                raise StratboxValueError('port.duplicate_coverage_coordinate')

    def validate(self, value):
        if not isinstance(value, self.value_type) or self.value_type in (int, bool, float) and type(value) is not self.value_type:
            raise StratboxTypeError('acceptance.value_type_mismatch', context={"subject": self.type_id})
        if isinstance(value,tuple) and self.element_types and any(not isinstance(item,self.element_types) for item in value):
            raise StratboxTypeError('acceptance.collection_element_type_mismatch')
        if self.source: self.source.validate(value)
        for predicate in self.predicates:
            if not predicate.accepts(value): raise StratboxValueError(predicate.code)
        assessment = getattr(value, 'assessment', None)
        if (self.expected_coverage or self.qualifications or self.expected_coordinates) and assessment is None:
            raise StratboxValueError('acceptance.assessment_required')
        coverage = getattr(assessment, 'coverage', None)
        coverage_facts = set(getattr(coverage, 'facts', ()))
        # Reserved coverage facts come only from exact coverage assessment.
        observed = {item for item in getattr(assessment, 'observed', ())
                    if not item.startswith(('coverage.', 'axis_coverage.', 'membership.', 'source.selected'))}
        if self.expected_coverage and not self.expected_coverage <= observed | coverage_facts:
            raise StratboxValueError('acceptance.coverage_missing')
        if self.expected_coordinates and (coverage is None or not coverage.membership_closed
                or not {item.identity for item in self.expected_coordinates} <= set(coverage.members)):
            raise StratboxValueError('acceptance.coordinate_coverage_missing')
        if self.qualifications and not self.qualifications <= set(getattr(assessment, 'qualifications', ())):
            raise StratboxValueError('acceptance.qualification_missing')
        return value

    def validate_qualifications(self, claims, *, authority):
        """Verify each exact claim through the accepted occurrence owner.

        ``validate`` checks the value shape. This independent boundary checks
        semantic requirements without granting authority to candidate claims.
        """
        claims = tuple(claims)
        if len(claims) > 10000:
            raise StratboxValueError('qualification.required')
        for requirement in self.qualification_requirements:
            if not any(requirement.matches(claim) and authority(claim) for claim in claims):
                raise StratboxValueError('qualification.authority_required')
        return claims

    def compatible_with(self, producer):
        if not isinstance(producer, PortContract): return False
        accepted = {self.type_id, *self.alternatives}
        mine = self.value_type if isinstance(self.value_type, tuple) else (self.value_type,)
        theirs = producer.value_type if isinstance(producer.value_type, tuple) else (producer.value_type,)
        if not all(any(issubclass(t, m) and (m not in (bool, int, float) or t is m) for m in mine) for t in theirs):
            return False
        if self.source:
            if not self.source.accepts_declaration(producer.source): return False
        return (producer.type_id in accepted and self.role in (None, producer.role)
                and self.collection == producer.collection
                and self.qualifications <= producer.qualifications
                and self.expected_coverage <= producer.expected_coverage
                and all(requirement in producer.qualification_requirements for requirement in self.qualification_requirements)
                and {item.identity for item in self.expected_coordinates} <= {item.identity for item in producer.expected_coordinates})

@dataclass(frozen=True, slots=True)
class AcceptanceContract:
    coherent_outputs: tuple[str, ...] = ()
    predicates: tuple[SemanticPredicate, ...] = ()
    required_checks: tuple[str, ...] = ()
    required_effects: tuple[str, ...] = ()
    partial_allowed: bool = False

    def __post_init__(self):
        for name in ('coherent_outputs', 'predicates', 'required_checks', 'required_effects'):
            object.__setattr__(self, name, tuple(getattr(self, name)))

    def validate(self, outputs):
        if not set(self.coherent_outputs) <= outputs.keys():
            raise StratboxValueError('acceptance.coherent_outputs_missing',
                context={'outputs': tuple(safe_reference(name) for name in self.coherent_outputs[:64])})
        for predicate in self.predicates:
            if not predicate.accepts(outputs): raise StratboxValueError(predicate.code)
        return outputs

    def assess_outputs(self, outputs, *, names=None, settled=()):
        """Settle each output without waiting for unrelated scope completion."""
        names=tuple(names or tuple(dict.fromkeys((*outputs,*self.coherent_outputs))))
        settled=frozenset(settled)
        errors={};pending=set()
        coherent=set(self.coherent_outputs)
        def reject(targets,code):
            for name in targets: errors.setdefault(name,[]).append(code)
        def ready(group): return all(name in outputs or name in settled for name in group)
        if coherent:
            if not ready(coherent): pending.update(coherent)
            elif not coherent<=outputs.keys(): reject(coherent,'acceptance.coherent_outputs_missing')
        for predicate in self.predicates:
            first=predicate.path.split('.',1)[0] if predicate.path else None
            dependencies=(first,) if first in names else names
            targets=coherent if first in coherent else (first,) if first in names else names
            if not ready(dependencies): pending.update(targets)
            elif not predicate.accepts(outputs): reject(targets,predicate.code)
        group_errors={code for name in coherent for code in errors.get(name,())}
        for code in group_errors: reject(coherent,code)
        pending.difference_update(errors)
        return {key:tuple(dict.fromkeys(values)) for key,values in errors.items()},frozenset(pending)


def canonical_input_refs(value, contract, *, max_nodes=10000):
    """Find explicit body bindings while preserving reference values as data.

    Bare accepted-use references bind only typed scientific/material body ports.
    Generic objects and control containers preserve portable reference values.
    CanonicalValueRef explicitly selects a body for any authored input port.
    Scientific dataclasses remain opaque so embedded evidence refs stay data.
    """
    from stratbox.shared.data.state_evidence import AcceptedUseRef
    from stratbox.shared.errors.context import safe_reference
    from stratbox.actions.plan.models import CanonicalValueRef
    from stratbox.shared.data.datasets.models import SourceDataset
    from stratbox.shared.data.products import View, EncodedProduct
    from stratbox.shared.data.materials.carriers import Material, StagedMaterialRef, ImmutableMaterialRef
    from stratbox.shared.data.materials.attribution import IdentifiedMaterial
    from stratbox.shared.data.physical import WorkbookEvidence, JsonEvidence, DocumentEvidence, TableEvidenceSet
    from stratbox.shared.data.dbf import DbfEvidence
    body_types = (SourceDataset, View, EncodedProduct, Material, StagedMaterialRef,
        ImmutableMaterialRef, IdentifiedMaterial, WorkbookEvidence, JsonEvidence,
        DocumentEvidence, TableEvidenceSet, DbfEvidence)
    accepted = contract.value_type if isinstance(contract.value_type, tuple) else (contract.value_type,)
    admitted = (*accepted, *contract.element_types)
    bare_bindings = (AcceptedUseRef not in admitted and any(
        isinstance(candidate, type) and candidate is not object
        and any(issubclass(candidate, body_type) for body_type in body_types) for candidate in admitted))
    if type(max_nodes) is not int or not 1 <= max_nodes <= 100000:
        raise StratboxValueError('value.input_metadata_limit', context={
            'dimension': 'nodes', 'limit': 100000, 'subject': 'canonical_input_refs.max_nodes'})
    pending, seen, found = [(value, 'input')], set(), []
    while pending:
        item, path = pending.pop()
        if id(item) in seen:
            continue
        seen.add(id(item))
        if len(seen) > max_nodes:
            raise StratboxValueError('value.input_metadata_limit', context={
                'dimension': 'nodes', 'current': len(seen), 'limit': max_nodes,
                'subject': 'canonical_input_refs', 'path': safe_reference(path)})
        if isinstance(item, CanonicalValueRef):
            found.append(item.reference)
        elif isinstance(item, AcceptedUseRef) and bare_bindings:
            found.append(item)
        elif isinstance(item, Mapping):
            pending.extend((part, safe_reference(f'{path}.member.{index}'))
                for index, part in enumerate(item.values()))
        elif isinstance(item, (tuple, list)):
            pending.extend((part, safe_reference(f'{path}.{index}')) for index, part in enumerate(item))
    return tuple(dict.fromkeys(found))
