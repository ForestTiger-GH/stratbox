"""Host policy applies at the provider boundary, including discovery and redirects."""
from __future__ import annotations

from urllib.parse import urlsplit
from stratbox.core.network import HttpFailure, RequestsTransport


class SourceNetwork:
    """The host can further restrict built-in requests, never extend their allowed endpoints."""

    def __init__(self, provider, mode, policy):
        self._owned = provider is None
        self._provider = provider if provider is not None else RequestsTransport()
        self._mode, self._policy = mode, policy

    def _permit(self, request):
        if self._mode in ('offline', 'rebuild') or self._policy == 'offline':
            return False
        if self._policy == 'registered':
            return True
        hosts = {'www.cbr.ru', 'cbr.ru'}
        return (urlsplit(request.url).hostname in hosts and
                all(endpoint.host in hosts for endpoint in request.endpoints))

    def exchange(self, request, **kwargs):
        if not self._permit(request):
            return HttpFailure('destination_forbidden', 'admission')
        return self._provider.exchange(request, **kwargs)

    def exchange_into(self, request, sink, *, cancelled):
        if not self._permit(request):
            return HttpFailure('destination_forbidden', 'admission')
        return self._provider.exchange_into(request, sink, cancelled=cancelled)

    def close(self):
        if self._owned:
            self._provider.close()
