"""Bank of Russia financial form histories using independently scoped issues."""

from __future__ import annotations

import csv
from collections.abc import Mapping
from dataclasses import replace
from datetime import date, datetime, timedelta, timezone
from importlib.resources import files
from pathlib import Path

from stratbox.shared.data.selection import IssueQuery, SubjectChoice
from stratbox.shared.errors import StratboxError

from .._space_sources import asset_filename
from ._archive import json_material
from ._cbr_history import cached_dataset, cached_product, history_request, product_basis, remember_dataset, remember_product
from ._retained import retained_materials
from ._parallel import parallelism
from ._measurements import phase
from ._file_originals import RETAIN_FILE, retained_material
from ._reporting_forms_originals import FORMATS, direct_asset, receive_original, reopen_original, select_originals, source_key


FORMS = ('101', '102', '123', '135', '802', '805')
BANK = 'cbr.bank.registration'
GROUP = 'cbr.banking_group.registration'
NAMESPACES = {
    '101': (BANK,), '102': (BANK,), '123': (BANK,), '135': (BANK,),
    '802': (GROUP,), '805': (GROUP, BANK),
}
PRODUCT = 'cbr.forms.workbook'
_WORKBOOKS = 'workbooks'
_ERRORS = (RuntimeError, OSError, ValueError, StratboxError)


class _ActionError(RuntimeError):
    def __init__(self, action, result):
        self.codes = tuple(item.code for item in result.diagnostics)
        self.run_id = result.run_id
        self.diagnostic_refs = tuple(item.diagnostic_id for item in result.diagnostics)
        super().__init__(f'{action}: {result.outcome} ({", ".join(self.codes)}), run {self.run_id}')


def _require(result, action):
    if result.outcome != 'succeeded':
        raise _ActionError(action, result)
    return result


def _choices_for_forms(codes, banks, banking_groups, overrides):
    if overrides is not None and (not isinstance(overrides, Mapping) or set(overrides) - set(codes)):
        raise ValueError('Subject overrides must name selected forms')
    if banks is None or banking_groups is None:
        source = files('stratbox.shared.reference.banks').joinpath('_resources/selections/cbr_legacy.csv')
        with source.open('r', encoding='utf-8-sig', newline='') as stream:
            legacy = sorted(csv.DictReader(stream), key=lambda row: int(row['sort']))
    bank_pairs = banks if banks is not None else tuple((row['regn'], row['bank']) for row in legacy)
    group_pairs = banking_groups if banking_groups is not None else tuple(
        (row['regn'], f'Group {row["regn"]}') for row in legacy)
    default = {BANK: tuple((BANK, *pair) for pair in bank_pairs),
        GROUP: tuple((GROUP, *pair) for pair in group_pairs)}
    choices_by_form = {}
    for code in codes:
        cand = (overrides or {}).get(code)
        if cand is None:
            cand = (default[GROUP] + default[BANK] if code == '805' and banks is not None
                    and banking_groups is not None else default[NAMESPACES[code][0]])
        normalized = []
        for item in cand:
            if isinstance(item, SubjectChoice):
                choice = item
            else:
                namespace, raw, label = item
                raw = str(raw).strip()
                if not raw.isascii() or not raw.isdecimal() or int(raw) == 0:
                    raise ValueError(f'Form {code} requires positive registration numbers')
                choice = SubjectChoice(namespace, str(int(raw)), str(label).strip())
            if (choice.namespace not in NAMESPACES[code] or not choice.label
                    or not choice.subject_id.isascii() or not choice.subject_id.isdecimal()
                    or str(int(choice.subject_id)) != choice.subject_id or choice.subject_id == '0'):
                raise ValueError(f'Form {code} requires valid namespaced subjects and labels')
            normalized.append(choice)
        if (not normalized or len({(v.namespace, v.subject_id) for v in normalized}) != len(normalized)
                or len({v.label for v in normalized}) != len(normalized)):
            raise ValueError(f'Form {code} requires unique subjects and presentation labels')
        choices_by_form[code] = tuple(normalized)
    return choices_by_form


def _retained_format(candidate, selected, formats):
    fmt = candidate.reference.metadata.get('format')
    if fmt not in formats and selected is not None:
        fmt = selected.format
    if fmt not in formats:
        fmt = Path(str(candidate.reference.metadata.get('filename', ''))).suffix.lstrip('.').lower()
    return fmt if fmt in formats else None


