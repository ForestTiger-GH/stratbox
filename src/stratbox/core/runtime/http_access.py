"""Selected transport forms and command-bound read-only acquisition."""

from dataclasses import dataclass, replace
from inspect import getattr_static
from types import BuiltinFunctionType, FunctionType, MethodType
from urllib.parse import unquote

from stratbox.core.network.contracts import HttpRequest, HttpResponse, HttpStreamResponse, HttpsEndpoint, public_https_parts
from stratbox.core.runtime.grants import read_request
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.materials.acquisition import RequestSpec, RetainedRepresentation
from stratbox.shared.errors.failures import ExecutionFailure


def implemented_method(adapter, name):
    """Inspect an actual method without executing properties or adapter hooks."""
    member = getattr_static(adapter, name, None)
    return type(member) in (FunctionType, MethodType, BuiltinFunctionType)


@dataclass(frozen=True, slots=True)
class HttpOffer:
    buffered: str | None
    streamed: bool
    stable_dispatch: bool

    @classmethod
    def snapshot(cls, adapter):
        transport = next((name for name in ('exchange', 'fetch', 'request', 'send')
                          if implemented_method(adapter, name)), None)
        if transport is None and (isinstance(adapter, (FunctionType, MethodType, BuiltinFunctionType))
                                  or implemented_method(adapter, '__call__')):
            transport = '__call__'
        provider_type = type(adapter)
        stable = (getattr_static(provider_type, '__getattribute__') is object.__getattribute__
            and getattr_static(provider_type, '__getattr__', None) is None)
        return cls(transport, implemented_method(adapter, 'exchange_into'), stable)

    @property
    def operations(self):
        return frozenset(name for name, supported in (
            ('fetch_buffered', self.buffered is not None), ('fetch_streamed', self.streamed)) if supported)

    @property
    def protocol(self):
        if self.buffered is None:
            return None
        return 'legacy' if self.buffered in {'fetch', '__call__'} else 'projected'


def conditional_request(request, retained):
    headers = {key: value for key, value in request.headers.items()
               if key.lower() not in {'if-none-match', 'if-modified-since'}}
    if isinstance(retained, RetainedRepresentation):
        if 'etag' in retained.validators:
            headers['If-None-Match'] = retained.validators['etag']
        elif 'last-modified' in retained.validators:
            headers['If-Modified-Since'] = retained.validators['last-modified']
    return replace(request, headers=headers)


def _exchange(request, remaining, budget):
    try:
        parts = public_https_parts(request.url)
        endpoint = HttpsEndpoint(parts.hostname, unquote(parts.path, errors='strict') or '/', allow_query=True)
    except ValueError as error:
        raise ExecutionFailure('http.destination_forbidden') from error
    return HttpRequest(request.method, request.url, (endpoint,), headers=request.headers,
        body=request.body, form_fields=request.form, deadline_seconds=min(request.timeout, remaining()),
        max_response_bytes=request.max_bytes, read_only_post=request.method == 'POST' and request.read_only,
        budget=budget)


def http_operations(adapter, offer, requirements, inputs, *, checkpoint, remaining, budget):
    """Return only the selected operations, each bound to its named request input."""
    def bind(requirement):
        operation = requirement.operation
        original = inputs[requirement.input_name]
        admitted = {fingerprint(original), fingerprint(conditional_request(original, None))}
        retained = inputs.get('retained')
        if isinstance(retained, RetainedRepresentation) and retained.assurance == 'provider_validated':
            admitted.add(fingerprint(conditional_request(original, retained)))

        def verify(request):
            checkpoint()
            read_request((request,), {})
            if not isinstance(request, RequestSpec) or fingerprint(request) not in admitted:
                raise ExecutionFailure('provider.undeclared', context={'subject': 'http.' + operation})

        if operation == 'fetch_buffered':
            def buffered(request):
                verify(request)
                if offer.protocol == 'legacy':
                    # Preserve the typed request accepted by small functional adapters.
                    # Validate the endpoint even when the adapter lacks transport assurance.
                    _exchange(request, remaining, budget)
                    send = adapter if offer.buffered == '__call__' else getattr(adapter, offer.buffered)
                    response = send(request)
                    if isinstance(response, HttpResponse):
                        response = replace(response, origin_assurance='provider_reported',
                            transport_assurance=None, route_id=None, logical_target_sha256=None)
                    return response
                return getattr(adapter, offer.buffered)(_exchange(request, remaining, budget))
            return buffered

        def streamed(request, sink, *, cancelled):
            verify(request)
            return adapter.exchange_into(_exchange(request, remaining, budget), sink, cancelled=cancelled)
        return streamed

    return {item.operation: bind(item) for item in requirements if item.operation in offer.operations}
