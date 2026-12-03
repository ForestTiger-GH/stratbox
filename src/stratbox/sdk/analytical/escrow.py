"""Escrow publications, territorial selection and the ten-sheet workbook."""

import json
from pathlib import PurePath

from stratbox.domains.cbr.common.escrow import ESCROW_INDICATOR_SPECS
from stratbox.shared.data.materials.carriers import Material

from ._cbr_history import (
    FAILURES, collect_issues, issue_summary, product_reference, record_failure, resolved_history,
)


SOURCE = 'cbr.project_finance.escrow'
PRODUCT = 'cbr.escrow.history'
_INDICATORS = tuple(spec.code for spec in ESCROW_INDICATOR_SPECS)


def run(context, *, date_from=None, date_to=None, regions_mode='latest', custom_regions=(),
        revision_policy='reject', output_format='zip', include_originals_in_zip=True,
        output_basename='Escrow Accounts', allow_partial=True, issues=(), original_inputs=None,
        accepted_issues=None, source_inputs=None):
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

    requested, scope, found = collect_issues(context, SOURCE, date_from=date_from, date_to=date_to,
        issues=issues, original_inputs=original_inputs, accepted_issues=accepted_issues,
        source_inputs=source_inputs)
    regions = tuple(custom_regions) if regions_mode == 'custom' else ()
    geographic_issue = max(requested, default=None) if regions_mode == 'latest' else None
    references, originals, source_report = {}, {}, []
    for item in found:
        publication = issue_summary(item)
        observed_indicators = {row['metric'] for row in item.dataset.rows}
        publication['indicators_not_observed'] = tuple(code for code in _INDICATORS if code not in observed_indicators)
        if item.issue == geographic_issue:
            regions = tuple(dict.fromkeys(row['subject'] for row in sorted(item.dataset.rows,
                key=lambda row: row['subject_order'])))
        if output_format == 'zip' and include_originals_in_zip:
            if item.original is None:
                context.record(f'originals/{item.issue}', status='missing', diagnostic='original_not_supplied')
            else:
                originals[f'sources/{item.issue}/{item.filename or "escrow.xlsx"}'] = item.original
        context.record(item.issue, status='processed')
        references[item.issue] = item.accepted
        source_report.append(publication)

    source_report.sort(key=lambda item: item['issue'])

    details = {'requested_issues': requested, 'coverage_scope': scope, 'regions_mode': regions_mode,
        'regions': regions, 'geography_issue': geographic_issue, 'sources': source_report}
    if not requested:
        context.record('publications', status='missing', diagnostic='no_escrow_publications')
        return details
    if not references:
        return details
    if not regions:
        context.record('geography', status='missing', diagnostic='latest_geography_unavailable',
            detail=f'The requested geographic basis is publication {geographic_issue}.')
        return details
    if not allow_partial and len(references) != len(requested):
        context.record('workbook', status='failed', diagnostic='incomplete_history')
        return details

    try:
        history, ref = resolved_history(context, SOURCE,
            tuple(references[issue] for issue in sorted(references)), requested, revision_policy)
        book = product_reference(context, PRODUCT, ref,
            {'regions': regions, 'require_complete_history': not allow_partial})
        name = f'{output_basename}.xlsx'
        context.materialize(book, name, role='workbook' if output_format == 'zip' else 'result')
    except FAILURES as error:
        record_failure(context, 'workbook', error)
        return details
    details.update(periods=tuple(sorted({str(row['period']) for row in history.rows})),
        indicators=_INDICATORS, observations=len(history.rows), history_coverage=history.assessment.status,
        history_findings=history.assessment.findings, workbook_sha256=book.identity.sha256)
    if output_format == 'zip':
        report = Material(json.dumps({**details, 'coverage': context.coverage},
            ensure_ascii=False, indent=2, default=str).encode(), 'application/json')
        incomplete = not history.assessment.complete or any(
            unit['status'] != 'processed' for unit in context.coverage.values())
        archive_name = output_basename + ('_PARTIAL.zip' if incomplete else '.zip')
        try:
            context.bundle(archive_name, {name: book, **originals, 'escrow-report.json': report})
        except FAILURES as error:
            record_failure(context, 'archive', error)
    return details
