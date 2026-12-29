"""
Модуль загружает и проверяет семантические модели отчетных форм Банка России.

Каждая форма хранится в отдельном CSV-файле ``models/formXXX.csv``. Файлы
имеют единый schema и описывают смысл показателей, но не физические имена
полей DBF. Физическая структура источника остается в Python-модуле формы.
"""

from __future__ import annotations

from stratbox.shared.errors import StratboxValueError, StratboxRuntimeError
from stratbox.shared.errors.context import reference_context

from pathlib import Path
import re

import pandas as pd


MODEL_COLUMNS = (
    "form",
    "order",
    "id",
    "kind",
    "dataset",
    "source_code",
    "parent_code",
    "measure",
    "name",
    "expression",
    "section",
    "unit",
    "params",
)

ALLOWED_KINDS = {"direct", "formula", "passthrough"}
ALLOWED_UNITS = {"thousand_rub", "percent", "days", "text"}


def _default_models_dir() -> Path:
    """
    Функция возвращает каталог встроенных моделей cbr_forms.
    """
    return Path(__file__).resolve().parent / "models"


def _normalize_model(df: pd.DataFrame) -> pd.DataFrame:
    """
    Функция приводит все поля модели к строковому виду без крайних пробелов.
    """
    out = df.copy()
    for col in MODEL_COLUMNS:
        out[col] = out[col].astype(str).str.strip()
    return out


def _expected_form_from_path(path: Path) -> str:
    """
    Функция извлекает короткий код формы из имени ``formXXX.csv``.
    """
    match = re.fullmatch(r"form([0-9]+)", path.stem, flags=re.IGNORECASE)
    if not match:
        raise StratboxRuntimeError('cbr.form_model_filename_invalid', context=reference_context(filename_ref=path.name))
    return match.group(1)


def validate_model(df: pd.DataFrame, *, expected_form: str | None = None) -> None:
    """
    Функция проверяет единый контракт семантической модели формы.

    Проверяются schema, уникальность идентификаторов и порядка, допустимые
    ``kind``/``unit`` и обязательные поля для direct/formula/passthrough.
    """
    if list(df.columns) != list(MODEL_COLUMNS):
        raise StratboxRuntimeError('cbr.form_model_schema_mismatch', context={'expected_columns': MODEL_COLUMNS, 'observed_count': len(df.columns)})

    if len(df) == 0:
        raise StratboxRuntimeError('cbr.form_model_empty', context={})

    work = _normalize_model(df)

    forms = set(work["form"].tolist())
    if "" in forms or len(forms) != 1:
        raise StratboxRuntimeError('cbr.form_model_form_invalid', context={'reason': 'cardinality', 'observed_count': len(forms)})

    form = next(iter(forms))
    if expected_form is not None and form != str(expected_form).strip():
        raise StratboxRuntimeError('cbr.form_model_form_invalid', context={'reason': 'mismatch', **reference_context(expected_form=expected_form, observed_form=form)})

    if work["id"].eq("").any():
        raise StratboxRuntimeError('cbr.form_model_required_field_missing', context={'field': 'id', **reference_context(form=form)})
    if work["name"].eq("").any():
        raise StratboxRuntimeError('cbr.form_model_required_field_missing', context={'field': 'name', **reference_context(form=form)})
    if work["dataset"].eq("").any():
        raise StratboxRuntimeError('cbr.form_model_required_field_missing', context={'field': 'dataset', **reference_context(form=form)})
    if work["measure"].eq("").any():
        raise StratboxRuntimeError('cbr.form_model_required_field_missing', context={'field': 'measure', **reference_context(form=form)})

    orders = pd.to_numeric(work["order"], errors="coerce")
    if orders.isna().any() or (orders <= 0).any() or (orders % 1 != 0).any():
        raise StratboxRuntimeError('cbr.form_model_order_invalid', context=reference_context(form=form))

    if work["id"].duplicated().any():
        dup = work.loc[work["id"].duplicated(keep=False), "id"].tolist()
        raise StratboxRuntimeError('cbr.form_model_duplicate_identity', context={'field': 'id', 'duplicate_count': len(dup), **reference_context(form=form)})

    if orders.duplicated().any():
        dup = work.loc[orders.duplicated(keep=False), "order"].tolist()
        raise StratboxRuntimeError('cbr.form_model_duplicate_identity', context={'field': 'order', 'duplicate_count': len(dup), **reference_context(form=form)})

    unknown_kinds = sorted(set(work["kind"]) - ALLOWED_KINDS)
    if unknown_kinds:
        raise StratboxRuntimeError('cbr.form_model_kind_unknown', context={'unknown_count': len(unknown_kinds), **reference_context(form=form)})

    unknown_units = sorted(set(work["unit"]) - ALLOWED_UNITS)
    if unknown_units:
        raise StratboxRuntimeError('cbr.form_model_unit_unknown', context={'unknown_count': len(unknown_units), **reference_context(form=form)})

    direct = work[work["kind"] == "direct"]
    if direct["source_code"].eq("").any():
        raise StratboxRuntimeError('cbr.form_model_required_field_missing', context={'field': 'source_code', 'kind': 'direct', **reference_context(form=form)})
    if direct["expression"].ne("").any():
        raise StratboxRuntimeError('cbr.form_model_row_contract_invalid', context={'field': 'expression', 'kind': 'direct', 'rule': 'must_be_empty', **reference_context(form=form)})

    formula = work[work["kind"] == "formula"]
    if formula["expression"].eq("").any():
        raise StratboxRuntimeError('cbr.form_model_required_field_missing', context={'field': 'expression', 'kind': 'formula', **reference_context(form=form)})

    passthrough = work[work["kind"] == "passthrough"]
    if passthrough["source_code"].ne("*").any():
        raise StratboxRuntimeError('cbr.form_model_row_contract_invalid', context={'field': 'source_code', 'kind': 'passthrough', 'rule': 'wildcard_required', **reference_context(form=form)})
    if passthrough["expression"].ne("").any():
        raise StratboxRuntimeError('cbr.form_model_row_contract_invalid', context={'field': 'expression', 'kind': 'passthrough', 'rule': 'must_be_empty', **reference_context(form=form)})

    # Родительские коды проверяются внутри того же логического dataset.
    for dataset, sub in work.groupby("dataset", sort=False):
        available_codes = set(sub.loc[sub["source_code"].ne("*"), "source_code"].tolist())
        for parent_code in sub.loc[sub["parent_code"].ne(""), "parent_code"].tolist():
            if parent_code not in available_codes:
                raise StratboxRuntimeError('cbr.form_model_parent_missing', context=reference_context(form=form, dataset_ref=dataset, parent_ref=parent_code))


