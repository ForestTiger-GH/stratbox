"""Independent CBR corporate lending histories and workbooks by metric."""

from collections import defaultdict
from datetime import date
import json
from pathlib import PurePath
import re

from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.selection import ObservationQuery

from ._cbr_history import (
    FAILURES, cached_dataset, collect_issues, issue_summary, product_reference, record_failure,
    remember_dataset, resolved_history,
)


SOURCES = {'debt': 'cbr.corporate_lending.debt_0105a',
    'issuance': 'cbr.corporate_lending.issuance_0104a'}
_PREFIXES = {'debt': '01_05_A_Debt_corp', 'issuance': '01_04_A_New_loans_corp'}
_LABELS = {'apk': 'АПК', 'lpk': 'ЛПК', 'total': 'ВСЕГО'}
_DERIVED = frozenset({'apk', 'lpk'})


def _dataset_action(context, action, target, ref, **inputs):
    basis = action, target, ref, inputs
    cached = cached_dataset(context, basis)
    if cached is not None:
        return cached
    box = context.box
    with box.invoke(action, target=target,
            inputs={'dataset': box.evidence.bind(ref), **inputs}) as result:
        result.require()
        value, accepted = result.output('dataset'), result.accepted_use('dataset')
    remember_dataset(context, basis, accepted)
    return value, accepted


def _collect_series(context, family, source, calculated, items, codes, allow_missing_values):
    buckets = defaultdict(list)
    publications = []
    published_codes = tuple(code for code in codes if code not in _DERIVED)
    derived_codes = tuple(code for code in codes if code in _DERIVED)
    for item in items:
        key = f'{family}/{item.issue}'
        report = issue_summary(item)
        publications.append(report)
        failures = []
        for derived, group in ((False, published_codes), (True, derived_codes)):
            if not group:
                continue
            target = calculated if derived else source
            ref = item.accepted
            if derived:
                try:
                    _, ref = _dataset_action(context, 'command.calculate.formula', calculated, ref)
                except FAILURES as error:
                    failures.append(error)
                    report.setdefault('unavailable_metrics', []).extend(group)
                    continue
            for code in group:
                try:
                    selected, selected_ref = _dataset_action(context, 'command.observations.select', target,
                        ref, query=ObservationQuery(metrics=(code,)))
                    if not selected.rows:
                        raise ValueError(f'No observations for the selected metric {code}.')
                    missing_cells = sum(row['value'] is None for row in selected.rows)
                    report.setdefault('missing_cells', {})[code] = missing_cells
                    if missing_cells and not allow_missing_values:
                        raise ValueError(f'{missing_cells} missing numeric cells for {code}.')
                    buckets[code].append((item.issue, selected_ref))
                except FAILURES as error:
                    failures.append(error)
                    report.setdefault('unavailable_metrics', []).append(code)
        if failures:
            context.record(key, status='failed',
                diagnostic=tuple(getattr(error, 'diagnostic', None)
                    or getattr(error, 'code', type(error).__name__) for error in failures),
                detail=tuple(map(str, failures)))
        else:
            context.record(key, status='processed')
    return buckets, publications


def _write_series(context, family, source, calculated, requested, buckets, codes, *,
                  variant, revision_policy, max_history_rows, zip_output):
    outputs, members = {}, {}
    for code in codes:
        key = f'{family}/{code}/workbook'
        accepted = buckets.get(code)
        if not accepted:
            context.record(key, status='missing', diagnostic='no_qualified_metric')
            continue
        target = calculated if code in _DERIVED else source
        try:
            history, ref = resolved_history(context, target, tuple(ref for _, ref in accepted),
                requested, revision_policy, max_rows=max_history_rows)
            book = product_reference(context, 'cbr.industries.workbook', ref, {'metrics': (code,), **variant})
            name = f'{_PREFIXES[family]}_{_LABELS.get(code, code)}_по_регионам.xlsx'
            context.materialize(book, name, role='workbook' if zip_output else 'result')
        except FAILURES as error:
            record_failure(context, key, error)
            continue
        members[name] = book
        outputs[code] = {'name': name,
            'origin': 'derived' if code in _DERIVED else 'published',
            'included_issues': tuple(issue for issue, _ in accepted), 'rows': len(history.rows),
            'coverage': history.assessment.status, 'findings': history.assessment.findings,
            'sha256': book.identity.sha256}
    return outputs, members


