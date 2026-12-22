"""Independent record replay, commit boundaries and bounded recovery without O or HTTP."""
from dataclasses import replace
from datetime import date, datetime
from decimal import Decimal
from hashlib import sha256

import pytest

from stratbox.core.storage.space.record_groups import RecordCommit
from stratbox.sdk import DataSpace, StrategyBox
from stratbox.sdk.space.acquisition.sources import invoke
from stratbox.sdk.space.acquisition.writer import write_records
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.datasets.statistical import RecordProfile, StatisticalCoverage, StatisticalTable
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.space.statistical_csv import encode_group, reconstruct, verify_group, verify_rows


# Generic caller-defined profiles require a route without registered layouts.
TARGET = 'cbr.project_finance.escrow'
ISSUE = '2026-12-10'


def sample(kind='native', *, scope='regions', value='1.50', loss='exact'):
    row = {'area': '007', 'period': date(2026, 12, 10), 'value': Decimal(value), 'unit': 'persons',
           'scale': 1, 'value_status': 'derived' if kind == 'derived' else 'reported',
           'evidence_ref': 'source:17', 'raw_token': '00' + value, 'sample_time': datetime(2026, 10, 25, 2, fold=1),
           'dimensions': (('group', 'micro'), ('code', '07'))}
    coverage = StatisticalCoverage(scope, ('007',), ('007',), controls=('sum',))
    table = StatisticalTable(kind, TARGET, ISSUE, 'release-2', 'counters', (row,), ('area',), coverage,
                             origin='statistical-release', method='difference' if kind == 'derived' else 'read',
                             definition='method-signature-1', parents=('left', 'right') if kind == 'derived' else ())
    order = tuple(k for k in row if loss == 'exact' or k != 'dimensions')
    profile = RecordProfile('test.' + kind + '.' + loss, kind, 'sample.1', order, ('area',),
                            ('area',), 'value_status', ('evidence_ref', 'control:sum'),
                            'statistical_csv', 'statistical_csv', loss, ('source',))
    return table, profile


@pytest.mark.parametrize('kind', ('native', 'derived'))
@pytest.mark.parametrize('loss', ('exact', 'projection'))
def test_direct_rows_and_dataset_select_distinct_graphs(kind, loss):
    dataset, profile = sample(kind, loss=loss)
    request = dict(profile=profile, selection='regions')
    with StrategyBox() as box:
        checked = invoke(box, 'command.records.validate', {'dataset': dataset})
        assert checked['dataset'].identity == dataset.identity and checked['assessment'].complete
        encoded = invoke(box, 'operation.records.encode', dict(request, dataset=dataset))
        group = encoded['group']
        assert encoded['descriptor'] == group['descriptor']
        assert 'dataset_shell' not in group['descriptor']
        material = Material(group['data'], 'text/csv', TARGET, charset='utf-8')
        physical = dict(material=material, claim=group['descriptor'])
        page = invoke(box, 'operation.records.open', physical)
        assert set(page) == {'rows', 'evidence'}
        assert page['rows'][0]['period'] == date(2026, 12, 10)
        assert page['rows'][0]['value'].as_tuple() == Decimal('1.50').as_tuple()
        assert page['rows'][0]['area'] == '007'
        result = invoke(box, 'operation.records.open', dict(physical, **request))
        assert set(result) == {'dataset', 'assessment', 'losses'}
        restored = result['dataset']
        assert restored.kind == kind and restored.parents == dataset.parents
        assert result['assessment'].complete
        if loss == 'exact':
            assert restored.identity == dataset.identity and not result['losses']
        else:
            assert restored.identity != dataset.identity
            assert result['losses'] == ('dimensions',)
            assert 'dimensions' not in restored.rows[0]
        inverse = invoke(box, 'command.records.reconstruct', dict(page, **request))
        assert inverse['dataset'].identity == restored.identity


