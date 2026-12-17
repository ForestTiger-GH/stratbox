"""Bank of Russia financial form histories using independently scoped issues."""

from __future__ import annotations

import csv
from collections.abc import Mapping
from dataclasses import asdict, replace
from datetime import date
from importlib.resources import files
from time import monotonic

from stratbox.shared.data.selection import SubjectChoice
from stratbox.shared.data.state_evidence import AcceptedUseRef
from stratbox.shared.errors import StratboxError

from .._space_sources import asset_filename
from .._space_sources_dbf import readable_physical
from ._archive import json_material
from ._cbr_history import cached_dataset, cached_product, history_request, product_basis, remember_dataset, remember_product
from ._form_calendar import form_now
from ._form_inputs import _retained_format, plan_forms, rows_basis
from ._form_pipeline import advance_forms
from ._measurements import phase
from ._file_originals import RETAIN_FILE, retained_material
from ._reporting_forms_originals import (
    FORMATS, direct_asset, publisher_gap, receive_original, reopen_original, source_key,
)


FORMS = ('101', '102', '123', '135', '802', '805')
BANK = 'cbr.bank.registration'
GROUP = 'cbr.banking_group.registration'
# Explicit legacy candidate identifiers. A matching bank number does not establish group membership.
DEFAULT_GROUP_IDS = ('1326', '1000', '2312', '3349', '1978', '2546', '3292', '2272', '328',
                     '1481', '963', '3251', '2673', '2209', '354')
NAMESPACES = {
    '101': (BANK,), '102': (BANK,), '123': (BANK,), '135': (BANK,),
    '802': (GROUP,), '805': (GROUP, BANK),
}
PRODUCT = 'cbr.forms.workbook'
_WORKBOOKS = 'workbooks'
_ERRORS = (RuntimeError, OSError, ValueError, StratboxError)


class _ActionError(RuntimeError):
    def __init__(self, action, result):
        self.action = action
        self.outcome = result.outcome
        self.codes = tuple(item.code for item in result.diagnostics) or ('forms.issue_failed',)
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
    if banks is None:
        source = files('stratbox.shared.reference.banks').joinpath('_resources/selections/cbr_legacy.csv')
        with source.open('r', encoding='utf-8-sig', newline='') as stream:
            legacy = sorted(csv.DictReader(stream), key=lambda row: int(row['sort']))
    bank_pairs = banks if banks is not None else tuple((row['regn'], row['bank']) for row in legacy)
    group_pairs = banking_groups if banking_groups is not None else tuple(
        (key, f'Group {key}') for key in DEFAULT_GROUP_IDS)
    default = {BANK: tuple((BANK, *pair) for pair in bank_pairs),
        GROUP: tuple((GROUP, *pair) for pair in group_pairs)}
    choices_by_form = {}
    for code in codes:
        cand = (overrides or {}).get(code)
        if cand is None:
            if code == '805' and banks is not None:
                cand = default[GROUP] + default[BANK] if banking_groups is not None else default[BANK]
            else:
                cand = default[NAMESPACES[code][0]]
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
                             diagnostic_refs=error.diagnostic_refs, failed_action=error.action)
    else:
        status = 'failed'
        codes = (getattr(error, 'code', str(error) if str(error) == 'forms.ambiguous_publication' else 'forms.issue_failed'),)
        report[issue].update(status=status, error=str(error), diagnostics=codes)
    if ('http.origin_suspended' in codes and not report[issue].get('acquisition_attempts')
            and _publisher_unavailable(report[issue])):
        status = 'not_attempted'
        report[issue]['status'] = status
    context.record(issue, group=f'form_{code}_issues', status=status, diagnostic=codes, detail=str(error))


def selected_subjects(*, form_codes=FORMS, banks=None, banking_groups=None, subjects_by_form=None, **_):
    """Expose the exact namespaced choice before discovery and processing."""
    codes = tuple(str(code) for code in form_codes)
    if not codes or len(set(codes)) != len(codes) or set(codes) - set(FORMS):
        raise ValueError(f'Choose unique form codes from {FORMS}')
    choices = _choices_for_forms(codes, banks, banking_groups, subjects_by_form)
    return {code: tuple((s.namespace, s.subject_id, s.label) for s in subjects)
            for code, subjects in choices.items()}


