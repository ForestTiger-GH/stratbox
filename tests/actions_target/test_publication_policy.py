"""A publication subscription never grants ordinary material acquisition."""
from dataclasses import replace
from datetime import datetime, timezone
from hashlib import sha256
from types import SimpleNamespace
import json

import pytest

from stratbox.actions.catalog import DomainCatalog, catalog_snapshot, load_domains
from stratbox.actions.catalog.publication_policy import exact_destination
from stratbox.actions.catalog.routes import compile_routes
from stratbox.actions.model.targets import FeedTarget
from stratbox.core.network import HttpResponse
from stratbox.sdk import DataSpace, StrategyBox
from stratbox.sdk.space.acquisition.network import registered_hosts
from stratbox.shared.data.materials.acquisition import RequestSpec
from stratbox.shared.data.selection import SourceQuery
from stratbox.shared.data.space.routes import AssetBinding, SourceCollection
from stratbox.shared.errors import StratboxValueError


INDEXES = {'mineconomy.socioeconomic_forecasts', 'domrf.analytics_archive', 'jpmorgan.global_research'}
RELEASE = 'moex.trading_results'
ARCHIVE = 'domrf.analytics_archive'


def test_publication_purpose_is_visible_and_restricts_every_transition():
    snapshot = catalog_snapshot()
    with StrategyBox(snapshot=snapshot) as box:
        for purpose, feeds in [('observation_only', INDEXES), ('readable_release', {RELEASE})]:
            query = SourceQuery(mode='predicate', facets={'purpose': purpose})
            assert set(box.sources.select(query).source_ids) == feeds
            assert not box.sources.list(query=query)
            assert {s.id for s in box.sources.list(query=query, include_feeds=True)} == feeds
            for identifier in feeds:
                spec = box.sources.source(identifier)
                assert spec.descriptor.purpose == spec.purpose == purpose
                operations = {v.operation for v in snapshot.transitions.find(target=identifier)}
                additional = ({'operation.publication.collect', 'operation.publication.render_readable'}
                              if identifier == RELEASE else {'operation.publication.watch'})
                assert operations == {'operation.source.check'} | additional
                with pytest.raises(StratboxValueError):
                    replace(spec, purpose='unclassified')
        assert box.sources.source('rosstat.population_operational.publications').purpose == 'data'
    data_only = load_domains(('cbr', 'fns', 'frank_rg', 'minfin', 'rosstat'))
    assert registered_hosts(snapshot) == registered_hosts(SimpleNamespace(domains=data_only))


def test_invalid_placement_or_material_bindings_fail_catalog_admission():
    domains = load_domains().domains
    domain = domains['domrf']
    with pytest.raises(StratboxValueError, match='catalog.domain_identity'):
        DomainCatalog({'domrf': replace(domain, common={}, rules={}, errors=())})
    source = domain.common['publications'][ARCHIVE]
    collection = SourceCollection('russia/surveys/report/test', (AssetBinding(ARCHIVE, 'main', 'doc', 'day'),))
    with pytest.raises(ValueError, match='Observation feed'):
        compile_routes(DomainCatalog({'domrf': replace(domain, collections=(collection,))}))
    with pytest.raises(ValueError, match='single readable'):
        compile_routes(DomainCatalog({'moex': replace(domains['moex'], collections=())}))
    unsafe = replace(source, commands={**source.commands, 'command.material.fetch':
                                        source.commands['command.request.prepare']})
    with pytest.raises(StratboxValueError):
        DomainCatalog({'domrf': replace(domain, common={'publications': {ARCHIVE: unsafe}})})


def test_no_direct_material_or_record_and_no_generic_target_fallback():
    with StrategyBox() as box:
        for source in sorted(INDEXES | {RELEASE}):
            target = FeedTarget(source)
            for identifier in ('operation.series.acquire', 'scenario.series.refresh',
                               'operation.material.receive', 'command.material.receive',
                               'command.material.fetch', 'command.publication.record',
                               'command.artifact.commit', 'operation.originals.retain'):
                with pytest.raises(StratboxValueError, match='definition.transition_unavailable'):
                    box.prepare(identifier, target=target)
            for arguments in ({'parameters': {'placement': 'staged'}}, {'inputs': {'destination': 'path'}},
                              {'inputs': {'retained': 'other'}}):
                with pytest.raises(StratboxValueError):
                    box.prepare('operation.source.check', target=target, **arguments)
        with pytest.raises(StratboxValueError, match='definition.transition_unavailable'):
            box.prepare('cascade.sources.refresh', inputs={'members': ({'target': ARCHIVE},)})
        with pytest.raises(StratboxValueError):
            box.prepare('operation.publication.collect', target=ARCHIVE)
        with pytest.raises(StratboxValueError):
            box.prepare('operation.publication.watch', target=RELEASE)
        with pytest.raises(StratboxValueError):
            box.prepare('operation.publication.watch', target='cbr.project_finance.escrow')


