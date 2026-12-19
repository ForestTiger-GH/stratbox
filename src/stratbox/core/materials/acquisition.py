"""Bounded HTTP acquisition and qualified reuse of retained representations."""
from __future__ import annotations

from dataclasses import replace
from datetime import datetime, timezone
from hashlib import sha256
from itertools import count
from pathlib import PurePosixPath
from urllib.parse import urlsplit

from stratbox.shared.errors import StratboxError
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.shared.errors.context import reference_context
from stratbox.core.network.contracts import HttpFailure, HttpResponse, HttpStreamResponse
from stratbox.core.runtime.http_access import conditional_request
from stratbox.core.network.validation import CONDITIONS, valid_condition
from stratbox.shared.data.materials.acquisition import BoundFetchEvidence, resource_identity
from stratbox.shared.data.materials.acquisition import RetainedRepresentation, representation_identity
from stratbox.shared.data.materials.acquisition import FetchEvidence, RequestSpec, request_identity
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.configuration import parameter


def _headers(values):
    admitted = {'content-type','content-length','content-encoding','etag','last-modified','vary','retry-after'}
    return {str(key).lower():value for key,value in values.items()
            if str(key).lower() in admitted and isinstance(value,str) and len(value) <= 8192
            and not any(ord(char) < 32 or ord(char) == 127 for char in value)}


def _vary(headers):
    return tuple(sorted({name.strip().lower() for name in headers.get('vary','').split(',') if name.strip()}))


def _evidence(request, response, identity, binding, *, retained=None):
    headers = _headers(getattr(response,'headers',{}))
    if retained:
        headers = {**dict(retained.validators),**({'vary':','.join(retained.vary)} if retained.vary else {}),**headers}
    parts = urlsplit(request.url)
    actual = getattr(response,'effective_locator_safe',None)
    effective_parts = urlsplit(actual) if actual else parts
    actual_identity = getattr(response,'target_sha256',None)
    if actual_identity is None and actual and (effective_parts.path not in {'','/'} or effective_parts.query):
        actual_identity = sha256(actual.encode()).hexdigest()
    vary = _vary(headers) or (retained.vary if retained else ())
    try:
        representation = representation_identity(request,vary=vary)
    except ValueError:
        representation = None
    route, scope = binding
    evidence_type, details = FetchEvidence, {}
    logical = getattr(response, 'logical_target_sha256', None)
    if route.kind != 'unknown':
        evidence_type = BoundFetchEvidence
        logical = route.logical_target_sha256
        details = dict(route_kind=route.kind, route_policy_identity=route.policy_identity,
                       resource_identity=resource_identity(request), scope_identity=scope,
                       effective_headers_identity=route.effective_headers_identity)
    return evidence_type(request_identity(request), getattr(response,'observed_at_utc',datetime.now(timezone.utc)),
        getattr(response,'status_code',200), identity, headers,
        request.observation_id or getattr(response,'observation_id',''),
        # Durable acquisition evidence binds the actual target by hash. Even a
        # hostname is unnecessary in generic journal facts and progress logs.
        None, getattr(response,'origin_assurance','provider_reported'),
        getattr(response,'transport_assurance',None), getattr(response,'route_id',None),
        actual_identity, logical,
        'retained_validation' if retained else 'body', representation,
        retained.reference.effect_id if retained else None, **details)


def _retained_material_available(retained, context):
    try:
        with context.open_material(retained.reference):
            return True
    except (OSError, ValueError, TypeError) as error:
        if isinstance(error, StratboxError) and error.code.startswith("provider."):
            raise
        return False


