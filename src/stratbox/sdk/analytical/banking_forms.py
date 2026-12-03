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
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.processing import SourceStateKey
from stratbox.shared.data.publications import PublicationAsset
from stratbox.shared.data.selection import IssueQuery, SubjectChoice
from stratbox.shared.errors import StratboxError

from ._archive import json_material
from ._cbr_history import cached_dataset, remember_dataset
from ._publication_index import observed_publications
from ._retained import retained_materials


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
_ISSUE_WINDOW = 3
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


def _accepted(box, action, *, inputs, target=None, parameters=None):
    with box.invoke(action, inputs=inputs, target=target, parameters=parameters or {}) as result:
        _require(result, action)
        return result.output('dataset'), result.accepted_use('dataset')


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


def _receive(context, asset, retained):
    coord = fingerprint((asset.source_id, asset.issue_id, asset.asset_id))
    inputs = {'locator': asset,
        'destination': context.relative(context.workspace / 'retained' / 'forms-originals' / coord)}
    if context.mode == 'update' and retained is not None and retained.baseline is not None:
        inputs['retained'] = retained.baseline
    with context.box.invoke('operation.material.receive', target=FEED, inputs=inputs) as result:
        _require(result, 'operation.material.receive')
        return result.output('material'), result.output('inspection').format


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


def _original(context, code, issue, selected, retained, local, formats, probe):
    if local is not None:
        path, fmt = local
        source = f'cbr.reporting_forms.f{code}'
        return Material(path.read_bytes(), source_id=source, metadata={
            'filename': path.name, 'issue_id': issue, 'format': fmt}), fmt
    if context.mode in {'offline', 'rebuild'} and retained is not None:
        fmt = retained.reference.metadata.get('format')
        if fmt not in formats and selected is not None:
            fmt = selected.format
        if fmt not in formats:
            filename = str(retained.reference.metadata.get('filename', ''))
            fmt = Path(filename).suffix.lstrip('.').lower()
        if fmt in formats:
            return _reopen(context, code, issue, selected, retained, fmt)
    if context.mode in {'offline', 'rebuild'}:
        return None
    if selected is not None:
        return _receive(context, selected, retained)
    if probe:
        for fmt in formats:
            asset = _probe(context.box, code, issue, fmt)
            try:
                return _receive(context, asset, retained)
            except _ActionError as failure:
                if 'http.not_found' not in failure.codes:
                    raise
    return None


def _start_model(context, code, issue, original, choices):
    source = f'cbr.reporting_forms.f{code}'
    material, fmt = original
    basis = 'forms.financial_model', code, issue, material.identity, fmt, choices
    cached = cached_dataset(context, basis)
    if cached is not None:
        return basis, cached, None
    handle = context.box.submit('scenario.series.refresh', target=source,
        inputs={'material': material, 'issue': issue},
        parameters={'format': fmt, 'placement': 'staged', 'subject_selection': choices})
    return basis, None, handle


def _finish_model(context, code, issue, pending, choices, calculation):
    basis, cached, handle = pending
    if cached is not None:
        model, model_ref = cached
        return model_ref, _model_evidence(model, choices, cache_hit=True)
    with handle.result() as result:
        _require(result, 'scenario.series.refresh')
        dataset, source_ref = result.output('dataset'), result.accepted_use('dataset')
    if dataset.source_id != f'cbr.reporting_forms.f{code}' or dataset.issue_id != issue:
        raise ValueError(f'The accepted dataset does not identify form {code} at {issue}')
    available = {(row['subject_namespace'], row['subject']) for row in dataset.rows}
    missing = tuple((item.namespace, item.subject_id) for item in choices
        if (item.namespace, item.subject_id) not in available)
    if not any((item.namespace, item.subject_id) in available for item in choices):
        return None, {'absent_subjects': missing, 'source_findings': dataset.assessment.findings}
    model, model_ref = _accepted(context.box, 'command.calculate.formula', target=calculation,
        inputs={'dataset': context.box.evidence.bind(source_ref)})
    remember_dataset(context, basis, model_ref)
    return model_ref, _model_evidence(model, choices, cache_hit=False)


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


