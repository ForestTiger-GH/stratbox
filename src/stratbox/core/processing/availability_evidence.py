"""Translate bounded physical verification into explicit availability evidence."""
from collections.abc import Mapping
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.processing import ReferenceAvailability, retained_reference_identity
from stratbox.shared.data.state_evidence import AcceptedUseRef


def qualified_availability(provider, reference, *, evaluation_time, max_bytes):
    """Return verified evidence; caller status labels never enter this path."""
    identity = fingerprint(reference) if isinstance(reference, AcceptedUseRef) else retained_reference_identity(reference)
    if max_bytes <= 0 or not callable(getattr(provider, 'available', None)):
        return ReferenceAvailability(identity, evaluation_time, 'unknown'), 0
    result = provider.available(reference, max_bytes=max_bytes)
    if (not isinstance(result, Mapping) or not {'status', 'bytes_used'} <= set(result)
            or set(result) - {'status', 'bytes_used', 'observed_identity'}
            or result['status'] not in {'available', 'missing', 'changed', 'denied', 'unavailable', 'unknown'}
            or type(result['bytes_used']) is not int or not 0 <= result['bytes_used'] <= max_bytes):
        return ReferenceAvailability(identity, evaluation_time, 'unknown'), max_bytes
    status = ('missing' if result['status'] == 'changed' else 'unknown'
        if result['status'] in {'denied', 'unavailable'} else result['status'])
    return ReferenceAvailability(identity, evaluation_time, status), result['bytes_used']
