"""Host policy applies at the provider boundary, including discovery and redirects."""
from __future__ import annotations

from dataclasses import replace
from threading import BoundedSemaphore, Lock
from time import monotonic
from urllib.parse import urlsplit

from stratbox.core.network import HttpFailure, HttpResponse, HttpStreamResponse, RequestsTransport


class SourceNetwork:
    """Restrict publisher access and count exchanges for one provider lease."""

    def __init__(self, provider, mode, policy, *, capacity=12):
        if type(capacity) is not int or capacity < 1:
            raise ValueError('HTTP capacity must be a positive integer.')
        self._owned = provider is None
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
                    'response_bytes': self._response_bytes, 'wire_bytes': self._wire_bytes}

    def _permit(self, request):
        if self._mode in ('offline', 'rebuild') or self._policy == 'offline':
            return False
        if self._policy == 'registered':
            return True
        hosts = {'www.cbr.ru', 'cbr.ru'}
        return (urlsplit(request.url).hostname in hosts and
                all(endpoint.host in hosts for endpoint in request.endpoints))

    def _measure(self, result):
        response = result.response if isinstance(result, HttpStreamResponse) else result
        if not isinstance(response, HttpResponse) or response.shared_reused:
            return
        size = result.identity.size if isinstance(result, HttpStreamResponse) else len(response.body)
        with self._lock:
            self._responses += 1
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
            with self._lock:
                self._calls += 1
                self._active += 1
                self._peak = max(self._peak, self._active)
            try:
                result = method(replace(request, deadline_seconds=remaining), *args, **kwargs)
                self._measure(result)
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