def run(context, *, date_from='2019-02-01', date_to=None, series=('debt', 'issuance'),
        industry_codes=('apk', 'total'), include_metadata=False, geography_policy='latest',
        geography_date=None, revision_policy='reject', allow_missing_values=True,
        zip_output=True, archive_filename='CBR_Industries_APK_Total.zip', max_history_rows=3_000_000,
        issues=None, original_inputs=None, accepted_issues=None, source_inputs=None):
    """Produce one book per series and metric using independently selected publication dates."""
    families, codes = tuple(series), tuple(industry_codes)
    if not families or len(set(families)) != len(families) or not set(families) <= SOURCES.keys():
        raise ValueError('Select debt and/or issuance, each at most once.')
    if (not codes or len(set(codes)) != len(codes)
            or any(not re.fullmatch(r'[a-z0-9_][a-z0-9_.-]*', code) for code in codes)):
        raise ValueError('Select distinct industry codes such as apk, lpk, total or mining.')
    if geography_policy not in {'strict', 'latest', 'as_of'}:
        raise ValueError('geography_policy must be strict, latest or as_of.')
    variant = {'geography_policy': geography_policy, 'include_metadata': include_metadata}
    if geography_policy == 'as_of':
        if geography_date is None:
            raise ValueError('as_of requires a geography_date.')
        variant['geography_date'] = date.fromisoformat(str(geography_date)).isoformat()
    if revision_policy not in {'reject', 'latest', 'earliest'}:
        raise ValueError('revision_policy must be reject, latest or earliest.')
    if (zip_output and (not archive_filename.lower().endswith('.zip')
            or PurePath(archive_filename).name != archive_filename)):
        raise ValueError('archive_filename must be a plain ZIP filename.')
    if type(max_history_rows) is not int or not 1 <= max_history_rows <= 10_000_000:
        raise ValueError('max_history_rows must be between 1 and 10000000.')

    reports, archives, index_pool = {}, {}, {}
    for family in families:
        source = SOURCES[family]
        calculated = f'cbr.corporate_lending.{family}_apk'
        try:
            requested, scope, found = collect_issues(context, source, date_from=date_from, date_to=date_to,
                issues=(issues or {}).get(family, ()), original_inputs=(original_inputs or {}).get(family),
                accepted_issues=(accepted_issues or {}).get(family), source_inputs=(source_inputs or {}).get(family),
                coverage_prefix=family + '/', pool=index_pool)
            if not requested:
                context.record(f'{family}/publications', status='missing', diagnostic='no_industry_publications')
                continue
            buckets, publications = _collect_series(context, family, source, calculated, found,
                codes, allow_missing_values)
        except FAILURES as error:
            record_failure(context, f'{family}/publications', error)
            continue
        products, members = _write_series(context, family, source, calculated, requested, buckets, codes,
            variant=variant, revision_policy=revision_policy, max_history_rows=max_history_rows, zip_output=zip_output)
        archives.update(members)
        reports[family] = {'source': source, 'requested_issues': requested, 'coverage_scope': scope,
            'sources': publications, 'products': products}
    details = {'geography': variant, 'series': reports}
    if zip_output and archives:
        archives['industry-report.json'] = Material(
            json.dumps({**details, 'coverage': context.coverage},
                ensure_ascii=False, indent=2, default=str).encode(), 'application/json')
        incomplete = (any(unit['status'] != 'processed' for unit in context.coverage.values())
            or any(product['coverage'] != 'complete' for family in reports.values()
                for product in family['products'].values()))
        if incomplete:
            path = PurePath(archive_filename)
            archive_filename = path.stem + '_PARTIAL' + path.suffix
        try:
            context.bundle(archive_filename, archives)
        except FAILURES as error:
            record_failure(context, 'archive', error)
    return details
