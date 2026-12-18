"""One refusal belongs to a publisher. A local suspension belongs to one plan."""
from dataclasses import replace
from io import BytesIO

from stratbox.core.network import HttpFailure, HttpRequest, HttpsEndpoint
from stratbox.sdk import DataSpace
from stratbox.sdk.space.acquisition.network import PublisherAccess, SourceNetwork
from tests.integration.notebook_tasks.http_fixture import ResourceHTTP


class Denied(ResourceHTTP):
    def __init__(self):
        super().__init__({})

    def _value(self, request):
        self.requests.append(request.url)
        return b'private response', 'text/html; charset=utf-8'

    def _response(self, request, body, media, **kwargs):
        response = super()._response(request, body, media, **kwargs)
        return replace(response, status_code=200 if len(self.requests) == 3 else 403)


def _request(host='www.cbr.ru'):
    return HttpRequest('GET', f'https://{host}/report', (HttpsEndpoint(host, '/report'),))


def test_access_limit_is_shared_across_read_modes_but_not_hosts_or_runs():
    origin, provider = PublisherAccess(), Denied()
    first = SourceNetwork(provider, 'update', 'registered', access=origin)
    second = SourceNetwork(provider, 'update', 'registered', access=origin)
    for _ in range(3):
        first.exchange(_request())
        second.exchange_into(_request(), BytesIO(), cancelled=None)
    assert len(provider.requests) == 6
    assert first.exchange(_request()) == HttpFailure('origin_suspended', 'admission')
    assert second.exchange_into(_request(), BytesIO(), cancelled=None) == HttpFailure('origin_suspended', 'admission')
    assert first.exchange(_request(), cancelled=lambda: True) == HttpFailure('cancelled', 'admission')
    assert origin.summary() == {'www.cbr.ru': {
        'forbidden': 5, 'skipped': 2, 'suspended': True, 'last_body_bytes': 16, 'last_media': 'text/html'}}
    assert first.traffic()['calls'] == second.traffic()['calls'] == 3
    assert first.exchange(_request('other.example')).status_code == 403
    assert SourceNetwork(provider, 'update', 'cbr').exchange(_request()).status_code == 403
    assert len(provider.requests) == 8


def test_archiver_suspends_at_the_provider_boundary_and_resets_on_retry(tmp_path):
    http = Denied()
    with DataSpace.open(tmp_path, providers={'http': http}, parallelism=1) as space:
        # The third response in the first run is an invalid workbook, not a valid success.
        run = space.run('cbr_originals', window=1)
        assert run.outcome == 'failed' and not run.downloads()
        assert len(http.requests) == 6
        access = run.manifest['publisher_access']['www.cbr.ru']
        assert access['forbidden'] == 5 and access['suspended']
        group = run.manifest['coverage']['groups']['source_workbooks']
        assert access['skipped'] == group['not_attempted'] == group['known'] - 6
        assert space.open_result('cbr_originals', run.run_id).manifest['publisher_access'] == run.manifest['publisher_access']
        again = space.run('cbr_originals', window=1)
        assert again.manifest['publisher_access']['www.cbr.ru']['forbidden'] == 5
        assert len(http.requests) == 11


def test_denied_industry_index_read_once_per_run(tmp_path):
    http = Denied()
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        for count in (1, 2):
            run = space.run('industry_apk', series=('debt', 'issuance'))
            assert run.outcome == 'failed' and not run.downloads()
            assert len(http.requests) == count
            assert run.manifest['publisher_access']['www.cbr.ru']['forbidden'] == 1
            assert all(run.manifest['coverage']['groups'][name + '_publications']['failed'] == 1
                       for name in ('debt', 'issuance'))


def test_index_probe_failure_belongs_to_one_series_except_shared_access_denials(monkeypatch):
    from contextlib import nullcontext
    from types import SimpleNamespace
    import pytest
    from stratbox.sdk.space.acquisition import sources as _space_sources
    from stratbox.sdk.analytical.history.snapshot import index_snapshot
    from stratbox.sdk.space.acquisition.indexes import IndexPool
    from stratbox.shared.data.selection import IssueQuery
    from stratbox.shared.errors import StratboxValueError

    url = 'https://www.cbr.ru/history/'
    box = SimpleNamespace(sources=SimpleNamespace(source=lambda key: SimpleNamespace(locator=url)))
    space = SimpleNamespace(_index_pool=IndexPool(), network_allowed=lambda _: True, box=lambda: nullcontext(box))

    def fail(*args):
        raise ValueError('unsupported debt layout')

    monkeypatch.setattr(_space_sources, 'invoke', fail)
    assert index_snapshot(space, ('debt',), discover=True) == (None, 0)
    query = IssueQuery(mode='observed', ambiguity='report')
    with pytest.raises(ValueError, match='unsupported debt'):
        space._index_pool.check('debt', query, lambda _: pytest.fail('A failed scan was retried'), locator=url)

    def deny(inputs):
        raise StratboxValueError('http.forbidden')

    with pytest.raises(StratboxValueError):
        space._index_pool.check('issuance', query, deny, locator=url)
    with pytest.raises(StratboxValueError):
        space._index_pool.check('other', query, lambda _: pytest.fail('A denied page was fetched twice'), locator=url)
