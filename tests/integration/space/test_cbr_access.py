"""Direct CBR admission on small scripted exchanges, with no external requests."""
from datetime import datetime, timezone
from io import BytesIO

from stratbox.core.network import HttpsEndpoint, HttpFailure, HttpRequest, HttpResponse, HttpStreamResponse
from stratbox.sdk.space.acquisition import network as network
from stratbox.shared.identity import ByteIdentity


def _request(path='forms', day=1, **options):
    return HttpRequest('GET', f'https://www.cbr.ru/vfs/{path}/{day}.xlsx',
                       (HttpsEndpoint('www.cbr.ru', '/vfs/'),), **options)


class Publisher:
    def __init__(self):
        self.status = 403
        self.calls = []

    def exchange(self, request, **kwargs):
        self.calls.append((request, network.monotonic()))
        return HttpResponse(self.status, b'', {}, datetime.now(timezone.utc), 'https://www.cbr.ru')

    def exchange_into(self, request, sink, **kwargs):
        return HttpStreamResponse(self.exchange(request), ByteIdentity.of(b''))

    def close(self):
        pass


def _direct(monkeypatch, provider):
    clock = [0.]
    monkeypatch.setattr(network, 'RequestsTransport', lambda **kwargs: provider)
    monkeypatch.setattr('stratbox.core.network.transport.RequestsTransport', lambda **kwargs: provider)
    monkeypatch.setattr(network, 'monotonic', lambda: clock[0])
    monkeypatch.setattr(network, 'sleep', lambda delay: clock.__setitem__(0, clock[0] + delay))
    return network.SourceNetwork(None, 'update', 'cbr')


def test_direct_series_pause_has_distinct_evidence_and_resets_on_new_lease(monkeypatch):
    publisher = Publisher()
    direct = _direct(monkeypatch, publisher)
    for i in range(5):
        request = _request(day=i)
        response = (direct.exchange_into(request, BytesIO(), cancelled=None).response if i % 2
                    else direct.exchange(request))
        assert response.status_code == 403
    assert [round(t, 3) for _, t in publisher.calls] == [0, 1, 3, 6, 9]
    for i in range(5, 197):
        assert direct.exchange(_request(day=i)) == HttpFailure('origin_suspended', 'admission')
    assert len(publisher.calls) == 5
    stats = direct.traffic()
    assert stats['capacity'] == 2 and stats['calls'] == stats['responses'] == stats['forbidden'] == 5
    assert stats['origin_suspended'] == 192
    publisher.status = 200
    assert direct.exchange(_request('other')) == HttpFailure('origin_suspended', 'admission')
    direct.close()
    assert _direct(monkeypatch, publisher).exchange(_request()).status_code == 200


def test_new_success_interrupts_denial_streak_and_pacing_respects_deadline(monkeypatch):
    publisher = Publisher()
    direct = _direct(monkeypatch, publisher)
    for day in range(3):
        assert direct.exchange(_request(day=day)).status_code == 403
    assert direct.exchange(_request(deadline_seconds=0.1)) == HttpFailure('timeout', 'admission')
    assert direct.exchange(_request(), cancelled=lambda: True) == HttpFailure('cancelled', 'admission')
    publisher.status = 200
    assert direct.exchange(_request(day=3)).status_code == 200
    assert direct.exchange(_request(day=4)).status_code == 200
    publisher.status = 403
    assert direct.exchange(_request(day=5)).status_code == 403
    assert len(publisher.calls) == 6 and direct.traffic()['forbidden'] == 4
    assert 'origin_suspended' not in direct.traffic()


def test_supplied_provider_owns_admission_but_keeps_actual_response_counts():
    publisher = Publisher()
    external = network.SourceNetwork(publisher, 'update', 'cbr')
    for day in range(5):
        assert external.exchange(_request(day=day)).status_code == 403
    assert external.traffic()['forbidden'] == 5
    disabled = network.SourceNetwork(publisher, 'offline', 'cbr')
    assert disabled.exchange(_request()) == HttpFailure('destination_forbidden', 'admission')
    assert 'forbidden' not in disabled.traffic()



def test_dbf_batch_distinguishes_direct_denials_from_unsent_archives(tmp_path, monkeypatch):
    from dataclasses import replace
    from stratbox.sdk import DataSpace
    from tests.integration.notebook_tasks.test_dbf_exports import HTTP

    class Refused(HTTP):
        def exchange_into(self, request, sink, *, cancelled):
            out = super().exchange_into(request, sink, cancelled=cancelled)
            return replace(out, response=replace(out.response, status_code=403))

        def close(self):
            pass

    http = Refused({f'https://www.cbr.ru/vfs/credit/forms/101-2026{m:02d}01.zip': b'forbidden'
                    for m in range(1, 10)})
    _direct(monkeypatch, http)
    with DataSpace.open(tmp_path, parallelism=1, network='cbr') as space:
        result = space.run('dbf_csv', form_codes=('101',))
        assert result.outcome == 'failed' and not result.downloads()
        assert len(http.requests) == 6  # Index and five refused archive requests
        diagnostics = result.manifest['journal']['diagnostic_counts']
        traffic = result.manifest['parallelism']['http_traffic']
        assert traffic['forbidden'] == diagnostics['http.forbidden'] == 5
        assert traffic['origin_suspended'] == diagnostics['http.origin_suspended'] == 4
        assert result.manifest['metrics']['failed_publications'] == 5
        assert result.manifest['metrics']['not_attempted_publications'] == 4
