"""Independent checks for low-level identities and lazy analytical entry points."""
from dataclasses import replace
from decimal import Decimal
from types import MappingProxyType

import pytest

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.cuts import KnowledgeCut
from stratbox.shared.data.observation_identity import observation_key
from stratbox.shared.errors import StratboxValueError


def test_observation_coordinates_are_ordered_and_typed():
    row = {"subject": "007", "scale": Decimal("1.00"), "amount": 11}
    assert observation_key(row, ("scale", "subject")) == fingerprint(
        (("scale", Decimal("1.00")), ("subject", "007")))
    assert observation_key(row) == observation_key(dict(row, amount=22))
    assert observation_key(row) != observation_key(dict(row, subject=7))


def test_cut_preserves_wire_identity_and_bounded_position():
    cut = KnowledgeCut("stream", 10, 4, 10)
    assert cut.__semantic_type_id__ == "data.knowledge_cut"
    for patch in ({"retained_floor": 11}, {"sequence": True}, {"generation": -1}, {"stream_id": ""}):
        with pytest.raises(StratboxValueError):
            replace(cut, **patch)


def test_all_analytical_tasks_resolve_from_the_same_catalog():
    from stratbox.sdk.analytical.catalog import TASKS, resolve_task
    from stratbox.sdk.space.results.reuse import product_scope

    assert isinstance(TASKS, MappingProxyType)
    assert set(TASKS) == {"frank_rg", "cbr_originals", "dbf_csv", "banking_forms",
                           "escrow_history", "industry_apk", "kep2", "regional_mart"}
    for task, spec in TASKS.items():
        assert resolve_task(task).__module__ == spec.module
    assert product_scope("banking_forms", {}) == "default"
    assert product_scope("banking_forms", {"form_codes": ("101",)}) != "default"
    with pytest.raises(KeyError):
        resolve_task("unregistered")


def test_local_retention_requires_explicit_activation():
    from stratbox.actions.catalog import standard_action_catalog
    from stratbox.actions.operations.originals.archive.retain_members import RETAIN_MEMBERS
    from stratbox.actions.operations.originals.material.retain_local import RETAIN_BYTES, RETAIN_FILE

    ids = {action.id for action in (RETAIN_BYTES, RETAIN_FILE, RETAIN_MEMBERS)}
    assert ids == {"operation.analytical.retain_file", "operation.analytical.receive_file",
                   "operation.analytical.retain_archive_members"}
    assert ids.isdisjoint(standard_action_catalog().definitions)
