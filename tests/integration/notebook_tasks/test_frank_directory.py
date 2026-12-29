"""Controlled complete delivered-directory workflows preserve reviewed bytes."""
from hashlib import sha256
from io import BytesIO
import json
from zipfile import ZipFile

import pytest
from openpyxl import Workbook

from stratbox.core.storage.filestore import LocalFileStore
from stratbox.domains.russia.frank_rg.common.naming import canonical_filename
from stratbox.domains.russia.frank_rg.methods.publications.recognition import recognize
from stratbox.sdk import StrategyBox
from stratbox.sdk.analytical import AnalyticalWorkspace
from tests.domains_target.frank_rg.names import SUPPLIER_NAMES


def book(label):
    workbook = Workbook()
    workbook.active['A1'] = label
    output = BytesIO()
    workbook.save(output)
    workbook.close()
    return output.getvalue()


def test_full_frank_preview_resolves_versions_preserves_and_applies_exact_changes(tmp_path):
    from examples.tasks.frank_directory import preview_frank_directory, apply_frank_directory
    supplier = 'FRG. Экспресс-мониторинг рынка. Выдачи. 2026-06-01.xlsx'
    older = 'FRG. Экспресс-мониторинг рынка. Выдачи. 2026-05-01.xlsx'
    rule, period, format, problem = recognize(supplier)
    assert problem is None
    canonical = canonical_filename(period, rule, format)
    originals = {supplier: book('explicit preferred revision'), older: book('older issue'),
        canonical: book('superseded same-issue revision')}
    for name, value in originals.items():
        (tmp_path / name).write_bytes(value)
    (tmp_path / 'unrelated.txt').write_bytes(b'leave unknown files alone')
    with StrategyBox(providers={'filestore': LocalFileStore(tmp_path)}) as box:
        ambiguous = preview_frank_directory(box, delete_others=True, replace_existing=True)
        assert ambiguous.conflicts
        assert all((tmp_path / name).read_bytes() == value for name, value in originals.items())
        with pytest.raises(ValueError, match='conflicts'):
            apply_frank_directory(box, ambiguous, reviewed_digest=ambiguous.digest)
        plan = preview_frank_directory(box, delete_others=True, replace_existing=True,
            archive_latest=True, preferred_paths={(rule.source_id, period.text): supplier})
        assert not plan.conflicts and len(plan.actions) == 3
        assert not (tmp_path / 'archives').exists()
        with pytest.raises(ValueError, match='reviewed'):
            apply_frank_directory(box, plan, reviewed_digest='another-review')
        result = apply_frank_directory(box, plan, reviewed_digest=plan.digest)
        assert all(receipt.status == 'confirmed' for receipt in result['receipts'])
        assert all(item['outcome'] == 'succeeded' for item in result['outcomes'])
        assert (tmp_path / canonical).read_bytes() == originals[supplier]
        assert not (tmp_path / supplier).exists() and not (tmp_path / older).exists()
        assert (tmp_path / 'unrelated.txt').read_bytes() == b'leave unknown files alone'
        with ZipFile(tmp_path / result['archive']['reference'].location) as archive:
            assert set(archive.namelist()) == set(originals)
            for name, value in originals.items():
                assert archive.read(name) == value


def test_frank_preview_cannot_delete_a_file_changed_after_review(tmp_path):
    from examples.tasks.frank_directory import preview_frank_directory, apply_frank_directory
    supplier = 'FRG. Экспресс-мониторинг рынка. Выдачи. 2026-06-01.xlsx'
    (tmp_path / supplier).write_bytes(book('reviewed original'))
    with StrategyBox(providers={'filestore': LocalFileStore(tmp_path)}) as box:
        plan = preview_frank_directory(box)
        assert len(plan.actions) == 1 and plan.actions[0]['operation'] == 'move'
        changed = book('changed after review')
        (tmp_path / supplier).write_bytes(changed)
        with pytest.raises(RuntimeError, match='maintenance_apply'):
            apply_frank_directory(box, plan, reviewed_digest=plan.digest)
        assert (tmp_path / supplier).read_bytes() == changed