def _process_issues(context, code, issues, choices, calculation, listed, ambiguous, retained,
        supplied, formats, probe, report, listing_error):
    models = []
    for offset in range(0, len(issues), _ISSUE_WINDOW):
        pending = {}
        for issue in issues[offset:offset + _ISSUE_WINDOW]:
            coordinate = code, issue
            key = _key(code, issue)
            try:
                if fingerprint((key.source_id, key.issue_id, key.asset_id)) in ambiguous:
                    raise ValueError('Several equally preferred archive revisions were observed')
                original = _original(context, code, issue, listed.get(coordinate), retained.get(key),
                    supplied.get(coordinate), formats, probe)
                if original is None:
                    report[issue] = {'status': 'missing'}
                    context.record(f'{code}/{issue}', status='missing',
                        diagnostic='forms.original_not_observed', detail=listing_error)
                else:
                    pending[issue] = original[0].identity, _start_model(context, code, issue, original, choices)
            except (RuntimeError, OSError, ValueError, StratboxError) as error:
                _issue_failure(context, code, issue, report, error)
        for issue, (identity, work) in pending.items():
            try:
                model, evidence = _finish_model(context, code, issue, work, choices, calculation)
            except (RuntimeError, OSError, ValueError, StratboxError) as error:
                _issue_failure(context, code, issue, report, error)
            else:
                report[issue] = {'status': 'processed', 'sha256': identity.sha256, **evidence}
                context.record(f'{code}/{issue}')
                if model is not None:
                    models.append(model)
    return models

def _workbook(context, code, calculation, models, required, choices, max_history_rows, name, role):
    policy = RevisionPolicy(expected_issues=required, max_rows=max_history_rows,
        limits=HistoryLimits(max_candidates=max_history_rows, max_coordinates=max_history_rows,
            max_witnesses=max_history_rows))
    history, history_ref = _accepted(context.box, 'operation.observations.history', target=calculation,
        inputs={'datasets': tuple(context.box.evidence.bind(ref) for ref in models), 'policy': policy})
    with context.box.invoke('operation.product.retain', target=PRODUCT, inputs={
            'dataset': context.box.evidence.bind(history_ref),
            'destination': context.relative(context.workspace / 'retained' / 'forms-products' / code),
            }, parameters={'subject_selection': choices, 'format': 'xlsx'}) as result:
        _require(result, 'operation.product.retain')
        path = context.materialize(result.output('reference'), name, role=role)
    return path, history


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
    reports, workbooks = {}, {}
    for code in codes:
        calculation = f'cbr.forms.f{code}.model'
        selected = subjects[code]
        required = expected[code]
        per_form = {'calendar': calendars[code], 'expected': required,
            'subjects': tuple((choice.namespace, choice.subject_id, choice.label) for choice in selected),
            'issues': {}}
        reports[code] = per_form
        models = _process_issues(context, code, required, selected, calculation,
            listed, ambiguous, retained, supplied, formats,
            probe_missing_selected_forms and originals_dir is None, per_form['issues'], listing_error)
        unavailable = any(entry['status'] != 'processed' for entry in per_form['issues'].values())
        if not per_form['calendar']['closed']:
            context.record(f'{code}/calendar', status='missing', diagnostic='forms.calendar_scope_open')
        if not models:
            per_form['status'] = 'no_selected_observations'
            context.record(f'{code}/workbook', status='missing', diagnostic='forms.no_selected_observations')
            continue
        if not allow_partial and (unavailable or not per_form['calendar']['closed']):
            per_form['status'] = 'incomplete_requested_scope'
            context.record(f'{code}/workbook', status='failed', diagnostic='forms.strict_publication_coverage_required')
            continue
        mode = 'LEGACY' if banks is None and banking_groups is None and not subjects_by_form else 'SELECTED'
        name = f'CBR_0409{code}_{mode}.xlsx'
        try:
            workbook, history = _workbook(context, code, calculation, models, required,
                selected, max_history_rows, name, 'workbook' if zip_output else 'result')
        except (RuntimeError, OSError, ValueError, StratboxError) as exc:
            per_form['status'] = 'workbook_failed'
            context.record(f'{code}/workbook', status='failed', diagnostic='forms.workbook_failed', detail=str(exc))
            continue
        context.record(f'{code}/workbook')
        per_form.update(status='partial' if unavailable or not calendars[code]['closed'] else 'complete_requested_scope',
            workbook=name, analytical_coverage=history.assessment.status,
            analytical_findings=history.assessment.findings, rows=len(history.rows))
        workbooks[name] = workbook
    if zip_output and workbooks:
        members = {**workbooks, 'forms.json': json_material({'forms': reports}, 'forms.json')}
        try:
            context.bundle(f'CBR_FORMS_{first:%Y%m%d}_{last:%Y%m%d}.zip', members)
        except (RuntimeError, OSError, ValueError, StratboxError) as error:
            context.record('bundle', status='failed', diagnostic='forms.bundle_failed', detail=str(error))
            for name in workbooks:
                context.artifacts[name]['role'] = 'result'
    return {'forms': reports, 'index_error': listing_error, 'workbooks': len(workbooks)}
