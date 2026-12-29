"""Selected transport forms and command-bound read-only acquisition."""

from dataclasses import dataclass, replace
from inspect import getattr_static
from types import BuiltinFunctionType, FunctionType, MethodType
from urllib.parse import unquote

from stratbox.core.network.contracts import HttpFailure, HttpRequest, HttpResponse, HttpStreamResponse, HttpsEndpoint, public_https_parts
from stratbox.core.network.validation import (
    CONDITIONS, HttpRouteBinding, describe_http_route, implemented_method, valid_condition,
)
from stratbox.core.runtime.grants import read_request
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.materials.acquisition import RequestSpec, RetainedRepresentation
from stratbox.shared.errors.failures import ExecutionFailure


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
        streamed = implemented_method(adapter, 'exchange_into')
        # A wrapper may restrict the dispatch surface it implements. Never
        # execute a property or an adapter hook during capability discovery.
        offered = getattr_static(adapter, 'http_offer', None)
        if isinstance(offered, cls):
            transport = transport if offered.buffered == transport else None
            streamed = streamed and offered.streamed is True
            stable = stable and offered.stable_dispatch is True
        supported = getattr_static(adapter, 'supported_http_operations', None)
        if isinstance(supported, frozenset):
            transport = transport if 'fetch_buffered' in supported else None
            streamed = streamed and 'fetch_streamed' in supported
        return cls(transport, streamed, stable)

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
               if key.lower() not in CONDITIONS}
    if request.method == 'GET' and isinstance(retained, RetainedRepresentation):
        if valid_condition('if-none-match', retained.validators.get('etag')):
            headers['If-None-Match'] = retained.validators['etag']
        elif valid_condition('if-modified-since', retained.validators.get('last-modified')):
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


def http_operations(adapter, offer, requirements, inputs, *, checkpoint, remaining, budget,
                    routed_only=False, scope_digest=None, exact_destination=False):
    """Bind a logical request, its permitted route and exactly one validated condition."""
    routes = {}
    resources = {}
    retained = inputs.get('retained')

    def project(request):
        exchange = _exchange(request, remaining, budget)
        return replace(exchange, max_redirects=0) if exact_destination else exchange

    def observe(event):
        checkpoint()
        if event not in {'accepted_304', 'rejected_304', 'unconditional_retry', 'unchanged_200', 'changed_200'}:
            raise ExecutionFailure('provider.undeclared', context={'subject': 'http.observe_validation'})
        if implemented_method(adapter, 'observe_validation'):
            adapter.observe_validation(event)

    def describe(request):
        checkpoint()
        read_request((request,), {})
        if not isinstance(request, RequestSpec) or (key := fingerprint(request)) not in resources:
            raise ExecutionFailure('provider.undeclared', context={'subject': 'http.describe_route'})
        original_key, legacy = resources[key]
        try:
            projected = project(request)
            route = HttpRouteBinding.unknown(projected) if legacy else describe_http_route(adapter, projected)
            if (routed_only and route.kind != 'routed'
                    or projected.headers.keys() & CONDITIONS and not route.conditional_get
                    or route != routes.setdefault(original_key, route)):
                raise ValueError('HTTP route mismatch')
        except ExecutionFailure:
            raise
        except (TypeError, ValueError):
            raise ExecutionFailure('http.destination_forbidden',
                context={'stage': 'admission', 'reason': 'destination_forbidden'}) from None
        return route, scope_digest

    def bind(requirement):
        operation = requirement.operation
        original = inputs[requirement.input_name]
        stripped = fingerprint(conditional_request(original, None))
        admitted = {stripped}
        legacy = operation == 'fetch_buffered' and offer.protocol == 'legacy'
        if not legacy and isinstance(retained, RetainedRepresentation) and retained.assurance == 'provider_validated':
            admitted.add(fingerprint(conditional_request(original, retained)))
        for key in admitted:
            resources[key] = stripped, legacy

        def verify(request):
            checkpoint()
            read_request((request,), {})
            if not isinstance(request, RequestSpec) or fingerprint(request) not in admitted:
                raise ExecutionFailure('provider.undeclared', context={'subject': 'http.' + operation})
            return describe(request)[0]

        def checked(request, route, result):
            response = result.response if isinstance(result, HttpStreamResponse) else result
            if exact_destination and getattr(response, 'redirected', False):
                return HttpFailure('redirect_forbidden', 'headers')
            if exact_destination and route.kind == 'unknown' and isinstance(response, HttpResponse):
                # Compare the evidence a provider did supply, even when it has
                # no route descriptor. A safe locator contains only the origin.
                if (public_https_parts(response.effective_locator_safe).hostname != route.host
                        or response.target_sha256 not in {None, route.target_sha256}):
                    return HttpFailure('destination_forbidden', 'headers')
            if isinstance(response, HttpFailure) or route.kind == 'unknown':
                return result
            if not isinstance(response, HttpResponse):
                return HttpFailure('invalid_http', 'headers')
            try:
                # A mutable provider must still describe the admitted path
                # after the read. The response itself must match it as well.
                if route.matches(response) and describe(request)[0] == route:
                    return result
            except ExecutionFailure as exc:
                if exc.code != 'http.destination_forbidden':
                    raise
            if response.status_code == 304:
                observe('rejected_304')
            return HttpFailure('destination_forbidden', 'headers')

        if operation == 'fetch_buffered':
            def buffered(request):
                route = verify(request)
                if legacy:
                    send = adapter if offer.buffered == '__call__' else getattr(adapter, offer.buffered)
                    response = send(request)
                    if isinstance(response, HttpResponse):
                        response = replace(response, origin_assurance='provider_reported',
                            transport_assurance=None, route_id=None, logical_target_sha256=None)
                    return checked(request, route, response)
                result = getattr(adapter, offer.buffered)(project(request))
                return checked(request, route, result)
            return buffered

        def streamed(request, sink, *, cancelled):
            route = verify(request)
            result = adapter.exchange_into(project(request), sink, cancelled=cancelled)
            return checked(request, route, result)
        return streamed

    operations = {item.operation: bind(item) for item in requirements if item.operation in offer.operations}
    if operations:
        operations.update(describe_route=describe, observe_validation=observe)
    return operations