def _receive_originals(context, expected, listed, ambiguous, retained, unavailable, formats,
        probe, reports, listing_error):
    """Complete one acquisition selection covering every selected form."""
    originals, attempts, jobs = {}, {}, []
    snapshot = context.box.overlay(RETAIN_FILE) if any(
        asset.metadata.get('discovery') == 'caller_local' for asset in listed.values()) else None
    destination = context.workspace / 'retained' / 'forms-originals'

    def job(coordinate, asset):
        source = f'cbr.reporting_forms.f{coordinate[0]}'
        local = asset.metadata.get('discovery') == 'caller_local'
        if local:
            asset = replace(asset, source_id=source, asset_id='main')
        action, kwargs = receive_original(context, asset, retained.get(source_key(*coordinate)),
                                          destination, snapshot=snapshot, target=source)
        return coordinate, action, kwargs

    for code, issues in expected.items():
        report = reports[code]['issues']
        for issue in issues:
            coordinate, key = (code, issue), source_key(code, issue)
            try:
                if coordinate in ambiguous:
                    report[issue].update(status='failed', diagnostics=('forms.ambiguous_publication',))
                    context.record(issue, group=f'form_{code}_issues', status='failed',
                        diagnostic='forms.ambiguous_publication')
                    continue
                candidate, selected = retained.get(key), listed.get(coordinate)
                if selected is not None and selected.metadata.get('discovery') == 'caller_local':
                    attempts[coordinate] = selected, ()
                    jobs.append(job(coordinate, selected))
                elif context.mode in {'offline', 'rebuild'}:
                    fmt = _retained_format(candidate, selected, formats) if candidate is not None else None
                    if fmt is not None:
                        asset = selected if selected is not None else direct_asset(context, code, issue, fmt)
                        originals[coordinate] = reopen_original(context, candidate, asset), fmt, asset
                        report[issue]['original'] = {'kind': 'reopened_retained', 'locator': asset.locator, 'format': fmt}
                    elif key in unavailable:
                        reason = unavailable[key]
                        status = 'missing' if reason in {'retained_original_unavailable', 'retained_file_missing'} else 'failed'
                        report[issue].update(status=status, diagnostics=(reason,))
                        context.record(issue, group=f'form_{code}_issues', status=status, diagnostic=reason)
                else:
                    if selected is not None or probe:
                        asset, alternatives = ((selected, ()) if selected is not None else
                            (direct_asset(context, code, issue, formats[0]), formats[1:]))
                        attempts[coordinate] = asset, alternatives
                        jobs.append(job(coordinate, asset))
            except _ERRORS as error:
                _issue_failure(context, code, issue, report, error)
    while jobs:
        following = []
        with context.completed(jobs, window=parallelism(context)) as results:
            for coordinate, result in results:
                code, issue = coordinate
                asset, alternatives = attempts[coordinate]
                local = asset.metadata.get('discovery') == 'caller_local'
                action = RETAIN_FILE.id if local else 'operation.material.receive'
                issue_report = reports[code]['issues'][issue]
                try:
                    _require(result, action)
                    material = result.output('material')
                    fmt = asset.format if local else result.output('inspection').format
                    if fmt != asset.format:
                        raise ValueError('The selected publication has an unexpected physical format.')
                    if local:
                        material, _ = retained_material(result)
                        http_status = None
                    elif result.output('receipt').status != 'confirmed':
                        raise RuntimeError('The remote original has no confirmed retention receipt.')
                    else:
                        http_status = result.output('evidence').status_code
                    originals[coordinate] = material, fmt, asset
                    issue_report['original'] = {'kind': asset.metadata.get('discovery'), 'locator': asset.locator,
                        'format': fmt, 'sha256': material.identity.sha256, 'http_status': http_status}
                except _ActionError as error:
                    issue_report.setdefault('acquisition_attempts', []).append({'locator': asset.locator,
                        'format': asset.format, 'diagnostics': error.codes, 'run_id': error.run_id})
                    if not local and 'http.not_found' in error.codes and alternatives:
                        try:
                            next_asset = direct_asset(context, code, issue, alternatives[0])
                            attempts[coordinate] = next_asset, alternatives[1:]
                            following.append(job(coordinate, next_asset))
                        except _ERRORS as fallback_error:
                            _issue_failure(context, code, issue, reports[code]['issues'], fallback_error)
                    else:
                        _issue_failure(context, code, issue, reports[code]['issues'], error)
                except _ERRORS as error:
                    _issue_failure(context, code, issue, reports[code]['issues'], error)
        jobs = following
    for code, issues in expected.items():
        for issue in issues:
            report = reports[code]['issues'][issue]
            if (code, issue) not in originals and 'status' not in report:
                diagnostic = ('forms.original_not_retained' if (code, issue) in listed
                              and context.mode in {'rebuild', 'offline'} else 'forms.original_not_observed')
                report.update(status='missing', diagnostics=(diagnostic,))
                context.record(issue, group=f'form_{code}_issues', status='missing',
                    diagnostic=diagnostic, detail=listing_error)
    return originals


