"""Bank of Russia financial form histories using independently scoped issues."""

from __future__ import annotations

import csv
from collections.abc import Mapping
from datetime import date, datetime, timedelta, timezone
from importlib.resources import files
from pathlib import Path
import re

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.history import HistoryLimits, RevisionPolicy
from stratbox.shared.data.processing import SourceStateKey
from stratbox.shared.data.publications import PublicationAsset
from stratbox.shared.data.selection import IssueQuery, SubjectChoice
from stratbox.shared.errors import StratboxError

from ._archive import json_material
from ._cbr_history import cached_dataset, remember_dataset
from ._publication_index import observed_publications
from ._retained import retained_materials
from ._parallel import completed, parallelism
from ._measurements import phase
from ._file_originals import RETAIN_FILE, retained_material


FORMS = ('101', '102', '123', '135', '802', '805')
BANK = 'cbr.bank.registration'
GROUP = 'cbr.banking_group.registration'
NAMESPACES = {
    '101': (BANK,), '102': (BANK,), '123': (BANK,), '135': (BANK,),
    '802': (GROUP,), '805': (GROUP, BANK),
}
FEED = 'cbr.reporting_forms.publications'
PRODUCT = 'cbr.forms.workbook'
FORMATS = ('rar', 'zip', 'dbf')
_ORIGINAL = re.compile(r'(\d{3})-(\d{4})(\d{2})(\d{2})\.(rar|zip|dbf)', re.IGNORECASE)


class _ActionError(RuntimeError):
    def __init__(self, action, result):
        self.codes = tuple(item.code for item in result.diagnostics)
        self.run_id = result.run_id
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


def _local_originals(directory, codes, start, end, formats):
    root = Path(directory).expanduser().resolve(strict=True)
    if not root.is_dir():
        raise ValueError('originals_dir must be a directory')
    originals = {}
    for item in sorted(root.iterdir()):
        match = _ORIGINAL.fullmatch(item.name)
        if match is None or not item.is_file():
            continue
        code, year, month, day, fmt = match.groups()
        fmt = fmt.lower()
        issued = date.fromisoformat(f'{year}-{month}-{day}')
        if code not in codes or fmt not in formats or not start <= issued <= end:
            continue
        key = code, issued.isoformat()
        chosen = originals.get(key)
        if chosen is None or formats.index(fmt) < formats.index(chosen[1]):
            originals[key] = item, fmt
        elif fmt == chosen[1]:
            raise ValueError(f'Ambiguous local original for form {code} at {issued}')
    return originals


def _key(code, issue):
    return SourceStateKey(FEED, issue, 'form-0409' + code)


def _probe(box, code, issue, fmt):
    with box.invoke('command.request.prepare', target=FEED,
            inputs={'query': {'role': 'asset', 'form_code': code, 'issue_id': issue, 'format': fmt}}) as result:
        request = _require(result, 'command.request.prepare').output('request')
    return PublicationAsset(FEED, issue, 'form-0409' + code, request.url, fmt,
        {'discovery': 'explicit_locator'})


def _receive_arguments(context, asset, retained):
    coord = fingerprint((asset.source_id, asset.issue_id, asset.asset_id))
    inputs = {'locator': asset,
        'destination': context.relative(context.workspace / 'retained' / 'forms-originals' / coord)}
    if context.mode == 'update' and retained is not None and retained.baseline is not None:
        inputs['retained'] = retained.baseline
    return {'target': FEED, 'inputs': inputs}


def _reopen(context, code, issue, selected, retained, fmt):
    box = context.box
    asset = selected if selected is not None and selected.format == fmt else _probe(box, code, issue, fmt)
    with box.invoke('command.request.prepare', target=FEED, inputs={'locator': asset}) as request:
        request = _require(request, 'command.request.prepare').output('request')
    with box.invoke('command.material.inspect', inputs={'material': retained.reference}) as inspection:
        inspection = _require(inspection, 'command.material.inspect').output('inspection')
    with box.invoke('command.material.identify', target=FEED, inputs={
            'material': retained.reference, 'retained': retained.acquisition, 'inspection': inspection,
            'asset': asset, 'request': request}) as identified:
        material = _require(identified, 'command.material.identify').output('material')
    if material.claim.attribution != 'verified':
        raise ValueError(f'The retained archive is missing verified acquisition evidence for {code}/{issue}')
    return material, inspection.format


