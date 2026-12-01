"""Source-change construction refuses ordinary unqualified accepted values."""
import pytest

from stratbox.sdk import StrategyBox


def test_accepted_value_without_source_attribution_cannot_mint_source_change():
    with StrategyBox() as box:
        result = box.invoke('command.value.encode', inputs={'value': {'value': 1}})
        assert result.outcome == 'succeeded', result.diagnostic_codes
        reference = result.accepted_use('representation')
        before = box.evidence.knowledge_cut()
        with pytest.raises(ValueError, match='source.change_asset_unproved'):
            box.evidence.source_change(previous_ref=None, candidate_ref=reference)
        assert box.evidence.knowledge_cut() == before


def test_builder_budget_and_exact_reference_are_required_before_comparison():
    with StrategyBox() as box:
        with pytest.raises(ValueError, match='source.change_budget_invalid'):
            box.evidence.source_change(None, None, max_bytes=0)
        with pytest.raises(ValueError, match='source.change_reference_invalid'):
            box.evidence.source_change(None, None)
