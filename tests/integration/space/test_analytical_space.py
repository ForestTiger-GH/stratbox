"""One-root acquisition, conversion and replay with private job state isolated."""
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace

import pytest

from stratbox.sdk import DataSpace
from stratbox.sdk.analytical.execution.context import TaskContext
from stratbox.sdk.analytical.forms.reporting_forms_originals import stage_form_files
from stratbox.sdk.analytical.workspace import _journal_report
from stratbox.sdk._requests import _logical_request
from tests.domains_target.frank_rg.names import SUPPLIER_NAMES
from tests.integration.notebook_tasks.test_dbf_exports import HTTP, INDEX, archive_bytes
from tests.integration.notebook_tasks.test_frank_directory import book
from tests.integration.standard_routes.test_selective_form_exports_example import dbf_bytes


FORM = 'cbr.reporting_forms.f101'
QUERY = {'form_codes': ('101',), 'dates_override': ('2026-04-01',)}


def test_online_dbf_conversion_has_no_implicit_original_or_archive_and_reopens_offline(tmp_path):
    url = 'https://www.cbr.ru/vfs/credit/forms/101-20260401.zip'
    data = archive_bytes({'Tables/ORIGINAL.DBF': dbf_bytes(b'0001.20')})
    http = HTTP({url: data})
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        result = space.run('dbf_csv', **QUERY)
        assert result.outcome in {'succeeded', 'partial'}, result.manifest['failure']
        assert http.requests == [INDEX, url]
        assert not space.inventory(FORM)
        assert not result.product_refs
        assert {ref.member for ref in result.selection} == {
            'tables/original.csv', 'tables/original.csv.preservation.json'}
        assert {ref.role for ref in result.selection} == {'technical'}
        assert {ref.metadata['source_sha256'] for ref in result.selection} == {sha256(data).hexdigest()}
        csv, = (file for file in result.files() if file.suffix == '.csv')
        assert b'0001.20' in csv.read_bytes()
    with DataSpace.open(tmp_path, mode='rebuild') as space:
        assert space.open_result('dbf_csv', result.run_id).selection == result.selection
        # Job internals cannot silently become the registered original for a fresh conversion.
        absent = space.run('dbf_csv', **QUERY)
        assert absent.outcome == 'failed' and not absent.selection


def test_explicit_dbf_and_container_preservation_share_the_readable_revision(tmp_path):
    dbf = dbf_bytes(b'0001.20')
    source = archive_bytes({'Tables/ORIGINAL.DBF': dbf})
    with DataSpace.open(tmp_path, mode='offline') as space:
        inbox = space.incoming(FORM) / '101-20260401.zip'
        inbox.write_bytes(source)
        (registered,) = space.admit(FORM)
        result = space.run('dbf_csv', save_dbf=True, save_originals=True, **QUERY)
        assert result.outcome == 'succeeded', result.manifest['failure']
        assert {ref.member: space.read(ref) for ref in result.original_refs} == {
            'source.zip': source, 'members/tables/original.dbf': dbf}
        assert registered in result.original_refs
        assert len({(ref.prefix, ref.revision) for ref in result.selection}) == 1
        assert len(result.technical_refs) == 2 and not result.product_refs
        assert all(str(tmp_path).encode() not in space.read(ref) for ref in result.technical_refs)
        assert inbox.read_bytes() == source
    with DataSpace.open(tmp_path, mode='rebuild') as space:
        again = space.run('dbf_csv', save_originals=True, **QUERY)
        assert again.outcome == 'succeeded', again.manifest['failure']
        assert again.original_refs == (registered,)
        assert again.technical_refs == result.technical_refs
        assert space.open_result('dbf_csv', result.run_id).selection == result.selection


def test_frank_mixed_deliveries_retain_history_select_latest_and_leave_inputs_untouched(tmp_path):
    source, old = SUPPLIER_NAMES[0]
    latest = old.replace('2026-05-01', '2026-06-01')
    with DataSpace.open(tmp_path, mode='offline') as space:
        past = space.incoming(source, '2026-05-01') / old
        past.write_bytes(book('earlier'))
        first = space.run('frank_rg', expected_families=[source])
        assert first.outcome == 'succeeded'
        past.unlink()  # Simulate the supplier retaining only its most recent release.
        current = space.incoming(source, '2026-06-01') / latest
        current.write_bytes(book('latest'))
        second = space.run('frank_rg', expected_families=[source])
        assert second.outcome == 'succeeded'
        assert second.original_ref.metadata['issue'] == '2026-06-01'
        assert {ref.metadata['issue'] for ref in space.inventory(source)} == {'2026-05-01', '2026-06-01'}
        assert second.files()[0].read_bytes() == current.read_bytes()
        assert not second.product_refs and not list(tmp_path.rglob('*.zip'))
        with pytest.raises(ValueError, match='cannot modify'):
            space.run('frank_rg', expected_families=[source], cleanup_mode='apply')


def test_offline_cbr_selection_can_use_a_registered_original_without_a_job_cache(tmp_path):
    target = 'cbr.funding.dep_corp'
    with DataSpace.open(tmp_path, mode='rebuild') as space:
        original, = space.capture(target, '', book('registered'), filename='source.xlsx')
        result = space.run('cbr_originals', source_ids=[target])
        assert result.outcome == 'succeeded', result.manifest['failure']
        assert result.selection == (original,) and space.inventory(target) == (original,)
        assert result.files() == (space.store.path(original),)


def test_managed_form_alias_cannot_relabel_a_different_published_issue(tmp_path):
    wrong = tmp_path / '101-20260501.dbf'
    wrong.write_bytes(b'ignored')
    with pytest.raises(ValueError, match='contradicts'):
        with stage_form_files({('101', '2026-04-01'): wrong}, tmp_path):
            pytest.fail('A conflicting reporting date cannot anchor a form conversion.')


def test_logical_identity_omits_host_paths_and_coverage_keeps_inventory_identity():
    def options(root):
        return {'original_inputs': {'debt': {'2026-01-01': root + '/debt.xlsx'}},
                'space_form_files': {('101', '2026-04-01'): Path(root) / 'source.dbf'}}
    assert _logical_request('options', options('/one')) == _logical_request('options', options('/two'))
    profile = SimpleNamespace(box=SimpleNamespace(settings=SimpleNamespace(max_workers=1)),
                              providers={'filestore': None})
    context = TaskContext(profile, Path('jobs'), Path('products'), 'offline')
    context.expect('issues', ['2026-04-01'], source='calendar', basis_identity='first')
    with pytest.raises(ValueError, match='Inconsistent'):
        context.expect('issues', ['2026-04-01'], source='calendar', basis_identity='other')


def test_journal_window_does_not_attribute_other_tasks_to_the_current_run():
    facts = tuple(SimpleNamespace(kind='run.finished', run_id=run, data={'outcome': outcome})
                  for run, outcome in [('foreign', 'failed'), ('child', 'succeeded')])
    journal = SimpleNamespace(checkpoint=lambda: SimpleNamespace(tail=2),
        read_page=lambda **kwargs: SimpleNamespace(facts=facts, scanned_through=2))
    box = SimpleNamespace(session=SimpleNamespace(journal=journal))
    report, diagnostics = _journal_report(box, SimpleNamespace(tail=0, stream_id='test'), run_ids={'child'})
    assert report['action_outcomes'] == {'succeeded': 1}
    assert diagnostics == []
