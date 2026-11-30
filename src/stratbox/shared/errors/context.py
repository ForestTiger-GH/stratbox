"""Bounded public references for authored diagnostics, without object traversal."""
from __future__ import annotations

from hashlib import sha256

from stratbox.shared.errors.contracts import ContextField

_REFERENCE = ContextField('reference')


def safe_reference(value):
    """Preserve a valid logical identifier or disclose only its exact text hash.

    Arbitrary objects are excluded rather than stringified. Hashing avoids
    placing locators, credentials, source captions or local paths in facts.
    None indicates that no textual identity was available at this boundary.
    """
    if not isinstance(value, str) or not value:
        return None
    try:
        return _REFERENCE.validate(value)
    except ValueError:
        return 'sha256:' + sha256(value.encode('utf-8', errors='surrogatepass')).hexdigest()


def reference_context(**values):
    """Project known optional identities; unavailable values remain absent."""
    return {key: reference for key, value in values.items()
            if (reference := safe_reference(value)) is not None}
