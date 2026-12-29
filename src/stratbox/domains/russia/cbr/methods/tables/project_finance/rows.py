"""Source geography row recognition."""

from __future__ import annotations

from stratbox.shared.errors import StratboxValueError
from stratbox.shared.errors.context import reference_context, safe_reference

import math
import re

import pandas as pd

from stratbox.domains.russia.cbr.methods.tables.project_finance.contracts import EscrowParsedRow


_RF_TOTAL_NORMALIZED_VARIANTS = {
    "итого",
    "итого по рф",
    "итого по российской федерации",
}


def cell_to_text(value: object) -> str | None:
    """Normalize source cell whitespace without interpreting its meaning."""
    if value is None:
        return None
    if pd.isna(value):
        return None

    text = str(value).replace("\u00a0", " ").strip()
    text = re.sub(r"\s+", " ", text)
    if not text:
        return None
    normalized_lower = text.lower()
    if normalized_lower in {"nan", "none"}:
        return None
    return text


def normalize_entity_name(value: object) -> str | None:
    """Preserve the source geography label with a normalized national total."""
    text = cell_to_text(value)
    if text is None:
        return None
    if text.lower() == "итого":
        return "Итого по РФ"
    # The same compound names use a spaced em dash in the archived HTML
    # and a spaced hyphen in the workbooks. Preserve internal hyphens.
    return re.sub(r" [–—] ", " - ", text)


def normalize_row_text_for_match(value: object) -> str:
    """Normalize row labels only for structural recognition."""
    text = cell_to_text(value)
    if text is None:
        return ""
    text = text.replace("ё", "е").replace("Ё", "Е")
    text = re.sub(r"[^0-9A-Za-zА-Яа-я]+", " ", text)
    text = re.sub(r"\s+", " ", text).strip().lower()
    return text


def is_number_like(value: object) -> bool:
    """Recognize the source subject ordinal."""
    if value is None:
        return False
    if pd.isna(value):
        return False

    if isinstance(value, bool):
        return False

    if isinstance(value, int):
        return True

    if isinstance(value, float):
        if math.isnan(value):
            return False
        return float(value).is_integer()

    text = str(value).strip()
    if not text:
        return False
    return bool(re.fullmatch(r"\d+", text))


def parse_region_number(value: object) -> int:
    """Decode the published subject ordinal."""
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        return int(value)
    return int(str(value).strip())


def is_rf_total_row(first_value: object, second_value: object) -> bool:
    """Recognize the national total row."""
    if cell_to_text(second_value) is not None:
        return False
    first_text = normalize_row_text_for_match(first_value)
    return first_text in _RF_TOTAL_NORMALIZED_VARIANTS


def is_federal_district_row(first_value: object, second_value: object) -> bool:
    """Recognize a federal-district heading."""
    first_text = normalize_entity_name(first_value)
    second_text = normalize_entity_name(second_value)

    if not first_text or second_text:
        return False

    label = normalize_row_text_for_match(first_text)
    return label.endswith((" фо", " федеральный округ")) or label in {
        "цфо", "сзфо", "юфо", "скфо", "пфо", "уфо", "сфо", "дфо", "кфо",
    }


def is_region_row(first_value: object, second_value: object) -> bool:
    """Recognize a numbered geography row."""
    return is_number_like(first_value) and normalize_entity_name(second_value) is not None


def parse_escrow_rows(data_df: pd.DataFrame) -> list[EscrowParsedRow]:
    """Read the published district, subject and national hierarchy through the total row."""
    parsed_rows: list[EscrowParsedRow] = []
    current_federal_district: str | None = None
    has_started = False
    has_total = False

    for source_row_index in range(len(data_df)):
        first_value = data_df.iat[source_row_index, 0]
        second_value = data_df.iat[source_row_index, 1]

        first_text = normalize_entity_name(first_value)
        second_text = normalize_entity_name(second_value)

        if first_text is None and second_text is None:
            continue

        if is_rf_total_row(first_value, second_value):
            parsed_rows.append(
                EscrowParsedRow(
                    source_row_index=source_row_index,
                    display_order=len(parsed_rows) + 1,
                    row_kind="rf_total",
                    entity_name="Итого по РФ",
                    federal_district_name=None,
                    region_number=None,
                )
            )
            has_total = True
            break

        if is_federal_district_row(first_value, second_value):
            current_federal_district = first_text
            has_started = True
            parsed_rows.append(
                EscrowParsedRow(
                    source_row_index=source_row_index,
                    display_order=len(parsed_rows) + 1,
                    row_kind="federal_district",
                    entity_name=first_text,
                    federal_district_name=current_federal_district,
                    region_number=None,
                )
            )
            continue

        if is_region_row(first_value, second_value):
            if current_federal_district is None:
                raise StratboxValueError('cbr.escrow_source_invalid', context={'condition': 'region_before_district', 'row': source_row_index + 1})

            parsed_rows.append(
                EscrowParsedRow(
                    source_row_index=source_row_index,
                    display_order=len(parsed_rows) + 1,
                    row_kind="region",
                    entity_name=second_text or "",
                    federal_district_name=current_federal_district,
                    region_number=parse_region_number(first_value),
                )
            )
            continue

        if has_started:
            raise StratboxValueError('cbr.escrow_source_invalid', context={'condition': 'unexpected_row', 'row': source_row_index + 1, **reference_context(first_ref=first_text, second_ref=second_text)})

    if not parsed_rows:
        raise StratboxValueError('cbr.escrow_source_invalid', context={'condition': 'rows_missing', 'actual_count': len(data_df)})

    if not has_started:
        raise StratboxValueError("cbr.escrow_source_invalid", context={
            "condition": "rows_missing", "actual_count": len(parsed_rows)})
    subjects = set()
    for row in parsed_rows:
        if row.entity_name in subjects:
            raise StratboxValueError("cbr.escrow_source_invalid", context={
                "condition": "territory_duplicate", "row": row.source_row_index + 1})
        subjects.add(row.entity_name)

    if not has_total:
        raise StratboxValueError('cbr.escrow_source_invalid', context={'condition': 'total_missing', 'actual_count': len(parsed_rows)})

    return parsed_rows


__all__ = [
    "cell_to_text",
    "is_federal_district_row",
    "is_number_like",
    "is_region_row",
    "is_rf_total_row",
    "normalize_entity_name",
    "normalize_row_text_for_match",
    "parse_escrow_rows",
    "parse_region_number",
]
