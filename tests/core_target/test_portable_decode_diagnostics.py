"""Untrusted portable inputs retain their semantic refusal through SDK execution."""
import json

import pytest

from stratbox.sdk import StrategyBox
from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.errors import StratboxError, diagnostic_view
from stratbox.shared.identity import ByteIdentity


@pytest.mark.parametrize('value,field,replacement,code,context', (
    (ByteIdentity.of(b'input'), 'sha256', 'private-invalid-digest', 'codec.value_invalid',
     {'type_id': 'identity.byte_identity', 'schema': 1, 'failure_kind': 'value'}),
    (ByteIdentity.of(b'input'), 'sha256', 12, 'codec.value_invalid',
     {'type_id': 'identity.byte_identity', 'schema': 1, 'failure_kind': 'type'}),
    (Material(b'input'), 'data', 'private-invalid-bytes', 'material.bytes_required', {}),
))
def test_constructor_failures_keep_typed_causes_and_bounded_context(value, field, replacement, code, context):
    tree = canonical_tree(value)
    tree['value']['fields'][field] = replacement
    encoded = json.dumps(tree).encode()
    with StrategyBox() as box:
        with box.invoke('command.value.decode', inputs={'representation': encoded}) as result:
            assert result.outcome == 'failed'
            failures = [item for item in result.diagnostics if item.code == code]
            assert len(failures) == 1
            assert dict(failures[0].context) == context
            assert failures[0].omitted_context_fields == 0
            assert 'diagnostic.contract_violation' not in result.diagnostic_codes
            assert 'private-invalid' not in json.dumps([diagnostic_view(item) for item in result.diagnostics])
            with pytest.raises(StratboxError) as caught:
                result.require()
            assert caught.value.code == code


@pytest.mark.parametrize('encoded,kind', (
    (b'{"private-content": invalid}', 'json_syntax'),
    (b'\xffprivate-content', 'text_encoding'),
    (b'[' * 10000 + b'0' + b']' * 10000, 'json_nesting'),
))
def test_wire_parse_failures_have_precise_codes_without_echoing_input(encoded, kind):
    with StrategyBox() as box:
        with box.invoke('command.value.decode', inputs={'representation': encoded}) as result:
            assert result.outcome == 'failed'
            failure = next(item for item in result.diagnostics if item.code == 'codec.encoded_value_invalid')
            assert failure.context['failure_kind'] == kind
            assert failure.omitted_context_fields == 0
            if kind == 'json_syntax':
                assert failure.context['line'] == 1
                assert failure.context['position'] == 20
                assert failure.context['column'] == 21
            assert 'diagnostic.contract_violation' not in result.diagnostic_codes
            assert 'private-content' not in json.dumps([diagnostic_view(item) for item in result.diagnostics])
            with pytest.raises(StratboxError) as caught:
                result.require()
            assert caught.value.code == 'codec.encoded_value_invalid'


def test_valid_portable_value_keeps_exact_identity():
    original = ByteIdentity.of(b'valid input')
    encoded = json.dumps(canonical_tree(original)).encode()
    with StrategyBox() as box:
        with box.invoke('command.value.decode', inputs={'representation': encoded}) as result:
            result.require()
            assert result.outputs['value'] == original
            assert not result.diagnostics