def _model_evidence(model, choices, *, cache_hit):
    present = {(row['subject_namespace'], row['subject']) for row in model.rows}
    return {'absent_subjects': tuple((item.namespace, item.subject_id) for item in choices
                if (item.namespace, item.subject_id) not in present),
        'model_findings': model.assessment.findings, 'assessment': model.assessment.status,
        'numerical_model': 'accepted', 'rows': len(model.rows), 'cache_hit': cache_hit}



def _issue_failure(context, code, issue, report, error):
    if isinstance(error, _ActionError):
        codes = tuple(dict.fromkeys(error.codes))
        status = 'missing' if 'http.not_found' in codes else 'failed'
        report[issue].update(status=status, diagnostics=codes, run_id=error.run_id,
                             diagnostic_refs=error.diagnostic_refs)
    else:
        status = 'failed'
        codes = (getattr(error, 'code', 'forms.issue_failed'),)
        report[issue].update(status=status, error=str(error), diagnostics=codes)
    context.record(issue, group=f'form_{code}_issues', status=status, diagnostic=codes, detail=str(error))


def _record_form(context, code, issue, dataset, accepted, choices, identity, parent):
    context.capture.records(f'cbr.reporting_forms.f{code}', issue, dataset, accepted,
        source_sha256=identity.sha256, parent=parent, asset_id=f'form-0409{code}',
        metadata={'subjects': [[subject.namespace, subject.subject_id] for subject in choices]})


def _process_forms(context, expected, choices_by_form, originals, reports, *, save_originals):
    """Extract every selected issue before jointly calculating the accepted models."""
    models, bases, jobs, calculations = {}, {}, [], []

    def accepted(code, issue, identity, model, model_ref, *, cache_hit):
        models[code, issue] = model_ref
        reports[code]['issues'][issue].update(status='processed', sha256=identity.sha256,
            **_model_evidence(model, choices_by_form[code], cache_hit=cache_hit))
        context.record(issue, group=f'form_{code}_issues')

    for code, issues in expected.items():
        # Labels belong to workbook presentation. Source interpretation needs
        # subject membership and stable order, independent of display names.
        choices = tuple(replace(choice, label=None) for choice in choices_by_form[code])
        for issue in issues:
            original = originals.get((code, issue))
            if original is None:
                continue
            material, fmt, asset = original
            basis = 'forms.financial_model', code, issue, material.identity, fmt, choices
            try:
                parent = None
                if context.capture is not None and save_originals:
                    parent = context.capture.original(f'cbr.reporting_forms.f{code}', issue,
                        material, asset_filename(asset), asset_id=f'form-0409{code}')
                cached = cached_dataset(context, basis)
                if cached is not None and context.capture is not None:
                    source = cached_dataset(context, ('forms.source_rows', *basis[1:]))
                    if source is None:
                        cached = None
                    else:
                        _record_form(context, code, issue, *source, choices, material.identity, parent)
                if cached is not None:
                    accepted(code, issue, material.identity, *cached, cache_hit=True)
                    continue
                bases[code, issue] = basis, material.identity, parent
                jobs.append(((code, issue), 'scenario.series.refresh', {
                    'target': f'cbr.reporting_forms.f{code}',
                    'inputs': {'material': material, 'issue': issue},
                    'parameters': {'format': fmt, 'placement': 'staged', 'subject_selection': choices}}))
            except _ERRORS as error:
                _issue_failure(context, code, issue, reports[code]['issues'], error)
    with phase(context, 'extraction'), context.completed(jobs, window=parallelism(context)) as results:
        for (code, issue), result in results:
            choices, report = choices_by_form[code], reports[code]['issues']
            try:
                _require(result, 'scenario.series.refresh')
                dataset, source_ref = result.output('dataset'), result.accepted_use('dataset')
                if dataset.source_id != f'cbr.reporting_forms.f{code}' or dataset.issue_id != issue:
                    raise ValueError(f'The accepted dataset does not identify form {code} at {issue}')
                if context.capture is not None:
                    basis, identity, parent = bases[code, issue]
                    _record_form(context, code, issue, dataset, source_ref, choices, identity, parent)
                    remember_dataset(context, ('forms.source_rows', *basis[1:]), source_ref)
                present = {(row['subject_namespace'], row['subject']) for row in dataset.rows}
                missing = tuple((item.namespace, item.subject_id) for item in choices
                    if (item.namespace, item.subject_id) not in present)
                if len(missing) == len(choices):
                    report[issue].update(status='processed', sha256=bases[code, issue][1].sha256,
                        numerical_model='no_selected_subjects', absent_subjects=missing,
                        source_findings=dataset.assessment.findings)
                    context.record(issue, group=f'form_{code}_issues')
                else:
                    calculations.append(((code, issue), 'command.calculate.formula', {
                        'target': f'cbr.forms.f{code}.model',
                        'inputs': {'dataset': context.box.evidence.bind(source_ref)}}))
            except _ERRORS as error:
                _issue_failure(context, code, issue, report, error)
    with phase(context, 'calculation'), context.completed(calculations, window=parallelism(context)) as results:
        for (code, issue), result in results:
            try:
                _require(result, 'command.calculate.formula')
                model, model_ref = result.output('dataset'), result.accepted_use('dataset')
                basis, identity, _ = bases[code, issue]
                remember_dataset(context, basis, model_ref)
                accepted(code, issue, identity, model, model_ref, cache_hit=False)
            except _ERRORS as error:
                _issue_failure(context, code, issue, reports[code]['issues'], error)
    return {code: tuple(models[code, issue] for issue in issues if (code, issue) in models)
            for code, issues in expected.items()}


