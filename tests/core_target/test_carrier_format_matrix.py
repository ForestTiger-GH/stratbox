"""The supported physical formats retain equivalent meaning across live carriers."""
from contextlib import ExitStack
from decimal import Decimal
from io import BytesIO
from struct import pack
from zipfile import ZipFile

import pytest

from stratbox.core.storage.filestore import LocalFileStore
from stratbox.sdk import StrategyBox
from stratbox.shared.data.materials.attribution import (
    IdentifiedMaterial, SourceClaim, resolve_material_semantics,
)
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.source_context import SourceCoordinate, SourceUse


def fixture(kind):
    if kind == 'csv':
        return b'code,value\n001,001.200\n', 'command.csv.decode'
    if kind == 'json':
        return b'{"code":"001","value":1.200}', 'command.json.decode'
    if kind == 'dbf':
        fields = pack('<11sc4xBB14x', b'VALUE', b'N', 12, 3)
        return (pack('<BBBBIHH20x', 3, 126, 11, 29, 1, 65, 13) + fields + b'\r' +
                b' ' + b'001.200'.ljust(12) + b'\x1a'), 'command.dbf.decode'
    output = BytesIO()
    if kind == 'xlsx':
        from openpyxl import Workbook
        book = Workbook()
        book.active.append(('code', 'value'))
        book.active.append(('001', 1.2))
        book.active['B2'].number_format = '0.000'
        book.save(output)
        book.close()
        command = 'command.workbook.decode'
    elif kind == 'docx':
        from docx import Document
        doc = Document()
        doc.add_paragraph('Preserved source paragraph')
        doc.add_table(rows=1, cols=1).cell(0, 0).text = '001.200'
        doc.save(output)
        command = 'command.document.decode'
    elif kind == 'zip':
        with ZipFile(output, 'w') as archive:
            archive.writestr('table.csv', b'code,value\n001,001.200\n')
        command = 'command.archive.unpack'
    else:
        raise AssertionError(kind)
    return output.getvalue(), command


def meaning(kind, evidence):
    if kind == 'xlsx':
        return evidence.workbook
    if kind == 'docx':
        return evidence.document
    if kind == 'csv':
        return evidence.tables
    if kind == 'json':
        assert evidence.value['value'] == Decimal('1.200')
        assert evidence.tokens[('value',)] == '1.200'
        return evidence.value, evidence.tokens
    if kind == 'dbf':
        assert evidence.records[0].values == ('001.200',)
        return evidence.fields, evidence.records, evidence.encoding, evidence.header
    raise AssertionError(kind)


@pytest.mark.parametrize('kind', ('xlsx', 'csv', 'json', 'dbf', 'docx', 'zip'))
def test_real_sdk_decode_agrees_for_ram_staged_and_confirmed_retention(tmp_path, kind):
    data, command = fixture(kind)
    material = Material(data, source_id='fixture.matrix', metadata={'issue_id': '2026-11'})
    use = SourceUse(SourceCoordinate('fixture.matrix', issue_id='2026-11',
        material_identity=material.identity), qualification='declared')
    claim = SourceClaim('fixture.matrix', '2026-11', attribution='asserted')
    original = IdentifiedMaterial(material, claim, source_uses=(use,))
    with StrategyBox(providers={'filestore': LocalFileStore(tmp_path)},
            build_identity='carrier-format-matrix') as box, ExitStack() as retained:
        committed = retained.enter_context(box.invoke('command.artifact.commit',
            inputs={'material': original, 'destination': 'objects'}))
        committed.require()
        reference = committed.output('reference')
        with box.session.staging.builder('matrix', source_id='fixture.matrix',
                metadata={'issue_id': '2026-11'}, source_uses=(use,)) as builder:
            builder.write(data)
            staged = builder.seal()
        carriers = (original, IdentifiedMaterial(staged, claim, source_uses=(use,)),
                    IdentifiedMaterial(reference, claim, source_uses=(use,)))
        values = []
        try:
            for carrier_index, source in enumerate(carriers):
                result = retained.enter_context(box.invoke(command, inputs={'material': source},
                    parameters={'placement': 'buffered'} if kind == 'zip' else {}))
                result.require()
                assert 'diagnostic.contract_violation' not in result.diagnostic_codes
                if kind == 'zip':
                    members = result.output('members')
                    assert len(members) == 1
                    assert members[0].data == b'code,value\n001,001.200\n'
                    assert members[0].source_uses == (use,)
                    assert members[0].lineage[-1] == material.identity
                    values.append(result.output('inventory'))
                else:
                    physical = result.output('physical')
                    semantics = resolve_material_semantics(physical)
                    assert semantics.physical_identity == material.identity
                    assert semantics.source_id == 'fixture.matrix'
                    assert semantics.source_uses == (use,)
                    assert semantics.attribution is not None, (carrier_index, type(physical.material))
                    assert semantics.attribution.attribution == 'asserted'
                    values.append(meaning(kind, physical))
            assert values[0] == values[1] == values[2]
            assert box.session.staging.status()['readers'] == 0
        finally:
            box.session.staging.release('matrix')


@pytest.mark.parametrize('kind', ('xlsx', 'csv', 'json', 'dbf', 'docx', 'zip'))
def test_unavailable_filestore_is_resolved_only_for_the_immutable_carrier(tmp_path, kind):
    data, command = fixture(kind)
    material = Material(data, source_id='fixture.matrix', metadata={'issue_id': '2026-11'})
    with StrategyBox(providers={'filestore': LocalFileStore(tmp_path)}) as writer:
        with writer.invoke('command.artifact.commit', inputs={
                'material': material, 'destination': 'objects'}) as committed:
            committed.require()
            reference = committed.output('reference')
    with StrategyBox(providers={'filestore': None}) as box:
        with box.session.staging.builder('matrix', source_id='fixture.matrix') as builder:
            builder.write(data)
            staged = builder.seal()
        try:
            parameters = {'placement': 'buffered'} if kind == 'zip' else {}
            for carrier in (material, staged):
                with box.invoke(command, inputs={'material': carrier}, parameters=parameters) as ready:
                    ready.require()
            with box.invoke(command, inputs={'material': reference}, parameters=parameters) as blocked:
                assert blocked.outcome == 'failed' and not blocked.outputs
                assert 'provider.unavailable' in blocked.diagnostic_codes
        finally:
            box.session.staging.release('matrix')
