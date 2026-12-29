"""Financial statements over managed originals, complete conversions and resumable selections."""

from dataclasses import replace
from hashlib import sha256
from threading import Event
from zipfile import ZipFile

from stratbox.sdk import DataSpace
from stratbox.sdk.analytical.forms import banking as forms
from stratbox.sdk.analytical.forms.inputs import preview_records
from tests.integration.notebook_tasks.http_fixture import ResourceHTTP
from tests.unit.macrobanks.cbr_forms.support import character_dbf


DAY = '2026-04-01'
NEXT = '2026-05-01'
TARGET = 'cbr.reporting_forms.f135'
ROOT = 'https://www.cbr.ru/vfs/credit/forms/'
NAME = '135-20260401.dbf'
OPTIONS = dict(form_codes=('135',), date_from=DAY, date_to=DAY,
               banks=(('2000', 'Selected bank'),), format_preference=('dbf',), zip_output=False)


def _dbf(value='10'):
    return character_dbf(('REGN', 'C1_3', 'C2_3'), (('2000', 'H1.0', value),))


class Index(ResourceHTTP):
    def __init__(self, resources):
        super().__init__({ROOT + name: (body, 'application/octet-stream') for name, body in resources.items()})
        self.indexes = 0

    def exchange(self, request, **_):
        self.indexes += 1
        body = ''.join(f'<a href="{url}">{url[-16:-13]}</a>' for url in self.resources)
        return self._response(request, body.encode(), 'text/html')


def _issue(result, day=DAY):
    return result.manifest['metrics']['forms']['135']['issues'][day]


def _convert(space):
    raw = space.incoming(TARGET) / NAME
    raw.write_bytes(_dbf())
    result = space.run('dbf_csv', form_codes=('135',), dates_override=(DAY,), format_preference=('dbf',))
    assert len(result.technical_refs) == 2 and not result.original_refs
    raw.unlink()


def test_complete_technical_resume_model_without_archive_or_record_serialization(tmp_path, monkeypatch):
    http = Index({})
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        _convert(space)
        decision, = space.preflight('banking_forms', **OPTIONS).items
        assert (decision.action, decision.role) == ('compute', 'technical')
        assert not http.requests and not http.indexes
        books = space.run('banking_forms', **OPTIONS)
        assert books.outcome == 'succeeded' and len(books.records_refs) == 1
        assert _issue(books)['original']['kind'] == 'technical'
        with space.box() as box:
            assert preview_records(space, box, OPTIONS, ('135',)) == {('135', DAY): books.records_refs[0]}
            assert preview_records(space, box, {**OPTIONS, 'banks': (('3000', 'Other'),)}, ('135',)) == {}

        def unexpected(*args, **kwargs):
            raise AssertionError('The selected source rows were already published.')

        monkeypatch.setattr(forms, '_extract', unexpected)
        monkeypatch.setattr(forms, '_record_form', unexpected)
        for ref in (space.root / '.stratbox' / 'jobs' / 'banking_forms' / 'history_refs').glob('*.json'):
            ref.unlink()
        repeat = space.run('banking_forms', **{**OPTIONS, 'banks': (('2000', 'New label'),)})
        assert repeat.outcome == 'succeeded'
        assert _issue(repeat)['records_reused'] and _issue(repeat)['source_cache_hit']
        assert not _issue(repeat)['cache_hit']
        assert books.records_refs == repeat.records_refs
        assert not http.requests and not http.indexes


def test_only_the_absent_month_uses_the_publisher(tmp_path):
    http = Index({NAME: _dbf('500'), '135-20260501.dbf': _dbf('20')})
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        (space.incoming(TARGET) / NAME).write_bytes(_dbf())
        result = space.run('banking_forms', **{**OPTIONS, 'date_to': NEXT})
        assert result.outcome == 'succeeded' and len(result.records_refs) == 2
        assert _issue(result)['sha256'] == sha256(_dbf()).hexdigest()
        assert _issue(result, NEXT)['sha256'] == sha256(_dbf('20')).hexdigest()
        assert http.requests == [ROOT + '135-20260501.dbf']


