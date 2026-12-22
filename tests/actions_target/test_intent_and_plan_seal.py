"""Goals and validated graph identities remain separate from runtime attempts."""
from dataclasses import replace
import math

import pytest

from stratbox.actions.catalog import ActionCatalog, DomainCatalog
from stratbox.actions.model import (AccessRequirement, CommandDefinition, MethodRef, PortContract,
    OperationDefinition, GraphBody, Call, DispatchCall, InputRef, MapCall, OutputRef, AcceptanceContract)
from stratbox.actions.model.parameters import ParameterContract
from stratbox.actions.model.invocation import ExecutionConstraints
from stratbox.actions.plan.seal import plan_identity, seal_plan, verify_plan
from stratbox.actions.preparation.requests import InvocationRequest
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.sdk import StrategyBox


def echo(inputs, settings, context):
    return {'value': inputs['value']}


def box_for(parameters=None, domains=None, *, access=(), control='call'):
    command = CommandDefinition('command.test.intent', inputs={'value': PortContract('value')},
        outputs={'value': PortContract('value')}, method=MethodRef(__name__ + ':echo'),
        parameters=parameters or {}, optional_providers=frozenset(item.role for item in access),
        access_requirements=access)
    if control == 'map':
        step = MapCall('echo', command.id, (1,), item_input='value', output_port='value')
        output = OutputRef('echo', 'items')
    elif control == 'dispatch':
        step = DispatchCall('echo', 'selected.csv', {'file': command.id},
            input_name='value', output_port='value', selector_kind='acquisition_kind')
        output = OutputRef('echo', 'value')
    else:
        step = Call('echo', command.id, {'value': InputRef('value')})
        output = OutputRef('echo', 'value')
    operation = OperationDefinition('operation.test.intent', inputs=command.inputs, outputs=command.outputs,
        body=GraphBody((step,), {'value': output}))
    return StrategyBox(catalog=ActionCatalog({value.id: value for value in (command, operation)}),
                       domains=domains if domains is not None else DomainCatalog({}))


def test_effective_defaults_produce_same_goal_and_independent_runs():
    with box_for({'scale': ParameterContract(int, default=2)}) as box:
        first = box.intent('command.test.intent', inputs={'value': 7})
        second = box.intent(InvocationRequest('command.test.intent', {'value': 7}, {'scale': 2}))
        assert first.intent_id == second.intent_id
        assert first.request.parameters['scale'] == 2
        plan = box.prepare(first)
        assert plan.intent_id == first.intent_id and plan.catalog_identity == box.snapshot.identity
        with box.run(plan) as left, box.run(plan) as right:
            assert left.run_id != right.run_id and left.output() == right.output() == 7
        assert box.prepare(first).fingerprint == plan.fingerprint


def test_relative_selection_anchor_is_frozen_per_intent_without_discovery():
    with box_for({'selection': ParameterContract(str, default='latest')}) as box:
        first = box.intent('command.test.intent', inputs={'value': 7})
        later = box.intent('command.test.intent', inputs={'value': 7})
        assert first.anchor and later.anchor and first.anchor != later.anchor
        assert first.intent_id != later.intent_id
        assert box.prepare(first).intent_id == first.intent_id
        assert box.intent(first) is first
        assert box._session is None


def test_latest_date_axis_is_bounded_by_the_same_explicit_anchor_on_reprepare():
    from datetime import date
    from stratbox.shared.data.selection import IssueQuery
    query = IssueQuery(mode='latest', date_axis='publication_date')
    with box_for({'query': ParameterContract(IssueQuery, default=query)}) as box:
        intent = box.intent('command.test.intent', inputs={'value': 1},
            anchor='2026-03-17T12:30:00+00:00')
        normalized = intent.request.parameters['query']
        assert normalized.date_to == date(2026, 3, 17)
        assert query.date_to is None and intent.deferred_selection
        first, second = box.prepare(intent), box.prepare(intent)
        assert first.fingerprint == second.fingerprint
        assert first.selection_anchor == intent.anchor and first.deferred_selection
        assert box._session is None


def test_ordinary_latest_literal_and_explicit_issue_name_do_not_create_a_time_anchor():
    from stratbox.shared.data.selection import IssueQuery
    with box_for({'destination': ParameterContract(str, default='latest'),
            'query': ParameterContract(IssueQuery, default=IssueQuery(mode='exact', issues=('latest',)))}) as box:
        first = box.intent('command.test.intent', inputs={'value': 1})
        second = box.intent('command.test.intent', inputs={'value': 1})
        assert first.intent_id == second.intent_id
        assert first.anchor is None and not first.deferred_selection


@pytest.mark.parametrize('issue_model,axis', (
    ('dated', 'issue_id'), ('publisher', 'issue_id'), ('dated', 'issue_order'),
))
def test_dated_publication_metadata_does_not_invent_calendar_day_issue_semantics(issue_model, axis):
    from stratbox.actions.model.domains import DomainSpec, PublicationSpec, SeriesSpec
    from stratbox.shared.data.selection import IssueQuery
    publication = PublicationSpec('test.publication', issue_model=issue_model, publisher_id='test')
    series = SeriesSpec('test.series', publication, {}, {})
    domains = DomainCatalog({'test': DomainSpec('test', {}, {series.id: series}, {})})
    query = IssueQuery(mode='latest', date_axis=axis)
    with box_for({'query': ParameterContract(IssueQuery, default=query)}, domains=domains) as box:
        intent = box.intent('command.test.intent', inputs={'value': 1}, target=series.id,
            anchor='2026-03-17T12:30:00+00:00')
        assert intent.request.parameters['query'].date_to is None
        assert intent.deferred_selection and box.intent(intent) is intent