def _request(context, key, stage, action, arguments):
    with phase(context, stage):
        result = yield stage, action, arguments, key
        return _require(result, action)


def _missing(context, plan, key, diagnostic):
    code, day = key
    status = ('failed' if diagnostic.startswith('retained_') and diagnostic not in {
        'retained_original_unavailable', 'retained_file_missing'} else 'missing')
    plan.reports[code]['issues'][day].update(status=status, diagnostics=(diagnostic,))
    context.record(day, group=f'form_{code}_issues', status=status, diagnostic=diagnostic,
                   detail=plan.summary['index_error'])


def _receive(context, plan, key, formats, save_originals):
    code, day = key
    target = f'cbr.reporting_forms.f{code}'
    issue = plan.reports[code]['issues'][day]
    item = plan.items[key]
    if item.error:
        raise item.error
    asset = item.asset
    group = f'form_{code}_issues'
    if (item.record or item.readables) and (not save_originals or item.parent):
        if save_originals:
            context.capture.select(item.parent)
        kind = 'records' if item.record else 'readables'
        issue['original'] = {'kind': kind, 'sha256': item.digest}
        context.stage(group, day, kind)
        return
    local = asset is not None and asset.metadata.get('discovery') == 'caller_local'
    candidate = plan.retained.get(source_key(*key))
    restore = (context.mode in {'offline', 'rebuild'} or
               (item.digest and not local and candidate and candidate.reference.identity.sha256 == item.digest))
    context.stage(group, day, 'acquisition')
    if not local and restore:
        fmt = _retained_format(candidate, asset, formats) if candidate is not None else None
        if fmt is None:
            _missing(context, plan, key, plan.unavailable.get(source_key(*key),
                'forms.original_not_retained' if asset else 'forms.original_not_observed'))
            return
        asset = asset or direct_asset(context, code, day, fmt)
        with phase(context, 'acquisition'):
            material = reopen_original(context, candidate, asset)
        issue['original'] = {'kind': 'reopened_retained', 'locator': asset.locator, 'format': fmt,
                             'sha256': material.identity.sha256}
    else:
        if asset is None and not plan.probe:
            _missing(context, plan, key, 'forms.original_not_observed')
            return
        if local:
            if plan.local_snapshot is None:
                plan.local_snapshot = context.box.overlay(RETAIN_FILE)
            asset = replace(asset, source_id=target, asset_id='main')
        choices = (asset.format,) if asset else formats
        for position, fmt in enumerate(choices):
            selected = asset or direct_asset(context, code, day, fmt)
            action, arguments = receive_original(context, selected, candidate,
                context.workspace / 'retained' / 'forms-originals', target=target,
                snapshot=plan.local_snapshot if local else None)
            try:
                result = yield from _request(context, key, 'acquisition', action, arguments)
            except _ActionError as error:
                if 'http.origin_suspended' not in error.codes:
                    issue.setdefault('acquisition_attempts', []).append({'locator': selected.locator,
                        'format': fmt, 'diagnostics': error.codes, 'run_id': error.run_id})
                if 'http.not_found' not in error.codes or position == len(choices) - 1:
                    raise
                continue
            asset = selected
            if local:
                material, _ = retained_material(result)
                status = None
                if item.digest is not None and item.digest != material.identity.sha256:
                    raise ValueError('The selected local file changed during acquisition.')
            else:
                if result.output('inspection').format != fmt:
                    raise ValueError('The selected publication has an unexpected physical format.')
                if result.output('receipt').status != 'confirmed':
                    raise RuntimeError('The remote original has no confirmed retention receipt.')
                material = result.output('material')
                status = result.output('evidence').status_code
            issue['original'] = {'kind': asset.metadata.get('discovery'), 'locator': asset.locator,
                'format': fmt, 'sha256': material.identity.sha256, 'http_status': status}
            break
    item.material, item.asset, item.digest = material, asset, material.identity.sha256
    if save_originals:
        if item.parent is None:
            item.parent = context.capture.original(target, day, material, asset_filename(asset),
                                                    asset_id=f'form-0409{code}')
        else:
            context.capture.select(item.parent)


