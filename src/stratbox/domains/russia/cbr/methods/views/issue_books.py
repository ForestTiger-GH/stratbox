"""Small workbook columns projected from accepted, single-date CBR releases.

An observation in either source has exactly one reporting issue. A selected
edition is unique by issue before projection. A revision therefore replaces
the entire column, never individual cells. A duplicate coordinate, a wrong
date or a second edition is an error, not a last-writer-wins update.
"""

from dataclasses import asdict, dataclass

from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.products import View
from stratbox.shared.data.state_evidence import AcceptedUseRef

from .industries import prepare as prepare_industry


@dataclass(frozen=True, slots=True)
class Column:
    issue: str
    reference: AcceptedUseRef
    uses: tuple
    complete: bool
    findings: tuple
    rows: tuple


def _column(dataset, reference, rows):
    if not rows:
        raise ValueError('No observations for the selected metric.')
    return Column(dataset.issue_id, reference, dataset.source_uses, dataset.assessment.complete,
                  dataset.assessment.findings, tuple(rows))


_INDUSTRY = ('subject', 'subject_label', 'subject_kind', 'subject_parent', 'subject_order',
             'reporting_date', 'reference_period', 'dimensions', 'metric', 'metric_label', 'value')


def industry_column(dataset, reference, code):
    rows = []
    for row in dataset.rows:
        if row['metric'] != code:
            continue
        if row['reporting_date'] != dataset.issue_id:
            raise ValueError('The selected industry row belongs to another issue.')
        rows.append(tuple(row[key] for key in _INDUSTRY))
    return _column(dataset, reference, rows)


def escrow_column(dataset, reference):
    from stratbox.domains.russia.cbr.methods.rendering.products import _display_value
    rows = []
    for row in dataset.rows:
        if row['reporting_date'] != dataset.issue_id:
            raise ValueError('The selected escrow row belongs to another issue.')
        dimensions = dict(row['dimensions'])
        rows.append((row['subject'], row['reporting_date'], row['metric'],
                     _display_value(row, 'source_token'), dimensions.get('row_kind', ''),
                     dimensions.get('federal_district'), dimensions.get('source_period_basis')))
    return _column(dataset, reference, rows)


def _view(columns, requested, value, settings, extra=()):
    observed = tuple(column.issue for column in columns)
    if len(set(observed)) != len(observed) or not set(observed) <= set(requested):
        raise ValueError('The selected history contains an unexpected issue or revision.')
    findings = dict.fromkeys(f for column in columns for f in column.findings)
    if set(requested) != set(observed):
        findings['missing_history_issues'] = None
    findings.update(dict.fromkeys(extra))
    complete = not extra and set(requested) == set(observed) and all(c.complete for c in columns)
    assessment = Assessment('complete' if complete else 'partial', tuple(findings), tuple(requested), observed)
    # The accepted source or formula value, including the complete validation
    # and operand evidence, remains pinned once per column in the evidence store.
    return View(value, {**settings, 'coverage': assessment},
                lineage=tuple(column.reference for column in columns),
                source_uses=tuple(use for column in columns for use in column.uses),
                assessment=assessment)


def industry_view(columns, requested, parameters):
    rows = tuple(dict(zip(_INDUSTRY, row, strict=True)) for column in columns for row in column.rows)
    return _view(columns, requested, prepare_industry(rows, parameters), {'kind': 'industries'})


def escrow_view(columns, requested, regions, geographic_issue):
    from stratbox.domains.russia.cbr.products._common import ESCROW_CONTENT
    selected = set(regions)
    rows = tuple(row for column in columns for row in column.rows if row[0] in selected)
    if not selected or len(selected) != len(regions) or selected != {row[0] for row in rows}:
        raise ValueError('Escrow geography includes an unavailable region.')
    from ..tables.project_finance.coverage import coverage
    from decimal import Decimal
    _, _, missing = coverage(
        ((subject, issue, metric, value, kind, 'reported' if isinstance(value, Decimal)
          else 'blank' if value is None else 'missing', basis)
         for subject, issue, metric, value, kind, _, basis in rows), requested, regions)
    settings = {'kind': 'escrow', 'packed_columns': True, 'region_order': regions,
                'period_order': tuple(c.issue for c in columns), 'geography_issue': geographic_issue,
                'sheets': tuple(asdict(sheet) for sheet in ESCROW_CONTENT.sheets),
                'missing_display': 'source_token'}
    return _view(columns, requested, rows, settings, ('escrow_indicator_not_observed',) if missing else ())


def industry_records(reader, *, issue, reference, uses, assessment, codes, expected_rows, check):
    """Select the same typed columns from a verified source-observations.v1 grid."""
    from decimal import Decimal
    import json

    rows = {code: [] for code in codes}
    count = 0
    for count, row in enumerate(reader, 1):
        if not count % 4096:
            check()
        if count > expected_rows or row['reporting_date'] != issue:
            raise ValueError('The industry grid does not match the selected source issue.')
        if row['metric'] not in rows:
            continue
        row['value'] = Decimal(row['value']) if row['value'] else None
        row['subject_order'] = int(row['subject_order'])
        row['dimensions'] = tuple(tuple(dimension) for dimension in json.loads(row['dimensions']))
        rows[row['metric']].append(tuple(row[key] for key in _INDUSTRY))
    if count != expected_rows:
        raise ValueError('The selected industry grid is incomplete.')
    return {code: Column(issue, reference, uses, assessment.complete, assessment.findings, tuple(values))
            for code, values in rows.items() if values}