def test_revalidate_bypasses_the_managed_selection_and_detects_a_revision(tmp_path):
    http = Index({NAME: _dbf('20')})
    with DataSpace.open(tmp_path, mode='offline') as space:
        _convert(space)
        assert space.run('banking_forms', **OPTIONS).outcome == 'succeeded'
    with DataSpace.open(tmp_path, reuse='validate', providers={'http': http}) as space:
        revised = space.run('banking_forms', **OPTIONS)
        assert _issue(revised)['sha256'] == sha256(_dbf('20')).hexdigest()
        assert not _issue(revised)['cache_hit']
        confirmed = space.run('banking_forms', **OPTIONS)
        assert _issue(confirmed)['cache_hit'] and _issue(confirmed)['records_reused']
        assert http.requests == [ROOT + NAME, ROOT + NAME]
    with DataSpace.open(tmp_path, mode='offline') as space:
        repeat = space.run('banking_forms', **{**OPTIONS, 'banks': (('2000', 'New label'),)})
        assert _issue(repeat)['sha256'] == sha256(_dbf('20')).hexdigest()


def test_a_slow_damaged_form_does_not_hold_back_an_independent_book(tmp_path, monkeypatch):
    ready = Event()
    workbook = forms._workbook

    def checked(context, plan, code, *args):
        yield from workbook(context, plan, code, *args)
        if code == '802':
            ready.set()

    class Slow(Index):
        def exchange_into(self, request, sink, **options):
            if request.url.endswith(NAME):
                assert ready.wait(20)
            return super().exchange_into(request, sink, **options)

    monkeypatch.setattr(forms, '_workbook', checked)
    http = Slow({NAME: b'broken', '802-20260401.dbf': character_dbf(
        ('REGN_GKO', 'STR', 'VSEGO'), (('2000', '1', '123456789'),))})
    with DataSpace.open(tmp_path, providers={'http': http}, parallelism=2) as space:
        result = space.run('banking_forms', **{**OPTIONS, 'form_codes': ('135', '802'),
                                               'banking_groups': (('2000', 'Group'),)})
        assert ready.is_set()
        assert _issue(result)['status'] == 'failed' and _issue(result)['diagnostics']
        assert result.manifest['metrics']['forms']['135']['status'] == 'issue_processing_failed'
        assert result.manifest['metrics']['forms']['802']['status'] == 'complete_requested_scope'
        assert result.outcome == 'failed' and not result.downloads()


class DeniedGroup(Index):
    def _response(self, request, body, media, **kwargs):
        response = super()._response(request, body, media, **kwargs)
        return replace(response, status_code=403) if request.url.endswith('802-20260401.dbf') else response


def test_unavailable_group_keeps_verified_bank_workbook_and_can_recover(tmp_path):
    options = dict(OPTIONS, form_codes=('135', '802'), banking_groups=(('2000', 'Group'),))
    http = DeniedGroup({NAME: _dbf(), '802-20260401.dbf': b'forbidden'})
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        result = space.run('banking_forms', **options, allow_partial=True)
        assert result.outcome == 'partial'
        group = result.manifest['metrics']['forms']['802']
        assert group['status'] == 'publisher_unavailable'
        assert group['issues'][DAY]['status'] == 'failed'
        assert 'http.forbidden' in group['issues'][DAY]['diagnostics']
        book, = result.downloads()
        assert book.name == 'CBR_0409135_SELECTED.xlsx' and book.is_file()
        assert 'partial' in book.relative_to(space.root).parts
        products = {p['product_key']: p for p in result.manifest['products']}
        assert products['workbook_802']['delivery'] == 'unavailable'
        assert products['workbook_135']['delivery'] == 'confirmed'
        with ZipFile(book) as workbook:
            assert workbook.testzip() is None
        with space.export_zip(result.product_refs) as archive, ZipFile(archive.path) as bundle:
            assert bundle.namelist() == [book.name]
            assert bundle.read(book.name) == book.read_bytes()
        assert space.open_result('banking_forms', result.run_id).downloads() == (book,)

        strict = space.run('banking_forms', **options, allow_partial=False)
        assert strict.outcome == 'failed' and not strict.downloads()
        assert book.is_file()

    restored = Index({'802-20260401.dbf': character_dbf(
        ('REGN_GKO', 'STR', 'VSEGO'), (('2000', '1', '123456789'),))})
    with DataSpace.open(tmp_path, providers={'http': restored}) as space:
        complete = space.run('banking_forms', **options, allow_partial=True)
        assert complete.outcome == 'succeeded'
        assert {file.name for file in complete.downloads()} == {book.name, 'CBR_0409802_SELECTED.xlsx'}
        assert all('partial' not in p.relative_to(space.root).parts for p in complete.downloads())
        assert restored.requests == [ROOT + '802-20260401.dbf']
    with DataSpace.open(tmp_path, mode='offline') as space:
        frozen = space.open_result('banking_forms', result.run_id)
        assert frozen.outcome == 'partial' and frozen.product_refs == result.product_refs
        assert frozen.downloads() == (book,)


