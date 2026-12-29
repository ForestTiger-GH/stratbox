"""Fixed native operands and independently expected measures for the eight forms."""
from dataclasses import replace
from decimal import Decimal

import pytest

from stratbox.domains.russia.cbr.calculations.reporting_forms.adjustments import net_adjustments
from .support import DAY, calculate, character_dbf, command, dataset, dbf, physical, reopen


@pytest.mark.parametrize("form,fields,values,indicator,expected,unit,scale,kind", [
    ("101", ("REGN", "NUM_SC", "IITG", "PLAN", "A_P"), ("1481", "45.2", "65", "A", "1"),
     "loans_individuals", "65", "RUB", 1000, "stock"),
    ("102", ("REGN", "CODE", "SIM_ITOGO"), ("1481", "27000", "-19"),
     "net_fee_income", "-19", "RUB", 1000, "flow"),
    ("123", ("REGN", "C1", "C3"), ("1481", "000", "177"),
     "capital_total", "177", "RUB", 1000, "stock"),
    ("135", ("REGN", "C1_3", "C2_3"), ("1481", "Н1.0", "11.45"),
     "f135.h1.0", "11.45", "percent", 1, "ratio"),
    ("802", ("REGN_GKO", "STR", "VSEGO"), ("1481", "1", "42"),
     "f802.1", "42", "RUB", 1000, "stock"),
    ("805", ("REGN_GKO", "NAME_NORM", "FAKT_ZN"), ("1481", "H20.0", "0"),
     "f805.h20.0", "0", "percent", 1, "ratio"),
])
def test_reviewed_model_field(tmp_path, form, fields, values, indicator, expected, unit, scale, kind):
    raw = dataset(form, fields, (values,))
    result = calculate(form, reopen(tmp_path, raw))
    row, = [r for r in result.rows if r["metric"] == indicator]
    assert (row["value"], row["unit"], row["scale"]) == (Decimal(expected), unit, scale)
    assert row["measure_kind"] == kind
    assert row["period"] == (("2026-01-01", "2026-03-31") if kind == "flow" else DAY)
    assert row["subject_namespace"] == ("cbr.banking_group.registration" if form[0] == "8"
                                         else "cbr.bank.registration")


def test_account_movements_are_qualified_per_bank_and_never_added_to_the_closing_model():
    fields = ("REGN", "NUM_SC", "PLAN", "A_P", "VITG", "OITGA", "OITGP", "IITG", "IR", "IV", "DT")
    balance = physical("101", character_dbf(fields, (
        ("1481", "45.2", "A", "1", "70", "0", "5", "65", "40", "25", "20200401"),
        ("2000", "45.2", "A", "1", "30", "", "2", "28", "8", "20", "20200401"))))
    register = physical("101", character_dbf(("REGN", "PRIZ_P"), (("1481", "1"), ("2000", "2"))))
    tables = command("101", "table.extract", {"physical": (register, balance)}, issue_id="2020-04-01")["tables"]
    raw = command("101", "table.interpret", {"tables": tables})["dataset"]
    keyed = {(r["subject"], r["measure"]): r for r in raw.rows}
    assert keyed["1481", "opening"]["period"] == "2020-03-01"
    assert keyed["2000", "opening"]["period"] == "2020-01-01"
    assert keyed["1481", "debit"]["period"] == ("2020-03-01", "2020-03-31")
    assert keyed["1481", "debit"]["value"] == 0
    assert keyed["2000", "debit"]["value_status"] == "blank"
    assert keyed["2000", "credit"]["measure_kind"] == "flow"
    assert keyed["1481", "closing_foreign"]["currency_basis"] == "foreign_and_metals"
    result = calculate("101", raw)
    assert {r["subject"]: r["value"] for r in result.rows if r["metric"] == "loans_individuals"} == {
        "1481": Decimal(65), "2000": Decimal(28)}
    with pytest.raises(ValueError, match="flow_period_invalid"):
        command("101", "table.interpret", {"tables": tables}, period=("2020-01-01", "2020-03-31"))
    with pytest.raises(ValueError, match="duplicate_variable"):
        calculate("101", replace(raw, rows=(*raw.rows, keyed["1481", "VALUE"])))


def test_period_and_disclosure_do_not_fabricate_zero_turnover():
    labels = ("REGN", "NUM_SC", "PLAN", "A_P", "VITG", "OITGA", "OITGP", "IITG")
    values = (("1481", "45.2", "A", "1", "70", "0", "0", "65"),)
    unknown = dataset("101", labels, values, issue_id="2020-04-01")
    assert [r["measure"] for r in unknown.rows] == ["VALUE"]
    assert "cbr.form_flow_period_required" in unknown.assessment.findings
    limited = dataset("101", labels, values, issue_id="2024-04-01", period=("2024-03-01", "2024-03-31"))
    assert {r["measure"] for r in limited.rows} == {"opening", "VALUE"}


@pytest.mark.parametrize("form", ("134", "803"))
def test_field_adjustments_require_both_operands_and_declared_sign(tmp_path, form):
    if form == "134":
        fields = (("REGN", "N", 4, 0), ("C1", "C", 15, 0), ("C3", "N", 16, 0))
        values = ((b"1481", b"U104.2.2.1", b"28"), (b"1481", b"U104.2.2.2", b"10"))
        period = DAY
    else:
        fields = (("REGN_GKO", "N", 4, 0), ("RAZDEL", "C", 3, 0), ("STR", "C", 5, 0),
                  ("KORR_P", "N", 16, 0), ("KORR_M", "N", 16, 0), ("VSEGO", "N", 16, 0))
        values = ((b"1481", b"1", b"0012", b"28", b"10", b"754"),)
        period = ("2026-01-01", "2026-03-31")
    member = physical(form, dbf(fields, tuple((b" ", row) for row in values)))
    tables = command(form, "table.extract", {"physical": member}, issue_id=DAY)["tables"]
    raw = command(form, "table.interpret", {"tables": tables}, unit="RUB", scale=1000, period=period)["dataset"]
    result = net_adjustments(reopen(tmp_path, raw), negative_values="magnitudes")
    assert result.rows[0]["value"] == 18
    assert result.rows[0]["period"] == period and result.rows[0]["scale"] == 1000
    assert result.rows[0]["measure"] == "net_adjustment"
    assert "field_arithmetic_only" in result.assessment.qualifications
    partial = net_adjustments(replace(raw, rows=raw.rows[:1]), negative_values="magnitudes")
    assert partial.rows[0]["value"] is None and not partial.assessment.complete
    with pytest.raises(ValueError, match="sign_conflict"):
        net_adjustments(raw, negative_values="signed")
    with pytest.raises(ValueError, match="requires_publisher_evidence"):
        calculate(form, raw)
