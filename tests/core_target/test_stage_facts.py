"""Action functions and admitted data stages survive immutable journal replay."""
import pytest

from stratbox.actions.catalog import ActionCatalog, DomainCatalog, standard_action_catalog
from stratbox.actions.model import CommandDefinition, MethodRef, PortContract
from stratbox.actions.preparation import prepare
from stratbox.core.execution.service import ExecutionService
from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.core.observability.projections.source_state import project_page


def number(inputs, settings, context):
    return {'value': 7}


def test_authored_stage_distinguishes_function_from_family_and_data():
    from stratbox.actions.route.stages import STAGES
    catalog = standard_action_catalog()
    decode = catalog.get('command.workbook.decode')
    assert decode.action_stage == 'decode'
    assert decode.data_stages == {'physical': 'physical'}
    assert decode.id in STAGES['decode']
    assert catalog.get('command.observations.validate').action_stage == 'validate'
    for stage, identifiers in STAGES.items():
        assert all(catalog.get(identifier).action_stage == stage for identifier in identifiers)


@pytest.mark.parametrize('metadata,code', (
    ({'action_stage': 'workbook'}, 'definition.invalid_action_stage'),
    ({'data_stages': {'value': 'imaginary'}}, 'definition.invalid_data_stage'),
    ({'data_stages': {'absent': 'physical'}}, 'definition.unknown_stage_output'),
))
def test_invalid_stage_declarations_fail_at_authoring(metadata, code):
    with pytest.raises(ValueError, match=code):
        CommandDefinition('command.fixture.stage', outputs={'value': PortContract('integer', int)},
            method=MethodRef(__name__ + ':number'), **metadata)


def test_custom_bound_stage_is_written_on_command_and_scope_facts():
    command = CommandDefinition('command.fixture.stage',
        outputs={'value': PortContract('integer', int)}, method=MethodRef(__name__ + ':number'),
        action_stage='calculate', data_stages={'value': 'calculation'})
    plan = prepare(command.id, catalog=ActionCatalog({command.id: command}),
        domains=DomainCatalog({}), build_identity='stage-fact-test')
    with ExecutionService(build_identity='stage-fact-test') as service:
        with service.run(plan) as result:
            assert result.outcome == 'succeeded'
            outputs = [record for fact in service.journal.read()
                if fact.kind == 'acceptance.committed' and fact.data.get('action_id') == command.id
                for record in service.evidence.acceptance_records(fact)]
            assert outputs
            assert all(record['data_stage'] == 'calculation' for record in outputs)
            assert all(record['action_stage'] == 'calculate' for record in outputs)
            assert all(record['catalog_identity'] == plan.catalog_identity for record in outputs)


def test_replay_uses_fact_stage_without_consulting_another_catalog(monkeypatch):
    import stratbox.actions.catalog
    def unavailable():
        raise AssertionError('Replay must not resolve current action definitions')
    monkeypatch.setattr(stratbox.actions.catalog, 'standard_action_catalog', unavailable)
    journal = StateEvidenceStore.memory()
    common = {'accepted_value_id': 'accepted', 'value_identity': 'value',
        'source_id': 'fixture', 'processing_basis': ('basis',), 'persistent': False,
        'producer_authority': 'none'}
    journal.acceptance.commit_acceptance(commit_id='one', run_id='run', command_id='command.custom.decode',
        records=({**common, 'output_name': 'value', 'data_stage': 'physical',
            'producer_action_id': 'command.custom.decode'},))
    journal.acceptance.commit_acceptance(commit_id='two', run_id='run', command_id='command.workbook.decode',
        records=({**common, 'output_name': 'physical', 'accepted_value_id': 'unqualified',
            'producer_action_id': 'command.workbook.decode'},))
    records = project_page(journal.journal.read_page(), journal.evidence).results
    records = tuple(record for record in records if record.stage is not None)
    assert len(records) == 1
    assert records[0].stage == 'physical' and records[0].accepted_value_id == 'accepted'
