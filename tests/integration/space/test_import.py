"""One-time migration preserves evidence and never writes to the former source folder."""
from datetime import date
import json

import pytest

from stratbox.sdk import DataSpace
from tests.domains_target.fns.fixtures import encoded, fixture


def test_reconcile_copy_and_reuse_without_disclosing_the_former_root(tmp_path):
    previous = tmp_path / 'old'
    (previous / 'nested').mkdir(parents=True)
    data = encoded(fixture(count=1))
    (previous / 'a.json').write_bytes(data)
    (previous / 'nested' / 'b.json').write_bytes(data)
    (previous / 'unrelated.txt').write_text('notes')
    with DataSpace.open(tmp_path / 'space', mode='offline') as space:
        plan = space.plan_import('fns.sme', previous)
        assert [x.status for x in plan.items] == ['new', 'duplicate', 'unsupported']
        assert not space.inventory('fns.sme')
        with pytest.raises(ValueError, match='unresolved'):
            space.import_originals(plan)
        run = space.import_originals(plan, allow_partial=True)
        assert run.outcome == 'partial'
        assert space.read(run.original_ref) == data
        assert str(previous) not in json.dumps(run.manifest)
        assert space.open_result('import.originals', run.run_id).original_ref == run.original_ref
        second = space.plan_import('fns.sme', previous)
        assert second.items[0].status == 'known'
        assert space.import_originals(second, allow_partial=True).original_ref == run.original_ref
        assert (previous / 'a.json').read_bytes() == data
        assert (previous / 'nested' / 'b.json').read_bytes() == data


def test_reconcile_detects_conflicts_and_changes_before_publishing(tmp_path):
    previous = tmp_path / 'old'
    previous.mkdir()
    first = previous / 'a.json'
    second = previous / 'b.json'
    first.write_bytes(encoded(fixture(count=1)))
    second.write_bytes(encoded(fixture(count=2)))
    with DataSpace.open(tmp_path / 'space', mode='offline') as space:
        plan = space.plan_import('fns.sme', previous)
        assert {x.status for x in plan.items} == {'ambiguous'}
        with pytest.raises(ValueError, match='no_ready_files'):
            space.import_originals(plan, allow_partial=True)
        second.write_bytes(encoded(fixture(date(2026, 10, 10), count=1)))
        with pytest.raises(ValueError, match='inventory_changed'):
            space.import_originals(plan)
        assert not space.inventory('fns.sme')
        run = space.import_originals(space.plan_import('fns.sme', previous))
        assert len(run.original_refs) == 2
        first.write_bytes(encoded(fixture(count=3)))
        assert space.plan_import('fns.sme', previous).items[0].status == 'different_revision'
        with pytest.raises(ValueError, match='separate_directory'):
            space.plan_import('fns.sme', tmp_path)
        with pytest.raises(ValueError, match='separate_directory'):
            space.plan_import('fns.sme', space.incoming('fns.sme'))


def test_minfin_sibling_workbooks_keep_their_own_publisher_identities(tmp_path):
    from tests.integration.notebook_tasks.test_frank_directory import book
    monthly = 'minfin.fedbud.annex3.monthly'
    annual = 'minfin.fedbud.annex3.annual'
    with DataSpace.open(tmp_path, mode='offline') as space:
        folder = space.incoming(monthly)
        assert folder == space.incoming(annual)
        for tag in ('mes', 'god'):
            (folder / f'Prilozhenie_3_dannye_109-111_demo_{tag}.xlsx').write_bytes(book(tag))
        one, = space.admit(monthly)
        two, = space.admit(annual)
        assert one.metadata['issue'] == 'id_57:80042'
        assert two.metadata['issue'] == 'id_57:80041'
        assert one.prefix != two.prefix