def _extract(context, key, item, choices):
    code, day = key
    target = f'cbr.reporting_forms.f{code}'
    context.stage(f'form_{code}_issues', day, 'extraction')
    if item.readables:
        space = context.capture.space
        route = space.routes.resolve(target)
        with phase(context, 'extraction'):
            physical = readable_physical(space, route, item.readables)
        for ref in item.readables:
            context.capture.select(ref)
        tables = yield from _request(context, key, 'extraction', 'command.table.extract',
            {'target': target, 'inputs': {'physical': physical}, 'parameters': {'issue_id': day}})
        arguments = {'target': target,
            'inputs': {'tables': tables.output('tables'), 'issue': {'issue_id': day, 'as_of': day}},
            'parameters': {'subject_selection': choices}}
        action = 'operation.series.extract_any'
    else:
        arguments = {'target': target, 'inputs': {'material': item.material, 'issue': day},
            'parameters': {'format': item.asset.format, 'placement': 'staged', 'subject_selection': choices}}
        action = 'scenario.series.refresh'
    result = yield from _request(context, key, 'extraction', action, arguments)
    return result.output('dataset'), result.accepted_use('dataset')


def _record_form(context, key, dataset, accepted, choices, item, signature):
    code, day = key
    context.capture.records(f'cbr.reporting_forms.f{code}', day, dataset, accepted,
        source_sha256=item.digest, parent=item.parent, asset_id=f'form-0409{code}',
        # A header-only table advances the source head even when every
        # selected subject disappeared from a valid replacement issue.
        empty_columns=('subject_namespace', 'subject', 'metric', 'unit', 'scale', 'measure_kind', 'period',
                       'period_kind', 'perimeter', 'value', 'value_status', 'raw_token', 'form', 'source_dataset',
                       'source_code', 'measure', 'reporting_date', 'evidence_ref', 'dimensions', 'subject_order',
                       'subject_label'),
        metadata={'subjects': [[s.namespace, s.subject_id] for s in choices],
                  'selection_status': 'observed' if dataset.rows else 'no_selected_subjects',
                  'forms_signature': signature, 'forms_accepted': asdict(accepted)})


def _source_rows(context, plan, key, choices, basis):
    code, day = key
    issue = plan.reports[code]['issues'][day]
    item = plan.items[key]
    cached = cached_dataset(context, basis)
    if cached is None and item.record is not None:
        accepted = AcceptedUseRef(**item.record.metadata['forms_accepted'])
        if accepted.value_identity != item.record.metadata['identity']:
            raise ValueError('The stored source row identity does not match the accepted selection.')
        cached = context.box.evidence.value(accepted, max_bytes=256 * 1024**2), accepted
    issue['source_cache_hit'] = cached is not None
    if cached is None:
        dataset, accepted = yield from _extract(context, key, item, choices)
    else:
        dataset, accepted = cached
    if dataset.source_id != f'cbr.reporting_forms.f{code}' or dataset.issue_id != day:
        raise ValueError(f'The accepted dataset does not identify form {code} at {day}')
    if item.record is None and context.capture is not None:
        _record_form(context, key, dataset, accepted, choices, item, plan.inventory.signature(basis))
    if cached is None:
        remember_dataset(context, basis, accepted)
    return dataset, accepted


def _calculate(context, plan, key, subjects, models):
    code, day = key
    group = f'form_{code}_issues'
    issue = plan.reports[code]['issues'][day]
    item = plan.items[key]
    choices = tuple(replace(choice, label=None) for choice in sorted(
        subjects[code], key=lambda choice: (choice.namespace, choice.subject_id)))
    source_basis = rows_basis(*key, item.digest, choices)
    basis = ('forms.financial_model', *source_basis[1:])
    if plan.inventory is not None and item.record is None:
        item.record = plan.inventory.record(key, item.digest, choices)
    if item.record:
        context.capture.select(item.record)
    issue.update(records_reused=item.record is not None, sha256=item.digest)
    cached = cached_dataset(context, basis)
    if cached is None or context.capture is not None and item.record is None:
        dataset, source_ref = yield from _source_rows(context, plan, key, choices, source_basis)
        present = {(row['subject_namespace'], row['subject']) for row in dataset.rows}
        missing = tuple((item.namespace, item.subject_id) for item in choices
                        if (item.namespace, item.subject_id) not in present)
        if len(missing) == len(choices):
            issue.update(status='processed', numerical_model='no_selected_subjects',
                         absent_subjects=missing, source_findings=dataset.assessment.findings)
            context.record(day, group=group)
            return
        del dataset
    if cached is not None:
        model, model_ref = cached
        context.stage(group, day, 'model_reused')
    else:
        context.stage(group, day, 'calculation')
        result = yield from _request(context, key, 'calculation', 'command.calculate.formula', {
            'target': f'cbr.forms.f{code}.model', 'inputs': {'dataset': context.box.evidence.bind(source_ref)}})
        model, model_ref = result.output('dataset'), result.accepted_use('dataset')
        remember_dataset(context, basis, model_ref)
    models[key] = model_ref
    issue.update(status='processed', **_model_evidence(model, choices, cache_hit=cached is not None))
    context.record(day, group=group)


