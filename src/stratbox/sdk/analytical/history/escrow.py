"""Escrow publications, territorial selection and the ten-sheet workbook."""

from collections.abc import Mapping
import json
from datetime import date
from pathlib import Path, PurePath

from stratbox.domains.russia.cbr.common.escrow import COVERAGE_GROUPS, ESCROW_INDICATOR_SPECS, REVEALED_INDICATORS, source_indicators
from stratbox.domains.russia.cbr.methods.tables.project_finance.coverage import coverage as measure_coverage, observations as source_readings
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.expectations import ExpectationSet, member_key
from stratbox.sdk.machine_evidence import fulfillment_page_view

from stratbox.sdk.analytical.forms.pipeline import advance_chains
from stratbox.sdk.analytical.execution.measurements import phase
from stratbox.sdk.analytical.history.replay import FAILURES, product_reference, replay_summary, resolved_history
from stratbox.sdk.analytical.history.naming import _history_asset_name, _history_format
from stratbox.sdk.analytical.history.acquisition import acquire_issues, issue_summary, iter_acquired_issues, stream_issues, column_product
from stratbox.sdk.analytical.history.selection import record_failure, select_issues


from stratbox.sdk.analytical.history.naming import SOURCE

PRODUCT = 'cbr.escrow.history'
_INDICATORS = tuple(spec.code for spec in ESCROW_INDICATOR_SPECS)


def _original_member(issue, filename):
    return f'sources/{issue}/{filename or "escrow.xlsx"}'


def _expected_originals(selection):
    for issue in selection.requested:
        supplied = selection.originals.get(issue)
        if isinstance(supplied, (str, Path)):
            name = Path(supplied).name
        elif isinstance(supplied, (Material, Mapping)):
            material = supplied if isinstance(supplied, Material) else supplied.get('material')
            metadata = getattr(material, 'metadata', {})
            name = metadata.get('filename') or metadata.get('name')
            if not name and _history_format(SOURCE, name, material) == 'html':
                name = issue + '.html'
        elif issue in selection.assets:
            name = _history_asset_name(selection.assets[issue])
        else:
            continue
        yield _original_member(issue, name)



def _accepted_coverage(context, selection, references, geographic_issue, revision_policy, regions, planned):
    requested = selection.requested
    closed = selection.coverage_scope == 'explicit_requested_issues'
    basis = fingerprint((PRODUCT, requested, selection.coverage_scope, geographic_issue,
                         revision_policy, regions, planned))

    def expected(group, kind, keys, *, closed=True):
        return ExpectationSet(group, basis, tuple(member_key(kind, group, key) for key in keys), closed=closed)

    outcomes = context.obligations.groups()[selection.coverage_group]
    observed_closed = (selection.discovery_failure is None and not selection.ambiguous
                       and not any(outcomes[state] for state in ('failed', 'pending', 'not_attempted')))
    with context.invoke('command.coverage.observe', target=SOURCE, inputs={
            'population': expected(COVERAGE_GROUPS['population'], 'issue', requested, closed=closed),
            'basis': expected(COVERAGE_GROUPS['basis'], 'issue', (geographic_issue,) if geographic_issue else ()),
            'measures': expected(COVERAGE_GROUPS['measures'], 'coordinate', planned),
            'members': regions,
            'datasets': tuple(context.box.evidence.bind(references[issue]) for issue in sorted(references)),
            'observation_closed': observed_closed}) as result:
        result.require()
        page = result.fulfillment()
        if len(page.records) != 3:
            raise RuntimeError('Escrow coverage is unavailable.')
        coverage = fulfillment_page_view(page)
        inventory = context.obligations.groups()
        context.confirm_coverage(result.run_id, coverage, bindings={
            COVERAGE_GROUPS[record.rule_id]: (record.scope_id, record.rule_id, record.phase)
            for record in page.records if COVERAGE_GROUPS[record.rule_id] in inventory})
        return coverage, all(record.status == 'complete' for record in page.records)