def _retained_basis(request, retained, context, binding):
    route, scope = binding
    if not isinstance(retained, RetainedRepresentation) or not retained.validators or request.method != 'GET':
        return None
    if (retained.assurance != 'provider_validated' or not route.conditional_get
            or request.freshness != 'observation' or retained.reference.identity.size > request.max_bytes
            or not set(retained.vary) <= route.header_names
            or not any(valid_condition(name, retained.validators.get(field)) for name, field in (
                ('if-none-match', 'etag'), ('if-modified-since', 'last-modified')))):
        return None
    try:
        if representation_identity(request,vary=retained.vary) != retained.representation_identity:
            return None
        lookup = getattr(context, 'lookup_effect', None)
        receipt = lookup(retained.reference.effect_id) if callable(lookup) else None
        if receipt is None or receipt.status != 'confirmed':
            return None
        original = receipt.value
        previous = retained.evidence
        def qualified(value):
            verifier = getattr(context, 'verify_acquisition_evidence', None)
            if verifier is None:
                return False
            return verifier(value, accepted_use_ref=retained.evidence_use) if retained.evidence_use is not None else verifier(value)
        if previous is not None:
            if not isinstance(previous,FetchEvidence) or not qualified(previous):
                return None
        else:
            previous = next((item for item in reversed(getattr(original,'lineage',()))
                            if isinstance(item,FetchEvidence)),None)
            if previous is None or not qualified(previous):
                return None
        if (not isinstance(previous, BoundFetchEvidence)
                or previous.route_kind != route.kind or previous.route_id != route.route_id
                or previous.route_policy_identity != route.policy_identity
                or previous.scope_identity != scope
                or previous.logical_target_identity != route.logical_target_sha256
                or previous.actual_target_identity != route.target_sha256
                or previous.effective_headers_identity != route.effective_headers_identity
                or previous.resource_identity != resource_identity(request)
                or previous.material_identity != retained.reference.identity
                or previous.representation_identity != retained.representation_identity
                or dict(retained.validators) != {key:value for key,value in previous.headers.items() if key in {'etag','last-modified'}}
                or retained.vary != _vary(previous.headers)
                or retained.request_identity and retained.request_identity != previous.request_identity):
            return None
    except (OSError, ValueError, TypeError):
        return None
    return replace(retained, evidence=previous) if _retained_material_available(retained, context) else None


def _account(context, response, size, before):
    budget = getattr(context,'budget',None)
    if budget is None:
        return
    for resource, amount in (('wire_bytes',getattr(response,'wire_size',None) or size),('decoded_bytes',size)):
        spent = budget.used(resource) - before.get(resource,0)
        if amount > spent:
            budget.charge(resource,amount-spent)


_TRANSPORT_FAILURES = {
    'destination_forbidden':'http.destination_forbidden',
    'origin_suspended':'http.origin_suspended',
    'connection_error':'http.connection_failed', 'timeout':'http.timeout',
    'redirect_forbidden':'http.redirect_forbidden', 'response_too_large':'http.response_limit',
    'truncated':'http.truncated', 'invalid_http':'http.invalid_response',
    'cancelled':'http.cancelled', 'capability_missing':'http.capability_missing',
    'staging_failed':'http.staging_failed',
}


def _request_context(request):
    if request is None:
        return {}
    return reference_context(request_ref=request_identity(request), source_ref=request.source_id,
        issue_ref=request.metadata.get('issue_id'))


def rebind_acquisition_failure(error, request):
    """Keep the shared transfer diagnosis and bind its logical request labels."""
    if (not isinstance(request, RequestSpec) or not isinstance(error, ExecutionFailure)
            or not error.code.startswith('http.') or 'request_ref' not in error.context):
        return error
    context = {key: value for key, value in error.context.items() if key not in {'source_ref', 'issue_ref'}}
    context.update(reference_context(source_ref=request.source_id, issue_ref=request.metadata.get('issue_id')))
    return ExecutionFailure(error.ref, context=context, outcome=error.outcome, cause_refs=error.cause_refs)


def _transport_failure(response, request=None):
    if isinstance(response,HttpFailure):
        code = _TRANSPORT_FAILURES.get(response.reason,'http.invalid_response')
        raise ExecutionFailure(code,context={**_request_context(request), 'reason':response.reason,'stage':response.stage},
            outcome='cancelled' if response.reason == 'cancelled' else 'failed')