@pytest.mark.parametrize('kind', ('native', 'derived'))
def test_lost_basis_or_wrong_scope_prevents_replay(kind):
    dataset, profile = sample(kind)
    group = encode_group(dataset, profile, 'regions')
    descriptor = dict(group['descriptor'])
    rows = verify_rows(group['data'], descriptor)
    with pytest.raises(ValueError, match='basis_required'):
        reconstruct(rows, dict(descriptor, basis=''), profile, 'regions')
    with pytest.raises(ValueError, match='profile_mismatch'):
        reconstruct(rows, descriptor, replace(profile, schema='other'), 'regions')
    with pytest.raises(ValueError, match='profile_mismatch'):
        reconstruct(rows, descriptor, profile, 'wider')
    with pytest.raises(ValueError, match='ineligible_use'):
        reconstruct(rows, descriptor, profile, 'regions', purpose='wiki')
    with pytest.raises(ValueError, match='pin_mismatch'):
        verify_rows(group['data'] + b'!', descriptor)
    spoofed = dict(dataset.rows[0], area='008', coordinate='007')
    with pytest.raises(ValueError, match='coordinate_mismatch'):
        encode_group(replace(dataset, rows=(spoofed,)), profile, 'regions')
    with pytest.raises(ValueError, match='missing_control'):
        encode_group(replace(dataset, coverage=replace(dataset.coverage, controls=())), profile, 'regions')
    with pytest.raises(ValueError, match='observed_scope_mismatch'):
        encode_group(replace(dataset, coverage=StatisticalCoverage(
            'regions', ('008',), ('008',), controls=('sum',))), profile, 'regions')
    if kind == 'derived':
        with pytest.raises(ValueError):
            replace(dataset, parents=())


@pytest.mark.parametrize('kind', ('native', 'derived'))
def test_commit_and_reopen_from_a_clean_root(tmp_path, kind):
    dataset, profile = sample(kind)
    group = encode_group(dataset, profile, 'regions')
    with DataSpace.open(tmp_path, mode='offline') as space:
        entry = {'dataset': dataset} if kind == 'native' else {'group': group}
        result = space.retain_records(profile=profile, selection='regions', **entry)
        ref, = result['references']
        assert result['receipt']['generation'] == ref.key
        assert result['group']['identity'] == group['identity']
        duplicate = space.retain_records(profile=profile, selection='regions', group=group)
        assert duplicate['references'] == (ref,)
        assert not space.inventory(TARGET, role='originals')
        assert len(space.inventory(TARGET, role='records')) == 1
        assert not (tmp_path / 'originals').exists()
    with DataSpace.open(tmp_path, create=False, mode='offline') as reopened:
        selected = reopened.resolve(TARGET, 'records', ISSUE, profile=profile, selection='regions')
        assert selected == ref
        page = reopened.open_records(selected)
        assert set(page) == {'rows', 'evidence'}
        assert page['rows'] == dataset.rows and page['evidence']['verified_rows'] == 1
        with pytest.raises(ValueError, match='selection_mismatch'):
            reopened.open_records(selected, profile=profile)
        restored = reopened.open_records(selected, profile=profile, selection='regions')
        assert restored['dataset'].identity == dataset.identity
        assert restored['dataset'].parents == dataset.parents
        assert restored['dataset'].rows[0]['period'].day == 10
        result = reopened.build(TARGET, issue=ISSUE, output='records', records_only=True,
                                profile=profile, record_scope='regions', select=('counters',))
        assert result.primary() == (ref,)
        assert result.dataset.identity == dataset.identity
        assert not (tmp_path / 'originals').exists()
        with pytest.raises(ValueError, match='profile_mismatch'):
            reopened.open_records(selected, profile=profile, selection='all')


