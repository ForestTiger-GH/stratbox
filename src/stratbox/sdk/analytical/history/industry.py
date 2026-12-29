"""Independent CBR corporate lending histories and workbooks by metric."""

from collections import defaultdict
from collections.abc import Mapping
from datetime import date
import json
from pathlib import PurePath
import re

from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.selection import ObservationQuery

from stratbox.sdk.analytical.history.replay import FAILURES, cached_dataset, cached_product, history_request, product_basis, product_request, remember_dataset, remember_product, replay_summary
from stratbox.sdk.analytical.history.selection import _normalize_issues, record_failure, select_issues
from stratbox.sdk.analytical.history.acquisition import acquire_issues, issue_summary, issue_batches, iter_issue_batch, column_product, stream_issues
from stratbox.sdk.analytical.execution.measurements import phase
from stratbox.sdk.analytical.execution.parallel import parallelism


from stratbox.sdk.analytical.history.naming import SOURCES, _PREFIXES

_LABELS = {'apk': 'АПК', 'lpk': 'ЛПК', 'total': 'ВСЕГО'}
_DERIVED = frozenset({'apk', 'lpk'})


def validate_selection(series=('debt', 'issuance'), issues=None, date_from='2019-02-01', date_to=None,
                       original_inputs=None, accepted_issues=None, source_inputs=None, **_):
    """Validate every family before even the first listing or local admission."""
    if not isinstance(series, (list, tuple)) or not series or any(
            not isinstance(key, str) or key not in SOURCES for key in series) or len(set(series)) != len(series):
        raise ValueError('Select debt and/or issuance, each at most once.')
    for name, mapping in (('issues', issues), ('original_inputs', original_inputs),
                          ('accepted_issues', accepted_issues), ('source_inputs', source_inputs)):
        if mapping is not None and (not isinstance(mapping, Mapping) or set(mapping) - set(series)):
            raise ValueError(f'{name} must be a mapping keyed only by selected industry series.')
    first = date.fromisoformat(str(date_from)).isoformat() if date_from is not None else None
    last = date.fromisoformat(str(date_to)).isoformat() if date_to is not None else None
    if first and last and first > last:
        raise ValueError('The selected history end precedes its start.')
    normalized = {}
    for family, dates in (issues or {}).items():
        if not isinstance(dates, (tuple, list)):
            raise ValueError(f'Provide a sequence of issue dates for {family}.')
        normalized[family] = days = _normalize_issues(dates)
        if any((first and day < first) or (last and day > last) for day in days):
            raise ValueError(f'Explicit issues for {family} must lie inside the selected dates.')
    return normalized


def _workbook_name(family, code):
    return f'{_PREFIXES[family]}_{_LABELS.get(code, code)}_по_регионам.xlsx'


