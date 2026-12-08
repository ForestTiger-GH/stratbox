"""Reuse follows actual content, interpretation, method and observation policy."""
from dataclasses import replace
from threading import Event
import pytest

from stratbox.actions.catalog import ActionCatalog, DomainCatalog
from stratbox.actions.model import (
    CalculationSpec, CommandDefinition, CommandSpec, DomainSpec, MethodRef, PortContract, ReuseContract, WorkDependency,
)
from stratbox.actions.preparation import prepare
from stratbox.actions.preparation.binding import bind_command
from stratbox.actions.plan.models import BoundCommand, CommandTask, PreparedPlan, ValueRef
from stratbox.actions.plan.seal import seal_plan, verify_seal
from stratbox.actions.model.immutable import fingerprint
from stratbox.core.execution.service import ExecutionService
from stratbox.core.execution.contracts import ExecutionSettings
from stratbox.shared.data.products import EncodedProduct
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.source_context import SourceCoordinate, SourceUse
from stratbox.shared.identity import ByteIdentity

CALLS=[]
ENTERED=Event()
RELEASE=Event()
FACTOR = 2


def observe(inputs,settings,context):
    CALLS.append(inputs['value'])
    return {'value':inputs['value']}


def blocked(inputs,settings,context):
    CALLS.append(inputs['value'])
    ENTERED.set()
    assert RELEASE.wait(3)
    return {'value':inputs['value']}


def definition(handler='observe',reuse=None):
    return CommandDefinition('command.test.observe',inputs={'value':PortContract('value')},
        outputs={'value':PortContract('value')},method=MethodRef(__name__+':'+handler, work_dependencies=()),
        reuse=reuse if reuse is not None else ReuseContract.deterministic_work(completed=True))


def test_completed_false_still_joins_inflight_work_then_reexecutes_after_completion():
    CALLS.clear();ENTERED.clear();RELEASE.clear()
    command=definition('blocked',ReuseContract.deterministic_work())
    catalog=ActionCatalog({command.id:command})
    plan=prepare(command.id,inputs={'value':3},catalog=catalog)
    with ExecutionService(settings=ExecutionSettings(max_workers=1)) as service:
        first=service.submit(plan,timeout=4)
        assert ENTERED.wait(2)
        second=service.submit(plan,timeout=4)
        # Inspect admission under the coordinator lock before releasing producer.
        from time import monotonic
        deadline=monotonic()+2
        while not second.snapshot()['tasks']['root']=='waiting_shared' and monotonic()<deadline:
            Event().wait(.002)
        assert second.snapshot()['tasks']['root']=='waiting_shared'
        RELEASE.set()
        assert first.result(3).output()==second.result(3).output()==3
        assert len(CALLS)==1
        assert service.run(plan,timeout=3).output()==3
        assert len(CALLS)==2


def test_equal_bytes_with_distinct_media_or_semantic_descriptors_do_not_share():
    CALLS.clear()
    command=definition();catalog=ActionCatalog({command.id:command})
    values=(EncodedProduct(b'1','application/json',descriptor={'schema':'number'}),
            EncodedProduct(b'1','text/csv',descriptor={'schema':'cell'}))
    with ExecutionService() as service:
        for value in values:
            assert service.run(prepare(command.id,inputs={'value':value},catalog=catalog),timeout=3).outcome=='succeeded'
    assert len(CALLS)==2


def test_exact_qualified_source_uses_remain_consumer_significant():
    CALLS.clear()
    command=definition();catalog=ActionCatalog({command.id:command})
    def value(issue,group):
        use=SourceUse(SourceCoordinate('A','family',group,issue,material_identity=ByteIdentity.of(b'same')),
            'operand','domain_validated')
        return SourceDataset('A',({'value':1},),source_uses=(use,))
    with ExecutionService() as service:
        for supplied in (value('2026-10-01','first'),value('2026-11-01','second')):
            assert service.run(prepare(command.id,inputs={'value':supplied},catalog=catalog),timeout=3).outcome=='succeeded'
    assert len(CALLS)==2


def test_prepared_identity_binds_actual_settings_order_multiplicity_and_code_basis():
    command=definition();catalog=ActionCatalog({command.id:command})
    first=prepare(command.id,inputs={'value':(1,2,1)},catalog=catalog,build_identity='build-A')
    reordered=prepare(command.id,inputs={'value':(1,1,2)},catalog=catalog,build_identity='build-A')
    other_build=prepare(command.id,inputs={'value':(1,2,1)},catalog=catalog,build_identity='build-B')
    domains=DomainCatalog({'test':DomainSpec('test',{}, {},calculations={'test.calc':CalculationSpec('test.calc',{},settings={'factor':2})})})
    specified=prepare(command.id,inputs={'value':(1,2,1)},catalog=catalog,domains=domains,target='test.calc',build_identity='build-A')
    other_method=replace(command,method=MethodRef(__name__+':blocked', work_dependencies=()))
    changed=prepare(command.id,inputs={'value':(1,2,1)},catalog=ActionCatalog({command.id:other_method}),build_identity='build-A')
    assert len({plan.fingerprint for plan in (first,reordered,other_build,specified,changed)})==5


def test_prepared_dataframe_owns_its_values_and_identity_handles_typed_cells():
    pd=pytest.importorskip('pandas')
    frame=pd.DataFrame({'value':[1,2]})
    command=definition();plan=prepare(command.id,inputs={'value':frame},catalog=ActionCatalog({command.id:command}))
    before=fingerprint(plan.tasks[0].inputs['value'])
    frame.loc[0,'value']=100
    assert plan.tasks[0].inputs['value'].loc[0,'value']==1
    assert fingerprint(plan.tasks[0].inputs['value'])==before


