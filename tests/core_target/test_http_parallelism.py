"""Per-origin admission and physical streaming observations under contention."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from io import BytesIO
from threading import Condition, Event

import pytest

from stratbox.core.network import HttpRequest, HttpStreamResponse, HttpsEndpoint, RequestsTransport


_ENDPOINT = HttpsEndpoint('parallel.example', '/', subtree=True)
_REQUEST = HttpRequest('GET', 'https://parallel.example/0', (_ENDPOINT,))


class _Response:
    status_code = 200
    headers = {'content-length': '2'}
    def __init__(self):
        self.raw = self
        self.body = BytesIO(b'ok')
    def __enter__(self):
        return self
    def __exit__(self, *exc):
        self.body.close()
    def read1(self, size, *, decode_content):
        return self.body.read(size)


class _Session:
    def get_adapter(self, url):
        return self
    def send(self, prepared, **kwargs):
        return _Response()


def test_stock_origin_refills_a_released_stream_slot_and_measures_sink_writes():
    capacity = 100
    count = capacity + 1
    condition = Condition()
    entered, release = set(), {i: Event() for i in range(count)}
    class Sink(BytesIO):
        def __init__(self, item):
            super().__init__()
            self.item = item
        def write(self, data):
            with condition:
                entered.add(self.item)
                condition.notify_all()
            assert release[self.item].wait(30)
            return super().write(data)
    transport = RequestsTransport(session=_Session())
    sinks = [Sink(i) for i in range(count)]
    with transport, ThreadPoolExecutor(count) as workers:
        pending = [workers.submit(transport.exchange_into,
            replace(_REQUEST, url=f'https://parallel.example/{i}'), sink)
            for i, sink in enumerate(sinks)]
        try:
            with condition:
                assert condition.wait_for(lambda: len(entered) >= capacity, timeout=15)
                assert len(entered) == capacity
                initial = set(entered)
            measured = transport.statistics()
            assert measured['active_requests'] == measured['active_streams'] == measured['active_writes'] == capacity
            finished = min(initial)
            release[finished].set()
            assert isinstance(pending[finished].result(15), HttpStreamResponse)
            with condition:
                assert condition.wait_for(lambda: len(entered) == count, timeout=15)
            assert transport.statistics()['active_requests'] == capacity
        finally:
            for event in release.values():
                event.set()
        assert all(isinstance(future.result(15), HttpStreamResponse) for future in pending)
    measured = transport.statistics()
    assert measured['configured_per_origin'] == capacity
    assert measured['peak_active_requests'] == measured['peak_active_streams'] == measured['peak_active_writes'] == capacity
    assert measured['completed_requests'] == count
    assert measured['active_requests'] == measured['active_streams'] == measured['active_writes'] == 0
    assert all(sink.getvalue() == b'ok' for sink in sinks)


def test_waiting_origin_obeys_deadline_and_cancellation_before_an_adapter_is_entered():
    entered, release, cancelled = Event(), Event(), Event()
    class Sink(BytesIO):
        def write(self, data):
            entered.set()
            assert release.wait(5)
            return super().write(data)
    with RequestsTransport(session=_Session(), per_origin=1) as transport, ThreadPoolExecutor(3) as pool:
        held = pool.submit(transport.exchange_into, _REQUEST, Sink())
        try:
            assert entered.wait(2)
            timeout = pool.submit(transport.exchange, replace(_REQUEST, deadline_seconds=.05))
            assert timeout.result(2).reason == 'timeout'
            waiting = pool.submit(transport.exchange, _REQUEST, cancelled=cancelled.is_set)
            cancelled.set()
            assert waiting.result(2).reason == 'cancelled'
            assert transport.statistics()['completed_requests'] == 0
        finally:
            release.set()
        assert isinstance(held.result(2), HttpStreamResponse)
    assert transport.statistics()['completed_requests'] == 1


@pytest.mark.parametrize(('profile', 'capacity'), (({}, 100), ({'per_origin': 7}, 7)))
def test_owned_session_mounts_a_blocking_pool_matching_the_origin_limit(profile, capacity):
    with RequestsTransport(**profile) as transport:
        with transport._lease() as session:
            adapter = session.get_adapter(_REQUEST.url)
            assert adapter._pool_connections == adapter._pool_maxsize == capacity
            assert adapter._pool_block is True and session.trust_env is False