def _dataset_job(context, key, action, target, ref, *, parameters=None, **inputs):
    basis = action, target, ref, inputs, parameters
    arguments = {'target': target, 'inputs': {'dataset': context.box.evidence.bind(ref), **inputs}}
    if parameters is not None:
        arguments['parameters'] = parameters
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
        with context.completed(jobs, window=parallelism(context)) as results:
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
    publications = {}
    derived_codes = tuple(code for code in codes if code in _DERIVED)
    published_codes = tuple(code for code in codes if code not in _DERIVED)
    buckets = defaultdict(list)

    def fail(family, issue, code, error):
        report = publications[family, issue]
        report.setdefault('unavailable_metrics', []).append(code)
        report.setdefault('metric_diagnostics', {})[code] = {
            'code': getattr(error, 'code', type(error).__name__), 'detail': str(error),
        }
        record_failure(context, f'{family}/{issue}/{code}', error, group=f'{family}_metrics')

    def selected(key, value, reference):
        family, issue, code = key
        if not value.rows:
            raise ValueError(f'No observations for the selected metric {code}.')
        missing = sum(row['value'] is None for row in value.rows)
        publications[family, issue].setdefault('missing_cells', {})[code] = missing
        if missing and not allow_missing_values:
            raise ValueError(f'{missing} missing numeric cells for {code}.')
        buckets[family, code].append((issue, reference))
        context.record(f'{family}/{issue}/{code}', group=f'{family}_metrics')

    for batch in issue_batches(context, selections.values()):
        jobs = []
        try:
            for source, item in iter_issue_batch(context, batch, acquired):
                family, issue = by_source[source], item.issue
                publications[family, issue] = issue_summary(item)
                context.record(f'{family}/{issue}', group=selections[family].coverage_group)
                for code in published_codes:
                    jobs.append(_dataset_job(context, (family, issue, code), 'command.observations.select',
                        selections[family].target, item.accepted, query=ObservationQuery(metrics=(code,))))
                for code in derived_codes:
                    jobs.append(_dataset_job(context, (family, issue, code), 'command.calculate.formula',
                        f'cbr.corporate_lending.{family}_apk', item.accepted, parameters={'member': code, 'use': 'regional'}))
        except FAILURES as error:
            for source, issue in batch:
                family = by_source[source]
                if (family, issue) not in publications:
                    record_failure(context, f'{family}/{issue}', error, group=selections[family].coverage_group)
        _dataset_jobs(context, sorted(jobs, key=lambda job: job[0]), selected,
                      lambda key, error: fail(*key, error))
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
                context.fail_product(f'{family}/{code}/workbook', diagnostic='no_qualified_metric')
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
        product_key = f'{family}/{code}/workbook'
        record_failure(context, product_key, error, product_key=product_key)

    _dataset_jobs(context, jobs, history_ready, workbook_failed)
    jobs, bases = [], {}
    target = 'cbr.industries.workbook'
    for key, (ref, _) in sorted(histories.items()):
        parameters = {'metrics': (key[1],), **variant}
        basis = product_basis(target, ref, parameters)
        cached = cached_product(context, basis)
        if cached is None:
            jobs.append((key, 'operation.product.retain', product_request(context, target, ref, parameters)))
            bases[key] = basis
        else:
            books[key] = cached
    with phase(context, 'rendering'), context.completed(jobs, window=parallelism(context)) as results:
        for key, result in results:
            try:
                books[key] = result.require().output('reference')
                remember_product(context, bases[key], result)
            except FAILURES as error:
                workbook_failed(key, error)
    for (family, code), book in sorted(books.items()):
        name = _workbook_name(family, code)
        try:
            context.materialize(book, name, role='workbook' if zip_output else 'result',
                product_key=f'{family}/{code}/workbook')
        except FAILURES as error:
            workbook_failed((family, code), error)
            continue
        members[name] = book
        outputs[family][code] = {'name': name,
            'origin': 'derived' if code in _DERIVED else 'published',
            'included_issues': tuple(issue for issue, _ in buckets[family, code]),
            **histories[family, code][1], 'sha256': book.identity.sha256}
    return outputs, members


