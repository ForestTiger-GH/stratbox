"""Published native wire formats survive a reviewed publisher relocation."""
from dataclasses import replace
from hashlib import sha256

import pytest

from stratbox.actions.model import MethodRef
from stratbox.domains.russia.cbr.calculations.sors.contracts import SorsRunConfig
from stratbox.domains.russia.cbr.methods.tables.corporate_lending.industry.contracts import IndustrySelection
from stratbox.domains.russia.cbr.payloads import PAYLOAD_CODECS
from stratbox.shared.data.codecs.identity import fingerprint


@pytest.mark.parametrize("codec_id,identity,value,digest", (
    ("cbr.canonical_value", "b4ac6d704cf12e887f9b7ee9ed03abcdc0943f3c28eca744dfd299103d92314f",
     IndustrySelection(), "67597ee895f0d183b4f928afe9fdd9cf7739e74bfb37bd35059e8ff67cdb8c97"),
    ("cbr.sors_value", "3346e04a5815c9478c8d8863016a629d93fd05622d391563f0963df9a1caadc1",
     SorsRunConfig("2026-06-01"), "7c648aa39c8923e190786cce34b8d172ddd7ceb37467f5c16682ce11c028a4c8"),
))
def test_published_descriptor_and_canonical_bytes(codec_id, identity, value, digest):
    codec = next(spec for spec in PAYLOAD_CODECS if spec.codec_id == codec_id)
    assert codec.identity == identity
    data = codec.encoder.resolve()(value, max_bytes=1024**2)
    assert sha256(data).hexdigest() == digest
    restored = codec.decoder.resolve()(data, max_bytes=len(data))
    assert type(restored) is type(value)
    assert fingerprint(restored) == fingerprint(value)


@pytest.mark.parametrize("codec", PAYLOAD_CODECS, ids=lambda item: item.codec_id)
def test_approval_is_specific_to_the_entire_binding(codec):
    foreign = MethodRef("other.publisher.payloads:decode")
    for change in (
        dict(codec_id="other.payload"),
        dict(schema=codec.schema + 1),
        dict(native_type_ids=codec.native_type_ids[:-1]),
        dict(encoder=foreign),
        dict(decoder=foreign),
        dict(decoder=replace(codec.decoder, work_dependencies=())),
        dict(format_identity="0" * 64),
        dict(approved_binding="0" * 64),
    ):
        changed = replace(codec, **change)
        assert changed.identity not in (codec.identity, changed.format_identity)
    for field in ("format_identity", "approved_binding"):
        with pytest.raises(ValueError, match="domain.invalid_payload_codec"):
            replace(codec, **{field: "z" * 64})
