"""Opaque callable state can execute but cannot claim equivalent physical work."""
from plan_helpers import authored_plan
from functools import partial

import pytest

from stratbox.actions.model import MethodRef, PortContract, ReuseContract
from stratbox.actions.plan.models import BoundCommand, CommandTask, PreparedPlan, ValueRef
from stratbox.core.execution import ExecutionService
from stratbox.core.execution.values.identity import code_identity


def offset(inputs, settings, context, *, amount):
    return {'value': inputs['value'] + amount}


first = partial(offset, amount=10)
second = partial(offset, amount=20)
selected = first


class Configured:
    def __init__(self, amount):
        self.amount = amount

    def __call__(self, inputs, settings, context):
        return {'value': inputs['value'] + self.amount}


@pytest.mark.parametrize('value', [first, second, Configured(10), Configured(20).__call__, [].append])
def test_opaque_callable_does_not_advertise_exact_code_identity(value):
    with pytest.raises(TypeError, match='opaque_callable_state'):
        code_identity(value)


def test_opaque_callable_cannot_reuse_even_with_the_same_locator_and_explicit_permission(monkeypatch):
    port = PortContract('integer', int)
    command = BoundCommand('command.test.partial',
        MethodRef(__name__ + ':selected', work_dependencies=()), None, {'value': port}, {'value': port},
        reuse=ReuseContract.deterministic_work(completed=True))
    plan = authored_plan(PreparedPlan('test', (CommandTask('work', command, {'value': 1}),), (),
        {'value': ValueRef('work')}, 'test', 'build'))
    with ExecutionService() as service, service.run(plan) as a:
        assert a.output() == 11
        monkeypatch.setattr(__name__ + '.selected', second)
        with service.run(plan) as b:
            assert b.output() == 21
            facts = service.journal.read(run_id=b.run_id)
            assert any(fact.kind == 'work.started' for fact in facts)
            assert not any(fact.kind in {'work.joined', 'work.reused'} for fact in facts)
