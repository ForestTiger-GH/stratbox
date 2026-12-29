"""Selected domain codecs have finite immutable bindings and data-only replay."""
from dataclasses import replace

import pytest

from stratbox.actions.model import DomainSpec, MethodRef, PayloadCodecSpec
from stratbox.domains.russia.cbr.payloads import (
    CBR_NATIVE_TYPES, PAYLOAD_CODECS, SORS_NATIVE_TYPES,
    sors_decode, sors_encode, standard_decode, standard_encode,
)
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.codecs.schema import semantic_type_id
from stratbox.shared.errors import StratboxValueError


def test_codec_identity_binds_version_selectors_and_trusted_methods():
    selected = PAYLOAD_CODECS[0]
    assert selected.identity != replace(selected, schema=2).identity
    assert selected.identity != replace(selected, decoder=MethodRef('stratbox.domains.russia.cbr.payloads:sors_decode')).identity
    assert selected.identity != replace(selected, native_type_ids=selected.native_type_ids[:-1]).identity
    assert selected.identity == replace(selected, native_type_ids=tuple(reversed(selected.native_type_ids))).identity


@pytest.mark.parametrize('changes', ({'schema':0}, {'schema':True}, {'codec_id':''},
    {'native_type_ids':()}, {'native_type_ids':('duplicate','duplicate')},
    {'native_type_ids':(['unhashable'],)}, {'encoder':'untrusted:call'}))
def test_invalid_codec_declaration_is_refused(changes):
    with pytest.raises(StratboxValueError, match='domain.invalid_payload_codec'):
        replace(PAYLOAD_CODECS[0], **changes)


def test_domain_cannot_bind_two_decoders_to_one_selector():
    first = PAYLOAD_CODECS[0]
    second = replace(first, codec_id='other.codec')
    with pytest.raises(StratboxValueError, match='domain.invalid_payload_codec'):
        DomainSpec('test', {}, {}, payload_codecs=(first, second))


def test_declared_native_selectors_match_supported_scientific_vocabularies():
    from stratbox.domains.russia.cbr.codecs import _TYPES
    from stratbox.domains.russia.cbr.calculations.sors.serialization import _CLASSES
    assert set(CBR_NATIVE_TYPES) == {semantic_type_id(cls) for cls in _TYPES
        if semantic_type_id(cls).startswith('domain.cbr.')}
    assert set(SORS_NATIVE_TYPES) == {semantic_type_id(cls) for cls in _CLASSES
        if semantic_type_id(cls).startswith('domain.cbr.')}


def test_standard_native_codec_is_bounded_and_roundtrips_exactly():
    from stratbox.domains.russia.cbr.methods.tables.corporate_lending.industry.contracts import IndustrySelection
    value = IndustrySelection()
    encoded = standard_encode(value, max_bytes=1024**2)
    restored = standard_decode(encoded, max_bytes=len(encoded))
    assert type(restored) is type(value)
    assert fingerprint(restored) == fingerprint(value)
    with pytest.raises(StratboxValueError, match='codec.output_limit'):
        standard_encode(value, max_bytes=len(encoded)-1)
    with pytest.raises(StratboxValueError, match='codec.output_limit'):
        standard_decode(encoded, max_bytes=len(encoded)-1)


def test_payload_cannot_choose_an_arbitrary_type_or_duplicate_envelope_key():
    with pytest.raises(StratboxValueError):
        standard_decode(b'{"schema":"stratbox.value/2","value":{"type":"os.system","schema":1,"fields":{}}}', max_bytes=1024)
    with pytest.raises(StratboxValueError, match='codec.mapping_duplicate_key'):
        standard_decode(b'{"schema":1,"schema":2}', max_bytes=1024)


def test_sors_native_codec_preserves_exact_config_and_enforces_read_budget():
    from stratbox.domains.russia.cbr.calculations.sors.contracts import SorsRunConfig
    value = SorsRunConfig('2026-06-01')
    encoded = sors_encode(value, max_bytes=1024**2)
    restored = sors_decode(encoded, max_bytes=len(encoded))
    assert fingerprint(restored) == fingerprint(value)
    with pytest.raises(StratboxValueError, match='sors.snapshot_byte_limit'):
        sors_decode(encoded, max_bytes=len(encoded)-1)
