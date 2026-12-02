"""Finite volatile work capacity protected by the canonical writer fence.

These leases reserve uncommitted work only. Process death releases them with
the exclusive writer; already published objects stay physically charged, and
committed projection charges live in the ledger until durable acknowledgement.
"""
from __future__ import annotations

from dataclasses import dataclass, fields

from stratbox.shared.errors import StratboxRuntimeError, StratboxValueError


@dataclass(frozen=True, slots=True)
class CapacityEnvelope:
    records: int = 0
    bytes: int = 0
    objects: int = 0
    object_bytes: int = 0
    accepted_uses: int = 0
    acceptance_groups: int = 0
    authority_rows: int = 0
    edges: int = 0
    basis_uses: int = 0
    product_editions: int = 0
    product_slots: int = 0
    product_transitions: int = 0
    product_delivery_intents: int = 0
    product_delivery_outcomes: int = 0
    ledger_bytes: int = 0
    projection_records: int = 0
    projection_bytes: int = 0

    def __post_init__(self):
        if any(type(getattr(self, field.name)) is not int or not 0 <= getattr(self, field.name) <= 2**63 - 1
                for field in fields(self)):
            raise StratboxValueError('evidence.reservation_invalid')

    def subtract(self, used):
        return CapacityEnvelope(**{field.name: max(0, getattr(self, field.name) - getattr(used, field.name))
            for field in fields(self)})

    def maximum(self, required):
        return CapacityEnvelope(**{field.name: max(getattr(self, field.name), getattr(required, field.name))
            for field in fields(self)})

    def plus(self, other):
        return CapacityEnvelope(**{field.name: getattr(self, field.name) + getattr(other, field.name)
            for field in fields(self)})


class WorkReservations:
    def __init__(self, maximum=1000):
        self.maximum, self.entries = maximum, {}

    def reserve(self, identity, envelope, *, request):
        if not isinstance(identity, str) or not 0 < len(identity) <= 1024:
            raise StratboxValueError('evidence.reservation_invalid')
        previous = self.entries.get(identity)
        if previous is not None:
            if previous[0] != request:
                raise StratboxValueError('evidence.reservation_conflict')
            return False
        if len(self.entries) >= self.maximum:
            raise StratboxRuntimeError('evidence.capacity_exhausted')
        self.entries[identity] = (request, envelope)
        return True

    def release(self, identity):
        return self.entries.pop(identity, None) is not None

    def spend(self, identity, used):
        if identity is None:
            return
        entry = self.entries.get(identity)
        if entry is None:
            raise StratboxValueError('evidence.reservation_missing')
        self.entries[identity] = (entry[0], entry[1].subtract(used))

    def increase(self, identity, required):
        if identity not in self.entries:
            raise StratboxValueError('evidence.reservation_missing')
        request, previous = self.entries[identity]
        self.entries[identity] = (request, previous.maximum(required))
        return previous

    def totals(self, *, exclude=None):
        return CapacityEnvelope(**{field.name: sum(getattr(envelope, field.name)
            for identity, (_, envelope) in self.entries.items() if identity != exclude) for field in fields(CapacityEnvelope)})
