"""One cancelled consumer cannot withdraw a surviving source demand."""
from threading import Event

import pytest

from stratbox.sdk import DataSpace, Goal, Request
from .fixtures import SME, SME_DAY
from .qualified_fixture import complete_sme


@pytest.mark.parametrize('cancel_both', [False, True])
def test_withdrawal_after_source_submission(tmp_path, monkeypatch, cancel_both):
    from stratbox.sdk.space.session import ManagedRun

    started, release = Event(), Event()
    submit = ManagedRun.begin_prepared

    def controlled(run, box, plan, stage, **options):
        ticket = submit(run, box, plan, stage, **options)
        if plan.action_id == 'operation.series.extract_any':
            started.set()
            assert release.wait(15)
        return ticket

    monkeypatch.setattr(ManagedRun, 'begin_prepared', controlled)
    args = dict(target=SME, issue=SME_DAY, profile='R3', inputs={'material': complete_sme()})
    request = Request(tuple(Goal(name, result='records', **args) for name in ('early', 'survivor')))
    with DataSpace.open(tmp_path, mode='offline') as space:
        handle = space.submit(request)
        try:
            assert started.wait(15)
            assert handle.cancel_goal('early')
            if cancel_both:
                assert handle.cancel_goal('survivor')
        finally:
            release.set()
        with handle.result(timeout=30) as result:
            assert result.goal('early').outcome == 'cancelled'
            assert not result.goal('early').accepted('dataset')
            assert result.goal('survivor').accepted('dataset') == (not cancel_both)
            assert result.manifest['work']['admitted']['extract'] == 1
            assert not handle.cancel_goal('early')
