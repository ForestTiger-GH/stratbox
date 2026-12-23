"""Subject membership obtained from exact selected escrow datasets."""
from datetime import date

from stratbox.shared.data.expectations import CoverageObservation, member_key
from stratbox.shared.errors import StratboxValueError
from .coverage import coverage, observations


def _identities(expected, kind):
    identities = []
    for item in expected.required:
        identity = dict(item.coordinate).get('identity')
        if not identity or item.kind != kind or len(item.coordinate) != 1:
            raise StratboxValueError('expectation.invalid_coordinate')
        if kind == 'issue':
            try:
                if date.fromisoformat(identity).isoformat() != identity:
                    raise ValueError
            except ValueError as error:
                raise StratboxValueError('expectation.invalid_coordinate') from error
        identities.append(identity)
    return tuple(identities)


def observe(inputs, settings, context):
    if inputs['datasets'] and not context.scientific_inputs_qualified():
        raise StratboxValueError('qualification.authority_required')
    expected, selected, measures = inputs['population'], inputs['basis'], inputs['measures']
    if (any(inputs[role].scope != group for role, group in settings.items())
            or len({inputs[role].basis_identity for role in settings}) != 1):
        raise StratboxValueError('expectation.scope_mismatch')
    requested = _identities(expected, 'issue')
    geographic = _identities(selected, 'issue')
    _identities(measures, 'coordinate')
    if set(geographic).difference(requested) or len(set(inputs['members'])) != len(inputs['members']):
        raise StratboxValueError('expectation.invalid_coordinate')
    issues, geographic_issues, rows = set(), set(), []
    for dataset in inputs['datasets']:
        context.checkpoint()
        if dataset.source_id != 'cbr.project_finance.escrow':
            raise StratboxValueError('cbr.dataset_source_mismatch')
        if (not dataset.issue_id or dataset.issue_id in issues or not dataset.rows
                or any(row.get('reporting_date') != dataset.issue_id for row in dataset.rows)):
            raise StratboxValueError('cbr.issue_input_conflict')
        issues.add(dataset.issue_id)
        if any(row.get('subject') for row in dataset.rows):
            geographic_issues.add(dataset.issue_id)
        if dataset.issue_id in requested:
            rows.extend(observations(dataset.rows))
    _, planned, incomplete = coverage(rows, requested, inputs['members'])
    indicators = set(planned).difference(incomplete)
    closed = inputs['observation_closed']
    return {
        'population': CoverageObservation(tuple(member_key('issue', expected.scope, issue)
            for issue in sorted(issues)), closed and expected.closed),
        'basis': CoverageObservation(tuple(member_key('issue', selected.scope, issue)
            for issue in geographic if issue in geographic_issues), closed),
        'measures': CoverageObservation(tuple(member_key('coordinate', measures.scope, indicator)
            for indicator in sorted(indicators)), closed),
    }