def _workbooks(context, expected, subjects, models, reports, *, allow_partial,
        max_history_rows, names, role):
    jobs, rendering, histories, bases, references, workbooks = [], [], {}, {}, {}, {}
    product_bases = {}

    def failure(code, error):
        report = reports[code]
        report.update(status='workbook_failed', workbook_error=str(error))
        if isinstance(error, _ActionError):
            report.update(workbook_run_id=error.run_id, workbook_diagnostic_refs=error.diagnostic_refs)
        context.record(code, group=_WORKBOOKS, status='failed', diagnostic='forms.workbook_failed', detail=str(error))
        context.fail_product(f'workbook_{code}', diagnostic='forms.workbook_failed')

    def render_history(code, history, history_ref):
        histories[code] = history.assessment, len(history.rows)
        parameters = {'subject_selection': subjects[code], 'format': 'xlsx'}
        basis = product_basis(PRODUCT, history_ref, parameters)
        cached = cached_product(context, basis)
        reports[code]['workbook_cache_hit'] = cached is not None
        if cached is not None:
            references[code] = cached
            return
        product_bases[code] = basis
        rendering.append((code, 'operation.product.retain', {'target': PRODUCT, 'inputs': {
            'dataset': context.box.evidence.bind(history_ref),
            'destination': context.relative(context.workspace / 'retained' / 'forms-products' / code)},
            'parameters': parameters}))

    for code, required in expected.items():
        report = reports[code]
        unavailable = any(entry['status'] != 'processed' for entry in report['issues'].values())
        if not models[code]:
            report['status'] = 'no_selected_observations'
            context.record(code, group=_WORKBOOKS, status='missing', diagnostic='forms.no_selected_observations')
            if any(entry['status'] == 'failed' for entry in report['issues'].values()):
                context.fail_product(f'workbook_{code}', diagnostic='forms.issue_processing_failed')
            else:
                context.unavailable_product(f'workbook_{code}', diagnostic='forms.no_selected_observations')
            continue
        if not allow_partial and (unavailable or not report['calendar']['closed']):
            report['status'] = 'incomplete_requested_scope'
            context.record(code, group=_WORKBOOKS, status='failed', diagnostic='forms.strict_publication_coverage_required')
            context.fail_product(f'workbook_{code}', diagnostic='forms.strict_publication_coverage_required')
            continue
        try:
            basis, arguments = history_request(context, f'cbr.forms.f{code}.model', models[code],
                                               required, 'reject', max_rows=max_history_rows)
            cached = cached_dataset(context, basis)
            if cached is not None:
                report['history_cache_hit'] = True
                render_history(code, *cached)
                continue
            report['history_cache_hit'] = False
            bases[code] = basis
            jobs.append((code, 'operation.observations.history', arguments))
        except _ERRORS as error:
            failure(code, error)
    with phase(context, 'calculation'), context.completed(jobs, window=parallelism(context)) as results:
        for code, result in results:
            try:
                _require(result, 'operation.observations.history')
                history, history_ref = result.output('dataset'), result.accepted_use('dataset')
                remember_dataset(context, bases[code], history_ref)
                render_history(code, history, history_ref)
            except _ERRORS as error:
                failure(code, error)
    with phase(context, 'rendering'), context.completed(rendering, window=parallelism(context)) as results:
        for code, result in results:
            try:
                _require(result, 'operation.product.retain')
                references[code] = result.output('reference')
                remember_product(context, product_bases[code], result)
            except _ERRORS as error:
                failure(code, error)
    for code in expected:
        if code not in references:
            continue
        name = names[code]
        try:
            workbooks[name] = context.materialize(references[code], name, role=role, product_key=f'workbook_{code}')
        except _ERRORS as error:
            failure(code, error)
            continue
        context.record(code, group=_WORKBOOKS)
        report = reports[code]
        unavailable = any(entry['status'] != 'processed' for entry in report['issues'].values())
        assessment, rows = histories[code]
        report.update(status='partial' if unavailable or not report['calendar']['closed'] else 'complete_requested_scope',
            workbook=name, analytical_coverage=assessment.status, analytical_findings=assessment.findings, rows=rows)
    return workbooks


