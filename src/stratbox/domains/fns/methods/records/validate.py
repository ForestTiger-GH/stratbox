"""One typed bridge from a source extraction to a registered record profile."""
from stratbox.domains.fns.methods.records import native
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.space.statistical_csv import validate_table
from stratbox.shared.errors import StratboxValueError


def validate(inputs, settings, context):
    dataset = inputs['dataset']
    if dataset.source_id != settings.source_id:
        raise StratboxValueError('source.context_conflict')
    profile = inputs.get('profile')
    try:
        if type(dataset) is SourceDataset:
            dataset = native(dataset, profile=profile.id if profile else None)
        if profile and dataset.semantics.get('profile') != profile.id:
            raise StratboxValueError('statistics.profile_invalid')
        return dict(dataset=dataset, assessment=validate_table(dataset))
    except (TypeError, KeyError, ValueError) as exc:
        raise StratboxValueError('statistics.coverage_conflict') from exc
