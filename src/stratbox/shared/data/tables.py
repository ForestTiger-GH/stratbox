"""Content identities of tables and the computations that produced them."""

from __future__ import annotations

from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal
from hashlib import sha256
import json
import math
from typing import Callable, TYPE_CHECKING

from stratbox.shared.identity import ByteIdentity

if TYPE_CHECKING:
    from pandas import DataFrame


TABLE_ENCODING = "stratbox.tables"
TABLE_MEDIA_TYPE = "application/vnd.stratbox.tables"


def _scalar(value, pandas, numpy, allow_infinite, scalar_check=None):
    if scalar_check is not None:
        scalar_check(value)
    if value is None:
        return ["none"]
    if type(value) is str:
        return ["text", value]
    if type(value) is int:
        return ["int", str(value)]
    if value is pandas.NA:
        return ["na"]
    if value is pandas.NaT:
        return ["nat"]
    if isinstance(value, numpy.datetime64):
        return _scalar(pandas.Timestamp(value), pandas, numpy, allow_infinite, scalar_check)
    if isinstance(value, numpy.timedelta64):
        return _scalar(pandas.Timedelta(value), pandas, numpy, allow_infinite, scalar_check)
    if isinstance(value, numpy.generic):
        value = value.item()
    if isinstance(value, bool):
        return ["bool", value]
    if isinstance(value, int):
        return ["int", str(value)]
    if isinstance(value, float):
        if math.isnan(value):
            return ["nan"]
        if math.isfinite(value):
            return ["float", value.hex()]
        if allow_infinite:
            return ["unbounded", "+" if value > 0 else "-"]
    if isinstance(value, Decimal) and value.is_finite():
        return ["decimal", str(value)]
    if isinstance(value, datetime):
        if value.utcoffset() is not None:
            return ["instant", value.astimezone(timezone.utc).isoformat()]
        return ["local_datetime", value.isoformat()]
    if isinstance(value, date):
        return ["date", value.isoformat()]
    if isinstance(value, time):
        return ["time", value.isoformat()]
    if isinstance(value, pandas.Timedelta):
        return ["timedelta", value.isoformat()]
    if isinstance(value, timedelta):
        return ["timedelta", pandas.Timedelta(value).isoformat()]
    if isinstance(value, str):
        return ["text", value]
    if isinstance(value, tuple):
        return ["tuple", [_scalar(item, pandas, numpy, allow_infinite, scalar_check) for item in value]]
    raise TypeError("Unsupported table value")


def table_identity(
    tables: tuple[tuple[str, DataFrame], ...],
    *,
    checkpoint: Callable[[], None] | None = None,
    allow_infinite: bool = False,
    scalar_check: Callable[[object], None] | None = None,
) -> ByteIdentity:
    """Hash the ordered schema and rows without building a second table encoding."""
    import numpy
    import pandas

    digest = sha256()
    size = 0
    encoder = json.JSONEncoder(ensure_ascii=False, allow_nan=False, separators=(",", ":"))

    def scalar(value):
        return _scalar(value, pandas, numpy, allow_infinite, scalar_check)

    def feed(value):
        nonlocal size
        def token(text):
            nonlocal size
            encoded = text.encode("utf-8")
            digest.update(encoded)
            size += len(encoded)

        def emit(item):
            if type(item) is str and len(item) <= 4096:
                if item and checkpoint is not None:
                    checkpoint()
                token(json.encoder.encode_basestring(item))
            elif isinstance(item, str):
                token('"')
                for start in range(0, len(item), 4096):
                    if checkpoint is not None:
                        checkpoint()
                    token(encoder.encode(item[start:start + 4096])[1:-1])
                token('"')
            elif isinstance(item, (tuple, list)):
                token("[")
                for index, member in enumerate(item):
                    if index:
                        token(",")
                    emit(member)
                token("]")
            else:
                token(encoder.encode(item))

        emit(value)
        digest.update(b"\n")
        size += 1

    def dtype(value):
        if isinstance(value, pandas.CategoricalDtype):
            return ["category", dtype(value.categories.dtype), value.ordered, [scalar(x) for x in value.categories]]
        return str(value)

    feed([TABLE_ENCODING, len(tables)])
    for role, frame in tables:
        if not isinstance(frame, pandas.DataFrame):
            raise TypeError("Expected a pandas DataFrame")
        if checkpoint is not None:
            checkpoint()
        feed([role, *frame.shape])
        feed([[scalar(x) for x in axis.names] for axis in (frame.index, frame.columns)])
        feed([[dtype(x) for x in axis.dtypes] if isinstance(axis, pandas.MultiIndex)
              else [dtype(axis.dtype)] for axis in (frame.index, frame.columns)])
        feed([scalar(x) for x in frame.columns])
        feed([dtype(x) for x in frame.dtypes])
        for number, (label, *values) in enumerate(frame.itertuples(index=True, name=None)):
            if checkpoint is not None and number % 1024 == 0:
                checkpoint()
            row = [scalar(label), *[scalar(value) for value in values]]
            # Encode ordinary, bounded rows in a single pass. Preserve the
            # incremental path for checkpoints, tuples and long/wide rows.
            if (checkpoint is None and len(row) <= 256 and all(
                    len(atom) == 1 or type(atom[1]) is bool
                    or type(atom[1]) is str and len(atom[1]) <= 256 for atom in row)):
                encoded = encoder.encode(row).encode("utf-8")
                digest.update(encoded)
                digest.update(b"\n")
                size += len(encoded) + 1
            else:
                feed(row)
    return ByteIdentity(digest.hexdigest(), size)
