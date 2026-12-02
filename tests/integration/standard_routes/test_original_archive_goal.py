"""Original preservation has independent completeness and exact physical proof."""
from io import BytesIO
from zipfile import ZipFile

import pytest

from stratbox.actions.catalog import DomainCatalog
from stratbox.core.storage.filestore import LocalFileStore
from stratbox.sdk import StrategyBox
from stratbox.shared.data.expectations import ExpectationSet, MemberKey
from stratbox.shared.data.materials.carriers import Material


def inventory(*names, closed=True):
    return ExpectationSet('controlled-original-archive', 'independent-caller-inventory',
        required=tuple(MemberKey('archive_member', 'controlled-original-archive', (('name', name),))
                       for name in names), closed=closed)


@pytest.mark.parametrize('expected,status,missing', (
    (inventory('one.unknown', 'two.unknown'), 'complete', 0),
    (inventory('one.unknown', 'two.unknown', 'missing.unknown'), 'partial', 1),
    (inventory('one.unknown', 'two.unknown', closed=False), 'unknown', 0),
))
def test_original_archive_keeps_exact_bytes_and_independent_coverage(tmp_path, expected, status, missing):
    members = tuple({'name': name, 'material': Material(value)} for name, value in (
        ('one.unknown', b'unknown scientific layout\x00exact original one'),
        ('two.unknown', b'unknown scientific layout\xffexact original two'),
    ))
    store = LocalFileStore(tmp_path)
    with StrategyBox(domains=DomainCatalog({}), providers={'filestore': store}) as box:
        plan = box.prepare('scenario.archive.originals', inputs={
            'members': members, 'expected': expected, 'destination': 'originals',
        })
        commands = [task.command.id for task in plan.tasks if hasattr(task, 'command')]
        assert commands == ['command.archive.pack', 'command.artifact.commit']
        with box.run(plan) as result:
            assert result.outcome in {'succeeded', 'partial'}, result.diagnostics
            assert result.output('assessment').status == status
            assert result.output('coverage').counts.missing == missing
            assert result.output('coverage').expectation_identity == expected.identity
            receipt = result.output('receipt')
            assert receipt.status == 'confirmed'
            reference = result.output('reference')
            assert reference.effect_id == receipt.effect_id
            retained_bytes = (tmp_path / reference.location).read_bytes()
            with ZipFile(BytesIO(retained_bytes)) as archive:
                assert archive.namelist() == ['one.unknown', 'two.unknown']
                for member in members:
                    assert archive.read(member['name']) == member['material'].data


def test_original_goal_requires_inventory_independent_of_successful_members(tmp_path):
    with StrategyBox(domains=DomainCatalog({}), providers={'filestore': LocalFileStore(tmp_path)}) as box:
        with pytest.raises((ValueError, TypeError), match='required|missing'):
            box.prepare('scenario.archive.originals', inputs={
                'members': (Material(b'original'),), 'destination': 'originals',
            })


def test_archive_rejects_an_observation_expectation_before_writing(tmp_path):
    expected = ExpectationSet('wrong-kind', 'independent', required=(
        MemberKey('coordinate', 'wrong-kind', (('name', 'original'),)),), closed=True)
    with StrategyBox(domains=DomainCatalog({}), providers={'filestore': LocalFileStore(tmp_path)}) as box:
        with box.invoke('scenario.archive.originals', inputs={
                'members': ({'name': 'original', 'material': Material(b'exact')},),
                'expected': expected, 'destination': 'originals'}) as result:
            assert result.outcome != 'succeeded'
            assert any(item.code == 'expectation.invalid_coordinate' for item in result.diagnostics)
            assert not tuple(tmp_path.rglob('*.zip'))


def test_direct_original_archival_fetches_once_without_scientific_layout(tmp_path):
    from openpyxl import Workbook
    workbook = Workbook()
    workbook.active['A1'] = 'Unknown scientific layout; original retention remains meaningful.'
    stream = BytesIO()
    workbook.save(stream)
    workbook.close()
    original = stream.getvalue()

    class HTTP:
        def __init__(self):
            self.calls = 0

        def fetch(self, request):
            self.calls += 1
            return Material(original,
                'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                request.source_id, metadata=request.metadata)

    http = HTTP()
    with StrategyBox(providers={'http': http, 'filestore': LocalFileStore(tmp_path)}) as box:
        plan = box.prepare('scenario.archive.originals', target='cbr.corporate_lending.corp_debt_a',
            inputs={'expected': inventory('original.xlsx'), 'destination': 'originals'},
            parameters={'names': ('original.xlsx',)})
        commands = [task.command.id for task in plan.tasks if hasattr(task, 'command')]
        assert commands.count('command.material.fetch') == 1
        assert 'command.workbook.decode' not in commands
        assert 'command.table.interpret' not in commands
        with box.run(plan) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            assert result.output('assessment').complete
            assert result.output('receipt').status == 'confirmed'
            with ZipFile(tmp_path / result.output('reference').location) as archive:
                assert archive.read('original.xlsx') == original
    assert http.calls == 1
