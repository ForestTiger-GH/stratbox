"""Physical recognition, bounded wrappers and independent original acceptance."""
from io import BytesIO
from types import SimpleNamespace
from zipfile import ZipFile

import pytest

from stratbox.core.materials.inspection import material_inspect
from stratbox.shared.data.materials.attribution import IdentifiedMaterial, SourceClaim, resolve_material_semantics
from stratbox.shared.data.materials.carriers import Material, StagedMaterialRef
from stratbox.shared.data.physical import ConvertedMaterial, JsonEvidence
from stratbox.shared.identity import ByteIdentity
from stratbox.shared.errors import StratboxValueError
from stratbox.sdk import StrategyBox


def inspect(material, *, parameters=None, data=None):
    body = material.data if data is None else data
    context = SimpleNamespace(open_material=lambda value: BytesIO(body), checkpoint=lambda: None)
    return material_inspect({'material': material}, {}, parameters or {}, context)['inspection']


def test_html_response_named_workbook_is_a_physical_mismatch():
    value = Material(b'<!doctype html><html>Access denied</html>', metadata={'filename': 'report.xlsx'})
    result = inspect(value)
    assert (result.declared_format, result.format, result.status) == ('xlsx', 'html', 'mismatch')
    assert 'inspection.declared_format_mismatch' in result.findings
    assert result.material_identity == value.identity


def test_unknown_binary_csv_declaration_is_not_recognized_from_its_name():
    result = inspect(Material(b'\x00\x01\x02not a table', metadata={'filename': 'file.csv'}))
    assert result.format == 'unknown'
    assert result.status == 'unknown'


def test_staged_and_buffered_recognition_have_equal_physical_results():
    body = b'key,value\nA,10\nB,20\n'
    material = Material(body, metadata={'filename': 'table.csv'})
    staged = StagedMaterialRef('stage', 'realm', 'session', material.identity, metadata=material.metadata)
    first, second = inspect(material), inspect(staged, data=body)
    assert (first.material_identity, first.format, first.status) == (second.material_identity, second.format, second.status)
    assert first.format == 'csv'


def test_polyglot_document_envelope_is_ambiguous():
    stream = BytesIO()
    with ZipFile(stream, 'w') as archive:
        archive.writestr('xl/workbook.xml', '<workbook/>')
        archive.writestr('word/document.xml', '<document/>')
    result = inspect(Material(stream.getvalue(), metadata={'filename': 'mixed.xlsx'}))
    assert result.status == 'ambiguous'
    assert 'inspection.ambiguous_envelope' in result.findings


def test_resolver_retains_conversion_parent_and_qualified_source_chain():
    origin = ByteIdentity.of(b'original document')
    value = IdentifiedMaterial(ConvertedMaterial(Material(b'{"key":1}'), origin, 'converter:1'),
        SourceClaim('fixture.source', 'issue:1'))
    resolved = resolve_material_semantics(JsonEvidence(value, {'key': 1}))
    assert resolved.source_id == 'fixture.source'
    assert resolved.parent_links == (('conversion', origin, 'converter:1'),)
    assert resolved.access_realm == 'memory'
    assert resolved.retention_reference is None


def test_resolver_counts_lineage_links_independently_of_wrapper_depth():
    value = Material(b'value', lineage=tuple('parent:' + str(index) for index in range(5)))
    with pytest.raises(StratboxValueError, match='material.wrapper_links_limit'):
        resolve_material_semantics(value, max_links=4)


def test_sdk_preserves_accepted_original_after_downstream_decode_refusal():
    # A previous original is an independent accepted occurrence. Physical
    # decoding failure cannot revoke it or turn HTML into workbook evidence.
    original = Material(b'<html>Access denied</html>', metadata={'filename': 'report.xlsx'})
    with StrategyBox() as box:
        inspected = box.invoke('command.material.inspect', inputs={'material': original})
        assert inspected.outcome == 'succeeded', inspected.diagnostic_codes
        reference = inspected.accepted_use('inspection')
        result = box.invoke('command.workbook.decode', inputs={'material': original})
        assert result.outcome == 'failed'
        assert box.evidence.value(reference).status == 'mismatch'


@pytest.mark.parametrize('action,data,code', (
    ('command.json.decode', b'{broken', 'json.invalid_document'),
    ('command.json.decode', b'{"x":"\xff"}', 'json.encoding_invalid'),
    ('command.csv.decode', b'key,value\n"unterminated', 'csv.invalid_document'),
    ('command.csv.decode', b'key,value\nA,\xff', 'csv.encoding_invalid'),
))
def test_malformed_text_carrier_preserves_typed_primary_format_failure(action, data, code):
    with StrategyBox() as box:
        result = box.invoke(action, inputs={'material': Material(data)})
        assert result.outcome == 'failed'
        assert code in result.diagnostic_codes
        assert 'internal.error' not in result.diagnostic_codes
        assert 'diagnostic.contract_violation' not in result.diagnostic_codes