def _publisher_unavailable(entry):
    """Keep corrupt inputs, policy violations and internal errors fatal."""
    if entry.get('failed_action') != 'operation.material.receive':
        return False
    return publisher_gap(entry.get('diagnostics', ()))


def _workbook(context, plan, code, subjects, models, workbooks, options):
    names, role, allow_partial, max_history_rows = options
    name = names[code]
    required = plan.expected[code]
    selected = tuple(models[code, day] for day in required if (code, day) in models)
    report = plan.reports[code]
    unavailable = any(entry['status'] != 'processed' for entry in report['issues'].values())
    failures = [entry for entry in report['issues'].values() if entry['status'] in {'failed', 'not_attempted'}]
    report['publication_coverage'] = ('unknown' if not report['calendar']['closed'] else
                                      'partial' if unavailable else 'complete')
    report['included_issues'] = tuple(day for day in required if (code, day) in models)
    report['absent_subject_issues'] = tuple(day for day, entry in report['issues'].items()
                                           if entry.get('absent_subjects'))
    report['numerical_coverage'] = 'unavailable'
    # A missing publisher file can leave an independent book usable. A
    # corrupt input or internal failure must not look like a network gap,
    # even when another date in the same form produced observations.
    if any(not _publisher_unavailable(entry) for entry in failures):
        report['status'] = 'issue_processing_failed'
        context.record(code, group=_WORKBOOKS, status='failed', diagnostic='forms.issue_processing_failed')
        context.fail_product(f'workbook_{code}', diagnostic='forms.issue_processing_failed')
        return
    if not selected:
        report['status'] = 'publisher_unavailable' if failures else 'no_selected_observations'
        diagnostic = 'forms.' + report['status']
        context.record(code, group=_WORKBOOKS, status='missing', diagnostic=diagnostic)
        if failures and not allow_partial:
            context.fail_product(f'workbook_{code}', diagnostic=diagnostic)
        else:
            context.unavailable_product(f'workbook_{code}', diagnostic=diagnostic)
        return
    if not allow_partial and (unavailable or not report['calendar']['closed']):
        report['status'] = 'incomplete_requested_scope'
        context.record(code, group=_WORKBOOKS, status='failed', diagnostic='forms.strict_publication_coverage_required')
        context.fail_product(f'workbook_{code}', diagnostic='forms.strict_publication_coverage_required')
        return
    try:
        context.stage(_WORKBOOKS, code, 'history')
        basis, arguments = history_request(context, f'cbr.forms.f{code}.model', selected,
                                            required, 'reject', max_rows=max_history_rows)
        cached = cached_dataset(context, basis)
        report['history_cache_hit'] = cached is not None
        if cached is None:
            result = yield from _request(context, code, 'calculation', 'operation.observations.history', arguments)
            history, history_ref = result.output('dataset'), result.accepted_use('dataset')
            remember_dataset(context, basis, history_ref)
        else:
            history, history_ref = cached
        assessment, rows = history.assessment, len(history.rows)
        del history
        parameters = {'subject_selection': subjects[code], 'format': 'xlsx'}
        basis = product_basis(PRODUCT, history_ref, parameters)
        reference = cached_product(context, basis)
        report['workbook_cache_hit'] = reference is not None
        context.stage(_WORKBOOKS, code, 'rendering')
        if reference is None:
            result = yield from _request(context, code, 'rendering', 'operation.product.retain', {
                'target': PRODUCT, 'inputs': {'dataset': context.box.evidence.bind(history_ref),
                    'destination': context.relative(context.workspace / 'retained' / 'forms-products' / code)},
                'parameters': parameters})
            reference = result.output('reference')
            remember_product(context, basis, result)
        workbooks[name] = context.materialize(reference, name, role=role, product_key=f'workbook_{code}')
    except _ERRORS as error:
        report.update(status='workbook_failed', workbook_error=str(error))
        if isinstance(error, _ActionError):
            report.update(workbook_run_id=error.run_id, workbook_diagnostic_refs=error.diagnostic_refs)
        context.record(code, group=_WORKBOOKS, status='failed', diagnostic='forms.workbook_failed', detail=str(error))
        context.fail_product(f'workbook_{code}', diagnostic='forms.workbook_failed',
                             status='unknown' if getattr(error, 'outcome', None) == 'unknown' else 'failed')
        return
    elapsed = round(monotonic() - plan.started, 6)
    if 'first_workbook' not in plan.summary:
        plan.summary.update(first_workbook=name, first_workbook_seconds=elapsed)
    context.record(code, group=_WORKBOOKS, detail={'workbook': name, 'ready_after_seconds': elapsed})
    complete = report['publication_coverage'] == 'complete'
    report['numerical_coverage'] = ('complete' if complete and not report['absent_subject_issues']
                                    and assessment.status == 'complete' else 'partial')
    report.update(ready_after_seconds=elapsed, status='complete_requested_scope' if complete else 'partial',
        workbook=name, analytical_coverage=assessment.status, analytical_findings=assessment.findings, rows=rows)


