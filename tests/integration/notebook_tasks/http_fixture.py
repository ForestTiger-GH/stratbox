"""Finite explicit source resources for controlled application tasks."""
from datetime import datetime, timezone
from hashlib import sha256
from urllib.parse import urlsplit

from stratbox.core.network.contracts import HttpResponse, HttpStreamResponse
from stratbox.shared.identity import ByteIdentity


class ResourceHTTP:
    def __init__(self, resources):
        self.resources = resources
        self.requests = []

    def _value(self, request):
        self.requests.append(request.url)
        value = self.resources[request.url]
        if isinstance(value, Exception):
            raise value
        return value

    def _response(self, request, body, media, *, wire_size=None):
        parts = urlsplit(request.url)
        return HttpResponse(200, body, {'Content-Type': media}, datetime.now(timezone.utc),
            parts.scheme + '://' + parts.netloc + '/', target_sha256=sha256(request.url.encode()).hexdigest(),
            wire_size=len(body) if wire_size is None else wire_size)

    def exchange(self, request, *, cancelled=None):
        assert cancelled is None or not cancelled()
        body, media = self._value(request)
        return self._response(request, body, media)

    def exchange_into(self, request, sink, *, cancelled=None):
        assert cancelled is None or not cancelled()
        body, media = self._value(request)
        sink.write(body)
        response = self._response(request, b'', media, wire_size=len(body))
        return HttpStreamResponse(response, ByteIdentity.of(body))
