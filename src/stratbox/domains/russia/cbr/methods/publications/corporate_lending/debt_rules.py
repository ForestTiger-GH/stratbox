"""Publication filename and observation-period rules for the debt source profile."""
from __future__ import annotations

from stratbox.shared.errors import StratboxValueError
from stratbox.shared.errors.context import reference_context, safe_reference
import re
from datetime import date, datetime

CBR_0105A_DEBT_CORP_SERIES_CODE = "01_05_A_Debt_corp"

CBR_0105A_DEBT_CORP_FILENAME_RE = re.compile(
    r"^01_05_A_Debt_corp_(\d{8})\.xlsx$",
    flags=re.I,
)


def report_date_from_cbr_0105a_filename(source_name: str) -> str:
    """Resolve the observation date from an admitted canonical publication name."""
    match = CBR_0105A_DEBT_CORP_FILENAME_RE.fullmatch(str(source_name).strip())
    if not match:
        raise StratboxValueError('cbr.corporate_publication_invalid', context={'condition': 'filename', 'series': 'debt', **reference_context(source_ref=source_name)})
    try:
        parsed = datetime.strptime(match.group(1), "%Y%m%d").date()
    except ValueError as error:
        raise StratboxValueError('cbr.corporate_publication_invalid', context={
            'condition': 'date_invalid', 'series': 'debt', **reference_context(source_ref=source_name)}) from error
    return parsed.isoformat()
