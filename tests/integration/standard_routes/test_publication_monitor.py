"""A finite publisher cycle with real storage and offline publisher/channel doubles."""
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

import pytest

from stratbox.actions.catalog import DomainCatalog
from stratbox.core.network import HttpResponse
from stratbox.domains.russia.mineconomy.domain import DOMAIN as FORECASTS
from stratbox.domains.russia.domrf.domain import DOMAIN as REPORTS
from stratbox.domains.russia.moex.domain import DOMAIN as EXCHANGE
from stratbox.sdk import LocalProfile, DataSpace

MED = 'mineconomy.socioeconomic_forecasts'
DOM = 'domrf.analytics_archive'
MOEX = 'moex.trading_results'
CATALOG = DomainCatalog({d.id: d for d in (FORECASTS, REPORTS, EXCHANGE)})


class Channel:
    scope_id = 'publisher.test'

    def __init__(self):
        self.sent = []
        self.checked = []

    def deliver(self, intent):
        self.sent.append(intent)
        raise OSError('synthetic lost reply')

    def lookup(self, identity):
        self.checked.append(identity)
        return {'status': 'confirmed', 'effect_id': identity}


def title(month):
    return 'Московская биржа подвела итоги торгов в ' + month + ' 2024 года'


class Site:
    day = 1
    code = 200
    changed = False
    table = False
    amounts = '197,6'
    issues = {'n110': ('01.12.2024', 'ноябре'), 'n109': ('01.11.2024', 'октябре')}

    def __init__(self):
        self.urls = []

    def exchange(self, request):
        self.urls.append(request.url)
        site = urlsplit(request.url)
        mime = 'text/html'
        if site.path == '/ru/news/':
            text = '<h1>Все новости</h1>'
            for issue, (day, month) in self.issues.items():
                if issue == 'n110' and not self.changed:
                    continue
                text += (f'<article><time>{day} 17:30</time>'
                         f'<a href="/{issue}?nt=106">{title(month)}</a></article>')
        elif site.path.startswith('/n'):
            issue = site.path[1:]
            day, month = self.issues[issue]
            extra = '<table><tr><td>12</td></tr></table>' if self.table else ''
            text = (f'<link rel="canonical" href="/{issue}"><div class="news_date">{day} 17:30</div>'
                    f'<h1 class="news_title">{title(month)}</h1><div class="news_text">'
                    f'<p>Общий объем торгов на рынках Московской биржи в {month} 2024 года '
                    f'составил {self.amounts} трлн рублей.</p><p>Рынок акций</p>'
                    '<p>Объем торгов акциями 2,7 трлн рублей.</p><p>Срочный рынок</p>'
                    f'<p>Торги составили 16,4 трлн рублей.</p>{extra}</div>')
        elif 'analytics' in site.path:
            mime = 'application/json'
            files = [dict(id=str(n + 1), props={'file': {'name': f'old_private_row_{n}',
                     'date': '01.01.2020'}}) for n in range(952)]
            files.append(dict(id='9999', props={'file': {'name': 'Latest', 'date': '28.12.2020'}}))
            group = {'name': 'Report', 'date-min': '01.01.2020', 'date-max': '28.12.2020',
                     'items': {'2020': files}}
            text = json.dumps(dict(success=True, total=len(files), data=[group]))
        else:
            text = ('<h1>Прогнозы социально-экономического развития</h1><article>'
                    f'<h2>Прогноз до 2036 года</h2><time>{self.day} февраля 2020</time></article>')
        return HttpResponse(self.code, text.encode(), {'content-type': mime},
                            datetime.now(timezone.utc), 'https://' + site.netloc)


def opened(root, site, channel):
    return LocalProfile(root / 'state', artifact_root=root / 'artifacts',
                        providers={'http': site, 'notification': channel}, domains=CATALOG)


