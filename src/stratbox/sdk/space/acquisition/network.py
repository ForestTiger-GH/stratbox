"""Host policy applies at the provider boundary, including discovery and redirects."""
from __future__ import annotations

from collections import deque
from dataclasses import replace
from threading import BoundedSemaphore, Lock
from time import monotonic, sleep
from urllib.parse import urlsplit

from stratbox.core.network import HttpFailure, HttpResponse, HttpStreamResponse, RequestsTransport
from stratbox.shared.errors import StratboxError


class PublisherAccess:
    """One bounded window per HTTPS origin, shared only by a running data-space plan.

    Five 403s in up to six completed responses close admission. A single
    successful request does not mask a general denial. In-flight reads finish
    normally. Status, byte counts and a media category suffice for diagnostics.
    """

    def __init__(self):
        self._lock = Lock()
        self._windows = {}
        self._denials = {}
        self._direct_next = 0.0
        self._direct_blocked = {}

    def pace(self, host, deadline, cancelled):
        """Share direct CBR pacing across child tasks. Preserve the request deadline."""
        while True:
            if cancelled is not None and cancelled():
                return HttpFailure('cancelled', 'admission')
            with self._lock:
                if self._denials.get(host, {}).get('suspended'):
                    return None  # admit() records this local suspension exactly once.
                now = monotonic()
                delay = max(self._direct_next, self._direct_blocked.get(host, 0.0)) - now
                if deadline <= now + max(delay, 0.0):
                    return HttpFailure('timeout', 'admission')
                if delay <= 0:
                    self._direct_next = now + 0.6
                    return None
            sleep(min(delay, 0.1))

    def admit(self, host):
        with self._lock:
            record = self._denials.get(host)
            if record and record['suspended']:
                record['skipped'] += 1
                return False
            return True

    def observe(self, host, response, size):
        status = response.status_code
        with self._lock:
            recent = self._windows.setdefault(host, deque(maxlen=6))
            recent.append(status)
            if status != 403:
                self._direct_blocked.pop(host, None)
                return
            streak = 0
            for code in reversed(recent):
                if code != 403:
                    break
                streak += 1
            self._direct_blocked[host] = monotonic() + min(streak, 3)
            record = self._denials.setdefault(host, {'forbidden': 0, 'skipped': 0, 'suspended': False})
            record['forbidden'] += 1
            if recent.count(403) >= 5:
                record['suspended'] = True
            media = response.headers.get('content-type', '').partition(';')[0].strip().lower()
            record['last_body_bytes'] = size
            record['last_media'] = media if media in {
                'text/html', 'text/plain', 'application/json', 'application/octet-stream',
            } else 'other'

    def summary(self):
        with self._lock:
            return {host: dict(values) for host, values in sorted(self._denials.items())}