def _retained_format(candidate, selected, formats):
    fmt = candidate.reference.metadata.get('format')
    if fmt not in formats and selected is not None:
        fmt = selected.format
    if fmt not in formats:
        fmt = Path(str(candidate.reference.metadata.get('filename', ''))).suffix.lstrip('.').lower()
    return fmt if fmt in formats else None


def _receive_originals(context, expected, listed, ambiguous, retained, supplied, formats,
        probe, reports, listing_error):
    """Complete one acquisition selection covering every selected form."""
    originals, attempts, jobs = {}, {}, []
    snapshot = context.box.overlay(RETAIN_FILE) if supplied else None
    for code, issues in expected.items():
        report = reports[code]['issues']
        for issue in issues:
            coordinate, key = (code, issue), _key(code, issue)
            try:
                if fingerprint((key.source_id, key.issue_id, key.asset_id)) in ambiguous:
                    raise ValueError('Several equally preferred archive revisions were observed')
                local = supplied.get(coordinate)
                candidate, selected = retained.get(key), listed.get(coordinate)
                if local is not None:
                    path, fmt = local
                    source = f'cbr.reporting_forms.f{code}'
                    asset = PublicationAsset(source, issue, 'main', context.relative(path),
                        fmt, {'discovery': 'caller_local'})
                    attempts[coordinate] = (asset,)
                    destination = context.workspace / 'retained' / 'forms-originals' / fingerprint(coordinate)
                    jobs.append((coordinate, RETAIN_FILE.id, {
                        'target': source, 'snapshot': snapshot, 'inputs': {'locator': asset,
                            'destination': context.relative(destination)}}))
                elif context.mode in {'offline', 'rebuild'}:
                    fmt = _retained_format(candidate, selected, formats) if candidate is not None else None
                    if fmt is not None:
                        originals[coordinate] = _reopen(context, code, issue, selected, candidate, fmt)
                else:
                    options = ((selected,) if selected is not None else
                               tuple(_probe(context.box, code, issue, fmt) for fmt in formats) if probe else ())
                    if options:
                        attempts[coordinate] = options
                        jobs.append((coordinate, 'operation.material.receive',
                                     _receive_arguments(context, options[0], candidate)))
            except (RuntimeError, OSError, ValueError, StratboxError) as error:
                _issue_failure(context, code, issue, report, error)
    while jobs:
        following = []
        with completed(context.box, jobs, window=parallelism(context)) as results:
            for coordinate, result in results:
                code, issue = coordinate
                options = attempts[coordinate]
                local = coordinate in supplied
                action = RETAIN_FILE.id if local else 'operation.material.receive'
                try:
                    _require(result, action)
                    material = result.output('material')
                    fmt = options[0].format if local else result.output('inspection').format
                    if local:
                        material, _ = retained_material(result)
                    elif result.output('receipt').status != 'confirmed':
                        raise RuntimeError('The remote original has no confirmed retention receipt.')
                    originals[coordinate] = material, fmt
                except _ActionError as error:
                    if not local and 'http.not_found' in error.codes and len(options) > 1:
                        attempts[coordinate] = options[1:]
                        following.append((coordinate, 'operation.material.receive', _receive_arguments(
                            context, options[1], retained.get(_key(code, issue)))))
                    else:
                        _issue_failure(context, code, issue, reports[code]['issues'], error)
                except (RuntimeError, OSError, ValueError, StratboxError) as error:
                    _issue_failure(context, code, issue, reports[code]['issues'], error)
        jobs = following
    for code, issues in expected.items():
        for issue in issues:
            if (code, issue) not in originals and issue not in reports[code]['issues']:
                reports[code]['issues'][issue] = {'status': 'missing'}
                context.record(f'{code}/{issue}', status='missing',
                    diagnostic='forms.original_not_observed', detail=listing_error)
    return originals


