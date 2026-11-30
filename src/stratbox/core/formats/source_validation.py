"""Report bounded source validation facts without copying source values into events."""

from stratbox.shared.errors import StratboxError
from stratbox.shared.errors.context import reference_context

from stratbox.shared.evidence import SourcePayload, UsedInputReceipt

from stratbox.shared.errors.failures import OperationFailure


def use_payload(
    payload: SourcePayload, invocation, *, role: str, limit: int
) -> None:
    if not isinstance(payload, SourcePayload):
        raise OperationFailure("input.payload_required")
    if not 0 < payload.identity.size <= limit:
        raise OperationFailure("source.size_limit", context={"current":payload.identity.size, "limit":limit,
            **reference_context(source_ref=getattr(payload, "source_id", None))})
    if hasattr(invocation, "budget"):
        invocation.budget.charge("input_bytes", payload.identity.size)
    invocation.use(UsedInputReceipt.for_payload(payload, role))


def decode_html(payload: SourcePayload) -> str:
    try:
        text = payload.data.decode(payload.charset or "utf-8", errors="strict")
    except (UnicodeError, LookupError, TypeError):
        raise OperationFailure("source.charset_invalid") from None
    if "\x00" in text or "\ufffd" in text:
        raise OperationFailure("source.charset_invalid")
    return text


def source_failure(error: Exception) -> OperationFailure:
    if isinstance(error,StratboxError):
        if error.code in {'archive.rar_provider_missing','archive.rar_extractor_unavailable'}:
            failure = OperationFailure('provider.capability_missing')
        else:
            failure = OperationFailure(error.ref,context=error.context)
    else:
        failure = OperationFailure('source.content_invalid')
    failure.__cause__ = error
    return failure
