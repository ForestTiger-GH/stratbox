"""Resolve published column headers without presentation settings."""
from __future__ import annotations

from stratbox.shared.errors import StratboxValueError
from stratbox.shared.errors.context import reference_context, safe_reference
import re
from stratbox.domains.russia.cbr.methods.tables.project_finance.contracts import EscrowIndicatorSpec, ResolvedEscrowColumn
from stratbox.domains.russia.cbr.common.escrow import ESCROW_INDICATOR_SPECS, ESCROW_COLUMN_RULES, INDICATORS, EscrowColumnRule

HEADER_SUBJECT_REQUIRED_TOKENS: tuple[str, ...] = (
    "субъект",
    "федерации",
    "округ",
)

HEADER_SUBJECT_ALTERNATIVE_TOKENS: tuple[str, ...] = (
    "российской",
    "рф",
)

_HEADER_MIN_RECOGNIZED_INDICATORS = 5

_NOTICE = re.compile(r'\(\s*(?:с\s+01\.08\.2026\s+будет\s+публиковаться\s+по\s+'
                     r'["«]?раскрытым["»]?\s+счетам\s+эскроу\s+за\s+месяц'
                     r'|публикуется\s+по\s+01\.07\.2026\s+включительно)\s*\)', re.I)


def normalize_header_text(value: object) -> str:
    """Normalize source typography for deterministic header recognition."""
    if value is None:
        return ""

    text = str(value)
    text = text.replace(" ", " ")
    text = text.replace("ё", "е").replace("Ё", "Е")
    # Only the dated announcement is editorial. A parenthesized measure
    # qualifier such as a monthly basis or funded accounts is substantive.
    text = _NOTICE.sub(' ', text)
    text = text.replace("«", " ").replace("»", " ")
    text = text.replace('"', " ").replace("'", " ")
    text = text.replace("%", " процент ")
    text = re.sub(r"(?<=\D)\d+\)?(?=\s|$)", " ", text)
    text = re.sub(r"[^0-9A-Za-zА-Яа-я]+", " ", text)
    text = re.sub(r"\s+", " ", text).strip().lower()
    return text


def is_subject_header_cell(value: object) -> bool:
    """Recognize the publication subject and federal-district header."""
    # Parentheses can identify the geography level in this particular header.
    text = str(value).replace("(", " ").replace(")", " ") if value is not None else ""
    normalized = normalize_header_text(text)
    tokens = set(normalized.split())
    return (
        "субъект" in tokens
        and "округ" in tokens
        and ("федерации" in tokens or "российской" in tokens or "рф" in tokens)
    )


def _spec_matches_header(spec: EscrowColumnRule, normalized_header: str) -> bool:
    """Match a source column rule against normalized header tokens."""
    if not normalized_header:
        return False

    tokens = set(normalized_header.split())
    required_tokens = set(spec.required_tokens)
    forbidden_tokens = set(spec.forbidden_tokens)

    if not required_tokens.issubset(tokens):
        return False
    if forbidden_tokens.intersection(tokens):
        return False
    return True


def resolve_indicator_spec_by_header(source_name: object) -> EscrowIndicatorSpec:
    """Resolve one header to its reviewed published metric."""
    normalized = normalize_header_text(source_name)
    qualifiers = re.findall(r'\(([^()]*)\)', _NOTICE.sub(' ', str(source_name)))
    allowed = {'имеющих остатки', 'за месяц', 'шт', 'млн руб', 'процент'}
    if (any(normalize_header_text(q) not in allowed and not q.strip().isdigit() for q in qualifiers)
            or re.search(r'\b(?:за квартал|за год|с начала года|нарастающим итогом)\b', normalized)):
        raise StratboxValueError('cbr.escrow_source_invalid', context={
            'condition': 'indicator_unknown', **reference_context(header_ref=source_name)})
    matches = [spec for spec in ESCROW_COLUMN_RULES if _spec_matches_header(spec, normalized)]
    if not matches:
        raise StratboxValueError('cbr.escrow_source_invalid', context={'condition': 'indicator_unknown', **reference_context(header_ref=source_name)})

    if len(matches) == 1:
        return INDICATORS[matches[0].indicator_code]

    ranked = sorted(matches, key=lambda spec: (-len(spec.required_tokens), spec.indicator_code))
    best = ranked[0]
    if len(ranked) > 1 and len(ranked[0].required_tokens) == len(ranked[1].required_tokens):
        raise StratboxValueError('cbr.escrow_source_invalid', context={'condition': 'indicator_ambiguous', 'candidate_count': len(ranked), 'candidates': tuple(spec.indicator_code for spec in ranked)[:16], **reference_context(header_ref=source_name)})
    return INDICATORS[best.indicator_code]