def _model_evidence(model, choices, *, cache_hit):
    present = {(row['subject_namespace'], row['subject']) for row in model.rows}
    return {'absent_subjects': tuple((item.namespace, item.subject_id) for item in choices
                if (item.namespace, item.subject_id) not in present),
        'model_findings': model.assessment.findings, 'assessment': model.assessment.status,
        'rows': len(model.rows), 'cache_hit': cache_hit}



def _issue_failure(context, code, issue, report, error):
    if isinstance(error, _ActionError):
        codes = tuple(dict.fromkeys(error.codes))
        status = 'missing' if 'http.not_found' in codes else 'failed'
        report[issue] = {'status': status, 'diagnostics': codes, 'run_id': error.run_id}
    else:
        status = 'failed'
        codes = (getattr(error, 'code', 'forms.issue_failed'),)
        report[issue] = {'status': status, 'error': str(error)}
    context.record(f'{code}/{issue}', status=status, diagnostic=codes, detail=str(error))


def _process_forms(context, expected, choices_by_form, originals, reports):
    """Extract every selected issue before jointly calculating the accepted models."""
    models, bases, jobs, calculations = {}, {}, [], []

    def accepted(code, issue, identity, model, model_ref, *, cache_hit):
        models[code, issue] = model_ref
        reports[code]['issues'][issue] = {'status': 'processed', 'sha256': identity.sha256,
            **_model_evidence(model, choices_by_form[code], cache_hit=cache_hit)}
        context.record(f'{code}/{issue}')

    for code, issues in expected.items():
        choices = choices_by_form[code]
        for issue in issues:
            original = originals.get((code, issue))
            if original is None:
                continue
            material, fmt = original
            basis = 'forms.financial_model', code, issue, material.identity, fmt, choices
            try:
                cached = cached_dataset(context, basis)
                if cached is not None:
                    accepted(code, issue, material.identity, *cached, cache_hit=True)
                    continue
                bases[code, issue] = basis, material.identity
                jobs.append(((code, issue), 'scenario.series.refresh', {
                    'target': f'cbr.reporting_forms.f{code}',
                    'inputs': {'material': material, 'issue': issue},
                    'parameters': {'format': fmt, 'placement': 'staged', 'subject_selection': choices}}))
            except (RuntimeError, OSError, ValueError, StratboxError) as error:
                _issue_failure(context, code, issue, reports[code]['issues'], error)
    with phase(context, 'extraction'), completed(context.box, jobs, window=parallelism(context)) as results:
        for (code, issue), result in results:
            choices, report = choices_by_form[code], reports[code]['issues']
            try:
                _require(result, 'scenario.series.refresh')
                dataset, source_ref = result.output('dataset'), result.accepted_use('dataset')
                if dataset.source_id != f'cbr.reporting_forms.f{code}' or dataset.issue_id != issue:
                    raise ValueError(f'The accepted dataset does not identify form {code} at {issue}')
                present = {(row['subject_namespace'], row['subject']) for row in dataset.rows}
                missing = tuple((item.namespace, item.subject_id) for item in choices
                    if (item.namespace, item.subject_id) not in present)
                if len(missing) == len(choices):
                    report[issue] = {'status': 'processed', 'sha256': bases[code, issue][1].sha256,
                        'absent_subjects': missing, 'source_findings': dataset.assessment.findings}
                    context.record(f'{code}/{issue}')
                else:
                    calculations.append(((code, issue), 'command.calculate.formula', {
                        'target': f'cbr.forms.f{code}.model',
                        'inputs': {'dataset': context.box.evidence.bind(source_ref)}}))
            except (RuntimeError, OSError, ValueError, StratboxError) as error:
                _issue_failure(context, code, issue, report, error)
    with phase(context, 'calculation'), completed(context.box, calculations, window=parallelism(context)) as results:
        for (code, issue), result in results:
            try:
                _require(result, 'command.calculate.formula')
                model, model_ref = result.output('dataset'), result.accepted_use('dataset')
                basis, identity = bases[code, issue]
                remember_dataset(context, basis, model_ref)
                accepted(code, issue, identity, model, model_ref, cache_hit=False)
            except (RuntimeError, OSError, ValueError, StratboxError) as error:
                _issue_failure(context, code, issue, reports[code]['issues'], error)
    return {code: tuple(models[code, issue] for issue in issues if (code, issue) in models)
            for code, issues in expected.items()}


