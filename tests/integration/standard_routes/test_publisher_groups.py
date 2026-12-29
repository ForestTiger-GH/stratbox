"""Publisher selection stays local to the active catalog, including queued delivery."""
from dataclasses import replace
from datetime import datetime, timezone
import json
from urllib.parse import urlsplit

import pytest

from stratbox.actions.catalog import DomainCatalog, load_domains
from stratbox.core.network import HttpResponse
from stratbox.sdk import LocalProfile, StrategyBox
from stratbox.shared.errors import StratboxValueError


MED = 'mineconomy.socioeconomic_forecasts'
JPM = 'jpmorgan.global_research'


def test_group_selection_preserves_catalog_and_feed_order():
    with StrategyBox() as box:
        assert box.domains.list() == ('cbr', 'fns', 'minfin', 'frank_rg', 'rosstat',
                                      'domrf', 'jpmorgan', 'mineconomy', 'moex')
        assert box.domains.list(group='russia') == (
            'cbr', 'fns', 'minfin', 'frank_rg', 'rosstat', 'domrf', 'mineconomy', 'moex')
        assert box.domains.list(group='world') == ('jpmorgan',)
        assert box.publications.feeds() == ('domrf.analytics_archive', JPM, MED, 'moex.trading_results')
        assert box.publications.feeds(group='world') == (JPM,)
        assert box.publications.feeds(group='russia') == ('domrf.analytics_archive', MED, 'moex.trading_results')


def test_partial_catalog_and_unclassified_additions_do_not_infer_group_from_feed():
    subset = load_domains(('moex', 'mineconomy'))
    assert subset.list(group='russia') == ('moex', 'mineconomy')
    with StrategyBox(domains=subset) as box:
        assert box.domains.list(group='world') == ()
        assert box.publications.run(group='world') == {'feeds': {}, 'notifications': ()}
        assert box.publications.status(group='world') == {}
    original = load_domains(('jpmorgan',)).domains['jpmorgan']
    overlay = DomainCatalog({'independent': replace(original, id='independent')})
    with StrategyBox(domains=overlay) as box:
        assert box.domains.list() == ('independent',)
        assert box.publications.feeds() == (JPM,)
        assert box.publications.feeds(group='world') == ()
        assert box.publications.feeds(group='russia') == ()


def test_invalid_or_conflicting_groups_fail_before_io():
    with StrategyBox(domains=load_domains(('jpmorgan',))) as box:
        api = box.publications
        for group in ('', 'WORLD', 'all', 0, ['world']):
            for method in (box.domains.list, api.feeds, api.run, api.status, api.dispatch):
                with pytest.raises(StratboxValueError, match='catalog.unknown_domain_group'):
                    method(group=group)
        with pytest.raises(StratboxValueError, match='publication.observation_scope_invalid'):
            api.status(JPM, group='russia')


class Indexes:
    day = 1

    def __init__(self):
        self.reads = []

    def exchange(self, request):
        host = urlsplit(request.url).netloc
        self.reads.append(host)
        if host == 'www.jpmorgan.com':
            item = dict(date=f'February {self.day:02}, 2024', hideDate=False, type='article',
                        title='Outlook', link='/insights/global-research/economy/jobs')
            meta = {'page': 1, 'page-size': 1, 'total-items': 1, 'max-pages': 1, 'partition-size': '6'}
            body = json.dumps(dict(items=[item], meta=meta))
            mime = 'application/json'
        else:
            assert host == 'www.economy.gov.ru'
            body = ('<h1>Прогнозы социально-экономического развития</h1><article>'
                    f'<h2>Прогноз до 2036 года</h2><time>{self.day} февраля 2024</time></article>')
            mime = 'text/html'
        return HttpResponse(200, body.encode(), {'content-type': mime},
                            datetime.now(timezone.utc), 'https://' + host)


class Channel:
    scope_id = 'publisher.groups.test'

    def __init__(self):
        self.sent = []

    def deliver(self, intent):
        self.sent.append(intent['route'])
        return {'status': 'confirmed', 'effect_id': intent['id']}


def test_group_run_and_dispatch_leave_other_subscriptions_untouched_across_restart(tmp_path):
    site, channel = Indexes(), Channel()
    options = dict(directory=tmp_path / 'state', artifact_root=tmp_path / 'artifacts',
                   providers={'http': site, 'notification': channel},
                   domains=load_domains(('mineconomy', 'jpmorgan')))
    with LocalProfile(**options) as profile:
        api = profile.box.publications
        sub = api.subscribe(MED, route='daily')
        api.subscribe(JPM, route='foreign')
        assert {k: v['status'] for k, v in api.run()['feeds'].items()} == {
            JPM: 'first_seen', MED: 'first_seen'}
        site.day = 2
        queued = api.run(deliver=False)
        assert [r['pending'] for r in queued['notifications']] == [1, 1]
        assert channel.sent == []
        before = api.details(MED)
        site.reads.clear()
        report = api.run(group='world')
        assert site.reads == ['www.jpmorgan.com']
        assert tuple(report['feeds']) == (JPM,)
        assert [r['feed'] for r in report['notifications']] == [JPM]
        assert channel.sent == ['foreign']
        assert api.details(MED) == before
        assert api.status(group='world') == {JPM: {'day': '2024-02-02', 'status': 'unchanged'}}
        assert api.status(group='russia') == {MED: api.status(MED, group='russia')}
        assert api.status() == {**api.status(group='russia'), **api.status(group='world')}

    with LocalProfile(**options) as profile:
        api = profile.box.publications
        assert api.subscribe(MED, route='daily') == sub
        assert api.details(MED) == before
        assert api.dispatch(group='world')[0]['deliveries'] == {}
        assert channel.sent == ['foreign']
        remaining, = api.dispatch(group='russia')
        assert remaining['feed'] == MED and remaining['pending'] == 0
        assert channel.sent == ['foreign', 'daily']
        assert all(r['deliveries'] == {} for r in api.dispatch())
        assert len(channel.sent) == 2
