"""Discover, reuse, validate and export an explicit escrow history task."""
from __future__ import annotations

from datetime import date

from stratbox.actions.model.targets import ProductTarget, SeriesTarget
from stratbox.shared.data.history import RevisionPolicy
from stratbox.shared.data.selection import IssueQuery


SOURCE = 'cbr.project_finance.escrow'
PRODUCT = 'cbr.escrow.history'


def _checked(result, action):
    if result.outcome != 'succeeded':
        raise RuntimeError(f'{action}: {result.outcome}: {tuple(item.code for item in result.diagnostics)}')
    return result


def export_escrow_history(box, *, date_from, date_to=None, issues=(), original_inputs=None,
        accepted_issues=None, source_inputs=None, revision_policy=None,
        continue_on_error=False, allow_partial=False, destination='escrow',
        named_destination=None, expected_destination=None):
    """Use ordinary source, history and product Actions with finite obligations.

    ``original_inputs`` maps exact issue dates to normal refresh entrances such
    as material/physical/tables. ``accepted_issues`` maps dates to exact accepted
    dataset references; their former producing occurrences remain explicit.
    Remaining requested dates are acquired from one observed publication index.
    Without exact dates, the finite goal uses observed issues in the requested
    window and reports that observation scope without claiming absent issues.
    """
    first = date.fromisoformat(str(date_from))
    last = date.fromisoformat(str(date_to)) if date_to is not None else None
    if last is not None and last < first:
        raise ValueError('The selected history end precedes its start.')
    def normalized(values):
        result = {}
        for key, value in (values or {}).items():
            issue = date.fromisoformat(str(key)).isoformat()
            if issue in result:
                raise ValueError('Two late entrances identify the same normalized escrow issue.')
            result[issue] = value
        return result
    original_inputs, accepted_issues = normalized(original_inputs), normalized(accepted_issues)
    explicit = tuple(dict.fromkeys(date.fromisoformat(str(value)).isoformat() for value in issues))
    if any(date.fromisoformat(value) < first or last is not None and date.fromisoformat(value) > last
           for value in explicit):
        raise ValueError('Explicit history issues must lie in the requested date window.')
    retained_dates = {str(value) for value in (*original_inputs.keys(), *accepted_issues.keys())}
    need_discovery = not explicit or bool(set(explicit) - retained_dates)
    assets = {}
    query = None
    if need_discovery:
        query = IssueQuery(mode='exact', issues=explicit) if explicit else IssueQuery(
            mode='range', date_from=first, date_to=last, max_items=1000)
        with box.invoke('operation.source.check', target=SeriesTarget(SOURCE),
                inputs={**(source_inputs or {}), 'query': query}) as checked:
            _checked(checked, 'operation.source.check')
            selection = checked.output('selection')
            for asset in selection.entries:
                if asset.issue_id in assets:
                    raise ValueError('Choose an explicit publication edition for duplicate issue assets.')
                assets[asset.issue_id] = asset
    requested = explicit or tuple(sorted(set(assets) | {value for value in retained_dates
        if date.fromisoformat(value) >= first and (last is None or date.fromisoformat(value) <= last)}))
    if not requested or len(requested) > 1000:
        raise ValueError('An escrow history task requires between one and 1000 selected issues.')
    refs, observations, failures = [], [], []
    for issue in requested:
        try:
            if issue in accepted_issues:
                reference = accepted_issues[issue]
                dataset = box.evidence.value(reference)
                if dataset.source_id != SOURCE or dataset.issue_id != issue:
                    raise ValueError('Retained escrow input belongs to another source or issue.')
                refs.append(box.evidence.bind(reference))
                observations.append({'issue_id': issue, 'entrance': 'exact_accepted_dataset',
                    'accepted_use': reference, 'original_sha256': tuple(sorted({
                        use.coordinate.material_identity.sha256 for use in dataset.source_uses
                        if use.coordinate.material_identity is not None}))})
                continue
            if issue in original_inputs:
                entrances = {**original_inputs[issue], 'issue': issue}
                with box.invoke('scenario.series.refresh', target=SeriesTarget(SOURCE),
                        inputs=entrances) as refreshed:
                    _checked(refreshed, 'scenario.series.refresh')
                    dataset = refreshed.output('dataset')
                    reference = refreshed.accepted_use('dataset')
                    refs.append(box.evidence.bind(reference))
                    observations.append({'issue_id': issue, 'entrance': 'supplied_original_stage',
                        'accepted_use': reference, 'original_sha256': tuple(sorted({
                            use.coordinate.material_identity.sha256 for use in dataset.source_uses
                            if use.coordinate.material_identity is not None}))})
                continue
            asset = assets.get(issue)
            if asset is None:
                raise ValueError('The requested escrow issue was not observed in the source index.')
            with box.invoke('operation.material.receive', target=SeriesTarget(SOURCE),
                    inputs={'locator': asset, 'destination': destination + '/originals'}) as received:
                _checked(received, 'operation.material.receive')
                with box.invoke('scenario.series.refresh', target=SeriesTarget(SOURCE),
                        inputs={'material': received.output('material'),
                            'issue': issue}, parameters={'format': asset.format}) as refreshed:
                    _checked(refreshed, 'scenario.series.refresh')
                    reference = refreshed.accepted_use('dataset')
                    refs.append(box.evidence.bind(reference))
                    observations.append({'issue_id': issue, 'entrance': 'observed_source_asset',
                        'accepted_use': reference, 'original_reference': received.output('reference'),
                        'original_sha256': (received.output('reference').identity.sha256,)})
        except (RuntimeError, ValueError, TypeError, OSError) as error:
            failures.append({'issue_id': issue, 'reason': type(error).__name__, 'detail': str(error)[:2000]})
            if not continue_on_error:
                raise
    if not refs:
        raise RuntimeError('No accepted escrow issue remains for the requested history.')
    if failures and not allow_partial:
        raise RuntimeError('The original escrow history obligation has unresolved issue failures.')
    policy = revision_policy or RevisionPolicy(expected_issues=requested)
    with box.invoke('operation.observations.history', target=SeriesTarget(SOURCE),
            inputs={'datasets': tuple(refs), 'policy': policy}) as history:
        _checked(history, 'operation.observations.history')
        dataset = history.output('dataset')
        history_use = history.accepted_use('dataset')
        inputs = {'dataset': box.evidence.bind(history_use), 'destination': destination + '/workbooks'}
        parameters = {'format': 'xlsx', 'require_complete_history': not allow_partial}
        if named_destination is not None:
            inputs['named_destination'] = named_destination
        if expected_destination is not None:
            inputs['expected_destination'] = expected_destination
            parameters['policy'] = 'replace_if_matches'
        with box.invoke('operation.product.retain', target=ProductTarget(PRODUCT),
                inputs=inputs, parameters=parameters) as rendered:
            _checked(rendered, 'operation.product.retain')
            return {'requested_issues': requested, 'dates': tuple(sorted({str(row['period'])
                    for row in dataset.rows})),
                'regions': tuple(dict.fromkeys(str(row['subject']) for row in dataset.rows)),
                'indicators': tuple(dict.fromkeys(str(row['metric']) for row in dataset.rows)),
                'source_files': tuple(observations), 'failures': tuple(failures),
                'failed_issue_count': len(failures), 'history_reference': history_use,
                'dataset_assessment': dataset.assessment,
                'coverage_scope': 'explicit_requested_issues' if explicit else 'observed_index_window',
                'goal_status': 'partial' if failures or not dataset.assessment.complete else 'complete',
                'workbook_reference': rendered.output('reference'),
                'delivery_receipt': rendered.outputs.get('delivery_receipt')}
