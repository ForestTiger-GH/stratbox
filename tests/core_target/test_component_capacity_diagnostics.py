"""SDK acceptance budget refusals retain their declared primary diagnosis."""
import pytest

from stratbox.actions.catalog import ActionCatalog, DomainCatalog
from stratbox.actions.model import CommandDefinition, MethodRef, PortContract, ReuseContract
from stratbox.core.execution.acceptance.components import MAX_COMPONENT_NODES
from stratbox.sdk import StrategyBox
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.source_context import SourceCoordinate, SourceUse


def produce(inputs, settings, context):
    if inputs['mode'] == 'components':
        return {'value': tuple(range(MAX_COMPONENT_NODES + 1))}
    if inputs['mode'] == 'source_uses':
        uses = tuple(SourceUse(SourceCoordinate('fixture.source.' + str(index)))
            for index in range(10001))
        return {'value': Material(b'bounded source metadata', source_uses=uses)}
    return {'value': (1, 2)}


@pytest.mark.parametrize(('mode', 'code'), (
    ('components', 'value.input_metadata_limit'),
    ('source_uses', 'value.source_metadata_limit'),
))
def test_sdk_metadata_capacity_refusal_keeps_primary_error_and_releases_candidate(mode, code):
    command = CommandDefinition('command.fixture.component_capacity',
        inputs={'source': PortContract('material', Material), 'mode': PortContract('text', str)},
        outputs={'value': PortContract('value')}, method=MethodRef(__name__ + ':produce'),
        reuse=ReuseContract(shareable=False, completed=False))
    source = Material(b'source', source_uses=(SourceUse(SourceCoordinate('fixture.source')),))
    with StrategyBox(catalog=ActionCatalog({command.id: command}), domains=DomainCatalog({}),
            build_identity='component-capacity-diagnostics') as box:
        with box.invoke(command.id, inputs={'source': source, 'mode': mode}) as result:
            assert result.outcome == 'failed' and not result.outputs
            assert code in result.diagnostic_codes
            assert 'diagnostic.contract_violation' not in result.diagnostic_codes
            facts = box.session.journal.read(run_id=result.run_id)
            assert sum(fact.kind == 'work.started' for fact in facts) == 1
            assert not any(fact.kind == 'acceptance.committed' for fact in facts)
        state = box.session.value_statistics()
        assert all(state[key] == 0 for key in ('owners', 'live_values', 'resident_bytes', 'working_bytes'))
        with box.invoke(command.id, inputs={'source': source, 'mode': 'small'}) as following:
            following.require()
            assert following.output() == (1, 2)