def test_one_head_for_953_files_and_no_archive_payload(tmp_path):
    site = Site()
    with opened(tmp_path, site, Channel()) as profile:
        api = profile.box.publications
        assert api.watch(DOM)['status'] == 'first_seen'
        assert api.watch(DOM)['status'] == 'unchanged'
        assert api.status(DOM) == {'day': '2020-12-28', 'status': 'unchanged'}
        assert len(site.urls) == 2 and len(set(site.urls)) == 1
        assert not [f for f in profile.journal.read_page(after=0).facts if f.kind.startswith('publication.')]
    for path in (tmp_path / 'state').rglob('*'):
        if path.is_file():
            assert b'old_private_row_' not in path.read_bytes(), path
    assert not list((tmp_path / 'artifacts').rglob('*.json'))


def test_cold_restart_notification_and_date_regression(tmp_path):
    site, channel = Site(), Channel()
    with opened(tmp_path, site, channel) as profile:
        api = profile.box.publications
        subscription = api.subscribe(MED, route='daily')
        assert api.watch(MED)['status'] == 'first_seen'
        site.day = 4
        assert api.watch(MED)['status'] == 'date_advanced'
        site.day = 2
        assert api.watch(MED)['status'] == 'date_regressed'
        site.code = 503
        assert api.watch(MED)['status'] == 'unavailable'
        assert api.status(MED) == {'day': '2020-02-04', 'status': 'unavailable'}
        assert api.dispatch()[0]['pending'] == 1
        assert len(channel.sent) == 1
    with opened(tmp_path, site, channel) as profile:
        api = profile.box.publications
        assert api.subscribe(MED, route='daily') == subscription
        assert api.dispatch()[0]['pending'] == 0
        assert channel.checked == [channel.sent[0]['id']]
        assert len(channel.sent) == 1
        site.code, site.day = 200, 4
        assert api.watch(MED)['status'] == 'unchanged'
        assert api.dispatch()[0]['deliveries'] == {}
        assert api.status(MED) == {'day': '2020-02-04', 'status': 'unchanged'}


def test_moex_only_verified_markdown_and_no_duplicate_after_reopen(tmp_path):
    site, channel = Site(), Channel()
    data = tmp_path / 'data'
    with opened(tmp_path, site, channel) as p:
        api = p.box.publications
        api.subscribe(MOEX, route='daily')
        with DataSpace.open(data, mode='offline', snapshot=p.box.snapshot) as space:
            first = api.collect(MOEX, space=space)
            assert first['releases'][0]['status'] == 'release_initial'
            site.changed, site.table = True, True
            broken = api.collect(MOEX, space=space)
            assert broken['releases'][0]['status'] == 'needs_review'
            assert len(space.store.list('readables')) == 1
            assert not list(data.rglob('*.html'))
            assert api.dispatch(deliver=False)[0]['pending'] == 0
            site.table = False
            result = api.collect(MOEX, space=space, refresh=True, max_documents=1)
            assert result['releases'][0]['status'] == 'release_saved'
            assert api.status(MOEX) == {'day': '2024-12-01', 'issue': 'n110', 'status': 'release_saved'}
            assert '197,6' in (data / result['releases'][0]['path']).read_text('utf-8')
            assert api.dispatch(deliver=False)[0]['pending'] == 1
    with opened(tmp_path, site, channel) as p:
        api = p.box.publications
        with DataSpace.open(data, mode='offline', snapshot=p.box.snapshot) as space:
            assert api.collect(MOEX, space=space)['releases'] == ()
            assert api.audit(MOEX, space=space)['missing_periods'] == ()
            assert len(space.store.list('readables')) == 2
            assert not space.store.list('originals')
            assert api.dispatch(deliver=False)[0]['pending'] == 1
            assert len(list((data / 'readables').rglob('*.md'))) == 2
            opts = dict(space=space, data_root=tmp_path / 'export', issues=['n110'])
            receipt, = api.export_readables(MOEX, **opts)
            assert receipt['status'] == 'created'
            assert receipt['path'].endswith('2024-12-01_n110.md')
            assert api.export_readables(MOEX, **opts)[0]['status'] == 'existing'
            Path(receipt['path']).write_bytes(b'independent change')
            with pytest.raises(FileExistsError):
                api.export_readables(MOEX, **opts)
            assert Path(receipt['path']).read_bytes() == b'independent change'


