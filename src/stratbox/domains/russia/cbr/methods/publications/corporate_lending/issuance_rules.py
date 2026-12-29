"""Publication filename and observation-period rules for the issuance source profile."""
from __future__ import annotations

from stratbox.shared.errors import StratboxValueError
from stratbox.shared.errors.context import reference_context, safe_reference
import re
from datetime import date, datetime

SERIES_CODE = "01_04_A_New_loans_corp"


_FILENAME = re.compile(r"01_04_A_New_loans_corp_(\d{8})\.xlsx", re.I)


def report_date_from_filename(name: str) -> str:
    match = _FILENAME.fullmatch(name)
    if match is None:
        raise StratboxValueError('cbr.corporate_publication_invalid', context={'condition': 'filename', 'series': 'issuance', **reference_context(source_ref=name)})
    try:
        day = datetime.strptime(match.group(1), "%Y%m%d").date()
    except ValueError as error:
        raise StratboxValueError('cbr.corporate_publication_invalid', context={
            'condition': 'date_invalid', 'series': 'issuance', **reference_context(source_ref=name)}) from error
    if day.day != 1:
        raise StratboxValueError('cbr.corporate_publication_invalid', context={'condition': 'month_start_required', 'series': 'issuance', 'report_date': day, **reference_context(source_ref=name)})
    return day.isoformat()


def reference_period(report_date: str) -> str:
    try:
        day = date.fromisoformat(report_date)
    except (TypeError, ValueError) as error:
        raise StratboxValueError('cbr.corporate_publication_invalid', context={
            'condition': 'date_invalid', 'series': 'issuance', **reference_context(value_ref=report_date)}) from error
    if day.day != 1:
        raise StratboxValueError('cbr.corporate_publication_invalid', context={'condition': 'month_start_required', 'series': 'issuance', 'report_date': day})
    year, month = (day.year - 1, 12) if day.month == 1 else (day.year, day.month - 1)
    return f"{year:04d}-{month:02d}"
