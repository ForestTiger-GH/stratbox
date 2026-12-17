"""Financial statements over managed originals, complete conversions and resumable selections."""

from hashlib import sha256
from threading import Event

from stratbox.sdk import DataSpace
from stratbox.sdk.analytical import banking_forms as forms
from stratbox.sdk.analytical._form_inputs import preview_records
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
    assert len(result.readable_refs) == 2 and not result.original_refs
    raw.unlink()


def test_complete_readables_resume_model_without_archive_or_record_serialization(tmp_path, monkeypatch):
    http = Index({})
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        _convert(space)
        books = space.run('banking_forms', **OPTIONS)
        assert books.outcome == 'succeeded' and len(books.records_refs) == 1
        assert _issue(books)['original']['kind'] == 'readables'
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
        assert result.manifest['metrics']['forms']['802']['status'] == 'complete_requested_scope'


def test_805_honours_a_single_explicit_namespace_and_combines_only_explicit_pairs():
    kwargs = dict(form_codes=('805',))
    bank, group = ('2000', 'Bank'), ('2000', 'Group')
    assert forms.selected_subjects(**kwargs, banks=(bank,))['805'] == ((forms.BANK, *bank),)
    assert forms.selected_subjects(**kwargs, banking_groups=(group,))['805'] == ((forms.GROUP, *group),)
    assert forms.selected_subjects(**kwargs, banks=(bank,), banking_groups=(group,))['805'] == (
        (forms.GROUP, *group), (forms.BANK, *bank))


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
