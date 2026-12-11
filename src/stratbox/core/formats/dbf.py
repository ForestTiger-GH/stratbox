"""
dbf — чтение/запись DBF поверх FileStore.

DBF — старый, но живой формат (часто встречается в отчетности/выгрузках).
Важно: для работы нужны дополнительные библиотеки.

Чтение (рекомендуется):
  - pip install dbfread

Запись (best effort, опционально):
  - pip install dbf

Политика:
- Если нужной библиотеки нет, функция поднимает ImportError с понятным текстом.
- Для чтения используется загрузка в память (BytesIO), чтобы работать поверх Samba.
"""

from __future__ import annotations

from stratbox.core.materials.access import open_material
from stratbox.core.materials.attribution import evidence_original
from stratbox.shared.data.configuration import parameter
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.dbf import DbfEvidence
from stratbox.shared.errors import StratboxValueError

from typing import Any, TYPE_CHECKING

from stratbox.core.storage.filestore import FileStore
from stratbox.core.runtime.providers import default_filestore
from stratbox.core.storage.bytes import read_bounded_bytes, write_bytes
from stratbox.core.limits import BudgetMeter
from stratbox.core.formats.dbf_bytes import open_dbf_bytes
from stratbox.core.runtime.dependencies import require_extra

if TYPE_CHECKING:
    import pandas as pd


def read_df(path: str, encoding: str = "cp866", store: FileStore | None = None, *,
            limit: int = 128 * 1024 * 1024, budget: BudgetMeter | None = None, **kwargs: Any) -> pd.DataFrame:
    """
    Читает DBF и возвращает pandas.DataFrame.

    Параметры:
    - encoding: часто для русских DBF подходит cp866 или cp1251 (зависит от источника)
    - kwargs: пробрасывается в dbfread.DBF(...)
    """
    pd = require_extra("pandas", "dataframe")
    data = read_bounded_bytes(path, store=default_filestore(store),
                              limit=limit, budget=budget)
    with open_dbf_bytes(data, encoding=encoding, budget=budget, **kwargs) as table:
        rows = []
        for row in table:
            if budget is not None:
                budget.charge("cells", len(row))
            rows.append(row)
        return pd.DataFrame.from_records(rows)


def write_df(path: str, df: pd.DataFrame, store: FileStore | None = None) -> None:
    """
    Best-effort запись DataFrame в DBF.

    Важно:
    - DBF накладывает ограничения на типы и длины строк.
    - Эта функция рассчитана на простые выгрузки (без идеального контроля схемы).
    - Для точного контроля лучше писать специализированный экспорт под конкретный формат.

    Требует: pip install dbf
    """
    dbf = require_extra("dbf", "dbf-write")
    pd = require_extra("pandas", "dataframe")

    def _field_spec(col: str, series: pd.Series) -> str:
        # Упрощенные правила:
        # - int -> N(18,0)
        # - float -> N(18,6)
        # - bool -> L
        # - datetime -> D
        # - str/other -> C(254) (макс. безопасная длина без тонкой настройки)
        s = series
        if pd.api.types.is_bool_dtype(s):
            return f"{col} L"
        if pd.api.types.is_datetime64_any_dtype(s):
            return f"{col} D"
        if pd.api.types.is_integer_dtype(s):
            return f"{col} N(18,0)"
        if pd.api.types.is_float_dtype(s):
            return f"{col} N(18,6)"
        return f"{col} C(254)"

    # DBF не любит пробелы/символы в именах полей -> приводим к безопасным
    safe_cols = []
    col_map = {}
    for c in df.columns.astype(str):
        safe = "".join(ch if ch.isalnum() or ch == "_" else "_" for ch in c).upper()
        safe = safe[:10] if len(safe) > 10 else safe  # типичный лимит DBF на имя
        if not safe:
            safe = "FIELD"
        # избегаем дублей
        base = safe
        k = 1
        while safe in safe_cols:
            tail = str(k)
            safe = (base[: max(0, 10 - len(tail))] + tail)
            k += 1
        safe_cols.append(safe)
        col_map[safe] = c

    df2 = df.copy()
    df2.columns = safe_cols

    spec = "; ".join(_field_spec(c, df2[c]) for c in df2.columns)

    # Пишем во временный байтовый буфер через временный файл в памяти не получится.
    # dbf.Table требует файловую систему, поэтому используем NamedTemporaryFile.
    import tempfile
    from pathlib import Path

    with tempfile.TemporaryDirectory() as td:
        tmp_path = Path(td) / "tmp.dbf"
        table = dbf.Table(str(tmp_path), spec)
        table.open(mode=dbf.READ_WRITE)

        try:
            for _, row in df2.iterrows():
                rec = []
                for c in df2.columns:
                    v = row[c]
                    if pd.isna(v):
                        rec.append(None)
                    else:
                        rec.append(v)
                table.append(tuple(rec))
        finally:
            table.close()

        data = tmp_path.read_bytes()
        write_bytes(path, data, store=store)


def dbf_decode(inputs, settings, parameters, context):
    from stratbox.core.formats.dbf_lossless import decode_dbf_stream
    from stratbox.shared.data.dbf import DBFPreservationPolicy
    from stratbox.core.formats.tabular_export import dbf_encoding
    original = inputs["material"]
    material = evidence_original(original)
    policy = inputs.get("policy", parameter(parameters, settings, "policy", None))
    if policy is None:
        policy = DBFPreservationPolicy(encoding=parameter(parameters, settings, "encoding", "cp866"),
            encoding_basis=parameter(parameters, settings, "encoding_basis", "caller"))
    if not isinstance(policy, DBFPreservationPolicy):
        raise StratboxValueError("dbf.preservation_policy_invalid")
    encoding, basis, _ = dbf_encoding(policy, original)
    with open_material(original, context) as stream:
        value = decode_dbf_stream(stream, material.identity, encoding=encoding, encoding_basis=basis,
            max_records=parameter(parameters, settings, "max_records", 5_000_000),
            max_cells=parameter(parameters, settings, "max_cells", 50_000_000),
            budget=getattr(context, "budget", None), checkpoint=context.checkpoint)
    header = value.header
    return {"physical": DbfEvidence(material, value.fields, value.records,
        decoded_identity=fingerprint((material.identity, value.fields, value.records, value.encoding, header)),
        encoding=value.encoding, header=header)}
