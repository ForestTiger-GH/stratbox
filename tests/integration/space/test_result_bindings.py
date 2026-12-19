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
        assert first.members(position='readables') == first.readable_refs
        assert first.members(purpose='evidence') == (first.readable_refs[1],)
        assert not first.original_refs
        technical = space.run('operation.dbf.export_csv', target=FORM, issue=ISSUE)
        assert technical.primary() == (first.readable_refs[0],)
        assert technical.evidence()[0]['key'] == first.readable_refs[1].key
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