def run(context, *, form_codes=FORMS, date_from='2024-01-01', date_to=None,
        banks=None, banking_groups=None, subjects_by_form=None, allow_partial=True,
        format_preference=FORMATS, probe_missing_selected_forms=True, originals_dir=None,
        max_history_rows=3_000_000, index=None, zip_output=True, space_form_files=None, save_originals=False):
    """Build one workbook per selected form from the public feed or named local originals.

    Local mode takes explicitly supplied files named CODE-YYYYMMDD.<format>.
    Each workbook uses its own reporting-date inventory and subject selection.
    Publication coverage, selected-subject absence and numerical qualification
    are recorded independently. Forms 134 and 803 have no reviewed calculation.
    """
    if space_form_files is not None:
        if originals_dir is not None or context.capture is None:
            raise ValueError('Managed form files require one data space input.')
        originals_dir = space_form_files
    if type(save_originals) is not bool or save_originals and context.capture is None:
        raise ValueError('Saving originals requires a data space and a boolean switch.')
    codes = tuple(str(code) for code in form_codes)
    formats = tuple(format_preference)
    if not codes or len(set(codes)) != len(codes) or set(codes) - set(FORMS):
        raise ValueError(f'Choose unique form codes from {FORMS}')
    if not formats or len(set(formats)) != len(formats) or set(formats) - set(FORMATS):
        raise ValueError(f'Choose distinct archive formats from {FORMATS}')
    if type(max_history_rows) is not int or not 1 <= max_history_rows <= 10_000_000:
        raise ValueError('max_history_rows must be from 1 to 10,000,000')
    if any(type(value) is not bool for value in (allow_partial, probe_missing_selected_forms, zip_output)):
        raise ValueError('Policy options require boolean values')
    if originals_dir is not None and index is not None:
        raise ValueError('Choose supplied originals or a publication index.')
    evaluated_at = datetime.now(timezone.utc)
    first = date.fromisoformat(str(date_from))
    last = date.fromisoformat(str(date_to)) if date_to is not None else evaluated_at.date()
    if first > last:
        raise ValueError('Use an increasing reporting-date interval')
    context.allow_partial = allow_partial
    name_mode = 'LEGACY' if banks is None and banking_groups is None and not subjects_by_form else 'SELECTED'
    names = {code: f'CBR_0409{code}_{name_mode}.xlsx' for code in codes}
    role = 'workbook' if zip_output else 'result'
    context.expect(_WORKBOOKS, codes, source='selected_financial_forms', required=False)
    for code, name in names.items():
        context.require_product(f'workbook_{code}', name, role=role)
    context.require_product('forms_report', 'forms.json', role='report')
    filename = f'CBR_FORMS_{first:%Y%m%d}_{last:%Y%m%d}.zip'
    if zip_output:
        context.require_product('forms_zip', filename)
    with phase(context, 'discovery'):
        subjects = _choices_for_forms(codes, banks, banking_groups, subjects_by_form)
        listed, ambiguous, index_report, listing_error = {}, set(), None, None
        index_source = 'caller_local' if originals_dir is not None else 'caller_index' if index is not None else 'publisher_index'
        context.expect('publication_index', (index_source,), source=index_source, required=False)
        query = IssueQuery(mode='range', date_from=first, date_to=last, formats=formats,
            asset_ids=tuple('form-0409' + code for code in codes), ambiguity='report')
        try:
            selected, ambiguous, index_report = select_originals(context, query, originals_dir=originals_dir, index=index)
            listed = {(asset.asset_id[-3:], asset.issue_id): asset for asset in selected}
            context.record(index_source, group='publication_index')
        except _ERRORS as error:
            listing_error = {'code': getattr(error, 'code', 'forms.publication_index_failed'), 'message': str(error)}
            context.record(index_source, group='publication_index', status='failed',
                           diagnostic=listing_error['code'], detail=listing_error['message'])
        expected, reports = {}, {}
        for code in codes:
            source = f'cbr.reporting_forms.f{code}'
            observed_days = {day for form, day in listed.keys() | ambiguous if form == code}
            calendar = context.box.sources.calendar(source)
            end = last
            if date_to is None:
                latest_qualified = calendar.segments[-1].date_until - timedelta(days=1)
                latest_observed = max((date.fromisoformat(day) for day in observed_days), default=date.min)
                end = max(first, min(last, max(latest_qualified, latest_observed)))
            basis = context.box.sources.expectations(source, date_from=first, date_to=end,
                evaluated_at=evaluated_at)
            declared = {issue.issue_key for issue in basis.issues}
            expected[code] = tuple(sorted(declared | observed_days))
            context.expect(f'form_{code}_issues', expected[code], source='form_calendar_and_observed_index',
                           closed=basis.closed, phase='interpreted', basis_identity=basis.identity)
            reports[code] = {'calendar': {'basis_identity': basis.identity, 'closed': basis.closed,
                'limits': basis.limitations, 'date_to': end.isoformat(), 'observed_outside_calendar':
                tuple(sorted(observed_days - declared))}, 'expected': expected[code],
                'subjects': tuple((choice.namespace, choice.subject_id, choice.label) for choice in subjects[code]),
                'issues': {issue: {'inventory_sources': tuple(
                    origin for origin, present in (('declared_calendar', issue in declared),
                                                   (index_source, issue in observed_days)) if present)}
                    for issue in expected[code]}}
        retained, unavailable = {}, {}
        if originals_dir is None and context.mode != 'refresh':
            retained = retained_materials(context.box, tuple(source_key(code, issue)
                for code, days in expected.items() for issue in days), failures=unavailable)
    with phase(context, 'acquisition'):
        originals = _receive_originals(context, expected, listed, ambiguous, retained, unavailable,
            formats, probe_missing_selected_forms and originals_dir is None, reports, listing_error)
    models = _process_forms(context, expected, subjects, originals, reports, save_originals=save_originals)
    workbooks = _workbooks(context, expected, subjects, models, reports, allow_partial=allow_partial,
        max_history_rows=max_history_rows, names=names, role=role)
    summary = {'forms': reports, 'index_error': listing_error, 'index_source': index_source,
               'index_identity': index_report.basis_identity if index_report else None, 'workbooks': len(workbooks)}
    forms_report = json_material(summary, 'forms.json')
    if zip_output:
        members = {**workbooks, 'forms.json': forms_report}
        context.require_product('forms_zip', filename, members=tuple(members))
    context.materialize(forms_report, 'forms.json', role='report', product_key='forms_report')
    if zip_output:
        if not workbooks:
            context.unavailable_product('forms_zip', diagnostic='forms.no_workbooks')
            return summary
        try:
            context.bundle(filename, members, product_key='forms_zip')
        except _ERRORS as error:
            context.record('bundle', status='failed', diagnostic='forms.bundle_failed', detail=str(error))
    return summary
