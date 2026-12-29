"""Evaluate the admitted additive form models against dated source rows."""

from stratbox.shared.errors import StratboxValueError, StratboxRuntimeError
from stratbox.shared.errors.context import reference_context


from decimal import Decimal, InvalidOperation, localcontext
import re

import pandas as pd

from stratbox.domains.russia.cbr.methods.tables.reporting_forms.layouts.schema import normalize_regn, integer_account
from stratbox.domains.russia.cbr.calculations.reporting_forms.model import get_model_rows

_TERM = re.compile(r"([+-]?)([0-9A-Za-zА-Яа-я]+(?:\.[0-9]+)?)")


def _number(value: object) -> Decimal | None:
    if value is None or pd.isna(value):
        return None
    try:
        number = Decimal(str(value).strip().replace(",", "."))
    except InvalidOperation:
        return None
    return number if number.is_finite() else None


def _terms(text, normalize):
    compact = re.sub(r"\s+", "", text)
    tokens = tuple(_TERM.finditer(compact))
    if (
        not tokens
        or "".join(match[0] for match in tokens) != compact
        or any(not match[1] for match in tokens[1:])
    ):
        raise StratboxValueError('cbr.form_model_expression_invalid', context=reference_context(expression_ref=text))
    return tuple(
        (-1 if match[1] == "-" else 1, normalize(match[2])) for match in tokens
    )


def build_formula_long(snapshots, banks, model, spec):
    rows = get_model_rows(model, kind="formula", dataset=spec.dataset)
    if rows.empty:
        raise StratboxValueError('cbr.form_model_rows_unavailable', context={'kind': 'formula', **reference_context(form=spec.form, dataset_ref=spec.dataset)})
    prepared = []
    for row in rows.to_dict("records"):
        side = re.fullmatch(r"a_p=([12])", row["params"]) if spec.side_fields else None
        if row["params"] and side is None:
            raise StratboxValueError('cbr.form_model_account_side_invalid', context=reference_context(form=spec.form, model_ref=row['id']))
        prepared.append(
            (
                row,
                _terms(row["expression"], spec.normalize_account),
                side[1] if side is not None else "",
            )
        )
    result = []
    for as_of, frame in snapshots:
        # The form 101 DBF contains several account-plan chapters with
        # overlapping account numbers. Formula indicators refer only to
        # chapter А (balance-sheet accounts); other chapters are separate
        # financial meanings and must not be summed or resolved as duplicates.
        if spec.account_plan is not None:
            if "PLAN" not in frame.columns:
                raise StratboxValueError('cbr.form_model_required_chapter_missing', context=reference_context(form=spec.form, chapter_ref=spec.account_plan))
            normalized = frame["PLAN"].astype("string").str.strip().str.upper()
            chapter = normalized.isin({"А", "A"}) if spec.account_plan == "А" else normalized.eq(spec.account_plan)
            frame = frame.loc[chapter]
        columns = ["REGN", "CODE", "VALUE"]
        if "SIDE" in frame.columns:
            columns.append("SIDE")
        values = {}
        for bank, account, value, *sides in frame[columns].itertuples(index=False, name=None):
            side = integer_account(sides[0]) if sides else ""
            key = (normalize_regn(bank), spec.normalize_account(account), side)
            if not all(key[:2]):
                continue
            numeric = _number(value)
            if key in values and values[key] != numeric:
                raise StratboxValueError('cbr.form_model_account_rows_conflict', context=reference_context(form=spec.form, bank_ref=key[0], account_ref=key[1], side_ref=key[2]))
            values[key] = numeric
        side_is_reported = any(side for _, _, side in values)
        for bank, regn in banks[["bank", "regn"]].itertuples(index=False, name=None):
            identity = normalize_regn(regn)
            for row, terms, side in prepared:
                physical_side = side if side_is_reported else ""
                numbers = [
                    (sign, values.get((identity, code, physical_side)))
                    for sign, code in terms
                ]
                with localcontext() as context:
                    context.prec = 40
                    numeric = (
                        sum((sign * amount for sign, amount in numbers), Decimal(0))
                        if all(amount is not None for _, amount in numbers)
                        else ""
                    )
                result.append(
                    {
                        "Форма": spec.form,
                        "Дата": as_of,
                        "REGN": identity,
                        "Банк": bank,
                        "IndicatorId": row["id"],
                        "Код": "",
                        "Показатель": row["name"],
                        "Раздел": row["section"],
                        "Measure": row["measure"],
                        "Значение": numeric,
                        "Единица": row["unit"],
                    }
                )
    return pd.DataFrame(result), {
        row["id"]: int(row["order"]) for row, _, _ in prepared
    }
