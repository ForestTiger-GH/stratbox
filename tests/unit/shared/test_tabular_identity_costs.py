"""Large table shortcuts must retain exact bytes, limits and copy ownership."""
from decimal import Decimal
from hashlib import sha256
import json
import sys

import pytest

from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.identity import exact_fingerprint
from stratbox.shared.data.codecs.isolation import cell_count, isolate, measure_size
from stratbox.shared.data.dbf import DBFRecord
from stratbox.shared.data.tables import table_identity


def test_scalar_and_key_shortcuts_follow_sorted_typed_json_and_budgets():
    value = {"Я": ("Номер\n", -14, True, None, False), "z": Decimal("12.00"),
             "\t": [DBFRecord(12, False, ("001", '"', "£"))], 1: {"М", "z"}}
    tree = canonical_tree(value)
    keys = [key for key, _ in tree["value"]["mapping"]]
    assert keys == sorted(value, key=lambda key: json.dumps(key, sort_keys=True))
    encoded = json.dumps(tree, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()
    assert exact_fingerprint(value) == sha256(encoded).hexdigest()
    for function in (canonical_tree, exact_fingerprint):
        with pytest.raises(ValueError, match="structure_limit"):
            function(("a", "b"), max_nodes=2)
        with pytest.raises(ValueError, match="structure_limit"):
            function((("a",),), max_depth=1)


def test_rows_count_shared_strings_once_per_object_but_each_occurrence_per_cell():
    label = "регион" * 100
    record = DBFRecord(1, False, (label, label))
    assert measure_size(record) == sum(map(sys.getsizeof, (record, 1, False, record.values, label)))
    rows = (record, record)
    assert cell_count(rows) == 4
    assert cell_count(rows, _owned=lambda item: 7 if item is record else None) == 14


def test_batch_and_incremental_table_digests_have_identical_size_and_bytes():
    pandas = pytest.importorskip("pandas")
    frame = pandas.DataFrame({
        "строка": ['\\\n"🧩', None, "", "x" * 5000],
        "значение": [Decimal("1.2"), True, -0.0, ("x", False)],
        "статус": [pandas.NA, pandas.NaT, False, 2],
    }, dtype=object)
    tables = (("таблица", frame),)
    checked = []
    actual = table_identity(tables, scalar_check=checked.append)
    calls = []
    reference = table_identity(tables, checkpoint=lambda: calls.append(1))
    assert actual == reference and calls
    assert any(value is pandas.NA for value in checked)
    assert any(value is pandas.NaT for value in checked)
    assert any(type(value) is str and len(value) == 5000 for value in checked)


def test_object_cells_still_receive_private_copies_with_shared_aliases():
    pandas = pytest.importorskip("pandas")
    original = {"rows": [1]}
    series = pandas.Series([original, original, "constant", pandas.NA], dtype=object)
    for source in (series, series.to_frame()):
        copy = isolate(source)
        first, second = (copy.iat[0], copy.iat[1]) if source is series else (copy.iat[0, 0], copy.iat[1, 0])
        assert first is second and first is not original
        first["rows"].append(2)
        assert original["rows"] == [1]
