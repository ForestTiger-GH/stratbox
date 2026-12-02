"""Controlled complete delivered-directory workflows preserve reviewed bytes."""
from io import BytesIO
from zipfile import ZipFile

import pytest
from openpyxl import Workbook

from stratbox.core.storage.filestore import LocalFileStore
from stratbox.domains.frank_rg.common.naming import canonical_filename
from stratbox.domains.frank_rg.methods.publications.recognition import recognize
from stratbox.sdk import StrategyBox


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