def _managed_series(context, selections, codes, *, variant, revision_policy, max_history_rows,
                    allow_missing_values, zip_output):
    """Project published and calculated columns independently on the shared queue."""
    from collections import deque
    from dataclasses import asdict
    from stratbox.domains.russia.cbr.methods.views.issue_books import industry_column, industry_view

    by_source = {selected.target: family for family, selected in selections.items()}
    publications, members, outputs = {}, {}, defaultdict(dict)
    remaining = {(family, code): len(selection.requested)
                 for family, selection in selections.items() for code in codes}
    rows, buckets, ready = defaultdict(int), defaultdict(dict), deque()

    def workbook(key):
        family, code = key
        product = f'{family}/{code}/workbook'
        publishing = False
        try:
            if rows[key] > max_history_rows:
                raise ValueError(f'The {family}/{code} history exceeds {max_history_rows} rows.')
            if not buckets[key]:
                context.unavailable_product(product, diagnostic='no_qualified_metric')
                return
            context.stage('products', product, 'preparing_history')
            selected = buckets.pop(key)
            issues = tuple(sorted(selected))
            with phase(context, 'calculation'):
                view = industry_view(tuple(selected.pop(day) for day in issues),
                                     selections[family].requested, variant)
            parameters = {'metrics': (code,), **variant, 'revision_policy': revision_policy}
            book = yield from column_product(context, product, 'cbr.industries.workbook', view, parameters)
            name = _workbook_name(family, code)
            context.stage('products', product, 'publishing')
            publishing = True
            context.materialize(book, name, role='workbook' if zip_output else 'result', product_key=product)
            members[name] = book
            outputs[family][code] = {'name': name, 'origin': 'derived' if code in _DERIVED else 'published',
                'included_issues': issues, 'rows': rows[key], 'coverage': view.assessment.status,
                'findings': view.assessment.findings, 'sha256': book.identity.sha256}
        except FAILURES as error:
            if publishing or getattr(error, 'outcome', None) == 'unknown':
                record_failure(context, product, error, product_key=product)
            else:
                record_failure(context, product, error)
                context.unavailable_product(product, diagnostic=getattr(error, 'code', type(error).__name__))

    def settle(family, code):
        key = family, code
        remaining[key] -= 1
        if not remaining[key]:
            ready.appendleft(workbook(key))

    def fail(family, issue, code, error):
        report = publications[family, issue]
        report.setdefault('unavailable_metrics', []).append(code)
        report.setdefault('metric_diagnostics', {})[code] = {
            'code': getattr(error, 'code', type(error).__name__), 'detail': str(error)}
        record_failure(context, f'{family}/{issue}/{code}', error, group=f'{family}_metrics')

    def project(family, issue, code, column):
        if column is None:
            raise ValueError(f'No observations for the selected metric {code}.')
        missing = sum(row[-1] is None for row in column.rows)
        report = publications[family, issue]
        report.setdefault('missing_cells', {})[code] = missing
        if missing and not allow_missing_values:
            raise ValueError(f'{missing} missing numeric cells for {code}.')
        if code in _DERIVED:
            report.setdefault('formula_uses', {})[code] = asdict(column.reference)
        key = family, code
        rows[key] += len(column.rows)
        if rows[key] <= max_history_rows:
            buckets[key][issue] = column
        else:
            buckets.pop(key, None)  # Stop retaining columns for an over-limit workbook.
        context.record(f'{family}/{issue}/{code}', group=f'{family}_metrics')

    def derive(family, issue, code, accepted):
        key = family, issue, code
        try:
            context.stage(f'{family}_metrics', '/'.join(key), 'calculating')
            with phase(context, 'calculation'):
                _, action, args, basis = _dataset_job(context, key, 'command.calculate.formula',
                    f'cbr.corporate_lending.{family}_apk', accepted, parameters={'member': code, 'use': 'regional'})
                cached = cached_dataset(context, basis)
                if cached is None:
                    result = yield 'calculation', action, args, key
                    result.require()
                    data, reference = result.output('dataset'), result.accepted_use('dataset')
                    remember_dataset(context, basis, reference)
                else:
                    data, reference = cached
                if data.source_id != selections[family].target or data.issue_id != issue:
                    raise ValueError('The calculated dataset belongs to another series or date.')
                project(family, issue, code, industry_column(data, reference, code))
        except FAILURES as error:
            fail(family, issue, code, error)
        settle(family, code)

    def columns_ready(selection, issue, accepted, report, column_for):
        family = by_source[selection.target]
        if report is not None:
            publications[family, issue] = report
            context.record(f'{family}/{issue}', group=selection.coverage_group)
        for code in codes:
            if accepted is None:
                context.record(f'{family}/{issue}/{code}', group=f'{family}_metrics',
                               status='missing', diagnostic='source_issue_unavailable')
            elif code in _DERIVED:
                ready.append(derive(family, issue, code, accepted))
                continue
            else:
                try:
                    with phase(context, 'calculation'):
                        project(family, issue, code, column_for(code))
                except FAILURES as error:
                    fail(family, issue, code, error)
            settle(family, code)

    def consume(selection, issue, item):
        if item is None:
            columns_ready(selection, issue, None, None, None)
        else:
            columns_ready(selection, issue, item.accepted, issue_summary(item),
                          lambda code: industry_column(item.dataset, item.accepted, code))

    def resume(selection, issue, prepared):
        from stratbox.sdk.analytical.history.industry_replay import replay_columns
        replayed = replay_columns(context, selection, issue, prepared,
                                  tuple(code for code in codes if code not in _DERIVED))
        if replayed:
            accepted, report, columns, size = replayed
            columns_ready(selection, issue, accepted, report, columns.get)
            return size

    pipeline = stream_issues(context, selections.values(), consume, ready=ready, resume=resume)
    return _products_in_order(outputs, selections, codes), members, publications, pipeline


def _products_in_order(outputs, selections, codes):
    ordered = defaultdict(dict)
    for family in selections:
        ordered[family] = {code: outputs[family][code] for code in codes if code in outputs[family]}
    return ordered