def probe_indicator_columns(
    header_values: list[object] | tuple[object, ...],
    *,
    allow_unknown: bool = True,
) -> tuple[list[ResolvedEscrowColumn], list[tuple[int, str]]]:
    """Return recognized source columns and preserve every unknown header."""
    if len(header_values) < 3:
        raise StratboxValueError('cbr.escrow_source_invalid', context={'condition': 'columns_short', 'actual_count': len(header_values), 'minimum_count': 3})

    resolved: list[ResolvedEscrowColumn] = []
    used_codes: set[str] = set()
    unknown_headers: list[tuple[int, str]] = []

    for source_index, source_name in enumerate(list(header_values)[2:], start=2):
        normalized = normalize_header_text(source_name)
        if not normalized:
            continue

        # Through November 2020, concluded contracts (including expired
        # ones) accompanied accounts that could already have been closed.
        # Their headings must go through the dated survey rules. Treating
        # them as optional unknowns lets five other columns pass the modern
        # threshold and silently misclassifies transferred amounts as stock.
        if re.fullmatch(r"(?:кол во|количество|сумма) (?:заключенных )?кредитных договоров(?: шт| млн руб)?",
                        normalized):
            raise StratboxValueError('cbr.escrow_source_invalid', context={
                'condition': 'header_unresolved', 'column': source_index + 1,
                **reference_context(header_ref=source_name)})

        try:
            spec = resolve_indicator_spec_by_header(source_name)
        except StratboxValueError as error:
            if error.context.get('condition') != 'indicator_unknown':
                raise
            unknown_headers.append((source_index, str(source_name).strip()))
            continue

        if spec.code in used_codes:
            raise StratboxValueError('cbr.escrow_source_invalid', context={'condition': 'indicator_duplicate', 'column': source_index + 1, 'indicator': spec.code, **reference_context(header_ref=source_name)})

        used_codes.add(spec.code)
        resolved.append(
            ResolvedEscrowColumn(
                source_name=str(source_name),
                source_index=source_index,
                spec=spec,
            )
        )

    if unknown_headers and not allow_unknown:
        raise StratboxValueError('cbr.escrow_source_invalid', context={'condition': 'headers_unknown', 'unknown_count': len(unknown_headers), 'column': unknown_headers[0][0] + 1, **reference_context(header_ref=unknown_headers[0][1])})

    resolved = sorted(resolved, key=lambda item: item.source_index)
    return resolved, unknown_headers


def resolve_indicator_columns(
    header_values: list[object] | tuple[object, ...],
    *,
    allow_unknown: bool = False,
) -> list[ResolvedEscrowColumn]:
    """Require a reviewed header while retaining historically absent indicators."""
    resolved, unknown_headers = probe_indicator_columns(header_values, allow_unknown=allow_unknown)
    if len(resolved) < _HEADER_MIN_RECOGNIZED_INDICATORS:
        raise StratboxValueError('cbr.escrow_source_invalid', context={'condition': 'indicators_insufficient', 'actual_count': len(resolved), 'minimum_count': _HEADER_MIN_RECOGNIZED_INDICATORS, 'unknown_count': len(unknown_headers)})
    return resolved