def scientific_helper(value,factor=2):
    return value*factor


def scientific(inputs,settings,context):
    return {'value':scientific_helper(inputs['value'])}


def test_actual_reachable_helper_defaults_change_execution_reuse(monkeypatch):
    command=definition('scientific')
    catalog=ActionCatalog({command.id:command})
    plan=prepare(command.id,inputs={'value':3},catalog=catalog,build_identity='fixed-build')
    with ExecutionService(build_identity='fixed-build') as service:
        assert service.run(plan,timeout=3).output()==6
        monkeypatch.setattr(scientific_helper,'__defaults__',(3,))
        assert service.run(plan,timeout=3).output()==9


def test_missing_explicit_method_fails_one_invocation_and_keeps_service_usable():
    command=definition()
    missing=replace(command,method=MethodRef(__name__+':missing_explicit_algorithm'))
    with ExecutionService() as service:
        rejected=service.run(prepare(missing.id,inputs={'value':3},catalog=ActionCatalog({missing.id:missing})),timeout=3)
        assert rejected.outcome=='failed'
        accepted=service.run(prepare(command.id,inputs={'value':3},catalog=ActionCatalog({command.id:command})),timeout=3)
        assert accepted.outcome=='succeeded' and accepted.output()==3


def uses_ambient_factor(inputs, settings, context):
    CALLS.append(inputs['value'])
    return {'value': inputs['value'] * FACTOR}


@pytest.mark.parametrize('explicit_reuse', (False, True))
def test_unaudited_ambient_work_runs_independently(monkeypatch, explicit_reuse):
    CALLS.clear()
    method = MethodRef(__name__ + ':uses_ambient_factor', work_dependencies=None if explicit_reuse else ())
    policy = {'reuse': ReuseContract.deterministic_work(completed=True)} if explicit_reuse else {}
    port = PortContract('integer', int)
    command = CommandDefinition('command.test.ambient', inputs={'value': port}, outputs={'value': port},
        method=method, **policy)
    plan = prepare(command.id, inputs={'value': 3}, catalog=ActionCatalog({command.id: command}))
    with ExecutionService() as service:
        with service.run(plan) as first:
            assert first.output() == 6
        monkeypatch.setattr(__name__ + '.FACTOR', 3)
        with service.run(plan) as second:
            assert second.output() == 9
    assert CALLS == [3, 3]


def scalar(inputs, settings, context):
    CALLS.append(inputs['value'])
    return inputs['value']


scalar_alias = scalar


def test_physical_output_shape_method_locator_and_revision_partition_work():
    CALLS.clear()
    port = PortContract('integer', int)

    def draft(output='value', locator='scalar', revision='one'):
        method = MethodRef(f'{__name__}:{locator}',
            work_dependencies=(WorkDependency('scalar_rule', 'revision', revision),))
        command = BoundCommand('command.test.scalar', method, None, {'value': port}, {output: port},
            reuse=ReuseContract.deterministic_work(completed=True))
        return PreparedPlan(command.id, (CommandTask('root', command, {'value': 7}),), (),
            {output: ValueRef('root', output)}, '', 'test-build')

    plans = tuple(map(seal_plan, (draft(), draft(), draft(output='renamed'),
        draft(locator='scalar_alias'), draft(revision='two'))))
    with ExecutionService(build_identity='test-build') as service:
        for plan in plans:
            with service.run(plan) as result:
                assert result.outcome == 'succeeded', result.diagnostics
                assert result.output(next(iter(plan.outputs))) == 7
    assert CALLS == [7, 7, 7, 7]

    tampered = replace(plans[0], tasks=draft(revision='forged').tasks)
    with pytest.raises(ValueError) as error:
        verify_seal(tampered)
    assert error.value.code == 'plan.identity_mismatch'


def test_specialization_can_opt_in_unless_definition_requires_exclusive_ownership():
    standard = replace(definition(reuse=ReuseContract()), specification_required=True)
    method = MethodRef(__name__ + ':observe', work_dependencies=())
    policy = ReuseContract.deterministic_work(completed=True)
    record = CalculationSpec('test.calc', {standard.id: CommandSpec(method, reuse=policy)})

    bound = bind_command(standard, record, record.id, {}, {'value': 3})
    assert bound.method == method and bound.reuse.completed_eligible

    exclusive = replace(standard, reuse=ReuseContract(mutation='exclusive'))
    bound = bind_command(exclusive, record, record.id, {}, {'value': 3})
    assert bound.reuse.mutation == 'exclusive' and not bound.reuse.inflight_eligible


def test_observation_cannot_request_completed_reuse():
    with pytest.raises(ValueError) as error:
        replace(ReuseContract.observation(), completed=True)
    assert error.value.code == 'reuse.inconsistent_policy'


def test_dependency_names_are_unique_and_canonical():
    left = WorkDependency('a', 'input', 'value')
    right = WorkDependency('b', 'revision', 'v1')
    locator = __name__ + ':scalar'
    method = MethodRef(locator, work_dependencies=(right, left))
    assert method.work_dependencies == (left, right)
    with pytest.raises(ValueError) as error:
        MethodRef(locator, work_dependencies=(left, replace(right, name='a')))
    assert error.value.code == 'reuse.invalid_dependencies'
