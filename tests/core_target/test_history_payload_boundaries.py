"""Large scientific histories retain bounded control metadata and exact evidence."""

import pytest

from stratbox.actions.model import PortContract
from stratbox.actions.model.contracts import canonical_input_refs
from stratbox.core.execution.contracts import ExecutionSettings
from stratbox.core.execution.values.owned import OwnedValues, input_values
from stratbox.sdk import StrategyBox
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.portable import restore_tree
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.history import HistoryLimits, RevisionDecision, RevisionDecisions, RevisionPolicy
from stratbox.shared.data.source_context import SourceCoordinate, SourceUse
from stratbox.shared.errors import StratboxValueError, standard_error_catalog


def test_fifty_eight_issue_history_accepts_more_than_ten_thousand_decisions():
    issues = tuple(f'{2020 + index // 12:04d}-{index % 12 + 1:02d}-01' for index in range(58))
    datasets = tuple(SourceDataset('fixture.history', tuple(
        {'period': issue[:7], 'subject': f'region-{index}', 'metric': 'x', 'value': index}
        for index in range(175)), {}, issue, assessment=Assessment('complete'),
        source_uses=(SourceUse(SourceCoordinate('fixture.history', issue)),)) for issue in issues)
    with StrategyBox(settings=ExecutionSettings(max_retained_bytes=2 * 1024**3)) as box:
        with box.invoke('operation.observations.history', inputs={
                'datasets': datasets, 'policy': RevisionPolicy(expected_issues=issues)}) as result:
            result.require()
            history, decisions = result.output('dataset'), result.output('decisions')
            assert len(history.rows) == len(decisions) == 58 * 175
            assert isinstance(decisions, RevisionDecisions)
            assert decisions.items == history.history_membership.revisions
            assert history.assessment.complete
            assert len(history.source_uses) == 58
            assert tuple(input_values((decisions,))) == (decisions,)
            assert not canonical_input_refs(decisions, PortContract('revision_decisions', RevisionDecisions))
            assert restore_tree(canonical_tree(decisions)) == decisions
            assert result.accepted_use('decisions').value_identity
        stats = box.session.value_statistics()
        assert stats['working_bytes'] == 0


def test_revision_payload_preserves_its_own_coordinate_bound():
    decisions = tuple(RevisionDecision(f'coordinate.{index}', (), rule='unavailable') for index in range(3))
    with pytest.raises(StratboxValueError, match='history.coordinate_limit'):
        RevisionDecisions(decisions, HistoryLimits(max_coordinates=2))
    with pytest.raises(StratboxValueError, match='history.revision_decision_invalid'):
        RevisionDecisions((decisions[0], decisions[0]))
    with pytest.raises(StratboxValueError, match='history.typed_ledger_required'):
        RevisionDecisions((object(),))


@pytest.mark.parametrize('walk', (
    lambda value: tuple(input_values((value,), max_nodes=10)),
    lambda value: canonical_input_refs(value, PortContract('control'), max_nodes=10),
))
def test_control_metadata_limit_has_measured_context(walk):
    with pytest.raises(StratboxValueError) as caught:
        walk(tuple(f'member.{index}' for index in range(11)))
    error = caught.value
    assert error.code == 'value.input_metadata_limit'
    assert error.context['dimension'] == 'nodes'
    assert error.context['current'] == 11
    assert error.context['limit'] == 10
    assert error.context['path'].startswith('input.')
    standard_error_catalog().get(error.code).validate_context(error.context)


def test_owned_memory_high_water_survives_release_and_counts_overlapping_work():
    values = OwnedValues(max_bytes=1024**2)
    values.seal(b'first payload', 'first')
    resident = values.resident_bytes
    values.reserve_working('worker', 500)
    assert values.peak_resident_bytes == resident
    assert values.peak_working_bytes == 500
    assert values.peak_owned_bytes == resident + 500
    values.release('first')
    values.release_working('worker')
    assert values.resident_bytes == values.working_bytes == 0
    assert values.peak_owned_bytes == resident + 500


def test_deep_control_walk_has_a_bounded_diagnostic_path():
    value = 'leaf'
    for _ in range(1000):
        value = (value,)
    with pytest.raises(StratboxValueError) as caught:
        tuple(input_values((value,), max_nodes=150))
    error = caught.value
    assert error.context['current'] == 151 and error.context['limit'] == 150
    assert len(error.context['path']) <= 192
    standard_error_catalog().get(error.code).validate_context(error.context)
