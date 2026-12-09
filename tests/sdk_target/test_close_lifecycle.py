"""A second SDK close can wait for a previously requested asynchronous drain."""
from concurrent.futures import ThreadPoolExecutor
from threading import Event

import pytest

from stratbox.core.execution.service import ExecutionService
from stratbox.sdk import StrategyBox


def test_repeated_close_delegates_wait_and_cancel_to_the_existing_service(monkeypatch):
    class Service:
        def __init__(self):
            self.requests = []

        def close(self, *, wait, cancel):
            self.requests.append((wait, cancel))

    box = StrategyBox()
    service = Service()
    monkeypatch.setattr(box, '_create_service', lambda: service)
    assert box.session is service
    box.close(wait=False)
    box.close(wait=True, cancel=True)
    assert service.requests == [(False, False), (True, True)]
    assert box._closed


def test_concurrent_first_access_attaches_one_service(monkeypatch):
    entered, finish = Event(), Event()
    opened = []
    with StrategyBox(provider_discovery=False, build_identity='attachment-test') as box, ThreadPoolExecutor(max_workers=2) as pool:
        assert box.snapshot.identity
        create = box._create_service

        def delayed_create():
            entered.set()
            assert finish.wait(5)
            session = create()
            opened.append(session)
            return session

        monkeypatch.setattr(box, '_create_service', delayed_create)
        first = pool.submit(lambda: box.session)
        try:
            assert entered.wait(5)
            second = pool.submit(lambda: box.session)
        finally:
            finish.set()
        assert first.result(5) is second.result(5) is box.session
        assert opened == [box.session]


def test_close_during_attachment_drains_without_publishing_to_facade(monkeypatch):
    entered, finish = Event(), Event()
    opened = []
    service_open = ExecutionService._open

    def delayed_open(*args, **kwargs):
        entered.set()
        assert finish.wait(5)
        session = service_open(*args, **kwargs)
        opened.append(session)
        return session

    monkeypatch.setattr(ExecutionService, '_open', delayed_open)
    box = StrategyBox(provider_discovery=False)
    with ThreadPoolExecutor(max_workers=1) as pool:
        first = pool.submit(lambda: box.session)
        try:
            assert entered.wait(5)
            box.close(wait=False)
            with pytest.raises(RuntimeError, match='sdk.closed'):
                box.session
        finally:
            finish.set()
        with pytest.raises(RuntimeError, match='sdk.closed'):
            first.result(5)
    box.close(wait=True, cancel=True)
    assert len(opened) == 1 and opened[0].wait_closed(1)
