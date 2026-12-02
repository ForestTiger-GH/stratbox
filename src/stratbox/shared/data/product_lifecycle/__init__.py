"""Finite product contracts; authority remains in canonical State & Evidence."""
from .definitions import (
    ProductLimits, RepresentationProfile, ProductPublicationPolicy, ProductDefinitionRef,
    ProductSlotKey, ProductScope, ProductMemberRule, ProductCrossMemberRule,
    ProductRequirements, ProductContract, ProductBuildRequest,
)
from .composition import ArtifactBinding, ProductMemberBinding, ProductManifest, ProductCandidate, ProductAssessment, ProductEdition
from .publication import PublicationToken, ProductPublicationIntent, ProductPublicationReceipt, EditionRelation
from .delivery import (
    DeliveryMember, DeliveryIntent, DeliveryMemberOutcome, ProductDeliveryReceipt,
    ProductDeliveryRecord, AvailabilityObservation,
)
from .queries import (
    ProductEditionQuery, ProductHistoryQuery, ProductDeliveryQuery, ProductEditionRecord,
    ProductEditionPage, ProductHistoryPage, ProductDeliveryPage, ProductUseRequest,
    ProductUseAssessment, ProductImpactRequest, ProductImpactPage, ProductAvailabilityRequest,
    ProductCorrectionRequest,
)
from .processing import ProductProcessingGoal, ProductProcessingKey


def product_lifecycle_types():
    """The explicit portable allowlist, independent of domain catalogs."""
    return (
        ProductLimits, RepresentationProfile, ProductPublicationPolicy, ProductDefinitionRef,
        ProductSlotKey, ProductScope, ProductMemberRule, ProductCrossMemberRule,
        ProductRequirements, ProductContract, ProductBuildRequest, ArtifactBinding,
        ProductMemberBinding, ProductManifest, ProductCandidate, ProductAssessment, ProductEdition,
        PublicationToken, ProductPublicationIntent, ProductPublicationReceipt, EditionRelation,
        DeliveryMember, DeliveryIntent, DeliveryMemberOutcome, ProductDeliveryReceipt,
        ProductDeliveryRecord, AvailabilityObservation, ProductEditionQuery, ProductHistoryQuery,
        ProductDeliveryQuery, ProductEditionRecord, ProductEditionPage, ProductHistoryPage,
        ProductDeliveryPage, ProductUseRequest, ProductUseAssessment, ProductImpactRequest,
        ProductImpactPage, ProductAvailabilityRequest, ProductCorrectionRequest,
        ProductProcessingGoal, ProductProcessingKey,
    )
