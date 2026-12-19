"""Canonical request values for managed and standalone analytical runs."""
from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping
from datetime import date
from hashlib import sha256
from math import isfinite
from pathlib import Path

from stratbox.shared.data.space.refs import FileRef

_LOCAL_INPUTS = ('input_dir', 'source', 'originals_dir', 'index', 'data_root')


def request_digest(value):
    canonical = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)
    return hashlib.sha256(canonical.encode()).hexdigest()


def logical(value):
    if isinstance(value, FileRef):
        return {'source': value.key, 'sha256': value.sha256}
    if isinstance(value, Mapping):
        return {str(k): logical(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [logical(item) for item in value]
    if isinstance(value, (set, frozenset)):
        return sorted(map(logical, value), key=request_digest)
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, Path):
        raise ValueError('Use a data-space input selector instead of a physical path.')
    if isinstance(value, bytes):
        return {'sha256': sha256(value).hexdigest(), 'size': len(value)}
    if hasattr(value, 'identity') and hasattr(value.identity, 'sha256'):
        from stratbox.shared.data.codecs.identity import fingerprint
        return {'sha256': value.identity.sha256, 'size': value.identity.size,
                'semantic_identity': fingerprint(value)}
    if value is not None and not isinstance(value, (str, int, float, bool)):
        from stratbox.shared.data.codecs.identity import fingerprint
        return {'identity': fingerprint(value)}
    return value


def _json_value(value):
    """Project route metadata while keeping material bodies out of the report."""
    if isinstance(value, Mapping):
        return {str(key): _json_value(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [_json_value(item) for item in value]
    if value is None or type(value) in (str, int, bool):
        return value
    if type(value) is float:
        return value if isfinite(value) else None
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, date):
        return value.isoformat()
    identity = getattr(value, 'identity', None)
    result = {'type': type(value).__name__}
    if isinstance(identity, str):
        result['identity'] = identity
    elif hasattr(identity, 'sha256'):
        result.update(sha256=identity.sha256, size=identity.size)
    return result


def _logical_request(key, value, *, local_tree=False):
    local_tree = local_tree or key in {'original_inputs', 'space_form_files'}
    if isinstance(value, Mapping):
        return {str(name): _logical_request(name, item, local_tree=local_tree) for name, item in value.items()
                if name not in {'parallelism'}}
    if isinstance(value, (tuple, list, set, frozenset)):
        values = [_logical_request(key, item, local_tree=local_tree) for item in value]
        return sorted(values, key=request_digest) if isinstance(value, (set, frozenset)) else values
    if isinstance(value, Path) or ((local_tree or key in _LOCAL_INPUTS) and isinstance(value, str)):
        return {'local': Path(value).name if key in {'source', 'index'} else True}
    return _json_value(value)
