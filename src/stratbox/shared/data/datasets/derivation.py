"""Pure observation grain and qualified derivation of immutable datasets."""
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.datasets.models import DerivedDataset, SourceDataset
from stratbox.shared.data.codecs.identity import fingerprint


OBSERVATION_GRAIN = (
    'metric', 'subject_namespace', 'subject', 'unit', 'scale', 'perimeter',
    'measure_kind', 'frequency', 'period_kind', 'basis', 'value_basis',
    'dimensions', 'legal_kind', 'currency', 'portfolio', 'activity', 'bank',
    'sex', 'age',
)


def rows(dataset):
    if not isinstance(dataset, SourceDataset):
        raise StratboxValueError("dataset.required")
    return dataset.rows

def grain_key(row,names):
    values = []
    for name in names:
        value = row.get(name)
        try: hash(value)
        except TypeError: value = fingerprint(value)
        values.append(value)
    return tuple(values)

def derivation_assessment(*datasets):
    assessments = tuple(dataset.assessment for dataset in datasets)
    common = frozenset.intersection(*(item.qualifications for item in assessments))
    return Assessment('complete' if all(item.complete for item in assessments) else 'partial',
        tuple(dict.fromkeys(finding for item in assessments for finding in item.findings)),
        qualifications=common | frozenset({'derived_coordinates'}))

def derived(dataset, rows, *, sources=(), semantics=None):
    assessment = derivation_assessment(dataset)
    return DerivedDataset(dataset.source_id, tuple(rows), semantics or dataset.semantics,
        dataset.issue_id, (*dataset.lineage, dataset.identity, *sources), assessment, source_uses=dataset.source_uses)
