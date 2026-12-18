"""Replaying repeated observation labels preserves sharing within one decoded value."""
import json

import pandas as pd
import pytest

from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.portable import restore_tree
from stratbox.shared.data.codecs.schema import CodecError


def test_repeated_text_is_shared_across_record_and_object_column_after_json():
    label = "Задолженность по кредитам, млн руб."
    rows = ({"source_measure": label}, {"source_measure": label})
    frame = pd.DataFrame({"source_measure": [label, label]}, dtype=object)
    tree = canonical_tree((rows, frame))
    encoded = json.dumps(tree, ensure_ascii=False)
    restored, table = restore_tree(json.loads(encoded))
    first, second = restored
    assert first is not second
    assert next(iter(first)) is next(iter(second))
    assert first["source_measure"] is second["source_measure"]
    assert table.iat[0, 0] is table.iat[1, 0] is first["source_measure"]
    assert canonical_tree((restored, table)) == tree

    other, _ = restore_tree(json.loads(encoded))
    assert other[0]["source_measure"] is not first["source_measure"]


def test_repeated_labels_still_count_toward_the_structural_limit():
    tree = canonical_tree(("repeated label",) * 4)
    with pytest.raises(CodecError, match="codec.structure_limit"):
        restore_tree(tree, max_nodes=4)