def load_models(models_dir: str | Path | None = None) -> pd.DataFrame:
    """
    Функция загружает все ``form*.csv`` и объединяет их в единый каталог.
    """
    root = Path(models_dir) if models_dir is not None else _default_models_dir()
    paths = sorted(root.glob("form*.csv"), key=lambda p: p.name.lower())
    if not paths:
        raise FileNotFoundError(f"No form model CSV files found: {root}")

    frames: list[pd.DataFrame] = []
    for path in paths:
        expected_form = _expected_form_from_path(path)
        frame = pd.read_csv(path, dtype=str, keep_default_na=False)
        validate_model(frame, expected_form=expected_form)
        frames.append(_normalize_model(frame))

    out = pd.concat(frames, ignore_index=True)
    if out.duplicated(subset=["form", "id"]).any():
        raise StratboxRuntimeError('cbr.form_model_duplicate_identity', context={'field': 'form_id', 'duplicate_count': int(out.duplicated(subset=['form', 'id'], keep=False).sum())})

    out["_order_num"] = pd.to_numeric(out["order"], errors="raise").astype(int)
    out = out.sort_values(["form", "_order_num"], kind="stable").drop(columns=["_order_num"])
    return out.reset_index(drop=True)


def get_model_for(models_df: pd.DataFrame, *, form: str) -> pd.DataFrame:
    """
    Функция возвращает только модель указанной формы в порядке ``order``.
    """
    code = str(form).strip()
    out = models_df[models_df["form"].astype(str).str.strip() == code].copy()
    if len(out) == 0:
        raise StratboxRuntimeError('cbr.form_model_rows_unavailable', context={'kind': 'any', **reference_context(form=code)})

    validate_model(out, expected_form=code)
    out["_order_num"] = pd.to_numeric(out["order"], errors="raise").astype(int)
    return out.sort_values("_order_num", kind="stable").drop(columns=["_order_num"]).reset_index(drop=True)


def get_model_rows(
    model_df: pd.DataFrame,
    *,
    kind: str | None = None,
    dataset: str | None = None,
) -> pd.DataFrame:
    """
    Функция фильтрует уже выбранную модель формы по ``kind`` и ``dataset``.
    """
    out = model_df.copy()
    if kind is not None:
        out = out[out["kind"].astype(str) == str(kind).strip()].copy()
    if dataset is not None:
        out = out[out["dataset"].astype(str) == str(dataset).strip()].copy()

    out["_order_num"] = pd.to_numeric(out["order"], errors="raise").astype(int)
    return out.sort_values("_order_num", kind="stable").drop(columns=["_order_num"]).reset_index(drop=True)


def parse_form_model(data: bytes, form: str) -> pd.DataFrame:
    from io import BytesIO

    frame = pd.read_csv(BytesIO(data), dtype=str, keep_default_na=False)
    validate_model(frame, expected_form=form)
    return get_model_for(_normalize_model(frame), form=form)
