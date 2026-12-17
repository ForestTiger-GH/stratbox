"""Differential checks for repeated row shapes and bounded canonical encoding."""
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from enum import Enum
from hashlib import sha256
import json

import pytest

from stratbox.shared.data.codecs.canonical import canonical_chunks, canonical_tree
from stratbox.shared.data.codecs.identity import exact_fingerprint, fingerprint_and_enum_presence
from stratbox.shared.data.datasets.models import SourceDataset


class Marker(str, Enum):
    label = 'label'


@pytest.mark.parametrize('block', [1, 23, 65536])
def test_exact_fingerprint_and_canonical_storage_keep_different_encodings(block):
    rows = tuple({
        'subject': 'region-' + str(index), 'metric': 'A\tb\\c\n',
        'value': Decimal(f'-{index}.2000'), 'available': bool(index % 2),
        'dimensions': (('label', None), ('currency', 'RUB'), ('key', '🚀')),
        'annotations': {'label': 'value', '\u2606': ('\x00', index, -0.0)},
    } for index in range(12))
    value = (SourceDataset('test', rows), {1: Decimal('Infinity'), '1': Decimal('-0.00')},
             {'label': 0}, {Marker.label: 1}, ('label', Marker.label),
             {1, '1'}, date(2026, 12, 17), datetime(2026, 12, 17, tzinfo=timezone.utc), timedelta(days=-2),
             b'\x00\x01\xff' * 13, 'a\"\\🌐' * (10000 if block > 1 else 30))
    tree = canonical_tree(value)
    for ascii_only in (True, False):
        expected = json.dumps(tree, sort_keys=True, ensure_ascii=ascii_only, separators=(',', ':')).encode()
        chunks = tuple(canonical_chunks(tree, ensure_ascii=ascii_only, block_size=block))
        assert all(0 < len(part) <= block for part in chunks)
        assert b''.join(chunks) == expected
        if not ascii_only:
            assert fingerprint_and_enum_presence(value) == (sha256(expected).hexdigest(), True)


def test_repeated_layout_charges_every_key_and_tuple_member():
    value = ({'key': ('name', None)}, {'key': ('name', 'x')})
    assert exact_fingerprint(value, max_nodes=11, max_depth=3) == exact_fingerprint(value)
    with pytest.raises(ValueError, match='structure_limit'):
        exact_fingerprint(value, max_nodes=10)
    with pytest.raises(ValueError, match='structure_limit'):
        exact_fingerprint(value, max_depth=2)
    with pytest.raises(ValueError, match='invalid_limits'):
        tuple(canonical_chunks(canonical_tree(value), ensure_ascii=False, block_size=0))
    with pytest.raises(ValueError, match='decimal_nan'):
        exact_fingerprint((Decimal('NaN'),))
    first = exact_fingerprint(value)
    value[1]['key'] = ('name', 'updated')
    assert first != exact_fingerprint(value)
    value[0]['key'] = value
    with pytest.raises(ValueError, match='cyclic_value'):
        exact_fingerprint(value)


def test_enum_keys_never_borrow_a_text_key_layout():
    text = ({'label': 1}, {'label': 2})
    enum = ({'label': 1}, {Marker.label: 2})
    assert fingerprint_and_enum_presence(text) == (exact_fingerprint(enum), False)
    assert fingerprint_and_enum_presence(enum) == (exact_fingerprint(text), True)
