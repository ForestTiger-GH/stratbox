from stratbox.shared.data.physical import WorkbookEvidence
from stratbox.shared.data.physical import TableEvidenceSet
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.physical import JsonEvidence
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
from stratbox.shared.data.materials.attribution import IdentifiedMaterial
from stratbox.shared.data.physical import DocumentEvidence
from stratbox.shared.data.dbf import DbfEvidence
from stratbox.shared.data.assessment import Assessment
"""Authored standard actions. Domain tables never generate definitions."""
from collections.abc import Mapping
from datetime import datetime
from stratbox.shared.data.journal import JournalPage
from stratbox.shared.data.materials.carriers import StagedMaterialRef
from stratbox.shared.data.materials.inspection import MaterialInspection
from stratbox.shared.data.materials.acquisition import RetainedRepresentation
from stratbox.shared.data.archives import ArchiveInventory, ArchiveMemberSelection
from stratbox.shared.data.dbf import DBFPreservationPolicy
from stratbox.shared.data.selection import SelectionReport, ObservationQuery
from stratbox.shared.data.history import RevisionPolicy
from stratbox.shared.data.processing import (SourceStatePage, StateProjectionCheckpoint, ProcessingAssessment,
    ProcessingGoal, ProcessingBasis, ProcessingPolicy, SourceObservation)
from stratbox.actions.model import AccessRequirement, AcceptanceContract, CommandDefinition, PortContract, MethodRef, ReuseContract
from stratbox.shared.errors import StratboxValueError


def P(name, cls=object, *, required=True, role=None):
    return PortContract(name, cls, role=role, required=required)

MATERIAL = P('material', (Material, IdentifiedMaterial))
READABLE = PortContract('material', (Material, IdentifiedMaterial, StagedMaterialRef, ImmutableMaterialRef),
                        alternatives=frozenset({'artifact'}))
DATASET = P('dataset', SourceDataset)
PHYSICAL = PortContract('physical',(WorkbookEvidence,DocumentEvidence,JsonEvidence,DbfEvidence,TableEvidenceSet,tuple),alternatives=frozenset({'result_collection'}),element_types=(WorkbookEvidence,DocumentEvidence,JsonEvidence,DbfEvidence,TableEvidenceSet))
ASSESSMENT = P('assessment', Assessment, required=False)
RETAINED_FILE_ACCESS = (AccessRequirement('filestore', 'read'), AccessRequirement('filestore', 'scope'))


def product_access(inputs, *operations):
    return tuple(AccessRequirement('products', operation, required=operation != 'value_size',
        input_name=inputs[0] if inputs else None, related_inputs=inputs[1:]) for operation in operations)



def C(identifier, inputs, outputs, *, handler, resource='cpu', resources=None, effects=(), providers=(),
      optional_providers=(), specialize=False, parameters=None, observes_mutable_state=False, acceptance=None,
      reuse=None, work_dependencies=None, access_requirements=(), **metadata):
    if reuse is None:
        reuse = ReuseContract()
    if observes_mutable_state and isinstance(reuse, ReuseContract) and reuse.inflight_eligible:
        raise StratboxValueError('reuse.mutable_state')
    return CommandDefinition(
        identifier, inputs=inputs, outputs=outputs, parameters=parameters or {}, **metadata,
        method=MethodRef(handler, work_dependencies=work_dependencies),
        specification_required=specialize,
        acceptance=acceptance or AcceptanceContract(),
        optional_providers=frozenset(optional_providers),
        access_requirements=access_requirements,
        resources=resources if resources is not None else ({'cpu':1,'parse':1,'converter':1} if resource=='converter' else {'cpu': 1} if resource == 'calculate' else {resource: 1, 'cpu': 1} if resource in {'parse','solver','render'} else {resource: 1}), effects=frozenset(effects), required_providers=frozenset(providers),
        reuse=reuse,
    )