def test_omitted_and_empty_outputs_and_effect_constraints_have_distinct_intents():
    with box_for() as box:
        original = box.intent('command.test.intent', inputs={'value': 1})
        empty = box.intent('command.test.intent', inputs={'value': 1}, outputs=())
        restricted = box.intent('command.test.intent', inputs={'value': 1},
            constraints=ExecutionConstraints(allowed_effects=frozenset()))
        assert len({original.intent_id, empty.intent_id, restricted.intent_id}) == 3


def test_runtime_input_identity_preserves_ieee_values():
    with box_for() as box:
        values = (float('nan'), float('inf'), -0.0)
        intent = box.intent('command.test.intent', inputs={'value': values})
        with box.run(box.prepare(intent)) as result:
            output = result.output()
            assert math.isnan(output[0]) and output[1] == float('inf')
            assert math.copysign(1, output[2]) < 0


def test_scope_acceptance_and_output_changes_require_a_new_seal():
    with box_for() as box:
        plan = box.prepare('operation.test.intent', inputs={'value': 2})
        scope = plan.scopes[0]
        modified = replace(plan, scopes=(replace(scope, acceptance=AcceptanceContract(partial_allowed=True)),
                                        *plan.scopes[1:]))
        with pytest.raises(ValueError, match='identity_mismatch'):
            verify_plan(modified)
        sealed = seal_plan(modified)
        assert sealed.fingerprint != plan.fingerprint
        assert verify_plan(sealed) == sealed
        with pytest.raises(ExecutionFailure, match='identity_mismatch'):
            box.run(modified)
        changed_outputs = seal_plan(replace(plan, outputs={}))
        assert changed_outputs.fingerprint != plan.fingerprint


def test_foreign_build_is_rejected_before_journal_admission():
    with box_for() as box:
        plan = seal_plan(replace(box.prepare('command.test.intent', inputs={'value': 2}), build_identity='foreign'))
        with pytest.raises(ExecutionFailure, match='build_mismatch'):
            box.run(plan)
        assert not box.session.journal.read()


def test_mutated_scientific_input_cannot_reuse_an_old_plan_identity():
    import numpy as np
    with box_for() as box:
        plan = box.prepare('command.test.intent', inputs={'value': np.array([1, 2])})
        plan.tasks[0].inputs['value'][0] = 3
        with pytest.raises(ExecutionFailure, match='identity_mismatch'):
            box.run(plan)


def test_operation_order_is_canonical_but_operation_and_requiredness_change_identity():
    read = AccessRequirement('filestore', 'read')
    scope = AccessRequirement('filestore', 'scope')
    with box_for(access=(read, scope)) as first, box_for(access=(scope, read)) as second:
        initial = first.prepare('command.test.intent', inputs={'value': 2})
        same = second.prepare('command.test.intent', inputs={'value': 2})
        from stratbox.actions.plan.models import PLAN_SCHEMA_EPOCH
        assert initial.schema_epoch == PLAN_SCHEMA_EPOCH and initial.fingerprint == same.fingerprint
        task, = initial.tasks
        assert task.command.access_requirements == (read, scope)
        changed = (
            (replace(read, required=False), scope),
            (replace(read, operation='enumerate'), scope),
        )
        for declarations in changed:
            altered = replace(initial, tasks=(replace(task, command=replace(
                task.command, access_requirements=declarations)),))
            with pytest.raises(ValueError, match='plan.identity_mismatch'):
                verify_plan(altered)
            assert seal_plan(altered).fingerprint != initial.fingerprint
        with pytest.raises(ValueError, match='plan.schema_mismatch'):
            seal_plan(replace(initial, schema_epoch=3))


@pytest.mark.parametrize('control', ('call', 'map', 'dispatch'))
def test_changed_command_access_cannot_be_readmitted_with_a_new_seal(control):
    with box_for(access=(AccessRequirement('filestore', 'read'),), control=control) as box:
        plan = box.prepare('operation.test.intent', inputs={'value': 2})

        def altered_leaf(owner):
            task, = owner.tasks
            command = replace(task.command, access_requirements=(AccessRequirement('filestore', 'enumerate'),))
            return replace(owner, tasks=(replace(task, command=command),))

        if control == 'call':
            altered = altered_leaf(plan)
        else:
            task, = plan.tasks
            update = ({'template': altered_leaf(task.template)} if control == 'map' else
                      {'alternatives': {'file': altered_leaf(task.alternatives['file'])}})
            altered = replace(plan, tasks=(replace(task, **update),))
        sealed = seal_plan(altered)
        assert verify_plan(sealed) == sealed
        with pytest.raises(ExecutionFailure, match='plan.catalog_mismatch'):
            box.run(sealed)
        assert not box.session.journal.read()


def test_direct_execution_rejects_noncanonical_access_after_snapshot():
    requirements = AccessRequirement('filestore', 'read'), AccessRequirement('filestore', 'scope')
    with box_for(access=requirements) as box:
        initial = box.prepare('command.test.intent', inputs={'value': 2})
        object.__setattr__(initial.tasks[0].command, 'access_requirements', tuple(reversed(requirements)))
        altered = replace(initial, fingerprint=plan_identity(initial))
        with pytest.raises(ExecutionFailure, match='definition.invalid_access_requirements'):
            box.session.run(altered)
        assert not box.session.journal.read()
