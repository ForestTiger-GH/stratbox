"""Bounded source search and managed delivery parity without live publishers."""
from dataclasses import replace
from types import SimpleNamespace

import pytest

from stratbox.sdk import DataSpace
from stratbox.sdk.space.planning.goals import FAMILY, PAIR, CONVERT, EXTRACT
from stratbox.sdk.space.planning.solver import Choice, Work, Limits, solve
from stratbox.sdk.space.session import ManagedRun
from tests.integration.notebook_tasks.http_fixture import ResourceHTTP
from tests.integration.space.test_series import BANK, DAY, FORM, OFFICE_TIME, REFRESH
from tests.integration.space.test_population_records import BULLETIN, OPERATIONAL, january
from tests.integration.standard_routes.test_selected_cbr_forms import form_archive


def test_solver_keeps_compatible_expensive_sibling_and_deduplicates_physical_work():
    shared = Work('one-download', requests=1)
    result = solve('ratio', {
        'ratio': (Choice('direct', ('a', 'b', 'a')),),
        'a': (Choice('cheap', facts=(('boundary', 'old'),)),
              Choice('fit', facts=(('boundary', 'new'),), work=(shared,))),
        'b': (Choice('fit', facts=(('boundary', 'new'),), work=(shared,)),),
    })
    assert result.status == 'ready'
    assert dict(result.binding.steps) == {'a': 'fit', 'b': 'fit', 'ratio': 'direct'}
    assert result.binding.work == (shared,)
    assert ('ratio', 'direct', 'incompatible_evidence') in result.rejected


def test_solver_rejects_ambiguous_identity_even_when_one_is_cheaper():
    answer = solve('goal', {'goal': (
        Choice('a', facts=(('identity', 'X'),)),
        Choice('b', facts=(('identity', 'Y'),), work=(Work('load', requests=1),)))})
    assert answer.status == 'conflict' and answer.binding is None


def test_solver_does_not_memoize_cyclic_branch_or_execute_truncated_frontier():
    graph = {'goal': (Choice('one', ('b',)), Choice('both', ('b', 'a'))),
             'b': (Choice('loop', ('a',)), Choice('leaf')),
             'a': (Choice('from-b', ('b',)),)}
    answer = solve('goal', graph)
    assert answer.status == 'ready'
    assert any(reason == 'cycle' for _, _, reason in answer.rejected)
    for limits in (Limits(depth=1), Limits(joins=2), Limits(requirements=1), Limits(alternatives=1)):
        answer = solve('goal', graph, limits=limits)
        assert answer.status == 'budget_exhausted' and answer.binding is None and answer.residual
    with pytest.raises(ValueError):
        Limits(joins=True)


