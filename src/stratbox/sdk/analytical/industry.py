"""Independent CBR corporate lending histories and workbooks by metric."""

from collections import defaultdict
from datetime import date
import json
from pathlib import PurePath
import re

from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.selection import ObservationQuery

from ._cbr_history import (
    FAILURES, acquire_issues, cached_dataset, history_request, issue_summary,
    iter_acquired_selections, product_request, record_failure, remember_dataset, select_issues,
)
from ._measurements import phase
from ._parallel import completed, parallelism


SOURCES = {'debt': 'cbr.corporate_lending.debt_0105a',
    'issuance': 'cbr.corporate_lending.issuance_0104a'}
_PREFIXES = {'debt': '01_05_A_Debt_corp', 'issuance': '01_04_A_New_loans_corp'}
_LABELS = {'apk': 'АПК', 'lpk': 'ЛПК', 'total': 'ВСЕГО'}
_DERIVED = frozenset({'apk', 'lpk'})


def _dataset_job(context, key, action, target, ref, **inputs):
    basis = action, target, ref, inputs
    arguments = {'target': target, 'inputs': {'dataset': context.box.evidence.bind(ref), **inputs}}
    return key, action, arguments, basis


def _dataset_jobs(context, specifications, consume, failed):
    """Consume each accepted value briefly, keeping only durable continuation refs."""
    jobs, bases = [], {}
    with phase(context, 'calculation'):
        for key, action, arguments, basis in specifications:
            try:
                cached = cached_dataset(context, basis)
                if cached is not None:
                    consume(key, *cached)
                else:
                    jobs.append((key, action, arguments))
                    bases[key] = basis
            except FAILURES as error:
                failed(key, error)
        with completed(context.box, jobs, window=parallelism(context)) as results:
            for key, result in results:
                try:
                    result.require()
                    value, reference = result.output('dataset'), result.accepted_use('dataset')
                    remember_dataset(context, bases[key], reference)
                    consume(key, value, reference)
                except FAILURES as error:
                    failed(key, error)


def _collect_series(context, selections, acquired, codes, allow_missing_values):
    """Extract both source inventories, then refill independent calculation work."""
    by_source = {selected.target: family for family, selected in selections.items()}
    references, publications, failures = {}, {}, defaultdict(list)
    try:
        for source, item in iter_acquired_selections(context, selections.values(), acquired):
            key = by_source[source], item.issue
            references[key] = item.accepted
            publications[key] = issue_summary(item)
    except FAILURES as error:
        for family in selections:
            record_failure(context, f'{family}/publications', error)

    derived_codes = tuple(code for code in codes if code in _DERIVED)
    published_codes = tuple(code for code in codes if code not in _DERIVED)
    derived, buckets = {}, defaultdict(list)

    def fail(key, error, unavailable):
        failures[key].append(error)
        publications[key].setdefault('unavailable_metrics', []).extend(unavailable)

    if derived_codes:
        jobs = (_dataset_job(context, key, 'command.calculate.formula',
            f'cbr.corporate_lending.{key[0]}_apk', reference)
            for key, reference in sorted(references.items()))
        _dataset_jobs(context, jobs, lambda key, value, ref: derived.__setitem__(key, ref),
            lambda key, error: fail(key, error, derived_codes))

    jobs = []
    for key, reference in sorted(references.items()):
        family, issue = key
        for code in published_codes:
            jobs.append(_dataset_job(context, (family, issue, code), 'command.observations.select',
                selections[family].target, reference, query=ObservationQuery(metrics=(code,))))
        if key in derived:
            for code in derived_codes:
                jobs.append(_dataset_job(context, (family, issue, code), 'command.observations.select',
                    f'cbr.corporate_lending.{family}_apk', derived[key], query=ObservationQuery(metrics=(code,))))

    def selected(key, value, reference):
        family, issue, code = key
        if not value.rows:
            raise ValueError(f'No observations for the selected metric {code}.')
        missing = sum(row['value'] is None for row in value.rows)
        publications[family, issue].setdefault('missing_cells', {})[code] = missing
        if missing and not allow_missing_values:
            raise ValueError(f'{missing} missing numeric cells for {code}.')
        buckets[family, code].append((issue, reference))

    _dataset_jobs(context, jobs, selected, lambda key, error: fail(key[:2], error, (key[2],)))
    for (family, issue), report in sorted(publications.items()):
        errors = failures[family, issue]
        if errors:
            context.record(f'{family}/{issue}', status='failed',
                diagnostic=tuple(getattr(error, 'diagnostic', None)
                    or getattr(error, 'code', type(error).__name__) for error in errors),
                detail=tuple(map(str, errors)))
        else:
            context.record(f'{family}/{issue}', status='processed')
    return {key: tuple(sorted(values)) for key, values in buckets.items()}, publications