def _status_failure(response, request=None):
    status = response.status_code
    if not 200 <= status < 300:
        code = {401:'http.unauthorized',403:'http.forbidden',404:'http.not_found',
                429:'http.rate_limited'}.get(status,'http.server_error' if status>=500 else 'http.response_failed')
        context = {**_request_context(request), 'status_code':status,'stage':'response'}
        retry_after = _headers(response.headers).get('retry-after')
        if retry_after and retry_after.isascii() and retry_after.isdigit() and len(retry_after)<=5:
            context['retry_after'] = min(int(retry_after),86400)
        raise ExecutionFailure(code,context=context)


def _buffered_response(response, request):
    _transport_failure(response, request)
    if isinstance(response,HttpResponse): return response
    # Lightweight functional providers explicitly return bytes or a Material.
    # Their evidence is provider-reported and contains no inferred HTTP status.
    if isinstance(response,(bytes,Material)):
        body = response if isinstance(response,bytes) else response.data
        headers = {} if isinstance(response,bytes) else {'content-type':response.media_type}
        return HttpResponse(200,body,headers,datetime.now(timezone.utc),
            'https://' + urlsplit(request.url).hostname)
    raise ExecutionFailure('http.invalid_response',context={**_request_context(request), 'response_kind':type(response).__name__})


def request_material_defaults(request):
    return {'url': request.url, 'filename': PurePosixPath(urlsplit(request.url).path).name}


def _request_metadata(request):
    return {**request_material_defaults(request), **request.metadata}


def acquisition_placement(settings, parameters):
    return parameter(parameters, settings, 'placement', 'buffered')


def _attempt(request, placement, context, *, attempts, binding):
    from stratbox.core.execution.context import command_progress
    progress = command_progress(context)
    provider = context.provider('http')
    context.checkpoint()
    budget = getattr(context,'budget',None)
    before = dict(budget.usage()) if budget else {}
    if budget and not getattr(provider,'accounts_http_budget',False):
        budget.charge('requests',1)
    metadata = _request_metadata(request)
    if placement == 'staged':
        with context.stage(source_id=request.source_id,metadata=metadata) as stage:
            class Sink:
                received = 0
                attempt = None

                def write(self,data):
                    if stage.tell() + len(data) > request.max_bytes:
                        raise ExecutionFailure('http.response_limit', context={**_request_context(request),
                            'received_bytes':stage.tell() + len(data), 'limit_bytes':request.max_bytes})
                    written = stage.write(data)
                    if written:
                        if self.attempt is None:
                            self.attempt = next(attempts)
                        self.received += written
                        progress.report(phase='download', unit='decoded_bytes',
                            completed=self.received, attempt=self.attempt)
                    return written
                def seek(self,*args): return stage.seek(*args)
                def tell(self): return stage.tell()
                def truncate(self,*args):
                    size = stage.truncate(*args)
                    if size == 0:
                        self.received = 0
                        self.attempt = None
                    return size
                def flush(self): return stage.flush()
            def cancelled():
                context.checkpoint()
                return False
            response = provider.fetch_streamed(request, Sink(), cancelled=cancelled)
            _transport_failure(response, request)
            if not isinstance(response,HttpStreamResponse):
                raise ExecutionFailure('http.invalid_response',context={**_request_context(request), 'response_kind':type(response).__name__})
            observed, identity = response.response, response.identity
            if observed.status_code == 304:
                if identity.size or stage.tell() or observed.wire_size:
                    provider.observe_validation('rejected_304')
                    raise ExecutionFailure('http.304_body_forbidden', context={**_request_context(request),
                        'status_code':304, 'received_bytes':max(identity.size, stage.tell(), observed.wire_size or 0)})
                _account(context,observed,0,before)
                return None,observed
            _status_failure(observed, request)
            if identity.size > request.max_bytes:
                raise ExecutionFailure('http.response_limit',context={**_request_context(request), 'received_bytes':identity.size,'limit_bytes':request.max_bytes})
            evidence = _evidence(request,observed,identity,binding)
            media_type = _headers(observed.headers).get('content-type', 'application/octet-stream').split(';')[0]
            material = stage.seal(lineage=(evidence,), media_type=media_type)
            if material.identity != identity:
                raise ExecutionFailure('http.stream_identity_mismatch', context=_request_context(request))
            _account(context,observed,identity.size,before)
            return material,observed
    response = provider.fetch_buffered(request)
    response = _buffered_response(response,request)
    status,body = response.status_code,response.body
    if status == 304:
        if body or response.wire_size:
            provider.observe_validation('rejected_304')
            raise ExecutionFailure('http.304_body_forbidden', context={**_request_context(request),
                'status_code':304, 'received_bytes':max(len(body), response.wire_size or 0)})
        _account(context,response,0,before)
        return None,response
    _status_failure(response, request)
    if len(body) > request.max_bytes:
        raise ExecutionFailure('http.response_limit',context={**_request_context(request), 'received_bytes':len(body),'limit_bytes':request.max_bytes})
    media = _headers(getattr(response,'headers',{})).get('content-type',getattr(response,'media_type','application/octet-stream')).split(';')[0]
    material = Material(body,media,request.source_id,metadata=metadata)
    evidence = _evidence(request,response,material.identity,binding)
    material = replace(material,lineage=(evidence,))
    _account(context,response,len(body),before)
    return material,response