def test_atomic_status_deduplication_and_rollback(tmp_path, monkeypatch):
    from stratbox.core.storage.evidence import sqlite
    with opened(tmp_path, Site(), Channel()) as profile:
        owner = profile._runtime.store.lifecycle
        change = dict(feed=MED, sequence=0, kind='date', run_id='local', qualified=True,
                      day='2024-01-01', today='2024-01-02', url='https://example.test/',
                      title='Example', topics=(), count=1, proof='observed')
        assert owner.record_publication(change)['status'] == 'first_seen'
        change['day'] = '2024-01-02'
        def crash(*args):
            raise OSError('before commit')
        with monkeypatch.context() as patch:
            patch.setattr(sqlite, 'install_head', crash)
            with pytest.raises(OSError):
                owner.record_publication(change)
        assert profile.box.publications.status(MED)['day'] == '2024-01-01'
        with ThreadPoolExecutor(8) as pool:
            outcomes = list(pool.map(owner.record_publication, [change]*32))
        assert sum(o['status'] == 'date_advanced' for o in outcomes) == 1
        facts = profile.journal.read_page(after=0).facts
        assert [f.kind for f in facts] == ['publication.date_advanced']
        with pytest.raises(ValueError):
            profile.journal.append(kind='publication.date_advanced', run_id='forged')
        assert profile.box.publications.status(MED)['day'] == '2024-01-02'



def test_resume_after_file_commit_does_not_fetch_again(tmp_path, monkeypatch):
    from stratbox.sdk import publication_documents
    site = Site()
    with opened(tmp_path, site, Channel()) as p:
        api = p.box.publications
        with DataSpace.open(tmp_path / 'files', mode='offline', snapshot=p.box.snapshot) as space:
            def lost(*args):
                raise OSError('synthetic stop after capture')

            with monkeypatch.context() as patch:
                patch.setattr(publication_documents, '_finish', lost)
                partial = api.collect(MOEX, space=space)
                assert partial['releases'][0]['status'] == 'writing'
                assert len(space.store.list('readables')) == 1
            site.code = 503
            resumed = api.collect(MOEX, space=space)
            assert resumed['releases'][0]['status'] == 'release_initial'
            assert len(space.store.list('readables')) == 1
            assert len([url for url in site.urls if url.endswith('/n109')]) == 1
            assert api.status(MOEX) == {'issue': 'n109', 'day': '2024-11-01', 'status': 'unavailable'}
            assert api.audit(MOEX, space=space)['documents'][0]['status'] == 'saved'


def test_silent_backfill_correction_and_retained_latest_day(tmp_path):
    site = Site()
    site.changed = True
    with opened(tmp_path, site, Channel()) as p:
        api = p.box.publications
        with DataSpace.open(tmp_path / 'files', mode='offline', snapshot=p.box.snapshot) as space:
            api.subscribe(MOEX, route='daily')
            assert api.collect(MOEX, space=space)['releases'][0]['issue'] == 'n110'
            initial = api.status(MOEX)
            history = api.collect(MOEX, space=space, mode='backfill', period_from='2024-10',
                                  period_to='2024-10', notify=False)
            assert history['releases'][0]['issue'] == 'n109'
            assert api.status(MOEX) == initial
            assert api.dispatch(deliver=False)[0]['pending'] == 0
            site.amounts = '192,6'
            revised = api.collect(MOEX, space=space, refresh=True, max_documents=1)
            assert revised['releases'][0]['status'] == 'release_corrected'
            assert api.status(MOEX)['day'] == initial['day']
            assert len(space.store.list('readables')) == 3
            assert len(list((space.root / 'readables').rglob('*.md'))) == 2
            assert api.dispatch(deliver=False)[0]['pending'] == 1
