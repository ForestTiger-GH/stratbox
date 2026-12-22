"""Immutable allowlists of explicitly named portable semantic types."""
from dataclasses import dataclass, fields, is_dataclass
from functools import lru_cache
from types import MappingProxyType
from collections.abc import Mapping
from stratbox.shared.errors.exceptions import StratboxError

from stratbox.shared.data.codecs.schema import CodecError, semantic_type_id, semantic_schema


@dataclass(frozen=True, slots=True)
class TypeCodec:
    type_id: str
    cls: type
    schema: int = 1

    def __post_init__(self):
        if not isinstance(self.cls, type) or not is_dataclass(self.cls):
            raise CodecError("codec.invalid_admitted_type")
        if (self.type_id != semantic_type_id(self.cls) or self.type_id.startswith("runtime:")
                or self.schema != semantic_schema(self.cls)):
            raise CodecError("codec.invalid_admitted_type", type_id=self.type_id)
        if vars(self.cls).get("__portable__", True) is False:
            raise CodecError("codec.session_local_value", type_id=self.type_id)
        if not self.cls.__dataclass_params__.frozen:
            raise CodecError("codec.mutable_type_not_admitted", type_id=self.type_id)

    def encode_fields(self, value, encode):
        if type(value) is not self.cls:
            raise CodecError("codec.type_mismatch", type_id=self.type_id)
        return {field.name: encode(getattr(value, field.name)) for field in fields(self.cls)}

    def decode_fields(self, payload, decode):
        descriptors = fields(self.cls)
        if isinstance(payload, dict) and "schema" not in payload and any(field.name == "schema" for field in descriptors):
            raise CodecError("codec.unsupported_schema", type_id=self.type_id)
        if not isinstance(payload, dict) or set(payload) != {field.name for field in descriptors}:
            raise CodecError("codec.fields_invalid", type_id=self.type_id)
        decoded = {key: decode(value) for key, value in payload.items()}
        try:
            result = self.cls(**{field.name: decoded[field.name] for field in descriptors if field.init})
        except StratboxError:
            raise
        except (TypeError, ValueError) as error:
            raise CodecError("codec.value_invalid", type_id=self.type_id, schema=self.schema,
                             failure_kind="type" if isinstance(error, TypeError) else "value") from error
        from stratbox.shared.data.codecs.canonical import canonical_tree
        if any(canonical_tree(getattr(result, field.name)) != canonical_tree(decoded[field.name])
               for field in descriptors if not field.init):
            raise CodecError("codec.derived_field_mismatch", type_id=self.type_id)
        return result


@dataclass(frozen=True, slots=True, init=False)
class TypeRegistry:
    by_id: Mapping[str, TypeCodec]
    by_class: Mapping[type, TypeCodec]

    def __init__(self, definitions=()):
        by_id, by_class = {}, {}
        for definition in definitions:
            if not isinstance(definition, TypeCodec):
                raise CodecError("codec.invalid_registry_entry")
            if definition.type_id in by_id or definition.cls in by_class:
                raise CodecError("codec.conflicting_type", type_id=definition.type_id)
            by_id[definition.type_id], by_class[definition.cls] = definition, definition
        object.__setattr__(self, "by_id", MappingProxyType(dict(sorted(by_id.items()))))
        object.__setattr__(self, "by_class", MappingProxyType(by_class))

    def with_types(self, admitted_types=None):
        if admitted_types is None:
            return self
        entries = admitted_types.by_id.values() if isinstance(admitted_types, TypeRegistry) else (
            TypeCodec(type_id, cls) for type_id, cls in dict(admitted_types).items())
        definitions = dict(self.by_id)
        by_class = dict(self.by_class)
        for definition in entries:
            previous = definitions.get(definition.type_id)
            if previous is not None:
                if previous != definition:
                    raise CodecError("codec.conflicting_type", type_id=definition.type_id)
                continue
            if definition.cls in by_class:
                raise CodecError("codec.conflicting_type", type_id=definition.type_id)
            definitions[definition.type_id] = definition
            by_class[definition.cls] = definition
        return TypeRegistry(definitions.values())

    def resolve(self, type_id, schema):
        if type_id == "data.staged_material_ref":
            raise CodecError("codec.session_local_value", type_id=type_id)
        definition = self.by_id.get(type_id) if isinstance(type_id, str) else None
        if definition is None:
            raise CodecError("codec.type_not_admitted", type_id=type_id)
        if type(schema) is not int or schema != definition.schema:
            raise CodecError("codec.unsupported_type_schema", type_id=type_id, schema=schema)
        return definition


