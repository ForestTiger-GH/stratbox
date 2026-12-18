"""Finite analytical admission continuously refills and releases every run."""
from concurrent.futures import ThreadPoolExecutor
from threading import Condition, Event

import pytest

from stratbox.actions.catalog import ActionCatalog
from stratbox.actions.catalog.domains import DomainCatalog
from stratbox.actions.model import CommandDefinition, MethodRef, PortContract, ReuseContract
from stratbox.core.execution.contracts import ExecutionSettings
from stratbox.core.execution.results import RunHandle
from stratbox.sdk import StrategyBox
from stratbox.sdk.analytical.execution.parallel import completed


_CONDITION = Condition()
_STARTED = set()
_RELEASE = {}


def held(inputs, settings, context):
    value = inputs['value']
    with _CONDITION:
        _STARTED.add(value)
        _CONDITION.notify_all()
    while not _RELEASE[value].wait(.01):
        context.checkpoint()
    return {'value': value}


@pytest.fixture(autouse=True)
def clear_gates():
    with _CONDITION:
        _STARTED.clear()
        _RELEASE.clear()
        _RELEASE.update({value: Event() for value in range(101)})
    yield
    for event in _RELEASE.values():
        event.set()


def _client(**settings):
    command = CommandDefinition('command.analytical.held',
        inputs={'value': PortContract('integer', int)}, outputs={'value': PortContract('integer', int)},
        method=MethodRef(__name__ + ':held'), resources={'network': 1, 'storage_write': 1},
        reuse=ReuseContract(shareable=False), action_stage='acquire')
    return StrategyBox(catalog=ActionCatalog({command.id: command}), domains=DomainCatalog({}),
                       settings=ExecutionSettings(**settings), build_identity='analytical-admission-test')


def _jobs(count):
    return ((value, 'command.analytical.held', {'inputs': {'value': value}})
            for value in range(count))


def _assert_drained(box):
    statistics = box.session.statistics()
    assert statistics['open_runs'] == statistics['active_physical_work'] == 0
    assert statistics['admitted_nodes'] == statistics['admitted_plan_bytes'] == 0
    assert all(value == 0 for value in statistics['resource_claims'].values())


@pytest.mark.parametrize('settings,expected,count', (
    ({}, 100, 101),
    ({'max_open_runs': 3}, 3, 25),
    ({'max_pending_runs': 3}, 3, 25),
))
def test_refills_before_slow_first_job_and_clips_to_admission_limits(settings, expected, count):
    def consume(box):
        with completed(box, _jobs(count), window=100) as results:
            return [(key, result.require().output()) for key, result in results]

    with _client(**settings) as box:
        with ThreadPoolExecutor(max_workers=1) as callers:
            future = callers.submit(consume, box)
            try:
                with _CONDITION:
                    assert _CONDITION.wait_for(lambda: len(_STARTED) == expected, timeout=10)
                    assert _STARTED == set(range(expected))
                _RELEASE[1].set()
                with _CONDITION:
                    assert _CONDITION.wait_for(lambda: expected in _STARTED, timeout=10)
                    assert not _RELEASE[0].is_set()
            finally:
                for event in _RELEASE.values():
                    event.set()
            observed = future.result(10)
        assert observed[0] == (1, 1)
        assert sorted(observed) == [(value, value) for value in range(count)]
        _assert_drained(box)
        measured = box.session.statistics()['parallelism']
        assert measured['peak_workers'] == expected
        assert measured['peak_resources']['network'] == expected
        assert measured['peak_resources']['storage_write'] == expected


@pytest.mark.parametrize('exit_kind', ('break', 'iterator_close', 'exception'))
def test_early_consumer_exit_cancels_and_drains_every_admitted_run(exit_kind):
    def consume(box):
        with completed(box, _jobs(25), window=3) as results:
            key, result = next(results)
            assert key == result.require().output() == 1
            if exit_kind == 'iterator_close':
                results.close()
            if exit_kind == 'exception':
                raise RuntimeError('Caller abandoned the remaining selection.')

    with _client() as box:
        with ThreadPoolExecutor(max_workers=1) as callers:
            future = callers.submit(consume, box)
            try:
                with _CONDITION:
                    assert _CONDITION.wait_for(lambda: len(_STARTED) == 3, timeout=10)
                _RELEASE[1].set()
                if exit_kind == 'exception':
                    with pytest.raises(RuntimeError, match='Caller abandoned'):
                        future.result(10)
                else:
                    future.result(10)
            finally:
                for event in _RELEASE.values():
                    event.set()
        assert _STARTED == {0, 1, 2}
        _assert_drained(box)


def test_submission_failure_drains_runs_that_were_already_admitted():
    class RefusingBox:
        def __init__(self, box):
            self.session = box.session
            self.submit = self._submit
            self.box = box
            self.count = 0

        def _submit(self, action, **arguments):
            self.count += 1
            if self.count == 3:
                raise RuntimeError('Selection admission refused.')
            return self.box.submit(action, **arguments)

    with _client() as box:
        refusing = RefusingBox(box)
        with pytest.raises(RuntimeError, match='admission refused'):
            with completed(refusing, _jobs(25), window=20) as results:
                tuple(results)
        assert refusing.count == 3
        _assert_drained(box)


def test_invalid_finite_selection_admits_nothing():
    def invalid_selection():
        yield from _jobs(2)
        raise ValueError('Selection could not be completed.')

    with _client() as box:
        with pytest.raises(ValueError, match='Selection could not'):
            with completed(box, invalid_selection(), window=20):
                pytest.fail('A partially enumerated selection must never start.')
        _assert_drained(box)
        assert not _STARTED


def test_wait_any_timeout_does_not_consume_or_cancel_handles():
    with _client() as box:
        handle = box.submit('command.analytical.held', inputs={'value': 0})
        try:
            assert RunHandle.wait_any(()) == ()
            assert RunHandle.wait_any((handle,), timeout=.01) == ()
            assert not handle.done()
        finally:
            _RELEASE[0].set()
        assert RunHandle.wait_any((handle,), timeout=10) == (handle,)
        with handle.result() as result:
            assert result.require().output() == 0
        _assert_drained(box)
