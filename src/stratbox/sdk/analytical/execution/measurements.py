"""Finite wall-time measurements and explicitly scoped process memory facts."""
from __future__ import annotations

from contextlib import contextmanager, nullcontext
from collections.abc import Mapping
from threading import RLock
from time import monotonic
import sys


PHASES = ('discovery', 'acquisition', 'extraction', 'calculation', 'rendering',
          'delivery', 'reporting', 'state_update')


class PhaseTimings:
    """Measure the union of active intervals for each finite phase name.

    Different phases may overlap. Nested intervals of the same phase count
    once, including calls made by separate client threads.
    """

    def __init__(self):
        self._lock = RLock()
        self._elapsed = dict.fromkeys(PHASES, 0.0)
        self._active = dict.fromkeys(PHASES, 0)
        self._started = {}

    @contextmanager
    def measure(self, name):
        if name not in self._elapsed:
            raise ValueError(f'Unknown analytical phase: {name}')
        with self._lock:
            if not self._active[name]:
                self._started[name] = monotonic()
            self._active[name] += 1
        try:
            yield
        finally:
            with self._lock:
                self._active[name] -= 1
                if not self._active[name]:
                    self._elapsed[name] += monotonic() - self._started.pop(name)

    def snapshot(self):
        with self._lock:
            now = monotonic()
            return {name + '_seconds': round(seconds + (
                now - self._started[name] if self._active[name] else 0), 6)
                for name, seconds in self._elapsed.items()}

    def active_phase(self):
        with self._lock:
            return max(self._started, key=self._started.get, default=None)

    def progress(self):
        with self._lock:
            timings = self.snapshot()
            return {name: {'active': self._active[name] > 0,
                           'elapsed_seconds': timings[name + '_seconds']} for name in PHASES}


def phase(context, name):
    """Allow the lightweight example contexts to use the same route functions."""
    measure = getattr(context, 'phase', None)
    return measure(name) if callable(measure) else nullcontext()


def process_memory():
    """Read an available process-lifetime RSS high-water mark without sampling.

    A process can predate an analytical run. This value is never described as
    a run-specific peak, and unavailable platforms report an explicit null.
    """
    peak, method = None, 'unavailable'
    try:
        import resource
        value = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        peak = int(value if sys.platform == 'darwin' else value * 1024)
        method = 'getrusage'
    except (ImportError, OSError, TypeError, ValueError, OverflowError):
        try:
            import psutil
            peak = getattr(psutil.Process().memory_info(), 'peak_wset', None)
            method = 'peak_working_set' if peak is not None else 'unavailable'
        except Exception:
            pass
    return {'scope': 'process_lifetime', 'peak_rss_bytes': peak, 'method': method}


def execution_measurements(service, settings):
    """Project exact scheduler counters and optional transport instrumentation."""
    from stratbox.core.runtime.capabilities import available_provider

    execution = service.statistics().get('parallelism', {})
    transport = available_provider(service.providers.get('http'))
    http, http_status = None, 'unavailable'
    try:
        inspect = getattr(transport, 'statistics', None)
        if callable(inspect):
            measured = inspect()
            counters = ('peak_active_requests', 'peak_active_streams', 'peak_active_writes')
            measured = ({name: measured.get(name) for name in (*counters, 'configured_per_origin')}
                        if isinstance(measured, Mapping) else {})
            if all(type(measured.get(name)) is int and measured[name] >= 0 for name in counters):
                http, http_status = measured, 'transport_counters'
            else:
                http_status = 'invalid'
    except Exception:
        # Optional observations from a supplied provider cannot erase the
        # analytical outcome or prevent its manifest from being written.
        http_status = 'error'
    # A cached preflight failure can settle the job before the child borrows
    # HTTP. Record a zero-use lease without activating a provider for statistics.
    from stratbox.core.runtime.bundle import BorrowedRole
    traffic = None
    if isinstance(transport, BorrowedRole):
        traffic = dict(peak_active=0, calls=0, responses=0, not_modified=0,
                       response_bytes=0, wire_bytes=0, capacity=None)
    try:
        observe = getattr(transport, 'traffic', None)
        if callable(observe):
            values = observe()
            keys = ('capacity', 'peak_active', 'calls', 'responses', 'not_modified', 'response_bytes', 'wire_bytes')
            if isinstance(values, Mapping) and all(
                    (key == 'wire_bytes' and values.get(key) is None)
                    or (type(values.get(key)) is int and values[key] >= 0) for key in keys):
                traffic = {key: values.get(key) for key in keys}
                for key in ('forbidden', 'origin_suspended', 'accepted_304', 'rejected_304',
                            'unconditional_retry', 'unchanged_200', 'changed_200'):
                    if type(values.get(key)) is int and values[key] > 0:
                        traffic[key] = values[key]
    except Exception:
        pass
    configured_http = http.get('configured_per_origin') if http is not None else None
    if type(configured_http) is not int or configured_http < 1:
        configured_http = None
    parallelism = {
        'configured_workers': settings.max_workers,
        'configured_active_runs': settings.active_runs,
        'configured_network': settings.capacities.get('network', 1),
        'configured_storage_write': settings.capacities.get('storage_write', 1),
        'configured_http_per_origin': configured_http,
        'configured_resources': dict(settings.capacities),
        'peak_active_workers': execution.get('peak_workers'),
        'peak_resource_claims': execution.get('peak_resources', {}),
        'peak_active_downloads': http.get('peak_active_requests') if http is not None else None,
        'peak_streaming_downloads': http.get('peak_active_streams') if http is not None else None,
        'peak_download_sink_writes': http.get('peak_active_writes') if http is not None else None,
        'http_measurement': http_status,
        'http_traffic': traffic,
        'http_measurement_scope': 'transport_lifetime' if http is not None else None,
    }
    worker = {
        'scope': 'summed_worker_occupation',
        'seconds_by_phase': execution.get('work_seconds_by_phase', {}),
        'completed_by_phase': execution.get('completed_work_by_phase', {}),
    }
    return parallelism, worker, service.value_statistics()
