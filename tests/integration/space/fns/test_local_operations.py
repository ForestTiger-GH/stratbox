"""Local and journal evidence are independent from publisher discovery."""
from dataclasses import replace

import pytest

from stratbox.actions.catalog import catalog_snapshot
from stratbox.sdk import DataSpace, StrategyBox
from stratbox.sdk.space.acquisition.sources import invoke
from stratbox.shared.data.space.inventory import InventoryCandidate, inspect_page


def test_inventory_cut_is_closed_only_by_its_owner():
    one = InventoryCandidate('fns.sme', 'statistics', '2026-03-10', 'records',
                             'table-a', 'a' * 64, 10, 'indexed', 'p1', 'sub')
    other = replace(one, key='table-b', state='inaccessible')
    query = dict(target=one.target, asset=one.asset, roles=('records',), profile='p1', selection='sub',
                 issues=(one.issue, '2026-04-10'), limit=1)
    first = inspect_page((other, one), query)
    assert first['inventory'] == (one,) and first['cursor']
    assert first['coverage']['unknown'] == (('2026-04-10', 'records'),)
    assert not first['gaps'] and first['coverage']['inaccessible'] == 1
    second = inspect_page((one, other), dict(query, cursor=first['cursor']))
    assert second['inventory'] == (other,) and not second['cursor']
    with pytest.raises(ValueError, match='invalid_cursor'):
        inspect_page((one, replace(other, size=1)), dict(query, cursor=first['cursor']))
    with pytest.raises(ValueError, match='scope_conflict'):
        inspect_page((replace(one, target='fns.1yur'),), query)
    with StrategyBox() as box:
        result = invoke(box, 'operation.inventory.inspect',
                        {'query': dict(query, closed=True), 'candidates': (one,)})
        assert result['gaps'] == first['coverage']['unknown']
        assert result['coverage']['publisher'] == 'unobserved'
        assert result['verification_needed'] == ((one.key, 'indexed'),)


def test_unknown_directory_does_not_authorise_a_route(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        before = tuple(sorted(tmp_path.rglob('*')))
        with pytest.raises((KeyError, ValueError)):
            space.inspect_inventory('../unregistered', issues=('2026-01-01',))
        assert tuple(sorted(tmp_path.rglob('*'))) == before


def test_registration_keeps_read_and_write_capabilities_separate():
    actions = catalog_snapshot().actions
    for name in ('inventory.inspect', 'processing.assess', 'originals.open'):
        op = actions.get('operation.' + name)
        assert all(case.allowed_effects == () for case in op.transitions)
        assert all('command.material.fetch' not in case.required_calls for case in op.transitions)
    decisions = actions.get('operation.processing.assess')
    assert {case.id for case in decisions.transitions} == {'state', 'journal'}
    assert all('command.processing.assess' in case.required_checks for case in decisions.transitions)
    retain = actions.get('operation.originals.retain')
    assert tuple(step.action_id for step in retain.body.steps) == ('command.artifact.commit',)
    assert retain.body.required_effects == ('save',)


def test_direct_original_retention_and_pinned_open(tmp_path):
    from stratbox.core.storage.filestore import LocalFileStore
    from stratbox.shared.data.materials.attribution import SourceClaim
    from stratbox.shared.data.materials.carriers import Material
    from .fixtures import SME, SME_DAY, sme_json

    with StrategyBox(providers={'filestore': LocalFileStore(tmp_path)}) as box:
        material = Material(sme_json(), 'application/json', SME)
        claim = SourceClaim(SME, SME_DAY, 'statistics')
        accepted = invoke(box, 'command.material.identify', {'material': material, 'claim': claim})
        saved = invoke(box, 'operation.originals.retain',
                       {'material': accepted['material'], 'destination': 'objects'})
        assert saved['receipt'].status == 'confirmed'
        loaded = invoke(box, 'operation.originals.open', {'reference': saved['reference']})
        assert loaded['material'].identity == material.identity
        assert loaded['material'].claim == claim
        assert loaded['evidence'].assurance == 'identity_checked'


def test_processing_and_inventory_plan_the_same_cut_without_opening_a_session():
    from datetime import datetime, timezone
    from stratbox.shared.data.processing import (
        ProcessingGoal, ProcessingRequirement, SourceStateKey, SourceStatePage, StateProjectionCheckpoint,
    )

    key = SourceStateKey('fns.sme', '2026-03-10', 'statistics')
    common = dict(goal=ProcessingGoal(key, (ProcessingRequirement('raw', 'basis', currentness='not_required'),)),
                  evaluation_time=datetime(2026, 4, 1, tzinfo=timezone.utc))
    query = dict(target=key.source_id, asset=key.asset_id, roles=('records',), issues=(key.issue_id,))
    with StrategyBox() as box:
        for inputs in (dict(common, state=SourceStatePage((key,), StateProjectionCheckpoint('stream', 0))),
                       dict(common, keys=(key,), stream_id='stream', journal_max_bytes=8192, max_bytes=4096)):
            for operation, supplied in (
                    ('operation.processing.assess', inputs),
                    ('operation.inventory.inspect', dict(inputs, query=query, candidates=()))):
                report = box.preflight(operation, inputs=supplied)
                providers = [check for check in report.checks if check.phase == 'provider']
                assert providers and all(check.status != 'blocked' for check in providers)
                assert box._session is None
