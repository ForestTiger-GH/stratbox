"""Methods rendering industries."""
from types import SimpleNamespace
from stratbox.core.formats.spreadsheets.workbook_bytes import openpyxl_bytes


_ORDER = (("debt", "rubles", "в рублях"), ("overdue_debt", "rubles", "в т.ч. просроч. в рублях"),
    ("debt", "foreign_currency_and_precious_metals", "в инвалюте"),
    ("overdue_debt", "foreign_currency_and_precious_metals", "в т.ч. просроч. в инвалюте"),
    ("debt", "total", "итого"), ("overdue_debt", "total", "в т.ч. просроч. итого"),
    ("new_loans", "rubles", "в рублях"), ("new_loans", "foreign_currency_and_precious_metals", "в инвалюте"),
    ("new_loans", "total", "итого"))


def render(value, checkpoint):
    import pandas as pd
    from openpyxl import Workbook
    from stratbox.domains.russia.cbr.products.corporate_lending.industry.rendering import _write_cbr_industry_sheet
    book = Workbook()
    book.remove(book.active)
    dates = value["dates"]
    try:
        for sheet, measure, currency, rows in value["sheets"]:
            checkpoint()
            frame = pd.DataFrame(rows, columns=("region_code", "region_name", "region_kind", "federal_district_name", *dates), dtype=object)
            label = "Объем кредитов" if value["flow"] else "Просроченная задолженность" if measure == "overdue_debt" else "Задолженность"
            denomination = {"rubles": "в рублях", "foreign_currency_and_precious_metals": "в иностранной валюте и драгоценных металлах", "total": "всего"}[currency]
            subtitle = ("Выдачи за отчетные месяцы " + value["periods"][0] + " — " + value["periods"][-1]
                if value["flow"] else "Динамика по состоянию на отчетные даты с " + dates[0][8:] + "." + dates[0][5:7] + "." + dates[0][:4] + " по " + dates[-1][8:] + "." + dates[-1][5:7] + "." + dates[-1][:4])
            _write_cbr_industry_sheet(book, table=SimpleNamespace(df_table=frame, data_columns=len(dates)), sheet_name=sheet,
                title=f"{label}, {value['name']}, {denomination}, в региональном разрезе, млн руб.", subtitle=subtitle, dates=dates)
            if value["flow"]:
                for ordinal, period in enumerate(value["periods"], 2):
                    book[sheet].cell(3, ordinal, period[5:7] + "." + period[:4])
        if value.get("include_metadata"):
            metadata = book.create_sheet("Metadata")
            metadata.append(("geography_policy", value["geography_policy"]))
            metadata.append(("geography_date", value.get("geography_date")))
            metadata.append(("subject", "reporting_date", "label", "kind", "parent", "order"))
            for row in value["geography_history"]:
                checkpoint()
                metadata.append(row)
            metadata.freeze_panes = "C4"
        return openpyxl_bytes(book, literal_text=True)
    finally:
        book.close()
