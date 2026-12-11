"""
csv — чтение/запись CSV в DataFrame поверх FileStore.
"""

from __future__ import annotations

import csv
from io import StringIO, TextIOWrapper
from typing import TYPE_CHECKING

from stratbox.core.materials.access import open_material
from stratbox.core.materials.attribution import evidence_original
from stratbox.core.storage.bytes import read_bytes, write_bytes
from stratbox.core.storage.filestore.ports import FileStore
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.configuration import parameter
from stratbox.shared.data.physical import TableEvidenceSet
from stratbox.shared.errors.failures import ExecutionFailure

if TYPE_CHECKING:
    import pandas as pd


def read_df(path: str, store: FileStore | None = None, encoding: str = "utf-8", **kwargs) -> pd.DataFrame:
    import pandas as pd

    data = read_bytes(path, store=store)
    text = data.decode(encoding, errors="replace")
    return pd.read_csv(StringIO(text), **kwargs)


def write_df(path: str, df: pd.DataFrame, store: FileStore | None = None, encoding: str = "utf-8", **kwargs) -> None:
    sio = StringIO()
    df.to_csv(sio, index=False, **kwargs)
    write_bytes(path, sio.getvalue().encode(encoding), store=store)


def csv_decode(inputs, settings, parameters, context):
    original = inputs["material"]
    material = evidence_original(original)
    rows, limit = [], parameter(parameters, settings, "max_rows", 1000000)
    try:
        with open_material(original, context) as stream, TextIOWrapper(stream,
                encoding=parameter(parameters, settings, "encoding", material.charset or "utf-8-sig"),
                errors="strict", newline="") as text:
            reader = csv.reader(text, delimiter=parameter(parameters, settings, "delimiter", ","), strict=True)
            for row in reader:
                context.checkpoint()
                if len(rows) == limit:
                    raise ExecutionFailure("csv.row_limit", context={'format':'csv',
                        'material_ref':material.identity.sha256, 'current':len(rows),
                        'required':len(rows) + 1, 'limit':limit})
                if getattr(context, "budget", None):
                    context.budget.charge("cells", len(row))
                rows.append(tuple(row))
    except (UnicodeDecodeError, LookupError) as error:
        raise ExecutionFailure("csv.encoding_invalid") from None
    except csv.Error as error:
        raise ExecutionFailure("csv.invalid_document") from None
    return {"physical": TableEvidenceSet((tuple(rows),), material, assessment=Assessment("complete", qualifications=frozenset({"decoded_physical"})))}
