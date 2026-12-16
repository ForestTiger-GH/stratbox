"""One inventory of analytical unit and product obligations."""
from __future__ import annotations

from collections import Counter
from datetime import date
from threading import RLock


_STATES = ('pending', 'processed', 'missing', 'failed', 'not_attempted')
_RECORD_KEY = ('run_id', 'scope_id', 'rule_id', 'phase', 'basis_identity', 'expectation_identity')


def record_key(record):
    return tuple(record[field] for field in _RECORD_KEY)


def unit_key(value):
    if isinstance(value, date):
        return value.isoformat()
    return str(value)


class _Group:
    def __init__(self, source, closed, required, phase, basis_identity=None):
        self.source, self.closed, self.required, self.phase = source, closed, required, phase
        self.basis_identity = basis_identity
        self.units = {}
        self.counts = Counter()

    def summary(self):
        known = len(self.units)
        return {'source': self.source, 'closed': self.closed, 'required': self.required,
                'phase': self.phase, 'basis_identity': self.basis_identity, 'known': known, 'expected': known if self.closed else None,
                **{status: self.counts[status] for status in _STATES},
                'remaining': self.counts['pending'] + self.counts['not_attempted'] if self.closed else None}

    def put(self, key, record):
        status = record['status']
        old = self.units.get(key)
        if old is not None:
            if old['status'] == 'processed' and status != 'processed':
                return
            self.counts[old['status']] -= 1
        self.units[key] = record
        self.counts[status] += 1


class Obligations:
    def __init__(self):
        self._lock = RLock()
        self._groups = {}

    def expect(self, group, keys, *, source, closed=True, required=True, phase=None, basis_identity=None):
        keys = tuple(map(unit_key, keys))
        with self._lock:
            inventory = self._groups.get(group)
            if inventory is None:
                inventory = self._groups[group] = _Group(source, closed, required, phase, basis_identity)
            elif (inventory.source, inventory.required, inventory.phase, inventory.basis_identity) != (
                    source, required, phase, basis_identity):
                raise ValueError(f'Inconsistent analytical inventory: {group}')
            inventory.closed = closed
            for key in keys:
                if key not in inventory.units:
                    inventory.put(key, {'status': 'pending'})

    def record(self, group, key, record):
        key = unit_key(key)
        with self._lock:
            inventory = self._groups.get(group)
            if inventory is None:
                inventory = self._groups[group] = _Group('route_observations', False, False, None)
            if inventory.closed and key not in inventory.units:
                raise ValueError(f'Unit {key!r} is outside closed inventory {group!r}')
            inventory.put(key, record)

    def groups(self):
        with self._lock:
            return {key: value.summary() for key, value in self._groups.items()}

    def finish(self):
        with self._lock:
            units = {}
            units_by_group = {}
            for group, inventory in self._groups.items():
                for key, unit in inventory.units.items():
                    if unit['status'] == 'pending':
                        inventory.put(key, {'status': 'not_attempted'})
                units_by_group[group] = dict(inventory.units)
                for key, record in inventory.units.items():
                    units[key if key not in units else f'{group}/{key}'] = record
            return {'groups': self.groups(), 'units': units, 'units_by_group': units_by_group}


def finalize(groups, products, *, failure=None, cancelled=False, allow_partial=False, fulfillment=None, selected=False):
    """Derive coverage independently of export and execution status."""
    fulfillment = fulfillment or {}
    confirmed = {record_key(item): item['status'] for item in fulfillment.get('records', ())}
    bindings = fulfillment.get('inventory_links', {})

    statuses = []
    for group_id, group in groups.items():
        if not group['required']:
            continue
        if group_id in bindings:
            status = confirmed.get(tuple(bindings[group_id]), 'unknown')
            if status != 'not_applicable':
                statuses.append('unknown' if status == 'pending' else status)
        elif not group['closed']:
            statuses.append('unknown')
        elif group['processed'] == group['expected']:
            statuses.append('complete')
        else:
            statuses.append('partial' if group['processed'] else 'none')
    if not statuses:
        coverage = 'not_applicable'
    elif 'conflicted' in statuses:
        coverage = 'conflicted'
    elif 'unknown' in statuses:
        coverage = 'unknown'
    elif all(status == 'complete' for status in statuses):
        coverage = 'complete'
    elif all(status == 'none' for status in statuses):
        coverage = 'none'
    else:
        coverage = 'partial'

    required = tuple(product for product in products if product['required'])
    if cancelled:
        execution = 'cancelled'
    elif failure == 'unknown' or any(product['delivery'] in ('unknown', 'initiated') for product in required):
        execution = 'unknown'
    elif failure or any(product['delivery'] not in {'confirmed', 'unavailable'} for product in required):
        execution = 'failed'
    elif (coverage in {'unknown', 'partial', 'none', 'conflicted'} or
          any(product['delivery'] == 'unavailable' for product in required)):
        ready = selected or any(p['delivery'] == 'confirmed' and p['role'] in {'result', 'workbook'} for p in products)
        execution = 'partial' if allow_partial and ready else 'failed'
    else:
        execution = 'succeeded'
    return {'execution': execution, 'coverage': coverage}
