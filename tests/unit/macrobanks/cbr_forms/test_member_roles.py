"""Published numerical fields stay separate from archive companion tables."""
from decimal import Decimal

import pytest

from .support import DAY, calculate, command, dbf, physical


def _physical(code, fields, values, member):
    return physical(code, dbf(fields, ((b" ", values),)), member=member)


def test_form134_dictionary_and_bank_metadata_cannot_become_numerical_observations():
    data = _physical("134", (("REGN", "N", 4, 0), ("C1", "C", 15, 0),
        ("C3", "N", 16, 0)), (b"1000", b"U104.2.2.1", b"123"), "134D.dbf")
    nomenclature = _physical("134", (("C1", "C", 15, 0), ("C2_1", "C", 20, 0),
        ("C2_2", "C", 20, 0)), (b"U104.2.2.1", b"published label", b"other label"), "134N.dbf")
    banks = _physical("134", (("REGN", "N", 4, 0), ("NAME_B", "C", 20, 0),
        ("NAME_B_SH", "C", 20, 0), ("DT", "D", 8, 0)),
        (b"1000", b"Bank label", b"Bank", b"20120801"), "134B.dbf")
    result = command("134", "table.extract", {"physical": (nomenclature, data, banks)},
        issue_id=DAY)["tables"]
    assert result.tables == (data,)
    assert result.metadata["all_members"] == tuple(x.material.identity for x in (nomenclature, data, banks))
    dataset = command("134", "table.interpret", {"tables": result}, issue_id=DAY,
        period=DAY, unit="RUB", scale=1000)["dataset"]
    assert len(dataset.rows) == 1
    assert dataset.rows[0]["source_code"] == "U104.2.2.1"
    assert dataset.rows[0]["value"] == Decimal(123)
    with pytest.raises(ValueError, match="requires_publisher_evidence"):
        calculate("134", dataset)


def test_form803_participant_fields_cannot_substitute_consolidated_adjustments():
    consolidated = _physical("803", (("REGN_GKO", "N", 4, 0), ("RAZDEL", "C", 3, 0),
        ("STR", "C", 5, 0), ("KORR_P", "N", 16, 0), ("KORR_M", "N", 16, 0),
        ("VSEGO", "N", 16, 0)), (b"1000", b"1", b"0012", b"2", b"1", b"10"), "PK803.dbf")
    participant = _physical("803", (("REGN_GKO", "N", 4, 0), ("NUMERIK", "C", 5, 0),
        ("TIP_UCH", "C", 1, 0), ("RAZDEL", "C", 3, 0), ("STR", "C", 5, 0),
        ("SUM", "N", 16, 0)), (b"1000", b"0012", b"1", b"1", b"0012", b"999"), "PF803.dbf")
    result = command("803", "table.extract", {"physical": (participant, consolidated)},
        issue_id=DAY)["tables"]
    assert result.tables == (consolidated,)
    dataset = command("803", "table.interpret", {"tables": result}, issue_id=DAY,
        period=("2026-01-01", "2026-03-31"), unit="RUB", scale=1000)["dataset"]
    assert {row["subject_namespace"] for row in dataset.rows} == {"cbr.banking_group.registration"}
    assert {row["measure"] for row in dataset.rows} == {"KORR_P", "KORR_M", "VSEGO"}
    assert {row["value"] for row in dataset.rows} == {Decimal(1), Decimal(2), Decimal(10)}
    with pytest.raises(ValueError, match="form_fields_unsupported"):
        command("803", "table.extract", {"physical": participant}, issue_id=DAY)
    with pytest.raises(ValueError, match="requires_publisher_evidence"):
        calculate("803", dataset)
