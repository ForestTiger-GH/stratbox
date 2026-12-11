"""Admission leases and durable charges for committed projection backlog."""
from __future__ import annotations

from contextlib import contextmanager
from dataclasses import fields
from uuid import uuid4

from stratbox.core.storage.evidence.reservations import CapacityEnvelope
from stratbox.shared.errors import StratboxRuntimeError, StratboxValueError


class StorageCapacity:
    def _reserved(self, *, include_active=False):
        return self._work_reservations.totals(exclude=None if include_active else self._active_reservation)

    def _capacity_reserved(self, *, include_active=False, protect_service=True):
        reserved = self._reserved(include_active=include_active)
        if not protect_service:
            return reserved
        allocated = CapacityEnvelope()
        for envelope in self._settlement_allocated.values():
            allocated = allocated.plus(envelope)
        return reserved.plus(self._settlement_pool.subtract(allocated))

    @contextmanager
    def _reservation_scope(self, reservation_id):
        if reservation_id is not None and reservation_id not in self._work_reservations.entries:
            raise StratboxValueError('evidence.reservation_missing')
        previous = self._active_reservation
        self._active_reservation = reservation_id
        self._publication_depth += 1
        try:
            yield
        finally:
            self._active_reservation = previous
            self._publication_depth -= 1

    def reserve_work(self, lease_id, *, output_slots, dependency_slots=0, settlement=False, service_only=False):
        """Reserve finite service capacity before a prepared instance starts.

        This minimum does not predict unknown output/evidence size. Actual
        publication and commitment expand it under the same exclusive owner.
        Effect reconciliation keeps its independently durable settlement claim.
        """
        if (type(output_slots) is not int or not 0 <= output_slots <= 10000
                or type(dependency_slots) is not int or not 0 <= dependency_slots <= 2**63 - 1
                or type(settlement) is not bool or type(service_only) is not bool):
            raise StratboxValueError('evidence.reservation_invalid')
        with self._lock:
            self._before_mutation()
            if (not settlement and lease_id not in self._work_reservations.entries
                    and self._settlement_allocated):
                raise StratboxRuntimeError('evidence.capacity_exhausted')
            result_slots = 0 if settlement or service_only else output_slots
            service_records = 1 if service_only and self._control_reservation(lease_id) else 4
            page_size = self._db.execute('PRAGMA page_size').fetchone()[0]
            source_row_bytes = (self._source_state.projection_capacity(self.stream_id)['max_record_bytes']
                if self._source_state is not None else 0)
            envelope = CapacityEnvelope(records=service_records, bytes=service_records * self.max_record_bytes,
                accepted_uses=result_slots, acceptance_groups=int(not settlement and not service_only),
                objects=result_slots + (3 if result_slots else 0), object_bytes=result_slots * 1024 + (2048 if result_slots else 0),
                edges=0 if settlement or service_only else dependency_slots,
                ledger_bytes=service_records * self._service_record_bytes + result_slots * page_size,
                projection_records=result_slots if self._source_state is not None else 0,
                projection_bytes=result_slots * source_row_bytes)
            request = (output_slots, dependency_slots, settlement, service_only, envelope)
            if settlement and self.settlement_reserve_records and lease_id not in self._settlement_allocated:
                if sum(item.records for item in self._settlement_allocated.values()) + envelope.records > self.settlement_reserve_records:
                    raise StratboxRuntimeError('evidence.capacity_exhausted')
            created = self._work_reservations.reserve(lease_id, envelope, request=request)
            if created and settlement:
                self._settlement_allocated[lease_id] = envelope
            try:
                self._validate_capacity(include_reservations=True, include_active=True, protect_service=True, deep=False)
                if not settlement:
                    self._check_projection_capacity(include_active=True)
            except BaseException:
                if created:
                    self._work_reservations.release(lease_id)
                    self._settlement_allocated.pop(lease_id, None)
                raise
            return self._work_reservations.entries[lease_id][1]

    def release_work(self, lease_id):
        with self._lock:
            removed = self._work_reservations.release(lease_id)
            self._settled_terminal.discard(lease_id)
            # Replenishment waits for ordinary work admitted before this
            # settlement wave: its terminal promise must remain protected.
            if not self._work_reservations.entries:
                self._settlement_allocated.clear()
            return removed

    @property
    def bound_source_state(self):
        return self._source_state

    @contextmanager
    def _object_allocation(self):
        """Convert published CAS bytes to occupancy, including failed orphans."""
        previous = (len(self.objects._sizes), self.objects.bytes_used)
        def charge():
            nonlocal previous
            current = (len(self.objects._sizes), self.objects.bytes_used)
            self._work_reservations.spend(self._active_reservation, CapacityEnvelope(
                objects=max(0, current[0] - previous[0]), object_bytes=max(0, current[1] - previous[1])))
            previous = current
        try:
            yield charge
        finally:
            charge()

    def _is_reserved_terminal(self, kind):
        entry = self._work_reservations.entries.get(self._active_reservation)
        return bool(entry and len(entry[0]) == 5 and self._active_reservation not in self._settled_terminal
            and not self._control_reservation(self._active_reservation)
            and kind in ({'run.finished'} if entry[0][3] else {'work.finished', 'work.reused', 'work.consumer_finished'}))

    def _is_reserved_service(self, kind):
        entry = self._work_reservations.entries.get(self._active_reservation)
        if self._control_reservation(self._active_reservation):
            return bool(entry and len(entry[0]) == 5 and entry[0][3] and kind == 'graph.control_decided')
        return bool(entry and len(entry[0]) == 5 and kind in (
            {'run.admitted', 'run.started', 'run.finished'} if entry[0][3] else
            {'work.started', 'work.joined', 'work.finished', 'work.reused', 'work.consumer_finished'}))

    def _terminal_floor(self, *, terminal=False):
        entry = self._work_reservations.entries.get(self._active_reservation)
        if (terminal or not entry or len(entry[0]) != 5 or self._active_reservation in self._settled_terminal
                or self._control_reservation(self._active_reservation)):
            return CapacityEnvelope()
        return CapacityEnvelope(records=1, bytes=self.max_record_bytes, ledger_bytes=self._service_record_bytes)

    @staticmethod
    def _control_reservation(lease_id):
        return isinstance(lease_id, str) and lease_id.startswith('control:')

    def _consume_commit(self, identity, envelope, physical_before, *, terminal=False):
        # Logical rows/bytes are known before staging. SQLite's allocated-page
        # delta becomes exact inside this still-uncommitted transaction.
        used = CapacityEnvelope(**{field.name: getattr(envelope, field.name)
            for field in fields(CapacityEnvelope) if field.name != 'ledger_bytes'},
            ledger_bytes=max(0, self.ledger.physical_bytes() - physical_before))
        self._work_reservations.spend(identity, used)
        self._work_reservations.increase(identity, self._terminal_floor(terminal=terminal))

    def _projection_pending(self, after=0):
        return self._db.execute('SELECT coalesce(sum(records),0),coalesce(sum(bytes),0) FROM projection_charges WHERE sequence>?',
            (after,)).fetchone()

    def _check_projection_capacity(self, delta=None, *, include_active=False):
        if self._source_state is None:
            return
        snapshot = self._source_state.projection_capacity(self.stream_id)
        if snapshot['stream_id'] != self.stream_id or not 0 <= snapshot['applied_through'] <= self._tail:
            raise StratboxValueError('evidence.projection_cut_invalid')
        pending_records, pending_bytes = self._projection_pending(snapshot['applied_through'])
        reserved = self._reserved(include_active=include_active)
        delta = delta or {'records': 0, 'bytes': 0}
        for dimension, current, required, limit in (
                ('records', snapshot['hot_records'] + snapshot['checkpoint_records'],
                    pending_records + reserved.projection_records + delta['records'], snapshot['max_records']),
                ('bytes', snapshot['hot_bytes'] + snapshot['checkpoint_bytes'],
                    pending_bytes + reserved.projection_bytes + delta['bytes'], snapshot['max_bytes'])):
            if current + required > limit:
                raise StratboxRuntimeError('evidence.projection_capacity_exhausted',
                    context={'dimension': dimension, 'current': current, 'required': required, 'limit': limit})

    def bind_source_state(self, state, *, catch_up=None):
        """Bind the configured projection owner at an acknowledged coherent cut."""
        state = state if all(callable(getattr(state, name, None)) for name in
            ('projection_capacity', 'projection_delta')) else None
        with self._lock:
            if self._work_reservations.entries:
                raise StratboxValueError('evidence.reservations_active')
            if state is self._source_state:
                return
            previous, previous_status = self._source_state, self._projection_binding_status
            self._source_state = state
            self._projection_binding_status = 'unavailable' if state is None else 'ready'
            try:
                if state is not None:
                    snapshot = state.projection_capacity(self.stream_id)
                    if snapshot['applied_through'] < self._floor:
                        self._projection_binding_status = 'history_missing'
                        self._check_projection_capacity()
                        return
                    if snapshot['applied_through'] != self._tail or self._consumers.get('source-state') != self._tail:
                        if catch_up is None:
                            raise StratboxValueError('evidence.projection_catchup_required')
                        checkpoint = catch_up()
                        if (checkpoint.applied_through != self._tail
                                or self._consumers.get('source-state') != self._tail):
                            raise StratboxValueError('evidence.projection_catchup_required')
                    self.reconcile_projection_capacity(state.projection_capacity(self.stream_id))
                    self._check_projection_capacity()
            except BaseException:
                self._source_state = previous
                self._projection_binding_status = previous_status
                raise

    def reconcile_projection_capacity(self, capacity):
        with self._lock:
            self._before_mutation()
            through = capacity.get('applied_through')
            if (capacity.get('stream_id') != self.stream_id or type(through) is not int
                    or not 0 <= through <= self._consumers.get('source-state', -1)):
                raise StratboxValueError('evidence.projection_cut_invalid')
            if self._source_state is not None:
                owned = self._source_state.projection_capacity(self.stream_id)
                if owned['stream_id'] != self.stream_id or through > owned['applied_through']:
                    raise StratboxValueError('evidence.projection_cut_invalid')
            if self._db.execute('SELECT 1 FROM projection_charges WHERE sequence<=? LIMIT 1', (through,)).fetchone():
                with self.ledger.transaction():
                    self._db.execute('DELETE FROM projection_charges WHERE sequence<=?', (through,))

    def _projection_delta(self, fact, *, records=None, data=None):
        return (self._source_state.projection_delta(fact, records=records, data=data)
            if self._source_state is not None else {'records': 0, 'bytes': 0})

    def _remember_projection(self, fact, delta):
        if delta['records'] or delta['bytes']:
            self._db.execute('INSERT INTO projection_charges VALUES(?,?,?)',
                (fact.sequence, delta['records'], delta['bytes']))

    @contextmanager
    def _exact_reservation(self, required, *, terminal=False):
        """Hold the actual logical commit envelope until its SQL transaction ends."""
        identity = self._active_reservation
        transient = identity is None
        if transient:
            identity = 'commit:' + uuid4().hex
            self._work_reservations.reserve(identity, CapacityEnvelope(), request=('exact', identity))
        previous = self._work_reservations.increase(identity, required.plus(self._terminal_floor(terminal=terminal)))
        try:
            with self._reservation_scope(identity):
                self._validate_capacity(include_reservations=True, include_active=True, protect_service=True, deep=False)
                self._check_projection_capacity(include_active=True)
                yield identity
        except BaseException:
            request, _ = self._work_reservations.entries[identity]
            self._work_reservations.entries[identity] = (request, previous)
            raise
        finally:
            if transient:
                self._work_reservations.release(identity)

    def _reservation_usage(self):
        total = self._reserved(include_active=True)
        pending_records, pending_bytes = self._projection_pending()
        return {**{'reserved_' + field.name: getattr(total, field.name) for field in fields(CapacityEnvelope)},
            'work_reservations': len(self._work_reservations.entries),
            'pending_projection_records': pending_records, 'pending_projection_bytes': pending_bytes,
            'projection_reservation_records': pending_records + total.projection_records,
            'projection_reservation_bytes': pending_bytes + total.projection_bytes,
            'projection_binding_status': self._projection_binding_status,
            'settlement_reserve_records': self.settlement_reserve_records,
            'settlement_reserve_bytes': self._settlement_pool.bytes}
