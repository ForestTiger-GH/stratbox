"""The same regional source projection can start from XLSX or a retained flake."""
from dataclasses import replace

import pandas as pd
import pytest

from stratbox.shared.evidence import SourcePayload
from stratbox.domains.russia.cbr.methods.tables.corporate_lending.industry.contracts import IndustrySelection
from stratbox.domains.russia.cbr.methods.tables.corporate_lending.debt.parser import parse_cbr_0105a_debt_corp_excel_bytes
from stratbox.domains.russia.cbr.common.contracts import SourceContentEvidence
from stratbox.shared.data.tables import table_identity
from stratbox.shared.evidence import UsedInputReceipt
from stratbox.domains.russia.cbr.calculations.sors.inputs.dependencies import original_input
from stratbox.domains.russia.cbr.calculations.sors.publication import RoundingPolicy
from stratbox.domains.russia.cbr.calculations.sors.inputs.regional_traditional import parse_regional_traditional
from stratbox.domains.russia.cbr.calculations.sors.inputs.regional_traditional import regional_traditional_from_flake

from test_cbr_industries_0105a_debt_corp import _workbook_bytes


def _parse(selection=IndustrySelection()):
    content = _workbook_bytes(report_date="01.02.2019", kemerovo_name="Кемеровская область")
    parsed = parse_cbr_0105a_debt_corp_excel_bytes(content,
        source_name="01_05_A_Debt_corp_20190201.xlsx", selection=selection)
    parsed = replace(parsed, evidence=SourceContentEvidence(table_identity((("stream",parsed.df_stream),)),
        (UsedInputReceipt.for_payload(SourcePayload(content, source_id=parsed.source_id),"source_workbook"),)))
    return content, parsed


def test_retained_debt_flake_matches_direct_sors_source_projection():
    content, parsed = _parse()
    from stratbox.domains.russia.cbr.codecs import encode as value_encode, decode as value_decode
    from types import SimpleNamespace
    context = SimpleNamespace(parameters={}, checkpoint=lambda: None)
    encoded = value_encode({"value": parsed}, None, context)["representation"]
    retained = value_decode({"representation": encoded}, None, context)["value"]
    original = [receipt.identity for receipt in retained.evidence.inputs
                if receipt.identity.sha256 == parsed.source_sha256]
    assert len(original) == 1 and original[0].size == len(content)
    reused = original_input(retained, "01_05_A")
    assert reused.identity == SourcePayload(content).identity
    assert reused.source_id == parsed.source_id
    assert reused.role == "01_05_A" and reused.availability == "reference_only"
    for step in (1.0, 0.1):
        policy = RoundingPolicy(step=step)
        direct = parse_regional_traditional(SourcePayload(content, source_id=parsed.source_id), "2019-02-01", policy)
        replayed = regional_traditional_from_flake(retained, "2019-02-01", policy)
        for expected, actual in zip(direct, replayed, strict=True):
            pd.testing.assert_frame_equal(expected, actual)
        assert set(replayed[0]["source_sha256"].dropna()) == {parsed.source_sha256}


def test_sors_rejects_partial_edited_and_wrong_date_flakes():
    _, partial = _parse(IndustrySelection(("total",)))
    with pytest.raises(ValueError, match="incomplete"):
        regional_traditional_from_flake(partial, "2019-02-01", RoundingPolicy())
    _, complete = _parse()
    with pytest.raises(ValueError) as wrong_date:
        regional_traditional_from_flake(complete, "2019-03-01", RoundingPolicy())
    assert wrong_date.value.code == 'sors.source_regional_date'
    assert dict(wrong_date.value.context) == {
        'actual_date': '2019-02-01', 'expected_date': '2019-03-01'}
    changed = replace(complete, df_stream=complete.df_stream.copy())
    changed.df_stream.loc[0, "value"] = 999.0
    with pytest.raises(ValueError, match="identity_mismatch"):
        regional_traditional_from_flake(changed, "2019-02-01", RoundingPolicy())
    with pytest.raises(ValueError, match="policy_invalid"):
        regional_traditional_from_flake(complete, "2019-02-01", RoundingPolicy(step=float("inf")))
