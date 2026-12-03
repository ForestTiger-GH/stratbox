"""rosstat / common / monthly."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError
from collections.abc import Mapping
from dataclasses import dataclass, fields


@dataclass(frozen=True)
class MonthlyWorkbookSettings:
    __semantic_type_id__ = 'domain.rosstat.methods.products.monthly_workbook_settings'
    sheet_name: str = "Rosstat"
    headers: tuple[str, str] = ("Indicator", "Measure")
    header_row: int = 1
    freeze_panes: str | None = None
    number_format: str = "0.00"
    date_format: str = "yyyy-mm-dd"
    date_cells: str = "iso"
    include_evidence: bool = True
    include_metadata: bool = True
    include_empty_periods: bool = False
    missing_display: str = "blank"
    title: str | None = None
    subtitle: str | None = None

    def __post_init__(self):
        if (not isinstance(self.sheet_name, str) or not self.sheet_name or len(self.sheet_name) > 31
                or any(char in self.sheet_name for char in "[]:*?/\\")
                or self.sheet_name.casefold() in {"evidence", "metadata"}):
            raise StratboxValueError("rosstat.kep2.sheet_name_invalid")
        if type(self.header_row) is not int or not 1 <= self.header_row <= 1000:
            raise StratboxValueError("rosstat.kep2.header_row_invalid")
        if len(self.headers) != 2 or any(not isinstance(value, str) or not value for value in self.headers):
            raise StratboxValueError("rosstat.kep2.headers_invalid")
        object.__setattr__(self, "headers", tuple(self.headers))
        if any(type(getattr(self, name)) is not bool for name in
                ("include_evidence", "include_metadata", "include_empty_periods")):
            raise StratboxValueError("rosstat.kep2.boolean_setting_required")
        if self.missing_display not in {"blank", "source_token"}:
            raise StratboxValueError("rosstat.kep2.missing_display_invalid")
        if self.date_cells not in {"iso", "date"}:
            raise StratboxValueError("rosstat.kep2.date_cells_invalid")
        if any(not isinstance(value, str) or not value for value in (self.number_format, self.date_format)):
            raise StratboxValueError("rosstat.kep2.number_format_invalid")
        if self.freeze_panes is not None:
            from re import fullmatch
            if not isinstance(self.freeze_panes, str) or fullmatch(r"[A-Z]{1,3}[1-9][0-9]{0,6}", self.freeze_panes) is None:
                raise StratboxValueError("rosstat.kep2.freeze_panes_invalid")
        titles = tuple(text for text in (self.title, self.subtitle) if text is not None)
        if self.header_row <= len(titles) or any(not isinstance(text, str) or not text.strip()
                or len(text) > 160 for text in titles):
            raise StratboxValueError("rosstat.kep2.workbook_settings_invalid")


def _settings(parameters):
    supplied = parameters.get("workbook_settings")
    if supplied is None:
        supplied = {field.name: parameters[field.name] for field in fields(MonthlyWorkbookSettings)
                    if field.name in parameters}
    if isinstance(supplied, MonthlyWorkbookSettings):
        return supplied
    if not isinstance(supplied, Mapping) or set(supplied) - {field.name for field in fields(MonthlyWorkbookSettings)}:
        raise StratboxValueError("rosstat.kep2.workbook_settings_invalid")
    return MonthlyWorkbookSettings(**supplied)
