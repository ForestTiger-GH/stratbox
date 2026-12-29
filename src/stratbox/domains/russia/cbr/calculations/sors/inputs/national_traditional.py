from __future__ import annotations

from stratbox.shared.errors import StratboxValueError, StratboxRuntimeError, StratboxTypeError, StratboxKeyError
from stratbox.domains.russia.cbr.calculations.sors._diagnostics import diagnostic_context

from stratbox.shared.evidence import SourcePayload

import pandas as pd

from stratbox.domains.russia.cbr.methods.tables.corporate_lending.industry.schema import CBR_0105A_DEBT_CORP_INDUSTRY_SPECS
from stratbox.domains.russia.cbr.calculations.sors.publication import RoundingPolicy
from stratbox.domains.russia.cbr.calculations.sors.schema import normalize_key
from stratbox.domains.russia.cbr.calculations.sors.inputs.national_common import parse_national_book


def _label_is_compatible(raw: str, canonical: str) -> bool:
    left = normalize_key(raw.replace('из них', '').replace('в том числе', ''))
    right = normalize_key(canonical)
    if left == right:
        return True
    left_words = {word for word in left.split() if len(word) >= 5}
    right_words = {word for word in right.split() if len(word) >= 5}
    if not right_words:
        return bool(left)
    return len(left_words & right_words) >= max(1, min(2, len(right_words)))


def parse_national_traditional(
    path: SourcePayload,
    as_of_date: str,
    policy: RoundingPolicy,
) -> pd.DataFrame:
    out = parse_national_book(
        path,
        as_of_date,
        classifier_id='cbr_traditional',
        source_series='01_02_A',
        source_role='STRICT_NATIONAL_TOTAL_AND_CROSSWALK_LEGACY',
        policy=policy,
    )
    specs = list(CBR_0105A_DEBT_CORP_INDUSTRY_SPECS)
    chunks: list[pd.DataFrame] = []
    for sheet, group in out.groupby('source_sheet', sort=False):
        if len(group) != len(specs):
            raise StratboxValueError('sors.source_national_sheet_count', context=diagnostic_context(references={'sheet_ref': sheet}, numbers={'actual_count': len(group), 'expected_count': len(specs)}))
        part = group.sort_values('source_row').copy().reset_index(drop=True)
        incompatible: list[str] = []
        for row, spec in zip(part.itertuples(index=False), specs, strict=True):
            if not _label_is_compatible(str(row.activity_raw), spec.canonical_name_ru):
                incompatible.append(
                    f'row {row.source_row}: {row.activity_raw!r} != '
                    f'{spec.canonical_name_ru!r}'
                )
        if incompatible:
            raise StratboxValueError('sors.source_activity_layout', context=diagnostic_context(numbers={'incompatible_count': len(incompatible)}))
        part['activity_code'] = [spec.code for spec in specs]
        part['activity_name'] = [spec.canonical_name_ru for spec in specs]
        chunks.append(part)
    return pd.concat(chunks, ignore_index=True)