def material_fetch(inputs, settings, parameters, context, *, placement=None):
    request = inputs['request']
    if request.method not in {'GET','POST'} or request.method == 'POST' and not request.read_only:
        raise ExecutionFailure('http.read_only_request_required')
    placement = placement or acquisition_placement(settings, parameters)
    if placement not in {'buffered','staged'}:
        raise ExecutionFailure('material.placement_invalid')
    provider = context.provider('http')
    binding = provider.describe_route(conditional_request(request, None))
    retained = _retained_basis(request, inputs.get('retained'), context, binding)
    effective = conditional_request(request,retained)
    attempts = count(1)
    material,response = _attempt(effective,placement,context,attempts=attempts,binding=binding)
    if getattr(response,'status_code',200) == 304:
        headers = _headers(getattr(response,'headers',{}))
        valid = (retained is not None and any(key.lower() in CONDITIONS for key in effective.headers)
                 and ('vary' not in headers or _vary(headers) == retained.vary))
        valid = valid and all(name not in headers or headers[name] == value for name,value in retained.validators.items())
        if valid:
            # The original was verified immediately before the request. Repeat
            # verification closes a deletion/corruption window during network IO.
            valid = _retained_material_available(retained, context)
        if valid:
            evidence = _evidence(effective,response,retained.reference.identity,binding,retained=retained)
            provider.observe_validation('accepted_304')
            # Projection references can omit logical request metadata. Bind
            # this occurrence as the corresponding body response would,
            # without changing its physical seal or analytical assessment.
            # The retained body's measured properties are not caller metadata.
            reference = retained.reference
            logical = replace(reference, metadata={**_request_metadata(effective),
                'source_id':effective.source_id, 'media_type':reference.media_type,
                'charset':reference.charset})
            return {'material':logical,'evidence':evidence,'request':effective}
        # At most one unconditional retry, including an unsolicited 304.
        provider.observe_validation('rejected_304')
        effective = conditional_request(request,None)
        provider.observe_validation('unconditional_retry')
        material,response = _attempt(effective,placement,context,attempts=attempts,binding=binding)
        if getattr(response,'status_code',200) == 304:
            provider.observe_validation('rejected_304')
            raise ExecutionFailure('http.retained_body_required', context=_request_context(effective))
    evidence = material.lineage[-1]
    if retained and evidence.status_code == 200:
        provider.observe_validation('unchanged_200' if material.identity == retained.reference.identity else 'changed_200')
    return {'material':material,'evidence':evidence,'request':effective}