def test_analytical_archive_covers_all_families_and_repeats_identically(tmp_path):
    source = tmp_path / 'input'
    source.mkdir()
    expected = {}
    for family, filename in SUPPLIER_NAMES:
        rule, period, format, problem = recognize(filename)
        assert problem is None
        content = family.encode('utf-8')
        (source / filename).write_bytes(content)
        expected[canonical_filename(period, rule, format)] = content
    newest = '2026-06 week 1_Экспресс выдачи — Weekly.xlsx'
    older = '2026-05 week 6_Экспресс выдачи — Weekly.xlsx'
    for filename in (newest, older):
        (source / filename).write_bytes(filename.encode('utf-8'))
    del expected['2026-05 week 3_Экспресс выдачи — Weekly.xlsx']
    expected[newest] = newest.encode('utf-8')
    redundant_name = '2026-05-01_Экспресс выдачи.xlsx'
    (source / redundant_name).write_bytes(expected[redundant_name])
    unknown = source / 'supplier-readme.xlsx'
    unknown.write_bytes(b'unknown')
    ignored = source / 'nested'
    ignored.mkdir()
    (ignored / '2026-08 week 1_Экспресс выдачи — Weekly.xlsx').write_bytes(b'ignored')
    original_names = sorted(item.name for item in source.iterdir())
    workspace = AnalyticalWorkspace(tmp_path / 'state', output_root=tmp_path / 'output')
    first = workspace.run('frank_rg', input_dir=source, show_catalog=False)
    assert first.outcome == 'succeeded', first.manifest['failure']
    assert first.manifest['coverage']['groups']['report_families']['expected'] == 14
    assert first.manifest['coverage']['groups']['report_families']['processed'] == 14
    assert first.manifest['metrics']['families'] == 14
    report_bytes = (first.output_dir / 'selection_report.json').read_bytes()
    report = json.loads(report_bytes)
    assert report['unknown_files'] == [str(unknown)]
    assert report['duplicate_resolutions'][0]['selected'] == str(source / redundant_name)
    assert not report['missing_families']
    assert sorted(item.name for item in source.iterdir()) == original_names
    result_path, = first.files()
    with ZipFile(result_path) as zipped:
        assert set(zipped.namelist()) == {*expected, 'selection_report.json'}
        assert zipped.read('selection_report.json') == report_bytes
        assert all(zipped.read(name) == data for name, data in expected.items())
    repeat = workspace.run('frank_rg', input_dir=source, show_catalog=False)
    assert repeat.outcome == 'succeeded', repeat.manifest['failure']
    assert sha256(result_path.read_bytes()).digest() == sha256(repeat.files()[0].read_bytes()).digest()


def test_missing_families_gate_cleanup_and_partial_archiving(tmp_path):
    source = tmp_path / 'input'
    source.mkdir()
    family, filename = SUPPLIER_NAMES[0]
    supplied = source / filename
    supplied.write_bytes(b'source bytes')
    workspace = AnalyticalWorkspace(tmp_path / 'state', output_root=tmp_path / 'output')
    partial = workspace.run('frank_rg', input_dir=source, cleanup_mode='rename_remove_old')
    assert partial.outcome == 'partial', partial.manifest['failure']
    assert partial.manifest['coverage']['groups']['report_families']['missing'] == 13
    assert partial.manifest['metrics']['maintenance_status'] == 'blocked'
    assert len(partial.files()) == 1 and supplied.exists()
    required = workspace.run('frank_rg', input_dir=source, allow_partial=False)
    assert required.outcome == 'failed' and not required.files()
    exact = workspace.run('frank_rg', input_dir=source, expected_families=[family], allow_partial=False)
    assert exact.outcome == 'succeeded', exact.manifest['failure']
    assert exact.manifest['coverage']['groups']['report_families']['expected'] == 1


def test_confirmed_frank_archive_survives_failed_copy(tmp_path, monkeypatch):
    from stratbox.sdk.analytical import frank_directory

    source = tmp_path / 'input'
    source.mkdir()
    family, filename = SUPPLIER_NAMES[0]
    (source / filename).write_bytes(b'archive member')
    workspace = AnalyticalWorkspace(tmp_path / 'state', output_root=tmp_path / 'output')

    def fail_copy(*args, **kwargs):
        raise OSError('Controlled maintenance failure after archive delivery')

    monkeypatch.setattr(frank_directory, '_apply', fail_copy)
    result = workspace.run('frank_rg', input_dir=source, expected_families=[family], cleanup_mode='copy_latest')
    assert result.outcome == 'succeeded', result.manifest['failure']
    assert result.manifest['metrics']['maintenance_status'] == 'failed'
    assert len(result.files()) == 1 and (source / filename).is_file()
    backups = json.loads((result.output_dir / 'FRG_maintenance_backups.json').read_text('utf-8'))['backups']
    assert backups[str(source / filename)]['sha256'] == sha256(b'archive member').hexdigest()


def test_frank_file_and_archive_limits_are_independent(tmp_path):
    source = tmp_path / 'input'
    source.mkdir()
    chosen = SUPPLIER_NAMES[:2]
    for (_, filename), contents in zip(chosen, (b'short', b'oversized')):
        (source / filename).write_bytes(contents)
    workspace = AnalyticalWorkspace(tmp_path / 'state', output_root=tmp_path / 'output')
    options = dict(input_dir=source, expected_families=[family for family, _ in chosen],
                   include_report_in_zip=False, show_catalog=False)
    bounded = workspace.run('frank_rg', max_member_bytes=7, **options)
    assert bounded.outcome == 'partial', bounded.manifest['failure']
    report = json.loads((bounded.output_dir / 'selection_report.json').read_text('utf-8'))
    assert report['family_conflicts'][chosen[1][0]]['code'] == 'archive.member_size_limit'
    with ZipFile(bounded.files()[0]) as zipped:
        assert len(zipped.namelist()) == 1 and zipped.read(zipped.namelist()[0]) == b'short'

    aggregate = workspace.run('frank_rg', max_unpacked_bytes=7, **options)
    assert aggregate.outcome == 'failed' and not aggregate.files()
    assert aggregate.manifest['outcome']['coverage'] == 'complete'
    limit = workspace.run('frank_rg', max_files=1, **options)
    assert limit.outcome == 'failed' and not limit.files()
    assert 'storage.inventory_limit' in limit.manifest['journal']['diagnostic_counts']