@lru_cache(maxsize=1)
def standard_type_registry():
    """Compose the fixed neutral vocabulary without importing any domain."""
    from stratbox.shared.data.archives import ArchiveMemberSelection, ArchiveInventoryMember, ArchiveInventory
    from stratbox.shared.data.assessment import ProcessingFinding, CoverageCoordinate, CoverageAssessment, Assessment, UpdateAssessment
    from stratbox.shared.data.calculations import FormulaSpec
    from stratbox.shared.data.coverage import SelectedScopeCoverage, CoverageDimension, SnapshotCoverage
    from stratbox.shared.data.space.inventory import InventoryCandidate
    from stratbox.shared.data.datasets.models import SourceDataset, IntegratedDataset, DerivedDataset, SnapshotRef
    from stratbox.shared.data.datasets.statistical import RecordProfile, StatisticalTable, StatisticalCoverage
    from stratbox.shared.data.harmonisation.proof import PropertyReceipt
    from stratbox.shared.data.harmonisation.specs import IndicatorSpec, MemberSpec, FieldBinding, ExtractionSpec, RuleSpec
    from stratbox.shared.data.harmonisation.selection import StatisticalSelection
    from stratbox.shared.data.dbf import DBFHeaderEvidence, DBFEncodingOverride, DBFPreservationPolicy, DbfEvidence, DBFField, DBFRecord
    from stratbox.shared.data.history.membership import HistoryMembership
    from stratbox.shared.data.history.models import ValidationCertificate, PublicationRevision, HistoryLimits, HistoryMember, HistoryRow, HistoryCandidate, HistoryExpectation, RevisionDecision, RevisionDecisions
    from stratbox.shared.data.history.policy import RevisionPolicy
    from stratbox.shared.data.journal import JournalFact, JournalPage, JournalCheckpoint
    from stratbox.shared.data.state_evidence import ObjectRef, AcceptedUseRef, AuthorityQuery, AuthorityDecision, DependencyEdge, DependencyPage
    from stratbox.shared.data.materials.acquisition import RequestSpec, FetchEvidence, BoundFetchEvidence, ReadEvidence, RetainedRepresentation
    from stratbox.shared.data.materials.attribution import SourceClaim, IdentifiedMaterial
    from stratbox.shared.data.materials.carriers import Material, ImmutableMaterialRef
    from stratbox.shared.data.materials.effects import NamedEffectIntent, NamedMaterialReceipt
    from stratbox.shared.data.materials.inspection import MaterialInspection
    from stratbox.shared.data.observations import SubjectRef, MetricRef, PeriodRef, Observation
    from stratbox.shared.data.physical import WorkbookEvidence, JsonEvidence, DocumentEvidence, TableEvidenceSet, DocumentBlock, DocumentStructure, ConvertedMaterial
    from stratbox.shared.data.processing.contracts import ProcessingRequirement, ProcessingGoal, ProcessingBasis, ReferenceAvailability, ProcessingPolicy, ProcessingDecision, ProcessingAssessment
    from stratbox.shared.data.processing.state import SourceStateKey, SourceObservation, AcceptedUseSummary, SourceLink, StateProjectionCheckpoint, SourceStateQuery, SourceStateReadBudget, SourceStatePage
    from stratbox.shared.data.products import View, EncodedProduct
    from stratbox.shared.data.publications import PublicationAsset, PublicationListing, AssetSelection
    from stratbox.shared.data.selection import SourceQuery, SourceSelection, IssueQuery, SelectionReport, SubjectChoice, ObservationQuery, MemberOutcome
    from stratbox.shared.data.source_context import SourceCoordinate, SourceUse, ValueContext
    from stratbox.shared.time.aggregation import PeriodValue
    from stratbox.shared.data.period_conversion import PeriodConversion
    from stratbox.shared.data.timeseries import TimeSeries, AdjustmentDiagnostics, TimeSeriesAdjustment
    from stratbox.shared.data.workbook_cells import WorkbookCell, SheetCells, WorkbookCells, SelectedWorkbookCells
    from stratbox.shared.identity import ByteIdentity
    from stratbox.shared.evidence import SourcePayload, AcquisitionReceipt, AcquiredSource, UsedInputReceipt, StoredBytesReceipt, MaterialReference, PublicationReceipt
    from stratbox.shared.errors.contracts import ErrorRef, ContextField, ErrorDefinition, DiagnosticContract
    from stratbox.shared.errors.occurrence import Diagnostic, DiagnosticLocation, SafeCauseSnapshot
    from stratbox.shared.data.history.models import RevisionChronology
    from stratbox.shared.data.history.policy import RevisionRule
    from stratbox.shared.data.publications import PublicationObservation
    from stratbox.shared.data.lifecycle import QualificationPage
    from stratbox.shared.data.qualifications import qualification_types
    from stratbox.shared.data.product_lifecycle import product_lifecycle_types
    from stratbox.shared.data.processing.basis import basis_types
    from stratbox.shared.data.processing.contracts import ProcessingRoute
    from stratbox.shared.data.expectations import MemberKey, AlternativeGroup, ExpectationSet, CoverageCounts, CoverageEvaluation
    from stratbox.shared.data.expectations.fulfillment import CoverageObservation, FulfillmentRecord
    from stratbox.shared.time.calendars import CalendarSegment, CalendarException, CalendarRule, ExpectedIssue, CalendarExpectation
    from stratbox.shared.data.cuts import KnowledgeCut
    from stratbox.shared.data.lifecycle import (BasisQuery, BasisUseRecord, BasisPage,
        ChangeObservation, ChangeQuery, ChangeRecord, ChangePage, CurrentnessRequest,
        CurrentnessAssessment, ImpactRequest, ImpactMember, ImpactAssessment)
    from stratbox.shared.data.space.goals import GoalSpec, ScopeSpec, RunPolicy
    from stratbox.shared.data.space.source_profiles import SourceProfile
    from stratbox.shared.data.space.pins import MemberPin
    from stratbox.shared.data.space.universe import UniversePin, SliceQuery, UniverseSlice
    lifecycle_types = (GoalSpec, ScopeSpec, RunPolicy, SourceProfile, MemberPin, UniversePin, SliceQuery, UniverseSlice, *qualification_types(), *basis_types(), *product_lifecycle_types(), ProcessingRoute,
        RevisionChronology, RevisionRule, PublicationObservation, QualificationPage,
        MemberKey, AlternativeGroup, ExpectationSet, CoverageCounts, CoverageEvaluation,
        CoverageObservation, FulfillmentRecord,
        CalendarSegment, CalendarException, CalendarRule, ExpectedIssue, CalendarExpectation,
        KnowledgeCut, BasisQuery, BasisUseRecord, BasisPage, ChangeObservation, ChangeQuery,
        ChangeRecord, ChangePage, CurrentnessRequest, CurrentnessAssessment, ImpactRequest,
        ImpactMember, ImpactAssessment)
    return TypeRegistry(TypeCodec(semantic_type_id(cls), cls, semantic_schema(cls)) for cls in (
        *lifecycle_types,
        ErrorRef, ContextField, ErrorDefinition, DiagnosticContract, Diagnostic, DiagnosticLocation, SafeCauseSnapshot,
        ArchiveMemberSelection, ArchiveInventoryMember, ArchiveInventory,
        ProcessingFinding, CoverageCoordinate, CoverageAssessment, Assessment, UpdateAssessment,
        FormulaSpec,
        SelectedScopeCoverage, CoverageDimension, SnapshotCoverage,
        InventoryCandidate,
        SourceDataset, IntegratedDataset, DerivedDataset, SnapshotRef,
        RecordProfile, StatisticalTable, StatisticalCoverage, PropertyReceipt, StatisticalSelection,
        IndicatorSpec, MemberSpec, FieldBinding, ExtractionSpec, RuleSpec,
        DBFHeaderEvidence, DBFEncodingOverride, DBFPreservationPolicy, DbfEvidence, DBFField, DBFRecord,
        HistoryMembership,
        ValidationCertificate, PublicationRevision, HistoryLimits, HistoryMember, HistoryRow, HistoryCandidate, HistoryExpectation, RevisionDecision, RevisionDecisions,
        RevisionPolicy,
        JournalFact, JournalPage, JournalCheckpoint,
        ObjectRef, AcceptedUseRef, AuthorityQuery, AuthorityDecision, DependencyEdge, DependencyPage,
        RequestSpec, FetchEvidence, BoundFetchEvidence, ReadEvidence, RetainedRepresentation,
        SourceClaim, IdentifiedMaterial,
        Material, ImmutableMaterialRef,
        NamedEffectIntent, NamedMaterialReceipt,
        MaterialInspection,
        SubjectRef, MetricRef, PeriodRef, Observation,
        WorkbookEvidence, JsonEvidence, DocumentEvidence, TableEvidenceSet, DocumentBlock, DocumentStructure, ConvertedMaterial,
        ProcessingRequirement, ProcessingGoal, ProcessingBasis, ReferenceAvailability, ProcessingPolicy, ProcessingDecision, ProcessingAssessment,
        SourceStateKey, SourceObservation, AcceptedUseSummary, SourceLink, StateProjectionCheckpoint, SourceStateQuery, SourceStateReadBudget, SourceStatePage,
        View, EncodedProduct,
        PublicationAsset, PublicationListing, AssetSelection,
        SourceQuery, SourceSelection, IssueQuery, SelectionReport, SubjectChoice, ObservationQuery, MemberOutcome,
        SourceCoordinate, SourceUse, ValueContext,
        TimeSeries, AdjustmentDiagnostics, TimeSeriesAdjustment, PeriodValue, PeriodConversion,
        WorkbookCell, SheetCells, WorkbookCells, SelectedWorkbookCells,
        ByteIdentity,
        SourcePayload, AcquisitionReceipt, AcquiredSource, UsedInputReceipt, StoredBytesReceipt, MaterialReference, PublicationReceipt,
    ))