def test_profiles_and_partial_scopes_do_not_compete_for_filenames(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        refs = []
        for scope, loss in (('regions', 'exact'), ('subset', 'exact'), ('regions', 'projection')):
            table, layout = sample(scope=scope, loss=loss)
            ref, = space.retain_records(profile=layout, selection=scope, dataset=table)['references']
            refs.append(ref)
        assert len({ref.relative_path for ref in refs}) == 3
        assert all(space.store.probe(ref) == 'ready' for ref in refs)
        assert len(space.inspect_inventory(TARGET, roles=('records',), profile='test.native.exact',
                                           selection='subset')['inventory']) == 1


def slot(space, table, profile, expected=''):
    return RecordCommit(space.store, 'russia/cbr/escrow/2026/test', '2026/sample.csv',
                        asset='main', target=TARGET, issue=ISSUE, table='counters', profile=profile,
                        selection='regions', source_identity=table.identity, expected_generation=expected)


def test_failed_verification_publication_and_acknowledgement(tmp_path, monkeypatch):
    first, profile = sample()
    second, _ = sample(value='2.00')
    old = encode_group(first, profile, 'regions')
    new = encode_group(second, profile, 'regions')
    with DataSpace.open(tmp_path, mode='offline') as space:
        owner = slot(space, first, profile)
        prior = owner.commit(owner.request, old)
        original = space.store.member(prior['generation'])
        stale = slot(space, second, profile)
        with pytest.raises(ValueError, match='stale_generation'):
            stale.commit(stale.request, new)
        update = slot(space, second, profile, prior['generation'])
        with pytest.raises(ValueError):
            verify_group(dict(new, data=b'broken'), profile, 'regions')
        assert space.read(original) == old['data']

        def fail(*args, **kwargs):
            raise OSError('injected')

        for method in ('_retain', '_apply_views'):
            with monkeypatch.context() as patch:
                patch.setattr(space.store, method, fail)
                with pytest.raises(OSError, match='injected'):
                    update.commit(update.request, new)
            assert space.read(original) == old['data']
            assert update.reconcile(update.request) is None
            assert space.store.list('records') == (original,)

        with monkeypatch.context() as patch:
            patch.setattr(update, '_receipt', fail)
            with pytest.raises(OSError, match='injected'):
                update.commit(update.request, new)
        recovered = update.reconcile(update.request)
        assert recovered['group'] == new['identity']
        assert update.commit(update.request, new) == recovered
        assert len(space.store.list('records')) == 2


def test_source_replay_does_not_inspect_originals(tmp_path, monkeypatch):
    from stratbox.sdk.space.planning.inventory import InventoryAccess
    rows = ({'subject': '007', 'value': Decimal('1.50'), 'raw_token': '01.50',
             'dimensions': (('section', 'a'),), 'period': ('2026-12-01', ISSUE)},)
    dataset = SourceDataset(TARGET, rows, issue_id=ISSUE, assessment=Assessment('complete'))
    with DataSpace.open(tmp_path, mode='offline') as space:
        ref, = write_records(space, space.capture, space.routes.resolve(TARGET), ISSUE, dataset,
                             source_sha256=sha256(b'known').hexdigest())
    with DataSpace.open(tmp_path, create=False, mode='offline') as space:
        monkeypatch.setattr(InventoryAccess, 'scan', lambda *args: pytest.fail('unexpected O scan'))
        result = space.build(TARGET, issue=ISSUE, output='records', records_only=True)
        assert result.primary() == (ref,)
        assert result.dataset.identity == dataset.identity
        assert not (tmp_path / 'originals').exists()


def test_projection_must_report_exactly_the_omitted_columns():
    dataset, profile = sample(loss='projection')
    group = encode_group(dataset, profile, 'regions')
    descriptor = group['descriptor']
    rows = verify_rows(group['data'], descriptor)
    for losses in ((), ('value',), ('other',), ('omitted', 'omitted')):
        with pytest.raises(ValueError, match='loss_claim_invalid'):
            reconstruct(rows, dict(descriptor, losses=losses), profile, 'regions')


def test_expected_generation_does_not_authorise_coverage_regression(tmp_path):
    base, profile = sample()
    full = replace(base, rows=(base.rows[0], dict(base.rows[0], area='008')),
                   coverage=StatisticalCoverage('regions', ('007', '008'), ('007', '008'), controls=('sum',)))
    partial = replace(base, coverage=StatisticalCoverage(
        'regions', ('007', '008'), ('007',), missing=('008',), controls=('sum',)))
    with DataSpace.open(tmp_path, mode='offline') as space:
        owner = slot(space, full, profile)
        prior = owner.commit(owner.request, encode_group(full, profile, 'regions'))
        for table in (partial, base):
            update = slot(space, table, profile, prior['generation'])
            with pytest.raises(ValueError, match='coverage_regression'):
                update.commit(update.request, encode_group(table, profile, 'regions'))
            assert owner.reconcile(owner.request) == prior
            assert len(space.store.list('records')) == 1


def test_unsupported_layout_and_wrong_purpose_are_rejected_during_preparation():
    dataset, profile = sample()
    inputs = dict(dataset=dataset, selection='regions', profile=profile)
    with StrategyBox() as box:
        for incompatible in (dict(profile=replace(profile, inverse='other')),
                             dict(profile=replace(profile, kind='derived')),
                             dict(purpose='presentation'), dict(selection='other')):
            with pytest.raises(ValueError, match='transition_unavailable'):
                box.prepare('operation.records.encode', inputs={**inputs, **incompatible})
            assert box._session is None


def test_equal_profile_names_with_distinct_layouts_have_separate_occurrences(tmp_path):
    dataset, first = sample()
    second = replace(first, schema='sample.2', order=tuple(reversed(first.order)))
    with DataSpace.open(tmp_path, mode='offline') as space:
        saved = []
        for profile in (first, second):
            ref, = space.retain_records(dataset=dataset, profile=profile, selection='regions')['references']
            saved.append(ref)
        assert saved[0].relative_path != saved[1].relative_path
        for profile, ref in zip((first, second), saved):
            assert space.resolve(TARGET, 'records', ISSUE, profile=profile, selection='regions') == ref
        with pytest.raises(ValueError, match='profile_version_required'):
            space.resolve(TARGET, 'records', ISSUE, profile=first.id, selection='regions')