def _write_series(context, selections, buckets, codes, *,
                  variant, revision_policy, max_history_rows, zip_output):
    """Build independent histories together, then retain their workbooks together."""
    jobs, histories, books, outputs, members = [], {}, {}, defaultdict(dict), {}
    for family, selection in selections.items():
        for code in codes:
            key = family, code
            accepted = buckets.get(key)
            if not accepted:
                context.record(f'{family}/{code}/workbook', status='missing', diagnostic='no_qualified_metric')
                continue
            target = f'cbr.corporate_lending.{family}_apk' if code in _DERIVED else selection.target
            basis, arguments = history_request(context, target, tuple(ref for _, ref in accepted),
                selection.requested, revision_policy, max_rows=max_history_rows)
            jobs.append((key, 'operation.observations.history', arguments, basis))

    def history_ready(key, value, ref):
        histories[key] = ref, {'rows': len(value.rows), 'coverage': value.assessment.status,
                              'findings': value.assessment.findings}

    def workbook_failed(key, error):
        family, code = key
        record_failure(context, f'{family}/{code}/workbook', error)

    _dataset_jobs(context, jobs, history_ready, workbook_failed)
    jobs = [(key, 'operation.product.retain', product_request(context,
        'cbr.industries.workbook', ref, {'metrics': (key[1],), **variant}))
        for key, (ref, _) in sorted(histories.items())]
    with phase(context, 'rendering'), completed(context.box, jobs, window=parallelism(context)) as results:
        for key, result in results:
            try:
                books[key] = result.require().output('reference')
            except FAILURES as error:
                workbook_failed(key, error)
    for (family, code), book in sorted(books.items()):
        name = f'{_PREFIXES[family]}_{_LABELS.get(code, code)}_по_регионам.xlsx'
        try:
            context.materialize(book, name, role='workbook' if zip_output else 'result')
        except FAILURES as error:
            workbook_failed((family, code), error)
            continue
        members[name] = book
        outputs[family][code] = {'name': name,
            'origin': 'derived' if code in _DERIVED else 'published',
            'included_issues': tuple(issue for issue, _ in buckets[family, code]),
            **histories[family, code][1], 'sha256': book.identity.sha256}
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

    reports, archives, index_pool, selections = {}, {}, {}, {}
    for family in families:
        source = SOURCES[family]
        try:
            selected = select_issues(context, source, date_from=date_from, date_to=date_to,
                issues=(issues or {}).get(family, ()), original_inputs=(original_inputs or {}).get(family),
                accepted_issues=(accepted_issues or {}).get(family), source_inputs=(source_inputs or {}).get(family),
                coverage_prefix=family + '/', pool=index_pool)
            if not selected.requested:
                context.record(f'{family}/publications', status='missing', diagnostic='no_industry_publications')
                continue
            selections[family] = selected
        except FAILURES as error:
            record_failure(context, f'{family}/publications', error)
    acquired = acquire_issues(context, selections.values())
    buckets, publications = _collect_series(context, selections, acquired, codes, allow_missing_values)
    products, archives = _write_series(context, selections, buckets, codes,
        variant=variant, revision_policy=revision_policy, max_history_rows=max_history_rows, zip_output=zip_output)
    for family, selected in selections.items():
        reports[family] = {'source': selected.target, 'requested_issues': selected.requested,
            'coverage_scope': selected.coverage_scope,
            'sources': [report for (owner, _), report in sorted(publications.items()) if owner == family],
            'products': products[family]}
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