def test_one_good_date_cannot_mask_a_corrupt_local_form(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        directory = space.incoming(TARGET)
        (directory / NAME).write_bytes(_dbf())
        (directory / '135-20260501.dbf').write_bytes(b'broken')
        result = space.run('banking_forms', **dict(OPTIONS, date_to=NEXT), allow_partial=True)
        assert _issue(result)['status'] == 'processed'
        assert _issue(result, NEXT)['status'] == 'failed'
        assert result.manifest['metrics']['forms']['135']['status'] == 'issue_processing_failed'
        assert result.outcome == 'failed' and not result.downloads()


def test_suspended_group_preserves_the_other_book_without_inventing_an_attempt(tmp_path):
    from stratbox.core.network import HttpFailure

    class Suspended(Index):
        def exchange_into(self, request, sink, **options):
            if request.url.endswith('802-20260401.dbf'):
                return HttpFailure('origin_suspended', 'admission')
            return super().exchange_into(request, sink, **options)

    http = Suspended({NAME: _dbf(), '802-20260401.dbf': b'skipped'})
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        result = space.run('banking_forms', **dict(OPTIONS, form_codes=('135', '802')))
        assert result.outcome == 'partial'
        issue = result.manifest['metrics']['forms']['802']['issues'][DAY]
        assert issue['status'] == 'not_attempted' and not issue.get('acquisition_attempts')
        assert 'http.origin_suspended' in issue['diagnostics']
        assert http.requests == [ROOT + NAME]


def test_all_forms_denied_cannot_publish_an_empty_partial_result(tmp_path):
    http = DeniedGroup({'802-20260401.dbf': b'forbidden'})
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        result = space.run('banking_forms', **dict(OPTIONS, form_codes=('802',)), allow_partial=True)
        assert result.manifest['metrics']['forms']['802']['status'] == 'publisher_unavailable'
        assert result.outcome == 'failed' and not result.product_refs and not result.downloads()
        assert result.reports()


def test_only_isolated_publisher_failures_are_eligible_for_partial_books():
    issue = {'failed_action': 'operation.material.receive'}
    for cause in ('http.origin_suspended', 'http.rate_limited', 'http.timeout',
                  'http.connection_failed', 'http.server_error'):
        assert forms._publisher_unavailable(dict(issue, diagnostics=(cause, 'execution.dependency_failed',
                                                                    'acceptance.required_obligation_failed')))
    for diagnostics in ((), ('execution.dependency_failed',), ('http.destination_forbidden',),
                        ('http.forbidden', 'http.stream_identity_mismatch')):
        assert not forms._publisher_unavailable(dict(issue, diagnostics=diagnostics))
    assert not forms._publisher_unavailable({'failed_action': 'operation.product.retain',
                                             'diagnostics': ('http.forbidden',)})


def test_805_honours_a_single_explicit_namespace_and_combines_only_explicit_pairs():
    kwargs = dict(form_codes=('805',))
    bank, group = ('2000', 'Bank'), ('2000', 'Group')
    assert forms.selected_subjects(**kwargs, banks=(bank,))['805'] == (('cbr.bank.registration', *bank),)
    assert forms.selected_subjects(**kwargs, banking_groups=(group,))['805'] == (('cbr.banking_group.registration', *group),)
    assert forms.selected_subjects(**kwargs, banks=(bank,), banking_groups=(group,))['805'] == (
        ('cbr.banking_group.registration', *group), ('cbr.bank.registration', *bank))


def test_a_different_selection_cannot_reopen_a_superseded_archive(tmp_path):
    http = Index({NAME: _dbf()})
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        assert space.run('banking_forms', **OPTIONS).outcome == 'succeeded'
        manual = space.incoming(TARGET) / NAME
        manual.write_bytes(_dbf('20'))
        changed = space.run('banking_forms', **{**OPTIONS, 'banks': (('2000', 'New delivery'),)})
        assert _issue(changed)['sha256'] == sha256(_dbf('20')).hexdigest()
        manual.unlink()
    with DataSpace.open(tmp_path, mode='offline') as space:
        other = space.run('banking_forms', **{**OPTIONS, 'banks': (('3000', 'Other bank'),)})
        assert _issue(other)['status'] == 'missing'
        assert _issue(other)['diagnostics'] == ['forms.original_superseded']


def _as_of(monkeypatch, month):
    from datetime import datetime
    from stratbox.sdk.analytical.forms import calendar as _form_calendar

    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            return cls(2026, month, 20, tzinfo=tz)

    monkeypatch.setattr(_form_calendar, 'datetime', Clock)


def test_open_window_does_not_close_at_truncated_calendar_and_reuses_only_verified_scope(tmp_path, monkeypatch):
    _as_of(monkeypatch, 12)
    options = dict(OPTIONS, date_from='2026-11-01', date_to=None)
    with DataSpace.open(tmp_path, mode='offline') as space:
        raw = space.incoming(TARGET) / '135-20261101.dbf'
        raw.write_bytes(_dbf())
        assert not space.preflight('banking_forms', **options).closed
        first = space.run('banking_forms', **options)
        calendar = first.manifest['metrics']['forms']['135']['calendar']
        assert calendar['date_to'] == '2026-11-30' and calendar['requested_date_to'] == '2026-12-20'
        assert not calendar['closed'] and calendar['calendar_closed'] and not calendar['index_checked']
        assert first.manifest['outcome'] == {'execution': 'partial', 'coverage': 'unknown'}
        repeat = space.run('banking_forms', **options)
        assert repeat.manifest.get('reused_from') == first.run_id
        assert repeat.manifest['outcome'] == first.manifest['outcome']
        strict = space.run('banking_forms', **options, allow_partial=False)
        assert strict.outcome != 'succeeded' and not strict.product_refs
        raw.write_bytes(_dbf('77'))
        revised = space.run('banking_forms', **options)
        assert 'reused_from' not in revised.manifest and revised.records_refs != first.records_refs


def test_open_window_requires_a_verified_index_and_rechecks_it_after_reuse(tmp_path, monkeypatch):
    _as_of(monkeypatch, 4)
    options = dict(OPTIONS, date_to=None)
    http = Index({NAME: _dbf()})
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        first = space.run('banking_forms', **options)
        assert first.manifest['metrics']['forms']['135']['calendar']['index_checked']
        assert first.outcome == 'succeeded' and http.indexes == 1
        review = space.preflight('banking_forms', **options, discover=True)
        assert review.closed and review.counts == {'reuse': 1}
        repeat = space.run('banking_forms', **options)
        assert repeat.manifest.get('reused_from') == first.run_id and http.indexes == 2
        assert http.requests == [ROOT + NAME]
        http.resources[ROOT + '135-20260410.dbf'] = (_dbf('20'), 'application/octet-stream')
        revised = space.run('banking_forms', **options)
        assert 'reused_from' not in revised.manifest and http.indexes == 3
        assert http.requests == [ROOT + NAME, ROOT + '135-20260410.dbf']


def test_unreachable_index_preserves_local_rows_but_cannot_confirm_coverage(tmp_path, monkeypatch):
    _as_of(monkeypatch, 4)

    class Unavailable(Index):
        def exchange(self, request, **_):
            raise OSError('publisher unavailable')

    with DataSpace.open(tmp_path, providers={'http': Unavailable({})}) as space:
        (space.incoming(TARGET) / NAME).write_bytes(_dbf())
        result = space.run('banking_forms', **dict(OPTIONS, date_to=None))
        assert result.manifest['metrics']['index_error']
        assert not result.manifest['metrics']['forms']['135']['calendar']['closed']
        assert result.records_refs and result.product_refs and result.outcome != 'succeeded'


def test_preview_and_forms_use_verified_csv_even_when_the_selected_download_format_differs(tmp_path):
    from tests.integration.notebook_tasks.test_dbf_exports import archive_bytes
    http = Index({})
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        raw = space.incoming(TARGET) / '135-20260401.zip'
        raw.write_bytes(archive_bytes({'032026_135_3.DBF': _dbf()}))
        assert space.run('dbf_csv', form_codes=('135',), dates_override=(DAY,)).outcome == 'succeeded'
        options = dict(OPTIONS, format_preference=('rar',))
        assert space.preflight('banking_forms', **options).counts == {'compute': 1}
        result = space.run('banking_forms', **options)
        assert result.outcome == 'succeeded' and _issue(result)['original']['kind'] == 'technical'
        assert not http.requests and not http.indexes


def test_first_book_uses_short_reviewed_calendar_without_rebuilding_the_local_overlay(tmp_path, monkeypatch):
    from stratbox.sdk.analytical.execution.context import TaskContext
    with DataSpace.open(tmp_path, mode='offline', parallelism=1) as space:
        directory = space.incoming(TARGET)
        (directory / NAME).write_bytes(_dbf())
        (directory / '135-20260501.dbf').write_bytes(_dbf())
        (directory / '802-20260401.dbf').write_bytes(character_dbf(
            ('REGN_GKO', 'STR', 'VSEGO'), (('2000', '1', '123456789'),)))
        options = dict(OPTIONS, date_to=NEXT, form_codes=('135', '802'), banking_groups=(('2000', 'Group'),))
        snapshots = []
        submit = TaskContext.submit

        def spy(self, action, **kwargs):
            if action == forms.RETAIN_FILE.id:
                snapshots.append(kwargs['snapshot'])
            return submit(self, action, **kwargs)

        monkeypatch.setattr(TaskContext, 'submit', spy)
        result = space.run('banking_forms', **options)
        assert result.outcome == 'succeeded' and len(snapshots) == 3
        assert all(value is snapshots[0] for value in snapshots)
        metrics = result.manifest['metrics']
        assert metrics['first_workbook'] == 'CBR_0409802_SELECTED.xlsx'
        assert 0 < metrics['first_workbook_seconds'] <= metrics['forms']['135']['ready_after_seconds']


def _book_values(result):
    from openpyxl import load_workbook
    book = load_workbook(result.downloads()[0], read_only=True, data_only=True)
    try:
        return [value for sheet in book for row in sheet.values for value in row if value is not None]
    finally:
        book.close()


def test_empty_selection_survives_label_and_order_changes_with_or_without_originals(tmp_path):
    for save in (False, True):
        for size in (1, 2):
            banks = (('2000', 'Selected bank'), ('3000', 'Other bank'))[:size]
            options = dict(OPTIONS, banks=banks, date_to=NEXT, save_originals=save, allow_partial=False)
            with DataSpace.open(tmp_path / f'{save}-{size}', mode='offline') as space:
                folder = space.incoming(TARGET)
                (folder / NAME).write_bytes(_dbf())
                may = folder / '135-20260501.dbf'
                may.write_bytes(_dbf('77'))
                first = space.run('banking_forms', **options)
                assert 77 in _book_values(first)
                replacement = character_dbf(('REGN', 'C1_3', 'C2_3'), (('1000', 'H1.0', '20'),))
                may.write_bytes(replacement)
                revised = space.run('banking_forms', **options)
                assert revised.outcome == 'succeeded' and 77 not in _book_values(revised)
                report = revised.manifest['metrics']['forms']['135']
                assert report['publication_coverage'] == 'complete' and report['numerical_coverage'] == 'partial'
                assert report['included_issues'] == [DAY] and NEXT in report['absent_subject_issues']
                marker, = [ref for ref in revised.records_refs if ref.metadata['issue'] == NEXT]
                assert marker.metadata['selection_status'] == 'no_selected_subjects'
                assert marker.metadata['source_sha256'] == sha256(replacement).hexdigest()
                assert marker.metadata['row_count'] == 0
                assert len(space.store.path(marker).read_text().splitlines()) == 1
                may.unlink()
                repeat = space.run('banking_forms', **options)
                assert repeat.manifest.get('reused_from') == revised.run_id
                renamed = tuple((number, f'Renamed {number}') for number, _ in reversed(banks))
                changed = space.run('banking_forms', **dict(options, banks=renamed))
                assert _issue(changed, NEXT)['records_reused']
                assert _issue(changed, NEXT)['numerical_model'] == 'no_selected_subjects'
                values = _book_values(changed)
                assert 10 in values and 77 not in values
                assert 77 in _book_values(space.open_result('banking_forms', first.run_id))


def test_empty_selection_does_not_evict_other_subjects_from_the_same_revision(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        raw = space.incoming(TARGET) / NAME
        raw.write_bytes(_dbf())
        accepted = space.run('banking_forms', **OPTIONS)
        absent = space.run('banking_forms', **dict(OPTIONS, banks=(('3000', 'Absent bank'),)))
        assert _issue(absent)['numerical_model'] == 'no_selected_subjects'
        raw.unlink()
        repeated = space.run('banking_forms', **dict(OPTIONS, banks=(('2000', 'New label'),)))
        assert _issue(repeated)['records_reused'] and repeated.records_refs == accepted.records_refs
        assert 10 in _book_values(repeated)


def test_save_calculated_records_and_render_again_without_carriers(tmp_path, monkeypatch):
    from io import BytesIO
    import pytest
    from openpyxl import load_workbook
    from stratbox.sdk.analytical.forms.records import calculate_records, reopen, workbook_from_records
    from stratbox.sdk.space.acquisition.records import read_records, records_dataset

    http = Index({NAME: _dbf('12'), '135-20260501.dbf': _dbf('20')})
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        result = space.run('banking_forms', **dict(OPTIONS, date_to=NEXT, save_models=True))
        assert result.outcome == 'succeeded', result.manifest
        refs = {r.metadata['issue']: r for r in result.records_refs if r.member.startswith('form-model/')}
        raw = {r.metadata['issue']: r for r in result.records_refs if r.member.startswith('form-observations/')}
        assert refs.keys() == raw.keys() == {DAY, NEXT}
        assert not result.original_refs and not result.technical_refs
        assert refs[DAY].metadata['operand_identity'] == raw[DAY].metadata['dataset_identity']
        assert refs[DAY].relative_path.endswith('-form-model.csv')
        assert refs[DAY].relative_path != raw[DAY].relative_path
        assert _issue(result)['model_table_sha256'] == refs[DAY].sha256
        recalculated = calculate_records(space, raw[DAY])
        assert records_dataset(space, recalculated).identity == records_dataset(space, refs[DAY]).identity
        with pytest.raises(ValueError, match='model_selection_invalid'):
            workbook_from_records(space, [raw[DAY]])
        with pytest.raises(ValueError, match='model_selection_invalid'):
            workbook_from_records(space, [refs[DAY], refs[DAY]])
        with pytest.raises(ValueError, match='pin_mismatch'):
            reopen(refs[DAY].metadata, space.read(refs[DAY]) + b' ')
        with pytest.raises(ValueError, match='profile_required'):
            read_records(space, refs[DAY], use='universe')

    def blocked(*args, **kwargs):
        raise AssertionError('No material or calculation required for a retained model.')

    from stratbox.domains.russia.cbr.calculations.reporting_forms import methods
    monkeypatch.setattr(forms, '_extract', blocked)
    monkeypatch.setattr(methods, 'calculate', blocked)
    with DataSpace.open(tmp_path, mode='offline') as space:
        assert read_records(space, refs[DAY]) == records_dataset(space, refs[DAY]).rows
        product = workbook_from_records(space, (refs[NEXT], refs[DAY]))
        book = load_workbook(BytesIO(product.data), data_only=True)
        try:
            values = [value for sheet in book for row in sheet.values for value in row]
            assert 12 in values and 20 in values
        finally:
            book.close()