def _workbooks(context, expected, subjects, models, reports, *, allow_partial,
        max_history_rows, name_mode, role):
    jobs, rendering, histories, references, workbooks = [], [], {}, {}, {}

    def failure(code, error):
        reports[code]['status'] = 'workbook_failed'
        context.record(f'{code}/workbook', status='failed', diagnostic='forms.workbook_failed', detail=str(error))

    for code, required in expected.items():
        report = reports[code]
        unavailable = any(entry['status'] != 'processed' for entry in report['issues'].values())
        if not report['calendar']['closed']:
            context.record(f'{code}/calendar', status='missing', diagnostic='forms.calendar_scope_open')
        if not models[code]:
            report['status'] = 'no_selected_observations'
            context.record(f'{code}/workbook', status='missing', diagnostic='forms.no_selected_observations')
            continue
        if not allow_partial and (unavailable or not report['calendar']['closed']):
            report['status'] = 'incomplete_requested_scope'
            context.record(f'{code}/workbook', status='failed', diagnostic='forms.strict_publication_coverage_required')
            continue
        policy = RevisionPolicy(expected_issues=required, max_rows=max_history_rows,
            limits=HistoryLimits(max_candidates=max_history_rows, max_coordinates=max_history_rows,
                                 max_witnesses=max_history_rows))
        jobs.append((code, 'operation.observations.history', {'target': f'cbr.forms.f{code}.model',
            'inputs': {'datasets': tuple(context.box.evidence.bind(ref) for ref in models[code]), 'policy': policy}}))
    with phase(context, 'calculation'), completed(context.box, jobs, window=parallelism(context)) as results:
        for code, result in results:
            try:
                _require(result, 'operation.observations.history')
                history, history_ref = result.output('dataset'), result.accepted_use('dataset')
                histories[code] = history.assessment, len(history.rows)
                rendering.append((code, 'operation.product.retain', {'target': PRODUCT, 'inputs': {
                    'dataset': context.box.evidence.bind(history_ref),
                    'destination': context.relative(context.workspace / 'retained' / 'forms-products' / code)},
                    'parameters': {'subject_selection': subjects[code], 'format': 'xlsx'}}))
            except (RuntimeError, OSError, ValueError, StratboxError) as error:
                failure(code, error)
    with phase(context, 'rendering'), completed(context.box, rendering, window=parallelism(context)) as results:
        for code, result in results:
            try:
                _require(result, 'operation.product.retain')
                references[code] = result.output('reference')
            except (RuntimeError, OSError, ValueError, StratboxError) as error:
                failure(code, error)
    for code in expected:
        if code not in references:
            continue
        name = f'CBR_0409{code}_{name_mode}.xlsx'
        try:
            workbooks[name] = context.materialize(references[code], name, role=role)
        except (RuntimeError, OSError, ValueError, StratboxError) as error:
            failure(code, error)
            continue
        context.record(f'{code}/workbook')
        report = reports[code]
        unavailable = any(entry['status'] != 'processed' for entry in report['issues'].values())
        assessment, rows = histories[code]
        report.update(status='partial' if unavailable or not report['calendar']['closed'] else 'complete_requested_scope',
            workbook=name, analytical_coverage=assessment.status, analytical_findings=assessment.findings, rows=rows)
    return workbooks