class _ArchiveTransport:
    def __init__(self, *, redirected=False, origin='https://xn--d1aqf.xn--p1ai', target=None):
        self.requests = []
        self.origin = origin
        self.target = target
        self.redirected = redirected

    def exchange(self, request):
        self.requests.append(request)
        file = {'name': 'Outlook', 'date': '05.12.2025'}
        group = {'name': 'Housing', 'date-min': file['date'], 'date-max': file['date'],
                 'items': {'2025': [{'id': '27', 'props': {'file': file}}]}}
        body = json.dumps({'total': 1, 'success': True, 'data': [group]}).encode()
        return HttpResponse(200, body, {'Content-Type': 'application/json'}, datetime.now(timezone.utc),
                            self.origin, redirected=self.redirected, target_sha256=self.target)


def test_index_is_one_redirect_free_get_and_never_grants_a_host_wide_read():
    transport = _ArchiveTransport()
    with StrategyBox(providers={'http': transport}) as box:
        feed = box.sources.source(ARCHIVE)
        with box.invoke('operation.source.check', target=FeedTarget(ARCHIVE)) as result:
            result.require()
            assert result.output('assessment').candidate == '2025-12-05'
        request, = transport.requests
        assert request.url == feed.index_url and request.method == 'GET' and request.max_redirects == 0
        assert request.headers['referer'] == feed.landing_url
        for raw in (RequestSpec(feed.index_url), RequestSpec(feed.landing_url + 'file.pdf'),
                    RequestSpec('https://example.org/file', source_id=feed.id)):
            with box.invoke('command.material.fetch', inputs={'request': raw}) as result:
                assert result.outcome != 'succeeded'
        assert len(transport.requests) == 1


@pytest.mark.parametrize('conflict', ({'redirected': True}, {'origin': 'https://example.org'},
                                      {'target': '1' * 64}))
def test_conflicting_transport_evidence_cannot_supply_a_publication_index(conflict):
    transport = _ArchiveTransport(**conflict)
    with StrategyBox(providers={'http': transport}) as box:
        with box.invoke('operation.source.check', target=ARCHIVE) as result:
            assert result.outcome != 'succeeded'
    assert len(transport.requests) == 1


def test_release_requests_are_typed_and_exact():
    domains = load_domains()
    news = domains.get(RELEASE)
    index = RequestSpec(news.index_url + '?page=12', source_id=RELEASE, metadata={'role': 'index'})
    article = RequestSpec('https://www.moex.com/n123', source_id=RELEASE,
                          metadata={'role': 'asset', 'asset_id': 'main', 'issue_id': 'n123'})
    assert exact_destination(domains, RELEASE, index)
    assert exact_destination(domains, RELEASE, article)
    for invalid in (replace(index, url=index.url + '&next=2'), replace(index, url=article.url),
                    replace(article, method='POST'), replace(article, url=article.url + '?nt=106'),
                    replace(article, url='https://www.moex.com/n124'),
                    replace(article, source_id=ARCHIVE), replace(article, url=article.url + '.pdf')):
        with pytest.raises(StratboxValueError, match='http.destination_forbidden'):
            exact_destination(domains, RELEASE, invalid)


def test_capture_only_one_verified_readable_and_no_other_roles(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        name, content = '2025-12-01_n123.md', b'# Document\n'
        digest = sha256(content).hexdigest()
        info = {'format': 'md', 'source_sha256': sha256(b'<h1>Document</h1>').hexdigest(),
                'member_sha256': {name: digest}}
        args = dict(asset_id='main', role='readables', members={name: content}, metadata=info, basis=digest)
        for changes in ({'role': 'records'}, {'role': 'originals'}, {'basis': '0' * 64},
                        {'members': {name: b'corrupt'}}, {'members': {name: content, 'other.md': b''}},
                        {'members': {'2025-12-01_n999.md': content}}):
            with pytest.raises(ValueError):
                space.capture(RELEASE, 'n123', **{**args, **changes})
        assert not space.store.list('readables')
        ref, = space.capture(RELEASE, 'n123', **args)
        assert space.read(ref) == content and space.store.verify(ref)