def test_closed_scope_counts_supported_issues_and_keeps_strict_gap(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        years = range(2012, 2026)
        strict = space.preflight('build', target=BULLETIN, years=years)
        assert len(strict.items) == 14
        assert strict.items[-1].issue == '2025' and strict.items[-1].action == 'unsupported'
        assert len(space.preflight('build', target=FAMILY, years=years).items) == 14
        both = space.preflight('build', target=FAMILY, years=years, selection='all_channels')
        assert len(both.items) == 19
        assert not space.store.list('records')


def test_validation_precedes_inventory_and_binds_the_detached_request(tmp_path, monkeypatch):
    with DataSpace.open(tmp_path, mode='offline') as space:
        monkeypatch.setattr(space, '_scan_collection', lambda *args: pytest.fail('inventory scan'))
        selected = ['regions']
        plan = space.prepare('build', target=BULLETIN, issue=2024, select=selected)
        selected.append('municipalities')
        assert plan.goals[0].select == ('regions',)
        with pytest.raises(ValueError, match='binding'):
            space.run(replace(plan, digest='changed'))
        for args in ({'issues': iter(['2024'])}, {'issues': ['2024', '2024']},
                     {'select': ['unavailable']}, {'retain_original': 'no'},
                     {'issues': []}, {'years': range(20000)}, {'target': None}):
            with pytest.raises(ValueError):
                space.prepare('build', **{'target': BULLETIN, **args})


def test_live_endpoint_cannot_supply_a_historical_observation(tmp_path):
    http = ResourceHTTP({})
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        preview = space.preflight('build', target=BANK, issue=OFFICE_TIME, discover=True)
        assert preview.counts == {'historical_input_required': 1}
        failed = space.run(preview)
        assert failed.outcome == 'failed' and failed.primary() == ()
        assert failed.manifest['outcome']['coverage'] == 'none'
        with pytest.raises(FileNotFoundError, match='historical_input_required'):
            space.acquire(BANK, issue=OFFICE_TIME)
        with pytest.raises(ValueError, match='observed_at'):
            space.prepare('build', target=BANK, material=b'undated')
        assert not http.requests


def test_exact_review_refuses_new_candidate_and_normal_plan_rebinds(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        plan = space.prepare('build', target=FORM, output='technical', issue=DAY)
        review = space.preflight(plan)
        assert review.counts == {'missing': 1}
        (space.incoming(FORM) / '101-20260401.zip').write_bytes(form_archive())
        with pytest.raises(ValueError, match='preview_changed'):
            space.run(review)
        assert not space.store.list('technical')
        result = space.run(plan)
        assert result.outcome == 'succeeded'
        csv, = result.primary()
        assert csv.member.endswith('.csv') and len(result.technical_refs) == 2
        assert sum(row['action'] == CONVERT for row in result.actions()) == 1


def test_form_records_cold_and_warm_and_fixed_reexecution(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        file = space.incoming(FORM) / '101-20260401.zip'
        file.write_bytes(form_archive())
        plan = space.prepare('build', target=FORM, issue=DAY, output='records', retain=('technical',))
        review = space.preflight(plan)
        assert review.counts == {'admit': 1} and review.witness
        result = space.run(review)
        assert result.primary() == result.records_refs
        assert len(result.members(position='technical')) == 2
        assert result.records_refs[0].parent_path == result.technical_refs[0].key
        assert not result.original_refs
        file.unlink()
        repeated = space.submit(plan)
        warm = repeated.result(timeout=90)
        assert repeated.progress().units['verified'] == 1
        assert warm.primary() == result.primary() and not warm.actions()
        assert space.open_result('build', warm.run_id).primary() == result.primary()
        fixed = space.run(EXTRACT, target=FORM, issue=DAY, execution='required')
        assert fixed.primary() == result.primary()
        assert any(row['action'] == EXTRACT for row in fixed.actions())
        # A separate original request is still unsatisfied.
        assert space.preflight('build', target=FORM, issue=DAY, output='originals').counts == {'missing': 1}


def test_ordered_goals_share_one_cold_conversion_and_keep_distinct_uses(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        body = form_archive()
        result = space.build(goals=[dict(target=FORM, issue=DAY, output=role,
                material=body, filename='101-20260401.zip') for role in ('originals', 'records', 'technical')])
        assert result.outcome == 'succeeded'
        assert [ref.role for ref in result.primary()] == ['originals', 'records', 'technical']
        assert sum(row['action'] == CONVERT for row in result.actions()) == 1
        assert len(result.manifest['goals']) == 3
        assert result.manifest['work']['units']['shared'] == 2


def test_population_selective_cold_and_warm_roles(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        supplied = dict(target=BULLETIN, issue='2024', material=january(2024), filename='BUL_MO_2024.xlsx')
        single = space.run(PAIR, **supplied, select='regions')
        assert single.outcome == 'succeeded'
        assert single.primary() == (single.table('regions'),)
        assert len(single.records_refs) == 1
        assert not single.original_refs and single.records_refs[0].parent_path is None
        complete = space.run(PAIR, **supplied, select=('regions', 'municipalities'),
                             retain_original=True)
        assert {r.parent_path for r in complete.records_refs} == {complete.original_ref.key}
        pair = space.build(goals=[dict(target=FAMILY, issue='2024', select=name)
                                   for name in ('municipalities', 'regions')])
        assert pair.primary() == (complete.table('municipalities'), complete.table('regions'))
        assert not pair.actions()
        warm = space.build(BULLETIN, issue='2024', select='regions')
        assert warm.selection == (complete.table("regions"),)
        assert {ref.key for ref in warm.selection} <= set(warm.manifest['goals'][0]['group_keys'])
        assert space.open_result('build', warm.run_id).primary() == warm.primary()


def test_bulletin_priority_and_partial_history(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        for target, name, bulletin in ((OPERATIONAL, 'Chisl_MO_01-01-2024.xlsx', False),
                                       (BULLETIN, 'BUL_MO_2024.xlsx', True)):
            space.run(REFRESH, target=target, issue='2024', filename=name,
                      material=january(2024, bulletin=bulletin))
        request = dict(target=FAMILY, years=(2024, 2025), select='regions')
        partial = space.build(**request, coverage='partial')
        assert partial.outcome == 'partial'
        replay = space.open_result('build', partial.run_id)
        assert replay.primary() == partial.primary()
        assert len(replay.coverage()) == 2
        assert len(replay.output_uses(purpose='primary')) == 1
        only, = partial.primary()
        assert only.metadata['target'] == BULLETIN
        assert space.build(**request, coverage='complete').outcome == 'failed'


def test_core_result_is_settled_and_closed_on_consumer_failure():
    events = []
    result = SimpleNamespace(outcome='succeeded', require=lambda: None, close=lambda: events.append('closed'))
    handle = SimpleNamespace(result=lambda: result, run_id='action')
    progress = SimpleNamespace(check=lambda: None, register=lambda *args: events.append('registered'),
                               settle=lambda *args: events.append('settled'))
    journal = SimpleNamespace(checkpoint=lambda: SimpleNamespace(stream_id='journal'))
    box = SimpleNamespace(submit=lambda _: handle, session=SimpleNamespace(journal=journal))
    run = ManagedRun(None, None, progress)
    plan = SimpleNamespace(action_id=EXTRACT, fingerprint='proof')
    with pytest.raises(ValueError, match='consumption'):
        run.record_prepared(box, plan, 'extract', lambda _: int('consumption'))
    assert events == ['registered', 'settled', 'closed']
    assert run._actions[0]['consumption'] == 'failed'
