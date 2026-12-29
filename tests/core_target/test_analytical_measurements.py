"""Honest analytical measurements and logical room for concurrent effects."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from datetime import date
from threading import Barrier, Event
from types import SimpleNamespace
import json
import sys

import pytest

from plan_helpers import authored_plan
from stratbox.actions.model import MethodRef, PortContract
from stratbox.actions.plan.models import BoundCommand, CommandTask, PreparedPlan, ValueRef
from stratbox.core.effects.contracts import EffectReceipt
from stratbox.core.effects.state import FileEffectState
from stratbox.core.execution.contracts import ExecutionSettings
from stratbox.core.execution.service import ExecutionService
from stratbox.core.runtime.capabilities import CapabilityRequirement, ProviderBinding
from stratbox.core.runtime.profiles.contracts import PersistentLimits
from stratbox.sdk.analytical import AnalyticalWorkspace
from stratbox.sdk.analytical.execution import measurements as _measurements


def echo(inputs, settings, context):
    return {'value': inputs['value']}


def test_report_distinguishes_configured_capacity_from_executed_work_and_absent_http():
    settings = ExecutionSettings()
    command = BoundCommand('command.measurement.echo', MethodRef(__name__ + ':echo'), {},
        {'value': PortContract('number', int)}, {'value': PortContract('number', int)},
        resources={'cpu': 1}, action_stage='calculate')
    plan = authored_plan(PreparedPlan('measurement.test', (CommandTask('echo', command, {'value': 7}),),
        (), {'value': ValueRef('echo')}, 'measurement.test', 'test-build'))
    with ExecutionService(settings=settings) as service:
        with service.run(plan, timeout=5) as result:
            assert result.outcome == 'succeeded' and result.output('value') == 7
        parallelism, worker_time, values = _measurements.execution_measurements(service, settings)
    assert parallelism['configured_workers'] == parallelism['configured_network'] == 100
    assert parallelism['peak_active_workers'] == 1
    assert parallelism['peak_resource_claims']['cpu'] == 1
    assert parallelism['peak_active_downloads'] is None
    assert parallelism['peak_streaming_downloads'] is None
    assert parallelism['peak_download_sink_writes'] is None
    assert parallelism['http_measurement'] == 'unavailable'
    assert parallelism['http_measurement_scope'] is None
    assert worker_time['scope'] == 'summed_worker_occupation'
    assert worker_time['completed_by_phase']['calculate'] == 1
    assert worker_time['seconds_by_phase']['calculate'] > 0
    assert values['peak_owned_bytes'] >= values['resident_bytes']


def _transport_report(transport):
    settings = ExecutionSettings()
    with ExecutionService(settings=settings, providers={'http': transport}) as service:
        return _measurements.execution_measurements(service, settings)[0]


def test_transport_peaks_remain_measured_lifetime_facts_instead_of_configured_limits():
    measured = {'peak_active_requests': 2, 'peak_active_streams': 1,
                'peak_active_writes': 1, 'configured_per_origin': 7}
    transport = SimpleNamespace(statistics=lambda: measured)
    binding = ProviderBinding('observed-http', CapabilityRequirement('http'), 'ready', transport)
    report = _transport_report(binding)
    assert report['configured_network'] == 100 and report['configured_http_per_origin'] == 7
    assert report['peak_active_workers'] == 0
    assert report['peak_active_downloads'] == 2
    assert report['peak_streaming_downloads'] == report['peak_download_sink_writes'] == 1
    assert report['http_measurement'] == 'transport_counters'
    assert report['http_measurement_scope'] == 'transport_lifetime'


@pytest.mark.parametrize('measured', [
    None, [], {},
    {'peak_active_requests': True, 'peak_active_streams': 1, 'peak_active_writes': 1},
    {'peak_active_requests': 1, 'peak_active_streams': -1, 'peak_active_writes': 1},
    {'peak_active_requests': 1, 'peak_active_streams': 1, 'peak_active_writes': 1.5},
])
def test_incompatible_optional_transport_statistics_are_explicitly_unavailable(measured):
    report = _transport_report(SimpleNamespace(statistics=lambda: measured))
    assert report['http_measurement'] == 'invalid'
    assert report['http_measurement_scope'] is None
    assert report['configured_http_per_origin'] is None
    assert all(report[name] is None for name in (
        'peak_active_downloads', 'peak_streaming_downloads', 'peak_download_sink_writes'))


class _BrokenStatistics:
    def statistics(self):
        raise RuntimeError('Optional inspection is unavailable')


class _BrokenStatisticsProperty:
    @property
    def statistics(self):
        raise RuntimeError('Optional adapter metadata is unavailable')


@pytest.mark.parametrize('transport', [_BrokenStatistics(), _BrokenStatisticsProperty()])
def test_optional_transport_inspection_errors_do_not_escape(transport):
    report = _transport_report(transport)
    assert report['http_measurement'] == 'error'
    assert report['peak_active_downloads'] is None
    assert report['http_measurement_scope'] is None


def test_unavailable_binding_is_not_probed_for_statistics():
    binding = ProviderBinding('offline-http', CapabilityRequirement('http'), 'unavailable',
                              _BrokenStatisticsProperty())
    report = _transport_report(binding)
    assert report['http_measurement'] == 'unavailable'
    assert report['peak_active_downloads'] is None


def test_workspace_publishes_manifest_when_optional_transport_inspection_fails(tmp_path):
    from stratbox.domains.russia.frank_rg.common.naming import ReportPeriod, canonical_filename
    from stratbox.domains.russia.frank_rg.common.recognition import RULES

    source = tmp_path / 'input'
    source.mkdir()
    rule = next(rule for rule in RULES if rule.source_id == 'frg.express.issuance')
    name = canonical_filename(ReportPeriod(date(2026, 6, 1)), rule, 'xlsx')
    (source / name).write_bytes(b'publication')
    workspace = AnalyticalWorkspace(tmp_path / 'state', output_root=tmp_path / 'outputs',
                                    providers={'http': _BrokenStatistics()})
    result = workspace.run('frank_rg', input_dir=source, expected_families=(rule.source_id,))
    assert result.outcome == 'succeeded', result.manifest.get('failure')
    assert result.manifest['parallelism']['http_measurement'] == 'error'
    assert result.manifest['parallelism']['peak_active_downloads'] is None
    assert json.loads(result.manifest_path.read_text('utf-8')) == result.manifest
    assert result.files()


def test_phase_timing_counts_nested_intervals_once_and_unwinds_failures(monkeypatch):
    clock = [0.0]
    monkeypatch.setattr(_measurements, 'monotonic', lambda: clock[0])
    timings = _measurements.PhaseTimings()
    with timings.measure('acquisition'):
        clock[0] = 2.0
        with timings.measure('acquisition'):
            clock[0] = 4.0
            with timings.measure('extraction'):
                clock[0] = 7.0
                snapshot = timings.snapshot()
                assert snapshot['acquisition_seconds'] == 7.0
                assert snapshot['extraction_seconds'] == 3.0
            clock[0] = 8.0
        clock[0] = 9.0
    clock[0] = 12.0
    with pytest.raises(RuntimeError, match='controlled failure'):
        with timings.measure('acquisition'):
            clock[0] = 14.0
            raise RuntimeError('controlled failure')
    clock[0] = 100.0
    snapshot = timings.snapshot()
    assert snapshot['acquisition_seconds'] == 11.0
    assert snapshot['extraction_seconds'] == 3.0
    assert set(snapshot) == {name + '_seconds' for name in _measurements.PHASES}
    with pytest.raises(ValueError, match='Unknown analytical phase'):
        with timings.measure('unbounded-user-label'):
            pytest.fail('An unsupported phase must not be measured.')
    assert timings.snapshot() == snapshot


def test_phase_timing_unions_overlapping_intervals_from_distinct_threads(monkeypatch):
    clock = [0.0]
    monkeypatch.setattr(_measurements, 'monotonic', lambda: clock[0])
    timings = _measurements.PhaseTimings()
    entered, finish = Event(), Event()

    def overlapping():
        with timings.measure('acquisition'):
            entered.set()
            assert finish.wait(5)

    with ThreadPoolExecutor(max_workers=1) as pool:
        try:
            with timings.measure('acquisition'):
                clock[0] = 2.0
                future = pool.submit(overlapping)
                assert entered.wait(5)
                clock[0] = 5.0
            assert timings.snapshot()['acquisition_seconds'] == 5.0
            clock[0] = 8.0
        finally:
            finish.set()
        future.result(5)
    clock[0] = 100.0
    assert timings.snapshot()['acquisition_seconds'] == 8.0


def test_unavailable_process_memory_is_null_and_process_scoped(monkeypatch):
    def denied(*args):
        raise OSError('Process resource query unavailable')

    def inaccessible():
        raise RuntimeError('Process inspection denied')

    monkeypatch.setitem(sys.modules, 'resource', SimpleNamespace(RUSAGE_SELF=0, getrusage=denied))
    monkeypatch.setitem(sys.modules, 'psutil', SimpleNamespace(Process=inaccessible))
    assert _measurements.process_memory() == {
        'scope': 'process_lifetime', 'peak_rss_bytes': None, 'method': 'unavailable'}


@pytest.mark.parametrize('partial_overrides', [False, True])
def test_profile_can_hold_one_hundred_concurrent_unknown_effects_without_allocating_reserved_bytes(
        tmp_path, partial_overrides):
    concurrency = 100
    limits = PersistentLimits(effects={'max_hot_receipts': 128}) if partial_overrides else PersistentLimits()
    state = FileEffectState(tmp_path / 'effects', **limits.effects)
    ready = Barrier(concurrency)

    def claim(index):
        ready.wait(timeout=10)
        return state.begin(EffectReceipt(str(index), 'test.write', 'unknown',
            resource=f'destination-{index}', intent={'source': index}))

    with ThreadPoolExecutor(max_workers=concurrency) as pool:
        claimed = list(pool.map(claim, range(concurrency)))
        assert all(owned for _, owned in claimed)
        usage = state.usage()
        assert usage['unknown_receipts'] == concurrency
        assert usage['effective_hot_bytes'] == concurrency * state.max_receipt_bytes
        assert usage['max_hot_bytes'] == 2 * usage['effective_hot_bytes']
        assert usage['hot_bytes'] < 1024**2
        assert sum(path.stat().st_size for path in state.directory.rglob('*') if path.is_file()) < 4 * 1024**2
        settled = list(pool.map(lambda item: state.put(replace(item[0], status='confirmed')), claimed))
    assert all(item.status == 'confirmed' for item in settled)
    assert state.usage()['unknown_receipts'] == state.usage()['reserved_bytes'] == 0
    assert all(state.get(str(index)).status == 'confirmed' for index in range(concurrency))


def test_explicit_smaller_effect_allowance_remains_authoritative(tmp_path):
    allowance = 3 * 16 * 1024**2
    limits = PersistentLimits(effects={'max_hot_bytes': allowance})
    state = FileEffectState(tmp_path / 'effects', **limits.effects)
    for index in range(3):
        assert state.begin(EffectReceipt(str(index), 'test.write', 'unknown'))[1]
    with pytest.raises(RuntimeError, match='hot_capacity_exhausted'):
        state.begin(EffectReceipt('fourth', 'test.write', 'unknown'))
    assert state.usage()['max_hot_bytes'] == allowance
    assert state.get('fourth') is None
