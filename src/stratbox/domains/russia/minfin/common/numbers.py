"""Source-local exact numeric tokens with distinct missing-value meanings."""
from stratbox.shared.errors import StratboxValueError
from decimal import Decimal, InvalidOperation
import re


def numeric_value(raw: str | None):
    if raw is None:
        return None, "missing"
    token = raw.strip()
    if not token:
        return None, "blank"
    if token in {"-", "—", "–"}:
        return None, "dash"
    token = re.sub(r"[¹²³⁴⁵⁶⁷⁸⁹⁰]+$", "", token).strip()
    token = re.sub(r"^([+-])\s+", r"\1", token.replace("−", "-"))
    if re.fullmatch(r"[+-]?\d{1,3}(?:,\d{3})+\.\d+", token):
        token = token.replace(",", "")
    if re.search(r"\s", token):
        if not re.fullmatch(r"[+-]?\d{1,3}(?:\s+\d{3})+(?:[,.]\d+)?", token):
            raise StratboxValueError("minfin.integration.numeric_value_invalid")
        token = "".join(token.split())
    normalized = token.replace(",", ".")
    if not re.fullmatch(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[Ee][+-]?\d+)?", normalized):
        raise StratboxValueError("minfin.integration.numeric_value_invalid")
    try:
        value = Decimal(normalized)
    except InvalidOperation:
        raise StratboxValueError("minfin.integration.numeric_value_invalid") from None
    if not value.is_finite() or abs(value.as_tuple().exponent) > 1024 or len(value.as_tuple().digits) > 1024:
        raise StratboxValueError("minfin.integration.numeric_value_invalid")
    return value, "reported"



def quantity(raw, unit, *, percent_format=False):
    """Distinguish literal percentage points from the numeric Excel fraction."""
    literal = raw is not None and raw.rstrip().endswith('%')
    if (literal or percent_format) and unit != 'percent':
        raise StratboxValueError("minfin.integration.numeric_value_invalid")
    value, status = numeric_value(raw.rstrip()[:-1] if literal else raw)
    if value is not None and percent_format and not literal:
        sign, digits, exponent = value.as_tuple()
        value = Decimal((sign, digits, exponent + 2))
    return value, status
