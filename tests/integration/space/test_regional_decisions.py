"""Regional inventory, scope, recovery and policy are independently falsifiable."""
from hashlib import sha256
import json

import pytest

from stratbox.actions.products.regional_mart.contracts import (
    DEFAULT_PROFILE, INDEX_NAME, PERIOD_PROFILES, PROFILE_ID, regional_route,
)
from stratbox.actions.products.regional_mart.periods.catalog import sheets_for, targets_for
from stratbox.actions.products.regional_mart.periods.publication import identities
from stratbox.actions.products.regional_mart.periods.qualification import assess_coverage, decide_publication
from stratbox.sdk import DataSpace
from stratbox.sdk.analytical.machine import analytical_task_catalog
from tests.integration.space.test_layout_audit import _regional_files
from tests.integration.space.test_regional_archive import _LEGAL, _write


def test_discovery_separates_closed_action_from_managed_profiles():
    task, = [item for item in analytical_task_catalog() if item['id'] == 'regional_mart']
    assert task['action']['profile'] == PROFILE_ID and regional_route(PROFILE_ID) == 'pilot'
    assert task['managed']['default_profile'] == DEFAULT_PROFILE == 'ru-macro'
    for profile in PERIOD_PROFILES:
        assert regional_route(profile) == 'periods'
        assert task['managed']['profiles'][profile]['inputs'] == list(targets_for(sheets_for(profile)))
    with pytest.raises(ValueError):
        regional_route('unregistered')


@pytest.mark.parametrize('profile', PERIOD_PROFILES)
def test_qualification_requires_sources_and_resolved_acquisition(profile):
    files, meta = _regional_files(b'demo', profile, False)
    proof = json.loads(files['coverage.json'])
    target = json.loads(files[INDEX_NAME])['sources'][0]['target']
    def assess(targets, failures):
        return assess_coverage(profile, meta['input_snapshot'], proof['coverage'], proof['totals'], targets, [],
                               {'failed_targets': failures})

    assert decide_publication(assess([target], {}), False).scope == profile
    for partial in (assess([], {}), assess([target], {target: {'timeout': 1}})):
        assert partial.coverage == 'partial'
        blocked = decide_publication(partial, False)
        assert blocked.execution == 'failed' and blocked.scope is None and blocked.coverage == 'partial'
        assert decide_publication(partial, True).scope == profile + '-partial'


def test_index_resealing_cannot_change_snapshot_status_or_ordered_profile():
    for key in ('input_snapshot', 'outcome', 'measures'):
        files, meta = _regional_files(b'demo', DEFAULT_PROFILE, False)
        index = json.loads(files[INDEX_NAME])
        if key == 'measures':
            index['measures']['monthly'].reverse()
        elif key == 'outcome':
            index['outcome'] = {'execution': 'partial', 'coverage': 'partial'}
        else:
            index[key] = 'unrelated'
        files[INDEX_NAME] = json.dumps(index).encode()
        files['COMMITTED.json'] = json.dumps(
            {'index': INDEX_NAME, 'sha256': sha256(files[INDEX_NAME]).hexdigest()}).encode()
        with pytest.raises(ValueError):
            identities(files, DEFAULT_PROFILE, meta)


@pytest.mark.parametrize("profile", ("ru-core", "ru-core-escrow"))
def test_commit_survives_failure_before_analytical_receipt(tmp_path, monkeypatch, profile):
    _write(tmp_path / 'regional-archive/2026-12-01_1-YUR.csv', _LEGAL)
    with DataSpace.open(tmp_path, mode='offline') as space:
        snapshot = space.store.snapshot

        def stop(refs, *, metadata):
            if metadata.get('task') == 'regional_mart':
                raise OSError('simulated receipt interruption')
            return snapshot(refs, metadata=metadata)

        with monkeypatch.context() as patch:
            patch.setattr(space.store, 'snapshot', stop)
            with pytest.raises(OSError, match='simulated receipt interruption'):
                space.run('regional_mart', as_of='2026-12-17', profile=profile)
        before = space.open_edition('regional_mart', profile + '-partial')
        original = before[0].metadata['input_snapshot']
    with DataSpace.open(tmp_path, mode='offline') as space:
        def duplicate(*args, **kwargs):
            pytest.fail('A verified prior commit must not be published again.')

        monkeypatch.setattr(space, 'publish_product', duplicate)
        recovered = space.run('regional_mart', snapshot_id=original)
        assert set(recovered.product_refs) == set(before)
        assert recovered.manifest['metrics']['publication'] == {
            'staged': False, 'committed': True, 'readable': True, 'recovered': True}
        assert space.open_result('regional_mart', recovered.run_id).downloads() == recovered.downloads()


def test_cancellation_precedes_commit(tmp_path, monkeypatch):
    from stratbox.sdk.analytical.execution.progress import TaskCancelled, TaskProgress

    _write(tmp_path / 'regional-archive/2026-12-01_1-YUR.csv', _LEGAL)
    with DataSpace.open(tmp_path, mode='offline') as space:
        monkeypatch.setattr(TaskProgress, 'close_admission', lambda self: True)
        with pytest.raises(TaskCancelled):
            space.run('regional_mart', as_of='2026-12-17', profile='ru-core')
        assert not space.store.list('wiki', 'regional-mart')


@pytest.mark.parametrize('period', ('monthly', 'quarterly', 'annual'))
def test_core_escrow_is_exactly_core_plus_project_finance(period):
    from stratbox.actions.products.regional_mart.periods.catalog import ESCROW, INDUSTRY

    base = sheets_for('ru-core', period)
    plan = sheets_for('ru-core-escrow', period)
    assert len(plan) + 1 == 91
    assert tuple(s for s in plan if ESCROW not in s.targets) == base
    assert tuple(s for s in sheets_for('ru-macro', period) if INDUSTRY not in s.targets) == plan
    assert set(targets_for(plan)) == set(targets_for(base)) | {ESCROW}
    assert INDUSTRY not in targets_for(sheets_for('ru-core-escrow'))


def test_completion_plan_has_no_deferred_members_or_network_escape():
    from datetime import date, timedelta
    from stratbox.actions.scenarios.regional_mart.recipe import period_settings, selection
    from stratbox.sdk.analytical.regional.run import _settings
    options = dict(profile='ru-core-escrow', as_of='2026-12-23', allow_partial=False)
    args = period_settings(options, {}, today=date(2026, 12, 23))
    assert _settings(options, {}) == args
    settings, day, end = args
    assert end == date(2026, 11, 30)
    targets = selection(settings, options, end + timedelta(days=1), day)
    assert 'cbr.project_finance.escrow' in targets
    assert set(targets) <= set(targets_for(sheets_for('ru-core-escrow')))
    assert {name for name in targets if name.startswith('rosstat.')} == {'rosstat.population_municipalities'}
    with pytest.raises(ValueError, match='network_targets'):
        selection(settings, dict(options, network_targets=('rosstat.short_term_indicators',)),
                  end + timedelta(days=1), day)