def run(context, *, form_codes=FORMS, date_from='2024-01-01', date_to=None,
        banks=None, banking_groups=None, subjects_by_form=None, allow_partial=True,
        format_preference=FORMATS, probe_missing_selected_forms=True, originals_dir=None,
        max_history_rows=3_000_000, index=None, zip_output=True):
    """Build one workbook per selected form from the public feed or named local originals.

    Local mode takes explicitly supplied files named CODE-YYYYMMDD.<format>.
    Each workbook uses its own reporting-date inventory and subject selection.
    Publication coverage, selected-subject absence and numerical qualification
    are recorded independently. Forms 134 and 803 have no reviewed calculation.
    """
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
    evaluated_at = datetime.now(timezone.utc)
    first, last = date.fromisoformat(date_from), date.fromisoformat(date_to) if date_to else evaluated_at.date()
    if first > last:
        raise ValueError('Use an increasing reporting-date interval')
    with phase(context, 'discovery'):
        subjects = _choices_for_forms(codes, banks, banking_groups, subjects_by_form)
        listed, ambiguous, supplied = {}, set(), {}
        listing_error = None
        if originals_dir is not None:
            supplied = _local_originals(originals_dir, codes, first, last, formats)
        else:
            query = IssueQuery(mode='range', date_from=first, date_to=last, formats=formats,
                asset_ids=tuple('form-0409' + code for code in codes), ambiguity='report')
            try:
                selection, report, _ = observed_publications(context, FEED, query, index=index)
                listed = {(asset.asset_id[-3:], asset.issue_id): asset for asset in selection.entries}
                ambiguous = set(report.ambiguous)
            except (RuntimeError, ValueError, OSError, StratboxError) as exc:
                listing_error = str(exc)
        calendars, expected = {}, {}
        for code in codes:
            source = f'cbr.reporting_forms.f{code}'
            observed_days = {day for form, day in (*listed, *supplied) if form == code}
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
            calendars[code] = {'basis_identity': basis.identity, 'closed': basis.closed,
                'limits': basis.limitations, 'date_to': end.isoformat(), 'observed_outside_calendar':
                tuple(sorted(observed_days - declared))}
        retained = {}
        if originals_dir is None and context.mode != 'refresh':
            retained = retained_materials(context.box, tuple(
                _key(code, issue) for code, days in expected.items() for issue in days))
        reports = {code: {'calendar': calendars[code], 'expected': expected[code],
            'subjects': tuple((choice.namespace, choice.subject_id, choice.label) for choice in subjects[code]),
            'issues': {}} for code in codes}
    with phase(context, 'acquisition'):
        originals = _receive_originals(context, expected, listed, ambiguous, retained, supplied,
            formats, probe_missing_selected_forms and originals_dir is None, reports, listing_error)
    models = _process_forms(context, expected, subjects, originals, reports)
    name_mode = 'LEGACY' if banks is None and banking_groups is None and not subjects_by_form else 'SELECTED'
    workbooks = _workbooks(context, expected, subjects, models, reports, allow_partial=allow_partial,
        max_history_rows=max_history_rows, name_mode=name_mode, role='workbook' if zip_output else 'result')
    if zip_output and workbooks:
        members = {**workbooks, 'forms.json': json_material({'forms': reports}, 'forms.json')}
        try:
            context.bundle(f'CBR_FORMS_{first:%Y%m%d}_{last:%Y%m%d}.zip', members)
        except (RuntimeError, OSError, ValueError, StratboxError) as error:
            context.record('bundle', status='failed', diagnostic='forms.bundle_failed', detail=str(error))
            for name in workbooks:
                context.artifacts[name]['role'] = 'result'
    return {'forms': reports, 'index_error': listing_error, 'workbooks': len(workbooks)}
