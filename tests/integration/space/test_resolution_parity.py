"""Paired review and writer observations over a fixed local inventory."""
from datetime import date
from hashlib import sha256

import pytest

from stratbox.sdk import DataSpace
from tests.integration.notebook_tasks.http_fixture import ResourceHTTP
from tests.integration.space.test_series import BANK, DAY, FORM, HTML, OFFICE_TIME, REFRESH
from tests.integration.space.test_history_reuse import SOURCE, _JULY, _ten_measure_publication
from tests.integration.standard_routes.test_selected_cbr_forms import form_archive


ACQUIRE = 'operation.series.acquire'


def _files(root):
    # SQLite's transient shared-memory locks are not workspace publications.
    return {entry.relative_to(root).as_posix(): sha256(entry.read_bytes()).hexdigest()
            for entry in root.rglob('*') if entry.is_file() and not entry.name.endswith('-shm')}


def test_preparation_detaches_nested_input_and_does_not_inspect_or_reserve(tmp_path, monkeypatch):
    filters = {'groups': [{'names': ['a', 'b']}]}
    with DataSpace.open(tmp_path, mode='offline') as space:
        before = _files(tmp_path)
        def forbidden(*args, **kwargs):
            pytest.fail('Preparation inspected an inventory or acquired material.')
        monkeypatch.setattr(space, '_scan_collection', forbidden)
        monkeypatch.setattr(space, 'box', forbidden)
        plan = space.prepare(REFRESH, target=FORM, issue=date.fromisoformat(DAY), parameters=filters)
        filters['groups'][0]['names'].append('late')
        assert plan.arguments['parameters']['groups'][0]['names'] == ('a', 'b')
        with pytest.raises(TypeError):
            plan.arguments['parameters']['groups'][0]['names'] = ('replacement',)
        equivalent = space.prepare(REFRESH, target=FORM, issue=DAY, representation='technical',
                                   parameters={'groups': [{'names': ['a', 'b']}]})
        assert plan.digest == equivalent.digest
        assert _files(tmp_path) == before


def test_office_clock_capture_day_and_publication_date_are_independent(tmp_path):
    http = ResourceHTTP({})
    with DataSpace.open(tmp_path, mode='offline', providers={'http': http}) as space:
        path = space.incoming(BANK) / 'c20261012t231112z.html'
        path.write_bytes(HTML.read_bytes())
        plan = space.prepare(REFRESH, target=BANK, official_as_of='2026-10-01')
        before = _files(tmp_path)
        item, = space.preflight(plan, discover=True).items
        assert (item.action, item.issue, item.role) == ('admit', OFFICE_TIME, 'records')
        assert _files(tmp_path) == before and not http.requests
        result = space.run(plan)
        row = result.table('offices')
        assert not result.original_refs
        assert row.metadata['source_sha256'] == sha256(path.read_bytes()).hexdigest()
        assert row.metadata['captured_on'] == '2026-10-13'
        assert row.metadata['official_as_of'] == '2026-10-01'
        path.unlink()
        local = space.prepare(ACQUIRE, target=BANK, issue='2026-10-13T02:11:12+03:00')
        assert space.preflight(local).counts == {'reuse': 1}
        assert space.run(local).records_refs == (row,)
        assert not http.requests


def test_conflicting_office_candidates_are_rechecked_before_writing(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        folder = space.incoming(BANK)
        (folder / 'c20261012t231112z.html').write_bytes(HTML.read_bytes())
        plan = space.prepare(REFRESH, target=BANK, issue=OFFICE_TIME)
        assert space.preflight(plan).counts == {'admit': 1}
        (folder / 'other.html').write_bytes(b'different')
        assert space.preflight(plan).counts == {'conflict': 1}
        with pytest.raises(ValueError, match='ambiguous_revision'):
            space.run(plan)
        assert not space.store.list('records')


def test_direct_conversion_cannot_imply_an_original(tmp_path):
    http = ResourceHTTP({})
    with DataSpace.open(tmp_path, mode='offline', providers={'http': http}) as space:
        converted = space.run('operation.dbf.export_csv', target=FORM, issue=DAY,
                              filename='101-20260401.zip', material=form_archive())
        assert len(converted.technical_refs) == 2 and not converted.original_refs
        plan = space.prepare(REFRESH, target=FORM, issue=DAY)
        item, = space.preflight(plan).items
        assert (item.action, item.role, item.members) == ('compute', 'technical', 2)
        assert space.run(plan).technical_refs == converted.technical_refs
        for task, extra in ((ACQUIRE, {}), (REFRESH, {'representation': 'originals'}),
                            (REFRESH, {'retain_original': True})):
            original = space.prepare(task, target=FORM, issue=DAY, **extra)
            assert space.preflight(original).counts == {'missing': 1}
            with pytest.raises(FileNotFoundError):
                space.run(original)
        assert not http.requests


@pytest.mark.parametrize('state', ['conflict', 'restore', 'missing'])
def test_writer_rechecks_each_member_after_review(tmp_path, state):
    with DataSpace.open(tmp_path, mode='offline') as space:
        result = space.run('operation.dbf.export_csv', target=FORM, issue=DAY,
                           filename='101-20260401.zip', material=form_archive())
        plan = space.prepare(ACQUIRE, target=FORM, issue=DAY, representation='technical')
        assert space.preflight(plan).counts == {'reuse': 1}
        sidecar = next(ref for ref in result.technical_refs if ref.member.endswith('.json'))
        path = space.store.path(sidecar)
        if state == 'conflict':
            path.write_bytes(b'changed')
        else:
            path.unlink()
            if state == 'missing':
                space.store.checked(f'.stratbox/objects/{sidecar.sha256[:2]}/{sidecar.sha256}').unlink()
        before = _files(tmp_path)
        assert space.preflight(plan).counts == {state: 1}
        assert _files(tmp_path) == before
        if state == 'restore':
            assert space.run(plan).selection == result.selection
            assert sha256(path.read_bytes()).hexdigest() == sidecar.sha256
        elif state == 'conflict':
            with pytest.raises(ValueError, match='changed'):
                space.run(plan)
            assert path.read_bytes() == b'changed'
        else:
            with pytest.raises(FileNotFoundError):
                space.run(plan)
            assert not path.exists()


def test_explicit_history_date_matches_manual_admission(tmp_path):
    http = ResourceHTTP({})
    with DataSpace.open(tmp_path, mode='offline', providers={'http': http}) as space:
        (space.incoming(SOURCE) / '01072022.xlsx').write_bytes(_ten_measure_publication())
        plan = space.prepare('escrow_history', issues=(_JULY,))
        item, = space.preflight(plan).items
        assert (item.issue, item.action) == (_JULY, 'admit')
        result = space.run(plan)
        assert result.outcome == 'succeeded' and result.original_ref.metadata['issue'] == _JULY
        assert not http.requests