def run(context, *, date_from='2019-02-01', date_to=None, series=('debt', 'issuance'),
        industry_codes=('apk', 'total'), include_metadata=False, geography_policy='latest',
        geography_date=None, revision_policy='reject', allow_missing_values=True,
        zip_output=True, archive_filename='CBR_Industries_APK_Total.zip', max_history_rows=3_000_000,
        issues=None, original_inputs=None, accepted_issues=None, source_inputs=None):
    """Produce one book per series and metric using independently selected publication dates."""
    issues = validate_selection(series, issues, date_from, date_to, original_inputs, accepted_issues, source_inputs)
    families, codes = tuple(series), tuple(industry_codes)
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

    context.allow_partial = True
    expected_members = []
    for family in families:
        for code in codes:
            name = _workbook_name(family, code)
            context.require_product(f'{family}/{code}/workbook', name, role='workbook' if zip_output else 'result')
            expected_members.append(name)
    if zip_output:
        context.require_product('archive', archive_filename, members=(*expected_members, 'industry-report.json'))

    from stratbox.sdk.space.acquisition.indexes import IndexPool
    reports, index_pool, selections = {}, IndexPool(), {}
    for family in families:
        source = SOURCES[family]
        try:
            selected = select_issues(context, source, date_from=date_from, date_to=date_to,
                issues=issues.get(family, ()), original_inputs=(original_inputs or {}).get(family),
                accepted_issues=(accepted_issues or {}).get(family), source_inputs=(source_inputs or {}).get(family),
                coverage_prefix=family + '/', coverage_group=f'{family}_publications', pool=index_pool)
            context.expect(f'{family}_metrics', (f'{family}/{issue}/{code}' for issue in selected.requested
                for code in codes), source=selected.coverage_scope,
                closed=selected.coverage_scope == 'explicit_requested_issues', phase='calculation')
            if not selected.requested:
                context.record(f'{family}/publications', group=selected.coverage_group,
                    status='missing', diagnostic='no_industry_publications')
                continue
            selections[family] = selected
        except FAILURES as error:
            context.expect(f'{family}_publications', (f'{family}/publications',), source='discovery',
                closed=False, phase='discovery')
            record_failure(context, f'{family}/publications', error, group=f'{family}_publications')
    if context.capture is not None:
        for family in set(families) - selections.keys():
            for code in codes:
                context.unavailable_product(f'{family}/{code}/workbook', diagnostic='no_industry_publications')
        products, archives, publications, pipeline = _managed_series(context, selections, codes,
            variant=variant, revision_policy=revision_policy, max_history_rows=max_history_rows,
            allow_missing_values=allow_missing_values, zip_output=zip_output)
    else:
        acquired = acquire_issues(context, selections.values())
        buckets, publications = _collect_series(context, selections, acquired, codes, allow_missing_values)
        products, archives = _write_series(context, selections, buckets, codes,
            variant=variant, revision_policy=revision_policy, max_history_rows=max_history_rows, zip_output=zip_output)
    for family in families:
        selected = selections.get(family)
        explicit = issues.get(family, ())
        candidates = ((selected.assets.keys() | selected.originals.keys() | selected.accepted.keys())
                      - selected.ambiguous) if selected else set()
        reports[family] = {'source': SOURCES[family], 'explicit_issues': explicit,
            'requested_issues': selected.requested if selected else explicit,
            'selected_issues': tuple(day for day in selected.requested if day in candidates) if selected else (),
            'accepted_issues': tuple(sorted(day for owner, day in publications if owner == family)),
            'coverage_scope': selected.coverage_scope if selected else 'unavailable',
            'sources': [report for (owner, _), report in sorted(publications.items()) if owner == family],
            'products': products[family]}
    details = {'geography': variant, 'series': reports, 'durable_reuse': replay_summary(context)}
    if context.capture is not None:
        details['pipeline'] = pipeline
    if zip_output and archives:
        archives['industry-report.json'] = Material(
            json.dumps({**details, 'coverage': context.coverage},
                ensure_ascii=False, indent=2, default=str).encode(), 'application/json')
        incomplete = (set(expected_members) - archives.keys()
            or any(selected.coverage_scope != 'explicit_requested_issues' for selected in selections.values())
            or any(unit['status'] != 'processed' for unit in context.coverage.values())
            or any(product['coverage'] != 'complete' for family in reports.values()
                for product in family['products'].values()))
        if incomplete:
            path = PurePath(archive_filename)
            archive_filename = path.stem + '_PARTIAL' + path.suffix
        context.require_product('archive', archive_filename)
        try:
            context.bundle(archive_filename, archives, product_key='archive')
        except FAILURES as error:
            record_failure(context, 'archive', error, product_key='archive')
    return details
