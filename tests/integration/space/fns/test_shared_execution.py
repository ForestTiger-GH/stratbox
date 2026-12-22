"""Count physical work at the managed/Core boundary with finite local publishers."""
from threading import Barrier

import pytest

from stratbox.sdk import DataSpace, Goal, Ref, Request
from .fixtures import LEGAL, LEGAL_DAY, SME, SME_DAY, Counters, Publisher
from .qualified_fixture import complete_sme


def test_transient_branch_and_failed_sibling_leave_independent_uses(tmp_path):
    mask = dict(target=SME, issue=SME_DAY, profile='R3', inputs={'material': complete_sme()})
    request = Request((
        Goal('one', result='records', **mask),
        Goal('copy', result='records', **mask),
        Goal('missing', result='records', target=LEGAL, issue=LEGAL_DAY),
        Goal('pair', result='wiki', target='regional_mart',
             inputs={'columns': (Ref('missing', 'dataset'), Ref('one', 'dataset'))}),
    ), window=1, forbid=('originals', 'records', 'wiki'))
    with DataSpace.open(tmp_path, mode='offline') as space:
        bound = space.preflight(space.prepare(request))
        with space.run(bound) as result:
            assert result.outcome == 'partial'
            assert result.goal('missing').outcome == 'failed'
            assert result.goal('pair').outcome == 'blocked'
            assert result.goal('one').output('dataset').issue == SME_DAY
            assert result.goal('copy').output('dataset').identity == result.goal('one').output('dataset').identity
            assert result.manifest['work']['admitted']['extract'] == 1
            assert not result.selection
        with pytest.raises(ValueError, match='expired_lease'):
            result.goal('one').output('dataset')
        reopened = space.open_result('statistical.goals', result.run_id)
        assert not reopened.goal('copy').accepted('dataset')
        assert reopened.output_uses('copy', purpose='primary')


def test_shared_r_and_o_warm_replay_and_inventory_witness(tmp_path):
    args = dict(target=SME, issue=SME_DAY, inputs={'material': complete_sme()})
    request = Request((Goal('original', result='originals', retain=('originals',), **args),
                       Goal('r', result='records', profile='R3', retain=('records',), **args)))
    offline = Request((Goal('native', target=SME, issue=SME_DAY, result='records', profile='R3'),),
                      read_from=('records',))
    with DataSpace.open(tmp_path, mode='offline') as space:
        before = space.preflight(offline)
        with space.run(request) as saved:
            assert saved.outcome == 'succeeded', saved.coverage()
            assert saved.manifest['work']['admitted']['original'] == 1
            assert saved.goal('r').output('group') == saved.records_refs
        with pytest.raises(ValueError, match='binding_changed'):
            space.run(before)
        with space.run(offline) as result:
            assert result.goal('native').output('dataset').issue == SME_DAY
            assert result.manifest['work']['admitted'] == {'records': 1, 'project': 1}


def test_parallel_acquisition_joins_before_dependent_work_only(tmp_path):
    gate = Barrier(2, timeout=15)

    class BoundedPublisher(Publisher):
        def _value(self, request):
            from .fixtures import LEGAL_URL, SME_DATA
            if request.url in (LEGAL_URL, SME_DATA):
                gate.wait()
            return super()._value(request)

    counts = Counters()
    source = BoundedPublisher(counts, legal=True)
    request = Request((Goal('sme', result='originals', target=SME, issue=SME_DAY),
                       Goal('copy', result='originals', target=SME, issue=SME_DAY),
                       Goal('legal', result='originals', target=LEGAL, issue=LEGAL_DAY)),
                      network='registered')
    with DataSpace.open(tmp_path, network='registered', providers={'http': source}) as space:
        with space.run(request) as result:
            assert result.outcome == 'succeeded', result.coverage()
            assert counts.calls['asset'] == 2
            assert result.manifest['work']['peak_actions'] >= 2
            assert result.manifest['work']['admitted']['fetch'] == 2
            assert 'extract' not in result.manifest['work']['admitted']


def test_invalid_supplied_guard_has_no_edge_to_another_occurrence(tmp_path):
    source = dict(target=SME, issue=SME_DAY, profile='R3', result='records')
    request = Request((
        Goal('wrong', inputs={'material': b'not-json', 'format': 'json'}, **source),
        Goal('right', inputs={'material': complete_sme(), 'format': 'json'}, **source),
    ))
    with DataSpace.open(tmp_path, mode='offline') as space, space.run(request) as result:
        assert result.goal('wrong').outcome == 'failed'
        assert result.goal('right').output('dataset').issue == SME_DAY
        assert result.manifest['work']['admitted']['original'] == 2


def test_failed_original_writer_does_not_invalidate_parser_output(tmp_path, monkeypatch):
    inputs = dict(target=SME, issue=SME_DAY, inputs={'material': complete_sme()})
    request = Request((
        Goal('archive', result='originals', retain=('originals',), **inputs),
        Goal('table', result='records', profile='R3', **inputs),
    ))

    def fail(*args, **kwargs):
        raise OSError('synthetic unavailable original slot')

    with DataSpace.open(tmp_path, mode='offline') as space:
        monkeypatch.setattr(space, 'capture', fail)
        with space.run(request) as result:
            assert result.outcome == 'partial'
            assert result.goal('archive').outcome == 'failed'
            assert result.goal('archive').accepted('material')
            assert not result.goal('archive').accepted('group')
            assert result.goal('table').output('dataset').issue == SME_DAY
            assert not result.selection
