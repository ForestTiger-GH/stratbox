"""Preserve source notation before applying a Rosstat measure's expected unit."""
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import re

from .cells import raw_token


@dataclass(frozen=True, slots=True)
class NumericToken:
    raw: str | None
    value: Decimal | None
    status: str
    footnotes: tuple[str, ...]
    suffix: str
    number_format: str
    formula_without_cache: bool
    numeric_cell: bool = True

    def qualified(self, unit):
        """A literal percent is already expressed in points. Excel stores a fraction."""
        if self.status != 'reported':
            return self.value, self.status, self.footnotes
        percent_format = self.numeric_cell and _percent_format(self.number_format)
        if (self.suffix or percent_format) and unit != 'percent':
            return None, 'unparsed', self.footnotes
        value = self.value
        if percent_format and not self.suffix:
            # Adjust the exponent exactly, without invoking the caller's decimal precision.
            sign, digits, exponent = value.as_tuple()
            try:
                value = Decimal((sign, digits, exponent + 2))
            except (InvalidOperation, OverflowError):
                return None, 'unparsed', self.footnotes
            if not value.is_finite():
                return None, 'unparsed', self.footnotes
        return value, self.status, self.footnotes


def _percent_format(fmt):
    # Quoted and escaped percent signs are literals, not Excel multipliers.
    return '%' in re.sub(r'"[^"]*"|\\.|[_*].', '', fmt)


def strip_footnotes(token: str) -> tuple[str, tuple[str, ...]]:
    # Keep superscript publisher notes distinct from both years and decimals.
    # A bare superscript (as in an area unit) is not a closing footnote.
    match = re.search(r"(?<![⁰¹²³⁴⁵⁶⁷⁸⁹])([⁰¹²³⁴⁵⁶⁷⁸⁹]{1,3}⁾)\s*$", token)
    if match:
        return token[:match.start()].strip(), (match.group(1),)
    match = re.search(r"\s+(\d{1,3}\))\s*$", token)
    if match is None:
        match = re.search(r"(?<=[\d….\-–—])(\d\))\s*$", token)
    if match:
        return token[:match.start()].strip(), (match.group(1),)
    match = re.search(r"(\*{1,3})\s*$", token)
    if match:
        return token[:match.start()].strip(), (match.group(1),)
    return token.strip(), ()


def numeric_token(raw: str | None, *, formula_without_cache=False, number_format='General',
                  numeric_cell=True) -> NumericToken:
    notes, suffix = (), ''

    def result(status, value=None):
        return NumericToken(raw, value, status, notes, suffix, number_format, formula_without_cache, numeric_cell)

    if formula_without_cache:
        return result('unparsed')
    if raw is None or not raw.strip():
        return result('blank')
    token, notes = strip_footnotes(raw)
    token = token.replace("\u00a0", " ").replace("\u202f", " ").strip()
    if token in {"-", "–", "—"}:
        return result('dash')
    if token in {"…", "...", "..", "н/д", "н.д.", "N/A"}:
        return result('missing')
    if token.casefold() in {"x", "х"}:
        return result('not_applicable')
    token = token.replace(" ", "").replace(",", ".").replace("−", "-")
    if token.endswith("%"):
        token, suffix = token[:-1], "%"
    if not re.fullmatch(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?", token):
        return result('unparsed')
    try:
        value = Decimal(token)
    except InvalidOperation:
        return result('unparsed')
    return result('reported', value) if value.is_finite() else result('unparsed')


def cell_token(cell):
    return numeric_token(raw_token(cell), numeric_cell=bool(cell and cell.kind == 'n'),
                         formula_without_cache=bool(cell and cell.formula and cell.value is None),
                         number_format=(cell.number_format or 'General') if cell else 'General')
