"""Observe retained representations in an exact, independently requested scope."""

from stratbox.actions.model import EvidenceRequirement
from stratbox.actions.commands._contracts import C, P, PortContract
from stratbox.shared.data.expectations import CoverageObservation, ExpectationSet
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
from stratbox.shared.errors import ErrorRef

DEFINITION = C('command.product.representation_coverage', inputs={
    'expectation': P('expectation', ExpectationSet),
    'references': PortContract('result_collection', tuple, element_types=(ImmutableMaterialRef,)),
    'outcomes': P('unit_outcomes', tuple, role='diagnostic'),
}, outputs={'coverage': P('coverage_observation', CoverageObservation)},
    evidence_requirements=(EvidenceRequirement('retention_read', ('references',)),),
    handler='stratbox.core.commands.products:representation_coverage', action_stage='inspect',
    direct_errors=(ErrorRef('qualification.authority_required'),),
    summary='Observe the formats confirmed by immutable retained artifact references.')