def run(context, *, date_from=None, date_to=None, regions_mode='latest', custom_regions=(),
        revision_policy='reject', output_format='zip', include_originals_in_zip=True,
        output_basename='Escrow Accounts', allow_partial=True, issues=(), original_inputs=None,
        accepted_issues=None, source_inputs=None, save_originals=True, save_records=True, records_only=False):
    """Build selected history and use one explicit publication as the latest territorial basis."""
    if regions_mode not in {'latest', 'custom'}:
        raise ValueError('regions_mode must be latest or custom.')
    if regions_mode == 'custom' and (not custom_regions or isinstance(custom_regions, str)
            or len(set(custom_regions)) != len(custom_regions)):
        raise ValueError('custom_regions must contain distinct published territorial names.')
    if output_format not in {'zip', 'xlsx'}:
        raise ValueError('output_format must be zip or xlsx.')
    if revision_policy not in {'reject', 'latest', 'earliest'}:
        raise ValueError('revision_policy must be reject, latest or earliest.')
    if not output_basename or output_basename in {'.', '..'} or PurePath(output_basename).name != output_basename:
        raise ValueError('output_basename must be a plain filename.')
    if type(allow_partial) is not bool or type(include_originals_in_zip) is not bool:
        raise ValueError('allow_partial and include_originals_in_zip must be booleans.')

    if any(type(choice) is not bool for choice in (save_originals, save_records, records_only)):
        raise TypeError('Escrow storage and input choices must be booleans.')
    if records_only:
        if context.capture is None or accepted_issues or source_inputs or output_format != 'xlsx':
            raise ValueError('Records-only history requires a managed workbook and local records.')
        save_originals = save_records = False

    context.allow_partial = allow_partial
    name = f'{output_basename}.xlsx'
    has_archive = output_format == 'zip'
    with_originals = has_archive and include_originals_in_zip
    context.require_product('workbook', name, role='workbook' if has_archive else 'result')
    if has_archive:
        context.require_product('archive', f'{output_basename}.zip', members=(name, 'escrow-report.json'))
    try:
        selection = select_issues(context, SOURCE, date_from=date_from, date_to=date_to,
            issues=issues, original_inputs=original_inputs, accepted_issues=accepted_issues,
            source_inputs=source_inputs, local_only=records_only)
    except FAILURES as error:
        context.expect('publications', ('publications',), source='discovery', closed=False, phase='discovery')
        record_failure(context, 'publications', error, group='publications')
        context.fail_product('workbook', diagnostic='escrow_inventory_unavailable')
        if has_archive:
            context.fail_product('archive', diagnostic='escrow_inventory_unavailable')
        return {'coverage_scope': 'unavailable', 'regions_mode': regions_mode}
    requested, scope = selection.requested, selection.coverage_scope
    regions = tuple(custom_regions) if regions_mode == 'custom' else ()
    geographic_issue = max(requested, default=None) if regions_mode == 'latest' else None
    if regions_mode == 'latest':
        context.expect('geography', ('geography',), source='latest_selected_publication', phase='extraction')
    if with_originals:
        context.expect('originals', (f'originals/{issue}' for issue in requested), source=scope,
            closed=scope == 'explicit_requested_issues', phase='acquisition')
        context.require_product('archive', f'{output_basename}.zip',
            members=(name, *_expected_originals(selection), 'escrow-report.json'))
    references, originals, source_report, missing_originals, readings = {}, {}, [], set(requested), []
    managed = context.capture is not None and not with_originals
    columns = {}
    if not managed:
        acquired = acquire_issues(context, (selection,))
    if with_originals:
        for issue in requested:
            entrance = acquired.get((SOURCE, issue))
            if entrance is None or entrance.original is None:
                context.record(f'originals/{issue}', group='originals', status='missing',
                    diagnostic='original_not_supplied' if issue in selection.accepted else 'original_not_available')
            else:
                originals[_original_member(issue, entrance.filename)] = entrance.original
                missing_originals.remove(issue)
                context.record(f'originals/{issue}', group='originals')

    def consume(selected, issue, item):
        nonlocal regions
        if item is None:
            return
        if managed:
            from stratbox.domains.russia.cbr.methods.views.issue_books import escrow_column
            columns[issue] = escrow_column(item.dataset, item.accepted)
        publication = issue_summary(item)
        observed_indicators, geography, revealed_basis = set(), {}, {}
        for row in item.dataset.rows:
            metric = row['metric']
            if row['value'] is not None:
                observed_indicators.add(metric)
            if metric in REVEALED_INDICATORS and metric not in revealed_basis:
                revealed_basis[metric] = dict(row['dimensions']).get('source_period_basis')
            if item.issue == geographic_issue:
                geography.setdefault(row['subject'], row['subject_order'])
        readings.extend(source_readings(item.dataset.rows))
        applicable = source_indicators(date.fromisoformat(item.issue))
        publication['indicators_not_applicable'] = tuple(code for code in _INDICATORS if code not in applicable)
        publication['indicators_not_observed'] = tuple(code for code in applicable if code not in observed_indicators)
        publication['revealed_accounts_period_basis'] = revealed_basis
        if item.issue == geographic_issue:
            regions = tuple(sorted(geography, key=geography.__getitem__))
            if regions:
                context.record('geography', group='geography')
        context.record(item.issue, group=selection.coverage_group)
        references[item.issue] = item.accepted
        source_report.append(publication)

    if managed:
        pipeline = stream_issues(context, (selection,), consume, save_originals=save_originals,
                                 save_records=save_records)
    else:
        for item in iter_acquired_issues(context, selection, acquired):
            consume(selection, item.issue, item)
    source_report.sort(key=lambda item: item['issue'])

    coordinates, planned, missing_indicators = measure_coverage(readings, requested, regions)
    readings.clear()
    context.expect('workbook_indicators', planned, source='escrow_indicator_registry', phase='calculation')
    details = {'requested_issues': requested, 'coverage_scope': scope, 'regions_mode': regions_mode,
        'regions': regions, 'geography_issue': geographic_issue, 'sources': source_report,
        'originals_not_archived': tuple(sorted(missing_originals)) if with_originals else (),
        'selected_coverage': coordinates, 'applicable_indicators': planned, 'history_coverage': 'partial',
        'indicators_not_observed': missing_indicators}
    for indicator in planned:
        if indicator not in missing_indicators:
            context.record(indicator, group='workbook_indicators')
        else:
            context.record(indicator, group='workbook_indicators', status='missing',
                diagnostic='escrow_selected_coordinates_incomplete')
    if not requested:
        context.record('publications', group=selection.coverage_group, status='missing',
            diagnostic='no_escrow_publications')
        return details
    if managed:
        details['pipeline'] = pipeline
        details['storage'] = dict(save_originals=save_originals, save_records=save_records,
                                  records_only=records_only)
        context.stage('products', 'workbook', 'checking_coverage')
    with phase(context, 'calculation'):
        details['fulfillment'], complete = _accepted_coverage(
            context, selection, references, geographic_issue, revision_policy, regions, planned)
    if not regions:
        context.record('geography', group='geography', status='missing', diagnostic='latest_geography_unavailable',
            detail=f'The requested geographic basis is publication {geographic_issue}.')
        return details
    if not references:
        return details
    incomplete = not complete or with_originals and bool(missing_originals)
    if incomplete and not allow_partial:
        context.fail_product('workbook', diagnostic='incomplete_history')
        return details

    try:
        parameters = {'regions': regions, 'geography_issue': geographic_issue,
                      'require_complete_history': not allow_partial}
        if managed:
            from stratbox.domains.russia.cbr.methods.views.issue_books import escrow_view
            context.stage('products', 'workbook', 'preparing_history')
            periods = tuple(sorted(columns))
            observations = sum(len(column.rows) for column in columns.values())
            if observations > 1_000_000:
                raise ValueError('Escrow history exceeds the observation limit.')
            with phase(context, 'calculation'):
                view = escrow_view(tuple(columns.pop(issue) for issue in periods), requested, regions, geographic_issue)
                assessment = view.assessment
                if not allow_partial and not assessment.complete:
                    raise ValueError('Escrow history is incomplete.')

            def render():
                nonlocal book
                book = yield from column_product(context, 'workbook', PRODUCT, view,
                                                 {**parameters, 'revision_policy': revision_policy})

            book = None
            advance_chains(context, (render(),))
            context.stage('products', 'workbook', 'publishing')
        else:
            history, ref = resolved_history(context, SOURCE,
                tuple(references[issue] for issue in sorted(references)), requested, revision_policy)
            book = product_reference(context, PRODUCT, ref, parameters)
            periods = tuple(sorted({str(row.get('reporting_date', row['period'])) for row in history.rows}))
            observations, assessment = len(history.rows), history.assessment
        context.materialize(book, name, role='workbook' if has_archive else 'result', product_key='workbook')
    except FAILURES as error:
        record_failure(context, 'workbook', error, product_key='workbook')
        details['durable_reuse'] = replay_summary(context)
        return details
    if missing_indicators and assessment.complete:
        from dataclasses import replace
        assessment = replace(assessment, status='partial',
            findings=(*assessment.findings, 'escrow_selected_coordinates_incomplete'))
    details.update(periods=periods, indicators=_INDICATORS, observations=observations,
        history_coverage=assessment.status, history_findings=assessment.findings, workbook_sha256=book.identity.sha256,
        durable_reuse=replay_summary(context))
    if has_archive:
        report = Material(json.dumps({**details, 'coverage': context.coverage},
            ensure_ascii=False, indent=2, default=str).encode(), 'application/json')
        incomplete = incomplete or not assessment.complete
        archive_name = output_basename + ('_PARTIAL.zip' if incomplete else '.zip')
        context.require_product('archive', archive_name)
        try:
            context.bundle(archive_name, {name: book, **originals, 'escrow-report.json': report}, product_key='archive')
        except FAILURES as error:
            record_failure(context, 'archive', error, product_key='archive')
    return details
