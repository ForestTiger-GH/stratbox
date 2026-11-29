"""Low-level semantic tokens and the portable value epoch.

Model identity depends on an authored token, never on registry imports. Unknown
runtime dataclasses may be hashed inside one build but cannot be replayed.
"""
import re
from stratbox.shared.errors.exceptions import StratboxValueError

VALUE_SCHEMA = "stratbox.value/2"
IDENTITY_ALGORITHM = "stratbox.value.sha256/2"
_TYPE_ID = re.compile(r"[a-z][a-z0-9_.-]{0,191}\Z", re.ASCII)


class CodecError(StratboxValueError):
    """A bounded, machine-readable failure of the portable value contract."""

    def __init__(self, code, *, type_id=None, schema=None, failure_kind=None):
        context = {key: value for key, value in (("type_id", type_id), ("schema", schema),
                                               ("failure_kind", failure_kind))
                   if isinstance(value, (str, int)) and len(str(value)) <= 192}
        super().__init__(code, context=context)


def semantic_type_id(cls):
    token = vars(cls).get("__semantic_type_id__")
    if token is None:
        return "runtime:" + cls.__module__ + ":" + cls.__qualname__
    if not isinstance(token, str) or not _TYPE_ID.fullmatch(token):
        raise CodecError("codec.invalid_semantic_type")
    return token


def semantic_schema(cls):
    schema = vars(cls).get("__semantic_schema__", 1)
    if type(schema) is not int or schema < 1:
        raise CodecError("codec.invalid_type_schema")
    return schema
