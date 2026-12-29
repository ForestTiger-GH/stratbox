"""Form 0409101 B1 fields. Period codes come from the matching N1 bank register."""
from datetime import date, timedelta

from stratbox.shared.errors import StratboxValueError


# B1 total amounts and currency columns are all expressed in thousands of rubles.
# "foreign" includes precious metals. VALUE is the existing closing-total model input.
AXES = {
    "VALUE": ("IITG", "closing", "total"),
    "closing_rub": ("IR", "closing", "rubles"),
    "closing_foreign": ("IV", "closing", "foreign_and_metals"),
    "opening": ("VITG", "opening", "total"),
    "opening_rub": ("VR", "opening", "rubles"),
    "opening_foreign": ("VV", "opening", "foreign_and_metals"),
    "debit": ("OITGA", "debit", "total"),
    "debit_rub": ("ORA", "debit", "rubles"),
    "debit_foreign": ("OVA", "debit", "foreign_and_metals"),
    "credit": ("OITGP", "credit", "total"),
    "credit_rub": ("ORP", "credit", "rubles"),
    "credit_foreign": ("OVP", "credit", "foreign_and_metals"),
}
CHANNELS = tuple((measure, (field,)) for measure, (field, _, _) in AXES.items())
_MONTHS = {"1": 1, "2": 3, "3": 6}


def bank_periods(members):
    """A register contributes reporting frequency, never a financial observation."""
    result = {}
    for member in members:
        columns = {f.name: i for i, f in enumerate(member.fields)}
        modes = [name for name in ("PRIZ_P", "PRIZ_Р") if name in columns]
        if not modes or "REGN" not in columns or "NUM_SC" in columns:
            continue
        if len(modes) != 1:
            raise StratboxValueError("cbr.form_fields_unsupported")
        origin = member.material.identity.sha256
        for record in member.records:
            if record.deleted:
                continue
            regn = str(record.values[columns["REGN"]]).strip().lstrip("0")
            mode = str(record.values[columns[modes[0]]]).strip()
            if not regn.isdecimal() or mode not in _MONTHS:
                continue
            if regn in result and result[regn][0] != mode:
                raise StratboxValueError("cbr.form_issue_conflict")
            result[regn] = (mode, f"sha256:{origin}#record={record.ordinal}&field={modes[0]}")
    return result


def reporting_window(issue, frequency, asserted=None):
    """A month-like filename alone cannot distinguish a quarterly report."""
    report = date.fromisoformat(issue)
    if frequency is None and asserted is None:
        return None
    if report.day != 1:
        raise StratboxValueError("cbr.form_flow_period_invalid")
    last = report - timedelta(days=1)
    if asserted is not None:
        start, end = map(date.fromisoformat, asserted)
        length = (report.year - start.year) * 12 + report.month - start.month
        if (end != last or start.day != 1 or length not in _MONTHS.values()
                or frequency is not None and _MONTHS[frequency[0]] != length):
            raise StratboxValueError("cbr.form_flow_period_invalid")
        return asserted
    year, month = divmod(report.year * 12 + report.month - 1 - _MONTHS[frequency[0]], 12)
    return date(year, month + 1, 1).isoformat(), last.isoformat()


def disclosed(channel, issue, category):
    # The reviewed 2024 disclosure explicitly withholds the currency split
    # and turnover. A placeholder zero in those columns carries no assertion.
    if issue >= "2024-01-01":
        return channel in ("VALUE", "opening")
    if category == "2":
        return AXES[channel][1] == "closing"
    return True


def measurement(channel, issue, window):
    _, movement, currency = AXES[channel]
    if movement == "closing":
        period, kind = issue, "as_of"
    elif movement == "opening":
        period, kind = window[0], "as_of"
    else:
        period, kind = window, "interval"
    return dict(period=period, period_kind=kind, movement=movement, currency_basis=currency,
                measure_kind="flow" if kind == "interval" else "stock")
