"""Dry checks, one-shot index sharing and exact published-edition reuse."""

import pytest

from stratbox.sdk import DataSpace
from tests.integration.notebook_tasks.test_dbf_exports import HTTP, INDEX, archive_bytes
from tests.integration.space.test_banking_forms_reuse import DAY, NEXT, TARGET, OPTIONS, NAME, _dbf


def tree(root):
    return {str(p.relative_to(root)): p.stat().st_size if p.is_file() else None for p in root.rglob('*')}


def test_preflight_has_no_disk_effect_and_does_not_infer_completion(tmp_path):
    http = HTTP({})
    with DataSpace.open(tmp_path, network='offline', providers={'http': http}) as space:
        folder = space.incoming(TARGET)
        (folder / NAME).write_bytes(_dbf())
        plan = space.prepare('dbf_csv', form_codes=('135', '101'), dates_override=(DAY, NEXT))
        before = tree(tmp_path)
        report = space.preflight(plan, discover=True)
        assert report.closed and report.counts == {'admit': 1, 'missing': 3}
        assert len(report.gaps) == 3 and not http.requests
        assert space.preflight('escrow_history').counts == {'need_index': 1}
        assert space.preflight('operation.series.acquire', target=TARGET, issue=DAY).counts == {'admit': 1}
        assert space.preflight('cbr_originals').counts == {'missing': 50}
        for key in ('kep2', 'frank_rg', 'banking_forms', 'industry_apk', 'regional_mart'):
            assert space.preflight(key).items
        assert tree(tmp_path) == before
    with DataSpace.open(tmp_path) as other:
        with pytest.raises(ValueError, match='binding'):
            other.preflight(plan)


def test_one_discovery_for_preview_and_run_then_verify_pair_and_restore(tmp_path):
    url = 'https://www.cbr.ru/vfs/credit/forms/135-20260401.zip'
    http = HTTP({url: archive_bytes({'032026_135_3.DBF': _dbf()})})
    args = dict(form_codes=('135',), dates_override=(DAY,), save_originals=False)
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        plan = space.prepare('dbf_csv', **args)
        before = tree(tmp_path)
        assert space.preflight(plan).counts == {'fetch': 1}
        assert not http.requests
        assert space.preflight(plan, discover=True).counts == {'fetch': 1}
        assert http.requests == [INDEX] and tree(tmp_path) == before
        first = space.submit(plan).result(timeout=90)
        assert first.outcome == 'succeeded' and http.requests == [INDEX, url]
        assert space.preflight(plan).counts == {'reuse': 1}
        assert space.preflight('dbf_csv', **{**args, 'save_originals': True}).counts == {'fetch': 1}
        companion = next(r for r in first.technical_refs if r.member.endswith('.json'))
        path = space.store.path(companion)
        body = path.read_bytes()
        path.unlink()
        assert space.preflight(plan).counts == {'restore': 1}
        assert not path.exists()
        again = space.run(plan)
        assert path.read_bytes() == body and again.technical_refs == first.technical_refs
        from zipfile import ZipFile
        exchange = tmp_path.parent / (tmp_path.name + '-exchange')
        with space.export_zip(again) as transfer, ZipFile(transfer.path) as archive:
            assert len(archive.namelist()) == 3 and 'dbf_collection_report.json' in archive.namelist()
            archive.extractall(exchange)
        with DataSpace.open(tmp_path.parent / (tmp_path.name + '-copy'), mode='offline') as other:
            moved = other.import_dbf_technical(exchange)
            assert moved.outcome == 'succeeded', moved.manifest
            assert other.preflight('dbf_csv', **args).counts == {'reuse': 1}
        path.write_bytes(b'changed')
        assert space.preflight(plan).items[0].action in {'conflict', 'invalid'}
        assert path.read_bytes() == b'changed' and http.requests == [INDEX, url]


def test_fresh_receipt_reuses_exact_edition_until_late_delivery(tmp_path, monkeypatch):
    from stratbox.sdk.analytical.workspace import AnalyticalWorkspace
    http = HTTP({})
    with DataSpace.open(tmp_path, mode='offline', providers={'http': http}) as space:
        path = space.incoming(TARGET) / NAME
        path.write_bytes(_dbf())
        plan = space.prepare('banking_forms', **OPTIONS)
        first = space.run(plan)
        assert first.outcome == 'succeeded' and first.product_refs
        assert space.preflight(plan).counts == {'reuse': 1}
        with monkeypatch.context() as patch:
            patch.setattr(AnalyticalWorkspace, 'run_with_progress', lambda *a, **k: pytest.fail('Repeated execution'))
            repeat = space.submit(plan).result(timeout=90)
            assert repeat.run_id != first.run_id and repeat.manifest['reused_from'] == first.run_id
            assert repeat.product_refs == first.product_refs and repeat.reports() == first.reports()
            assert space.open_result('banking_forms', repeat.run_id).files() == first.files()
        path.write_bytes(_dbf('77'))
        assert space.preflight(plan).counts == {'admit': 1}
        changed = space.run(plan)
        assert changed.outcome == 'succeeded' and changed.records_refs != first.records_refs
        assert not http.requests and space.open_result('banking_forms', first.run_id).product_refs
