"""Subject membership obtained from exact selected escrow datasets."""
from stratbox.shared.data.expectations import CoverageObservation, member_key
from stratbox.shared.errors import StratboxValueError
from .coverage import coverage, observations


def observe(inputs, settings, context):
    if inputs['datasets'] and not context.scientific_inputs_qualified():
        raise StratboxValueError('qualification.authority_required')
    expected = inputs['publications']
    open_observation = not inputs['observation_closed']
    issues, geographic_issues, rows = set(), set(), []
    for dataset in inputs['datasets']:
        context.checkpoint()
        if dataset.source_id != 'cbr.project_finance.escrow':
            continue
        issues.add(dataset.issue_id)
        if any(row.get('subject') for row in dataset.rows):
            geographic_issues.add(dataset.issue_id)
        rows.extend(observations(dataset.rows))
    requested = tuple(dict(item.coordinate)['identity'] for item in expected.required)
    _, planned, incomplete = coverage(rows, requested, inputs['regions'])
    indicators = set(planned).difference(incomplete)
    selected = inputs['geography']
    geographic_members = tuple(item for item in selected.required if dict(item.coordinate)['identity'] in geographic_issues)
    indicator_scope = inputs['workbook_indicators'].scope
    return {
        'publications': CoverageObservation(tuple(member_key('issue', expected.scope, issue)
            for issue in sorted(issues)), not open_observation),
        'geography': CoverageObservation(geographic_members, not open_observation),
        'workbook_indicators': CoverageObservation(tuple(member_key('coordinate', indicator_scope, indicator)
            for indicator in sorted(indicators)), not open_observation),
    }
