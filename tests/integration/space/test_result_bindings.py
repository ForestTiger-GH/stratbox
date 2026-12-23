"""Invariant tests for managed result identity, aliasing and isolated cutover."""
import json

import pytest

from stratbox.sdk import DataSpace
from stratbox.sdk.space.migration import apply_migration, plan_migration, verify_migration
from stratbox.sdk.space.results.receipts import receipt
from tests.domains_target.fns.fixtures import encoded, fixture
from tests.integration.standard_routes.test_selected_cbr_forms import form_archive


REFRESH = 'scenario.series.refresh'
FORM = 'cbr.reporting_forms.f101'
ISSUE = '2026-04-01'


def test_interpretation_and_conversion_share_members_but_keep_their_own_primary(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        source = space.incoming(FORM) / '101-20260401.zip'
        source.write_bytes(form_archive())
        first = space.run(REFRESH, target=FORM, issue=ISSUE)
        source.unlink()
        assert first.primary() == first.records_refs
        assert first.members(position='technical') == first.technical_refs
        assert first.members(purpose='evidence') == (first.technical_refs[1],)
        assert not first.original_refs
        technical = space.run('operation.dbf.export_csv', target=FORM, issue=ISSUE)
        assert technical.primary() == (first.technical_refs[0],)
        assert technical.evidence()[0]['key'] == first.technical_refs[1].key
        restored = space.open_result(REFRESH, first.run_id)
        assert restored.primary() == first.primary()
        assert restored.files() == tuple(space.store.path(ref) for ref in first.records_refs)


def test_same_key_two_uses_and_corrupt_purpose_refused(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        one, = space.capture('fns.sme', '2026-11-10', role='records',
                             members={'counters/part-0001.csv': b'subject,value\\nA,7\\n'})
        doc = {'goals': [{'goal_id': key, 'primary_keys': [one.key], 'output': 'records'}
                         for key in ('left', 'right')]}
        result = receipt(space, 'build', (one, one), manifest=doc)
        assert result.primary() == result.primary('left') == result.primary('right') == (one,)
        assert len(result.output_uses()) == 2
        data = json.loads(result.manifest_path.read_text(encoding='utf-8'))
        data['output_uses'][0]['purpose'] = 'supporting'
        result.manifest_path.write_text(json.dumps(data), encoding='utf-8')
        with pytest.raises(ValueError):
            space.open_result('build', result.run_id)


def test_large_goal_set_checks_every_page(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        one, = space.capture('fns.sme', '2026-11-10', role='records',
                             members={'counters/part-0001.csv': b'amount\\n7\\n'})
        goals = [{'goal_id': str(i), 'primary_keys': [one.key]} for i in range(513)]
        result = receipt(space, 'build', (one,), manifest={'goals': goals})
        assert space.open_result('build', result.run_id).primary('512') == (one,)
        result.manifest_path.with_name('uses-00001.json').write_text('[]')
        with pytest.raises(ValueError):
            space.open_result('build', result.run_id)


def test_cutover_preserves_verified_members_and_refuses_a_stale_plan(tmp_path):
    source, target = tmp_path / 'old', tmp_path / 'new'
    with DataSpace.open(source, mode='offline') as space:
        manual = space.incoming('fns.sme') / 'manual.json'
        manual.write_bytes(encoded(fixture(count=2)))
        prior = space.run(REFRESH, target='fns.sme')
        original = prior.primary()
    review = plan_migration(source, target)
    assert not target.exists()
    manual.write_bytes(b'changed')
    with pytest.raises(ValueError, match='changed'):
        apply_migration(review)
    manual.write_bytes(encoded(fixture(count=2)))
    plan = plan_migration(source, target)
    counts = apply_migration(plan)
    assert counts['results'] == 1
    assert verify_migration(target, expected_space_id=plan.space_id) == counts
    for root in (source, target):
        with DataSpace.open(root, create=False, mode='offline') as space:
            assert space.open_result(REFRESH, prior.run_id).primary() == original


def test_resume_interrupted_copy_checks_each_member_before_cutover(tmp_path, monkeypatch):
    from stratbox.sdk.space import migration

    source, target = tmp_path / 'old', tmp_path / 'candidate'
    with DataSpace.open(source, mode='offline') as space:
        one, = space.capture('fns.sme', '2026-01-10', b'one', filename='first.json')
        saved = receipt(space, 'operation.series.acquire', (one,),
                        request={'representation': 'originals'})
    plan = plan_migration(source, target)
    copy = migration._copy_file
    attempts = []

    def interrupted(path, destination, identity, temp):
        attempts.append(path)
        if len(attempts) == 2:
            temp.write_bytes(b'partial')
            raise InterruptedError('interrupted copy')
        copy(path, destination, identity, temp)

    with monkeypatch.context() as patch:
        patch.setattr(migration, '_copy_file', interrupted)
        with pytest.raises(InterruptedError):
            apply_migration(plan)
    assert not target.exists()
    assert plan_migration(source, target) == plan
    assert apply_migration(plan)['results'] == 1
    assert not list(tmp_path.glob('.stratbox-*'))
    with DataSpace.read_only(target) as reader:
        opened = reader.open_result('operation.series.acquire', saved.run_id)
        assert opened.primary() == (one,)
        assert reader.read(one) == b'one'


def test_mixed_value_and_file_batch_preserves_occurrences(tmp_path):
    from tests.integration.space.test_universe import HEADERS

    with DataSpace.open(tmp_path, mode='offline') as space:
        data = HEADERS + 'region,007,as_of,2026-11-10,all,total,count,stock,1,reported,7,007,A1\n'
        members = space.capture('fns.sme', '2026-11-10', role='records',
                                members={'counters/part-0001.csv': data.encode()})
        child = {'action_id': 'operation.universe.integrate', 'refs': members, 'required': False}
        form = {'action_id': 'build', 'target': FORM, 'issue': ISSUE, 'output': 'technical',
                'material': form_archive(), 'filename': '101-20260401.zip'}
        batch = space.run('sources_batch', members=(form, child))
        assert batch.outcome == 'partial'
        assert batch.primary(child=0)[0].role == 'technical'
        snapshot, = batch.primary(child=1)
        assert snapshot['coverage'] == 'partial'
        assert space.open_batch_child(batch.run_id, 1).primary() == (snapshot,)
        with pytest.raises(ValueError, match='open_batch_child'):
            space.open_result('sources_batch', batch.run_id).primary(child=1)
