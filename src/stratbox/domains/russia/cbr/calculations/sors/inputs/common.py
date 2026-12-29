from __future__ import annotations
from stratbox.shared.errors import StratboxValueError

import hashlib

import pandas as pd

from stratbox.shared.evidence import SourcePayload

from stratbox.domains.russia.cbr.calculations.sors.metrics import source_metric
from stratbox.domains.russia.cbr.calculations.sors.publication import RoundingPolicy



def source_dataset(value, publisher_code, *, period=None):
    from stratbox.domains.russia.cbr.methods.tables.corporate_lending.observations import CorporateSourceDataset, extract_observations, validate_source_dataset
    from .bindings import resolve_source
    value, series_id, meaning = resolve_source(value, publisher_code)
    if isinstance(value, CorporateSourceDataset):
        result = value
    else:
        if not hasattr(value, "sheets"):
            raise StratboxValueError("sors.interpreted_workbook_required")
        result = extract_observations(value, meaning, periods=(period,) if period is not None else None)
    validate_source_dataset(result)
    if result.series_id != series_id:
        raise StratboxValueError("sors.source_series_mismatch")
    if result.asset_id != "main":
        raise StratboxValueError("sors.source_asset_unsupported")
    if not result.observations["publisher_code"].eq(publisher_code).all():
        raise StratboxValueError("sors.source_meaning_unsupported")
    return result


def source_records(value, as_of_date, publisher_code):
    dataset = source_dataset(value, publisher_code, period=as_of_date)
    frame = dataset.observations.loc[dataset.observations["period"].eq(as_of_date)
        & dataset.observations["measure"].isin(("debt", "overdue"))].copy()
    if frame.empty:
        raise StratboxValueError("sors.source_period_missing")
    if not frame["status"].isin(("numeric", "numeric_text", "formula_cached")).all():
        raise StratboxValueError("sors.source_observation_missing_or_unresolved")
    actual_name = next((item.source_id for item in dataset.lineage if item.source_id), dataset.series_id)
    out = frame.rename(columns={"period": "as_of_date", "sheet": "source_sheet", "row": "source_row", "column": "source_column"})
    out["source_series"] = publisher_code
    out["source_file_actual"] = actual_name
    out["source_file_logical"] = dataset.series_id
    out["source_sha256"] = dataset.source_identity.sha256
    out["source_value"] = out["value"]
    # Solver arithmetic uses floating point; the exact reported value and lexical
    # cell evidence remain separate columns and in the reusable source dataset.
    out["value"] = out["value"].map(float)
    return out


def stable_observation_id(
    source_series: str,
    source_sheet: object,
    source_row: object,
    source_column: object,
    as_of_date: str,
) -> str:
    raw = '|'.join(
        map(str, (source_series, source_sheet, source_row, source_column, as_of_date))
    )
    digest = hashlib.sha256(raw.encode('utf-8')).hexdigest()[:16]
    return f'{source_series}:{digest}'


def canonicalize_observations(
    frame: pd.DataFrame,
    policy: RoundingPolicy,
    *,
    source_role: str,
) -> pd.DataFrame:
    if frame.empty:
        return frame.copy()
    out = frame.copy()
    intervals = out['value'].astype(float).map(policy.interval)
    out['published_lower'] = [item.lower for item in intervals]
    out['published_upper'] = [item.upper for item in intervals]
    out['published_lower_attained'] = [item.lower_attained for item in intervals]
    out['published_upper_attained'] = [item.upper_attained for item in intervals]
    out['metric'] = [
        source_metric(measure, currency)
        for measure, currency in zip(out['measure'], out['currency'], strict=True)
    ]
    out['unit'] = 'million_rubles'
    out['source_role'] = source_role
    out['record_origin'] = 'PUBLISHED'
    out['observation_id'] = [
        stable_observation_id(
            str(row.source_series),
            row.source_sheet,
            row.source_row,
            row.source_column,
            str(row.as_of_date),
        )
        for row in out.itertuples(index=False)
    ]
    return out


def source_manifest_record(
    source_series: str,
    source: SourcePayload,
    rows: int,
    *,
    required: bool,
    role: str,
) -> dict[str, object]:
    from stratbox.domains.russia.cbr.calculations.sors.inputs.dependencies import original_input
    receipt = original_input(source, source_series)
    return {
        'source_series': source_series,
        'source_role': role,
        'required': bool(required),
        'source_file_actual': receipt.source_id or source_series,
        'sha256': receipt.identity.sha256,
        'size_bytes': receipt.identity.size,
        'rows': int(rows),
    }