class SourceNetwork:
    """Restrict publisher access and count exchanges for one provider lease."""

    def __init__(self, provider, mode, policy, *, capacity=12, access=None):
        if type(capacity) is not int or capacity < 1:
            raise ValueError('HTTP capacity must be a positive integer.')
        self._access = access if access is not None else PublisherAccess()
        self._owned = provider is None
        if self._owned and policy == 'cbr':
            capacity = min(2, capacity)
        self._denied = self._paused = 0
        self._provider = provider if provider is not None else RequestsTransport(per_origin=capacity)
        self._mode, self._policy = mode, policy
        self._capacity = capacity
        self._slots = BoundedSemaphore(capacity)
        self._lock = Lock()
        self._active = self._peak = self._calls = self._responses = self._validated = 0
        self._response_bytes = self._wire_bytes = 0

    @property
    def accounts_http_budget(self):
        return getattr(self._provider, 'accounts_http_budget', False)

    @property
    def statistics(self):
        return getattr(self._provider, 'statistics', None)

    def traffic(self):
        """Count completed response bodies, excluding headers, shared hits and failed reads."""
        with self._lock:
            return {'capacity': self._capacity, 'peak_active': self._peak, 'calls': self._calls,
                    'responses': self._responses, 'not_modified': self._validated,
                    'response_bytes': self._response_bytes, 'wire_bytes': self._wire_bytes,
                    **({'forbidden': self._denied} if self._denied else {}),
                    **({'origin_suspended': self._paused} if self._paused else {})}

    def _permit(self, request):
        if self._mode in ('offline', 'rebuild') or self._policy == 'offline':
            return False
        if self._policy == 'registered':
            return True
        hosts = {'www.cbr.ru', 'cbr.ru'}
        return (urlsplit(request.url).hostname in hosts and
                all(endpoint.host in hosts for endpoint in request.endpoints))

    def _measure(self, host, result):
        response = result.response if isinstance(result, HttpStreamResponse) else result
        if not isinstance(response, HttpResponse) or response.shared_reused:
            return
        size = result.identity.size if isinstance(result, HttpStreamResponse) else len(response.body)
        self._access.observe(host, response, size)
        with self._lock:
            self._responses += 1
            self._denied += int(response.status_code == 403)
            self._validated += int(response.status_code == 304)
            self._response_bytes += size
            if response.wire_size is None:
                self._wire_bytes = None
            elif self._wire_bytes is not None:
                self._wire_bytes += response.wire_size

    def _send(self, request, method, *args, **kwargs):
        if not self._permit(request):
            return HttpFailure('destination_forbidden', 'admission')
        if not callable(method):
            return HttpFailure('capability_missing', 'admission')
        cancelled = kwargs.get('cancelled')
        deadline = monotonic() + request.deadline_seconds
        while True:
            if cancelled is not None and cancelled():
                return HttpFailure('cancelled', 'admission')
            remaining = deadline - monotonic()
            if remaining <= 0:
                return HttpFailure('timeout', 'admission')
            if self._slots.acquire(timeout=min(remaining, 0.1)):
                break
        try:
            if cancelled is not None and cancelled():
                return HttpFailure('cancelled', 'admission')
            remaining = deadline - monotonic()
            if remaining <= 0:
                return HttpFailure('timeout', 'admission')
            # Recheck after the semaphore, including requests queued before a denial.
            host = urlsplit(request.url).hostname
            if host == 'cbr.ru':
                host = 'www.cbr.ru'  # The source catalogue uses both names for the same publisher.
            if self._owned and host == 'www.cbr.ru':
                refusal = self._access.pace(host, deadline, cancelled)
                if refusal is not None:
                    return refusal
                remaining = deadline - monotonic()
                if remaining <= 0:
                    return HttpFailure('timeout', 'admission')
            if not self._access.admit(host):
                with self._lock:
                    self._paused += 1
                return HttpFailure('origin_suspended', 'admission')
            with self._lock:
                self._calls += 1
                self._active += 1
                self._peak = max(self._peak, self._active)
            try:
                try:
                    result = method(replace(request, deadline_seconds=remaining), *args, **kwargs)
                except OSError as error:
                    # A buffered adapter may raise instead of returning HttpFailure.
                    # Never reinterpret a stream sink, local file or typed failure.
                    if args or error.filename is not None or isinstance(error, StratboxError):
                        raise
                    if cancelled is not None and cancelled():
                        return HttpFailure('cancelled', 'connection')
                    reason = 'timeout' if isinstance(error, TimeoutError) else 'connection_error'
                    return HttpFailure(reason, 'connection')
                self._measure(host, result)
                return result
            finally:
                with self._lock:
                    self._active -= 1
        finally:
            self._slots.release()

    def exchange(self, request, **kwargs):
        return self._send(request, getattr(self._provider, 'exchange', None), **kwargs)

    def exchange_into(self, request, sink, *, cancelled):
        return self._send(request, getattr(self._provider, 'exchange_into', None), sink, cancelled=cancelled)

    def close(self):
        if self._owned:
            self._provider.close()