def _acquire(context, plan, key, formats, save_originals):
    try:
        yield from _receive(context, plan, key, formats, save_originals)
    except _ERRORS as error:
        _issue_failure(context, *key, plan.reports[key[0]]['issues'], error)


def _coordinates(plan):
    """Interleave forms to keep smaller selections out of long single-form queues."""
    return sorted(((code, day) for code, days in plan.expected.items() for day in days),
                  key=lambda key: key[1])


def _process_forms(context, plan, subjects, formats, save_originals, options):
    """Only a workbook's own selected dates must finish before that workbook can run."""
    models, workbooks = {}, {}
    remaining = {code: len(days) for code, days in plan.expected.items()}

    def chain(key):
        code, day = key
        issues = plan.reports[code]['issues']
        if plan.inventory is not None:
            yield from _acquire(context, plan, key, formats, save_originals)
        if 'status' not in issues[day]:
            try:
                yield from _calculate(context, plan, key, subjects, models)
            except _ERRORS as error:
                _issue_failure(context, code, day, issues, error)
        plan.items[key].material = None
        remaining[code] -= 1
        if not remaining[code]:
            yield from _workbook(context, plan, code, subjects, models, workbooks, options)

    def chains():
        for code, count in remaining.items():
            if not count:
                yield _workbook(context, plan, code, subjects, models, workbooks, options)
        # Complete short books first. The shared window can already admit
        # the next form while the last issues of its predecessor are in flight.
        for code in sorted(plan.expected, key=lambda key: len(plan.expected[key])):
            for day in plan.expected[code]:
                yield chain((code, day))

    advance_forms(context, chains())
    return {name: workbooks[name] for name in options[0].values() if name in workbooks}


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
    managed = context.capture is not None and originals_dir is None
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
    if not managed and originals_dir is not None and index is not None:
        raise ValueError('Choose supplied originals or a publication index.')
    started = getattr(context._progress, 'started', monotonic())
    evaluated_at = form_now()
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
        plan = plan_forms(context, subjects, first, last, evaluated_at, open_end=date_to is None,
            formats=formats, originals_dir=originals_dir, managed=managed, index=index,
            probe=probe_missing_selected_forms, save_originals=save_originals)
    plan.started = started
    if not managed:
        # Standalone local/index runs preserve the acquisition snapshot contract.
        advance_forms(context, (_acquire(context, plan, key, formats, save_originals)
                                for key in _coordinates(plan)))
    workbooks = _process_forms(context, plan, subjects, formats, save_originals,
                               (names, role, allow_partial, max_history_rows))
    summary = {**plan.summary, 'workbooks': len(workbooks)}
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
