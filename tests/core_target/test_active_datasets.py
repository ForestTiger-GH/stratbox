"""Exact leased datasets can serve overlapping commands without sharing authority."""
from contextlib import contextmanager
from dataclasses import replace
from types import SimpleNamespace

import pytest

from stratbox.core.execution.inputs.canonical import ActiveDatasets, restore_exact_inputs
from stratbox.core.execution.values.owned import OwnedValues
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.codecs.isolation import isolate
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.history import RevisionPolicy, history_for, project_history, resolve_revisions
from stratbox.shared.data.processing import processing_input_identity
from stratbox.shared.data.state_evidence import AcceptedUseRef, ObjectRef


class Reader:
    def __init__(self):
        self.body = SourceDataset('fixture', ({'metric': 'x', 'value': 1},))
        self.occurrence = AcceptedUseRef('stream', 'selected', fingerprint(self.body))
        self.payload = ObjectRef('value.manifest', 1, 'a' * 64, 32, 'fixture')
        self.pins = self.reads = self.records = self.checks = self.charges = 0
        self.allowance = 10_000

    @contextmanager
    def pin(self, refs):
        self.pins += 1
        try:
            yield
        finally:
            self.pins -= 1

    def accepted_record(self, reference, **kwargs):
        self.records += 1
        return {'accepted_use_ref': reference, 'value_identity': reference.value_identity,
                'record_ref': ObjectRef('record', 1, 'f' * 64, 32, 'fixture'),
                'value_payload_ref': self.payload}

    def value_size(self, reference, **kwargs):
        return 800

    def value(self, reference, **kwargs):
        assert self.pins
        self.reads += 1
        return isolate(self.body)

    def qualifications(self, reference, **kwargs):
        assert self.pins
        self.checks += 1
        return SimpleNamespace(bytes_used=1, complete=True, claims=(self.checks,))

    def charge(self, dimension, amount):
        self.charges += amount

    def remaining(self, dimension):
        return self.allowance

    def read(self, pool, use=None):
        ref = use or self.occurrence
        records, values, pins = restore_exact_inputs(
            self, [ref], pin=self.pin, max_bytes=10000, meter=self, active=pool)
        return values[ref], records[ref]['qualification_claims'], pins


def test_overlapping_leases_reuse_bodies_and_recheck_authority_and_limits():
    reader = Reader()
    pool = ActiveDatasets()
    first, claims, a = reader.read(pool)
    second, newer_claims, b = reader.read(pool)
    assert first is second and claims != newer_claims
    assert (reader.records, reader.pins, reader.checks, reader.reads, reader.charges) == (2, 2, 2, 1, 1600)
    # The runner isolates each command's mutable working copy.
    assert isolate(first) is not isolate(second)
    a.close()
    reader.allowance = 799
    with pytest.raises(ValueError, match='object_limit'):
        reader.read(pool)
    assert reader.pins == 1
    reader.allowance = 10_000
    different, _, other = reader.read(pool, replace(reader.occurrence, accepted_value_id='other'))
    with other:
        assert different is not first
    reader.payload = replace(reader.payload, digest='b' * 64)
    changed, _, changed_pin = reader.read(pool)
    with changed_pin:
        assert changed is not first
    b.close()
    assert reader.pins == 0 and not pool._live
    reader.payload = replace(reader.payload, digest='a' * 64)
    fresh, _, c = reader.read(pool)
    with c:
        assert fresh is not first and reader.reads == 4


def test_processing_key_of_sealed_input_is_still_normalized():
    values = OwnedValues(max_bytes=2**20)
    dataset = Reader().body
    for value in (dataset, 'literal', 23, None):
        values.seal(value, 'task')
        assert values.processing_identity(value) == processing_input_identity(value)
    assert values.identity(dataset) != values.processing_identity(dataset)
    values.release('task')
    assert values.resident_bytes == 0


def test_selected_rows_exclude_nonrepresentative_revisions_and_keep_custom_grain():
    old = SourceDataset('s', ({'metric': 'x', 'value': 1},), issue_id='a')
    new = SourceDataset('s', ({'metric': 'x', 'value': 2},), issue_id='b')
    policy = RevisionPolicy(conflicts='latest', ordered_issues=('a', 'b'), ordering_basis='publisher')
    current, _ = resolve_revisions((old, new), policy)
    assert project_history(current, new.rows).active_scope
    with pytest.raises(ValueError, match='projection_not_subset'):
        project_history(current, old.rows)
    mixed = replace(old, rows=old.rows + new.rows)
    with pytest.raises(ValueError, match='duplicate_grain'):
        history_for(mixed)
    assert len(history_for(mixed, grain=('metric', 'value')).rows) == 2
