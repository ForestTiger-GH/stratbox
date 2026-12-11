from dataclasses import replace

import pytest

from stratbox.actions.catalog import ActionCatalog, DomainCatalog
from stratbox.actions.model import CommandDefinition, FulfillmentRule, MethodRef, PortContract
from stratbox.actions.plan.seal import seal_plan
from stratbox.sdk import StrategyBox
from stratbox.shared.data.expectations import CoverageObservation, ExpectationSet, member_key
from stratbox.shared.errors.failures import ExecutionFailure


ACTION = 'command.test.fulfill'
MEMBERS = tuple(member_key('issue', 'test', month) for month in ('2026-01', '2026-02', '2026-03'))
EXPECTATION = ExpectationSet('test', 'selected-months-v1', MEMBERS, closed=True)


def produce(inputs, settings, context):
    return {'witness': inputs['observed'], 'product': 42}


def catalog(policy):
    definition = CommandDefinition(ACTION,
        method=MethodRef(f'{__name__}:produce'), inputs={
            'expected': PortContract('expectation', ExpectationSet),
            'observed': PortContract('observation', CoverageObservation)},
        outputs={'witness': PortContract('observation', CoverageObservation),
                 'product': PortContract('integer', int)},
        fulfillment=(FulfillmentRule('months', 'accepted', 'expected', 'witness',
                                    policy, ('product',) if policy != 'report' else ()),))
    return ActionCatalog({ACTION: definition})


@pytest.mark.parametrize(('policy', 'closed', 'status', 'outcome', 'product'), [
    ('report', False, 'unknown', 'succeeded', True),
    ('require_complete', False, 'unknown', 'failed', False),
    ('require_complete', True, 'partial', 'failed', False),
    ('allow_known_partial', True, 'partial', 'partial', True),
])
def test_one_confirmed_record_controls_only_the_declared_port(policy, closed, status, outcome, product):
    with StrategyBox(catalog=catalog(policy), domains=DomainCatalog({})) as box:
        with box.invoke(ACTION, inputs={'expected': EXPECTATION,
                'observed': CoverageObservation((MEMBERS[0], MEMBERS[2]), closed)},
                outputs=('product',)) as result:
            assert result.outcome == outcome
            assert ('product' in result.outputs) == product
            assert 'witness' not in result.outputs
            live = result.fulfillment()
            historical = box.evidence.fulfillment(result.run_id, scope_id='root')
            assert live.records == historical.records
            assert live.publication_refs == historical.publication_refs
            record, = live.records
            assert record.status == status
            assert record.execution_outcome == outcome
            assert record.coverage.counts.satisfied == 2
            assert record.coverage.counts.missing == int(closed)
            assert record.coverage.counts.not_observed == int(not closed)
            assert len(record.witnesses) == 1
            assert box.evidence.accepted(record.witnesses[0])['output_name'] == 'witness'


def test_rule_removal_cannot_be_authorized_by_resealing():
    with StrategyBox(catalog=catalog("require_complete"), domains=DomainCatalog({})) as box:
        plan = box.prepare(ACTION, inputs={'expected': EXPECTATION,
            'observed': CoverageObservation(MEMBERS, True)})
        altered = seal_plan(replace(plan, scopes=(replace(plan.scopes[0], fulfillment=()),)))
        with pytest.raises(ExecutionFailure, match='catalog'):
            box.submit(altered)


def test_forwarded_port_cannot_escape_child_fulfillment():
    from stratbox.actions.model import Call, GraphBody, InputRef, OperationDefinition, OutputRef

    base = catalog('require_complete')
    command = base.get(ACTION)
    outer = OperationDefinition('operation.test.forward_fulfillment',
        inputs=command.inputs, outputs={'product': command.outputs['product']},
        body=GraphBody((Call('checked', ACTION,
            inputs={name: InputRef(name) for name in command.inputs}),),
            outputs={'product': OutputRef('checked', 'product')}))
    with StrategyBox(catalog=ActionCatalog({ACTION: command, outer.id: outer}), domains=DomainCatalog({})) as box:
        with box.invoke(outer.id, inputs={'expected': EXPECTATION,
                'observed': CoverageObservation((MEMBERS[0], MEMBERS[2]), True)}) as result:
            assert result.outcome == 'failed'
            assert 'product' not in result.outputs
            assert result.fulfillment().records[0].status == 'partial'
        with box.invoke(outer.id, inputs={'expected': EXPECTATION,
                'observed': CoverageObservation(MEMBERS, True)}) as result:
            assert result.outcome == 'succeeded'
            assert result.output('product') == 42


def test_cold_history_pages_keep_cut_and_publication_reference(tmp_path):
    from stratbox.core.storage.evidence.store import StateEvidenceStore

    command = catalog('report').get(ACTION)
    two_rules = replace(command, fulfillment=(*command.fulfillment,
        replace(command.fulfillment[0], id='second_phase', phase='validated')))
    settings = {'catalog': ActionCatalog({ACTION: two_rules}), 'domains': DomainCatalog({})}
    with StateEvidenceStore.open(tmp_path) as store, StrategyBox(store=store, **settings) as box:
        with box.invoke(ACTION, inputs={'expected': EXPECTATION,
                'observed': CoverageObservation(MEMBERS, True)}) as result:
            run_id, expected = result.run_id, result.fulfillment()
            first = box.evidence.fulfillment(run_id, limit=1)
            assert first.next_cursor
            assert first.records == expected.records[:1]
    with StateEvidenceStore.open(tmp_path) as store, StrategyBox(store=store, **settings) as box:
        second = box.evidence.fulfillment(run_id, limit=1, cursor=first.next_cursor)
        assert second.records == expected.records[1:]
        assert second.publication_refs == first.publication_refs == expected.publication_refs
        assert second.next_cursor is None
        with pytest.raises(ValueError, match='cursor_invalid'):
            box.evidence.fulfillment(run_id, cursor=first.next_cursor, scope_id='different_scope')
