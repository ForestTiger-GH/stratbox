"""Checked material and observation carriers shared by technical actions."""
from __future__ import annotations
from stratbox.core.execution.service import ExecutionFailure
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.physical import ConvertedMaterial
from stratbox.shared.data.datasets.models import DerivedDataset, SourceDataset
from stratbox.shared.data.materials.attribution import IdentifiedMaterial
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.codecs.identity import fingerprint


# Observation identity excludes the value, its reporting status and evidence.
# Shared defaults prevent each numerical action from forgetting an axis.
OBSERVATION_GRAIN = (
    'metric', 'subject_namespace', 'subject', 'unit', 'scale', 'perimeter',
    'measure_kind', 'frequency', 'period_kind', 'basis', 'value_basis',
    'dimensions', 'legal_kind', 'currency', 'portfolio', 'activity', 'bank',
    'sex', 'age',
)


def _carrier(value):
    """Use the same bounded wrapper grammar as evidence and physical readers."""
    from stratbox.shared.data.materials.attribution import resolve_material_semantics
    return resolve_material_semantics(value).carrier


def _material(value):
    """An explicit buffered entrance preserving all qualified logical uses."""
    from dataclasses import replace
    from stratbox.shared.data.materials.attribution import resolve_material_semantics
    semantics = resolve_material_semantics(value)
    carrier = semantics.carrier
    if not isinstance(carrier, Material):
        raise ExecutionFailure("material.buffered_required")
    if semantics.attribution is not None and carrier.source_id not in (None, semantics.attribution.source_id):
        raise ExecutionFailure("source.context_conflict")
    return replace(carrier, source_id=semantics.source_id,
                   metadata=semantics.metadata, source_uses=semantics.source_uses)


def _rows(dataset):
    if not isinstance(dataset, SourceDataset):
        raise ExecutionFailure("dataset.required")
    return dataset.rows


def _grain_key(row,names):
    values = []
    for name in names:
        value = row.get(name)
        try: hash(value)
        except TypeError: value = fingerprint(value)
        values.append(value)
    return tuple(values)


def _derivation_assessment(*datasets):
    assessments = tuple(dataset.assessment for dataset in datasets)
    common = frozenset.intersection(*(item.qualifications for item in assessments))
    return Assessment('complete' if all(item.complete for item in assessments) else 'partial',
        tuple(dict.fromkeys(finding for item in assessments for finding in item.findings)),
        qualifications=common | frozenset({'derived_coordinates'}))


def _derived(dataset, rows, *, sources=(), semantics=None):
    assessment = _derivation_assessment(dataset)
    return DerivedDataset(dataset.source_id, tuple(rows), semantics or dataset.semantics,
        dataset.issue_id, (*dataset.lineage, dataset.identity, *sources), assessment, source_uses=dataset.source_uses)
