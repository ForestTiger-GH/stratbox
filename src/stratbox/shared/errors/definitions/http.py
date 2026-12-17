"""Canonical http failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

_REQUEST = {'request_ref': ContextField('reference'), 'source_ref': ContextField('reference'),
    'issue_ref': ContextField('reference')}
_STAGE = ContextField('enum', allowed_values=('admission','connection','headers','body','response'))
_REASON = ContextField('enum', allowed_values=('destination_forbidden','connection_error','timeout',
    'redirect_forbidden','response_too_large','truncated','invalid_http','cancelled','capability_missing','staging_failed'))
_TRANSPORT = {**_REQUEST, 'stage': _STAGE, 'reason': _REASON,
    'received_bytes': ContextField('int', minimum=0), 'limit_bytes': ContextField('int', minimum=0)}
_REPLY = {**_REQUEST, 'stage': ContextField('enum', allowed_values=('response',)),
    'retry_after': ContextField('int', minimum=0, maximum=86400)}

DEFINITIONS = (
    ErrorDefinition('http.304_body_forbidden', ErrorCategory.NETWORK, '304 body forbidden', 'A not-modified reply contained representation bytes; it cannot validate retained content.', 'stratbox.core.materials.acquisition', context_schema={**_REQUEST, 'status_code': ContextField('int', required=True, minimum=304, maximum=304), 'received_bytes': ContextField('int', required=True, minimum=1)}),
    ErrorDefinition('http.cancelled', ErrorCategory.NETWORK, 'Cancelled', 'Acquisition was cancelled before a complete representation was accepted. Partial bytes are not a successful source value.', 'stratbox.core.materials.acquisition', context_schema=_TRANSPORT),
    ErrorDefinition('http.capability_missing', ErrorCategory.NETWORK, 'Capability missing', 'The selected transport cannot provide the required connection or response capability.', 'stratbox.core.materials.acquisition', context_schema=_TRANSPORT),
    ErrorDefinition('http.connection_failed', ErrorCategory.NETWORK, 'Connection failed', 'The transport failed to establish or maintain the connection for this acquisition attempt.', 'stratbox.core.materials.acquisition', default_retry=RetryAdvice.CONDITIONAL, context_schema=_TRANSPORT),
    ErrorDefinition('http.destination_forbidden', ErrorCategory.ACCESS, 'Destination forbidden', 'The transport rejected the resolved destination under its declared network policy before accepting source bytes.', 'stratbox.core.materials.acquisition', context_schema=_TRANSPORT),
    ErrorDefinition('http.forbidden', ErrorCategory.ACCESS, 'Forbidden', 'The server returned HTTP 403 for the requested representation. Verify access policy before retrying.', 'stratbox.core.materials.acquisition', default_retry=RetryAdvice.AFTER_ACCESS_CHECK, context_schema={**_REPLY, 'status_code': ContextField('int', required=True, minimum=403, maximum=403)}),
    ErrorDefinition('http.invalid_response', ErrorCategory.NETWORK, 'Invalid response', 'The provider response violates the declared HTTP response protocol or contains invalid transport metadata.', 'stratbox.core.materials.acquisition', default_retry=RetryAdvice.INSPECT_DEFECT, context_schema={**_TRANSPORT, 'response_kind': ContextField('reference')}),
    ErrorDefinition('http.not_found', ErrorCategory.NETWORK, 'Not found', 'The server returned HTTP 404. This does not establish that the statistical publication is empty or legitimately absent.', 'stratbox.core.materials.acquisition', default_retry=RetryAdvice.DOMAIN_INTERPRETATION_REQUIRED, context_schema={**_REPLY, 'status_code': ContextField('int', required=True, minimum=404, maximum=404)}),
    ErrorDefinition('http.origin_suspended', ErrorCategory.ACCESS, 'Requests to this origin suspended',
        'The client skipped this request after repeated HTTP 403 responses from the same origin in this run. '
        'Verify source access before starting a new run.',
        'stratbox.core.materials.acquisition', default_retry=RetryAdvice.AFTER_ACCESS_CHECK,
        context_schema={**_REQUEST,
            'stage': ContextField('enum', required=True, allowed_values=('admission',)),
            'reason': ContextField('enum', required=True, allowed_values=('origin_suspended',))}),
    ErrorDefinition('http.provider_protocol', ErrorCategory.NETWORK, 'Provider protocol', 'The selected provider exposes no supported fetch, exchange, request or send operation.', 'stratbox.core.materials.acquisition', context_schema={}),
    ErrorDefinition('http.rate_limited', ErrorCategory.NETWORK, 'Rate limited', 'The server returned HTTP 429. Retry after the admitted delay and applicable request budget permit another attempt.', 'stratbox.core.materials.acquisition', default_retry=RetryAdvice.AFTER_DELAY, context_schema={**_REPLY, 'status_code': ContextField('int', required=True, minimum=429, maximum=429)}),
    ErrorDefinition('http.read_only_request_required', ErrorCategory.NETWORK, 'Read only request required', 'Acquisition accepts GET or an explicitly read-only POST. Other requests require a separately declared effect contract.', 'stratbox.core.materials.acquisition', context_schema={}),
    ErrorDefinition('http.redirect_forbidden', ErrorCategory.ACCESS, 'Redirect forbidden', 'A redirect violates the declared destination, protocol or redirect-count policy.', 'stratbox.core.materials.acquisition', context_schema=_TRANSPORT),
    ErrorDefinition('http.response_failed', ErrorCategory.NETWORK, 'Response failed', 'The server returned an unsuccessful response outside the dedicated authentication, access, missing-source and rate-limit cases.', 'stratbox.core.materials.acquisition', context_schema={**_REPLY, 'status_code': ContextField('int', required=True, minimum=100, maximum=499)}),
    ErrorDefinition('http.response_limit', ErrorCategory.NETWORK, 'Response limit', 'The observed or announced response exceeds the acquisition byte limit. Incomplete bytes cannot be accepted as a source representation.', 'stratbox.core.materials.acquisition', default_retry=RetryAdvice.AFTER_RESOURCE_REVIEW, context_schema=_TRANSPORT),
    ErrorDefinition('http.retained_basis_required', ErrorCategory.NETWORK, 'Retained basis required', 'Conditional HTTP reuse requires a verified retained representation and matching request and validator basis.', 'stratbox.shared.data.materials.acquisition', context_schema={}),
    ErrorDefinition('http.retained_body_required', ErrorCategory.NETWORK, 'Retained body required', 'A not-modified reply has no usable retained representation; the bounded unconditional retry also returned no body.', 'stratbox.core.materials.acquisition', context_schema=_REQUEST),
    ErrorDefinition('http.retained_reference_required', ErrorCategory.NETWORK, 'Retained reference required', 'A retained representation must identify confirmed immutable bytes rather than a temporary carrier or an unverified value.', 'stratbox.shared.data.materials.acquisition', context_schema={}),
    ErrorDefinition('http.server_error', ErrorCategory.NETWORK, 'Server error', 'The server returned an HTTP 5xx response. A later acquisition may succeed when budgets and effect state permit retry.', 'stratbox.core.materials.acquisition', context_schema={**_REPLY, 'status_code': ContextField('int', required=True, minimum=500, maximum=599)}, default_retry=RetryAdvice.CONDITIONAL),
    ErrorDefinition('http.staging_failed', ErrorCategory.NETWORK, 'Staging failed', 'The transport could not write the complete response into its admitted staging sink. Staged bytes remain unaccepted.', 'stratbox.core.materials.acquisition', context_schema=_TRANSPORT),
    ErrorDefinition('http.stream_identity_mismatch', ErrorCategory.NETWORK, 'Stream identity mismatch', 'The sealed staged bytes differ from the content identity reported by the transport for the same response.', 'stratbox.core.materials.acquisition', context_schema=_REQUEST),
    ErrorDefinition('http.streaming_provider_required', ErrorCategory.NETWORK, 'Streaming provider required', 'Staged acquisition requires a provider that implements the exchange-into-sink protocol.', 'stratbox.core.materials.acquisition', context_schema={}),
    ErrorDefinition('http.timeout', ErrorCategory.NETWORK, 'Timeout', 'The acquisition exceeded its effective connection, body or overall deadline before a complete representation was accepted.', 'stratbox.core.materials.acquisition', default_retry=RetryAdvice.CONDITIONAL, context_schema=_TRANSPORT),
    ErrorDefinition('http.truncated', ErrorCategory.NETWORK, 'Truncated', 'The received body ended before the complete declared representation was available.', 'stratbox.core.materials.acquisition', context_schema=_TRANSPORT),
    ErrorDefinition('http.unauthorized', ErrorCategory.ACCESS, 'Unauthorized', 'The server returned HTTP 401. Establish the authorized authentication context before retrying.', 'stratbox.core.materials.acquisition', default_retry=RetryAdvice.AFTER_AUTHENTICATION, context_schema={**_REPLY, 'status_code': ContextField('int', required=True, minimum=401, maximum=401)}),
    ErrorDefinition('http.validator_field_not_admitted', ErrorCategory.NETWORK, 'Validator field not admitted', 'Retained HTTP validators contain fields outside the admitted ETag and Last-Modified contract.', 'stratbox.shared.data.materials.acquisition', context_schema={}),
    ErrorDefinition('http.vary_not_reusable', ErrorCategory.NETWORK, 'Vary not reusable', 'The response Vary contract cannot identify a reusable representation under the admitted request headers.', 'stratbox.shared.data.materials.acquisition', context_schema={}),
)
