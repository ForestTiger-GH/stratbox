"""One typed bridge from a source extraction to a registered record profile."""
from stratbox.domains.russia.fns.common.record_profiles import PROFILES
from stratbox.domains.russia.fns.methods.records import native
from stratbox.domains.russia.fns.methods.records.native import _build
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.space.statistical_csv import validate_table, verify_sum
from stratbox.shared.errors import StratboxValueError


def verify(dataset):
    """Reconstruct the dated selection independently of caller-provided coverage claims."""
    assessment = validate_table(dataset)
    facts = dataset.semantics
    profile = facts['profile']
    if dataset.kind == 'derived':
        if profile != 'RD':
            raise StratboxValueError('statistics.profile_invalid')
        verify_sum(dataset, PROFILES[profile])
        return assessment
    if dataset.kind != 'native':
        raise StratboxValueError('statistics.native_basis_required')
    regions = facts.get('regions', ())
    if regions and (set(regions) != {row['region_code'] for row in dataset.rows}
                    or any(row['level'] for row in dataset.rows)):
        raise StratboxValueError('statistics.coverage_conflict')
    replay = _build(dataset.series, dataset.issue, dataset.edition,
                    dataset.rows + tuple(facts['control_rows']), profile, facts['selected_fields'],
                    origin=dataset.origin, method=dataset.method, diagnostics=facts['controls'],
                    gaps=facts['gaps'], protected=facts['protected'], regions=regions,
                    captions=facts.get('source_captions'))
    if replay != dataset:
        raise StratboxValueError('statistics.coverage_conflict')
    return assessment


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
        return dict(dataset=dataset, assessment=verify(dataset))
    except (TypeError, KeyError, ValueError) as exc:
        raise StratboxValueError('statistics.coverage_conflict') from exc
