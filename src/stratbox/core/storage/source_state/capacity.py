"""Finite reservations for the normalized rows a canonical fact can create."""
from __future__ import annotations

from types import SimpleNamespace

from stratbox.core.storage.source_state.errors import SourceStateCapacityExceeded
from stratbox.core.storage.source_state.ports import encode, link_fold, observation_fold, observation_id
from stratbox.shared.data.journal import JournalFact, JournalPage
from stratbox.shared.errors import StratboxValueError


class ProjectionCapacity:
    def projection_capacity(self, stream_id):
        """Read one coherent cut; the ledger owns outstanding reservations.

        A single checkpoint slot has its full row allowance held aside. Its
        cursor can therefore grow while accepted rows consume their separately
        reserved capacity. Physical SQLite space remains a profile concern.
        """
        if not isinstance(stream_id, str) or not stream_id:
            raise StratboxValueError('source_state.query_invalid')
        with self._lock:
            checkpoint = self.checkpoint(stream_id)
            records, size = self._db.execute('SELECT count,bytes FROM usage WHERE tier=0').fetchone()
            row = self._db.execute('SELECT size FROM projection_meta WHERE stream=?', (stream_id,)).fetchone()
            return {
                'stream_id': stream_id,
                'applied_through': checkpoint.applied_through if checkpoint else 0,
                'generation': checkpoint.generation if checkpoint else 0,
                'hot_records': records, 'hot_bytes': size,
                'max_records': self.max_records, 'max_bytes': self.max_bytes,
                'max_record_bytes': self.max_record_bytes,
                'checkpoint_records': int(row is None),
                'checkpoint_bytes': max(0, self.max_record_bytes - (row[0] if row else 0)),
            }

    def projection_delta(self, fact, *, records=None, data=None):
        """Bound one candidate before its durable accepted claim exists.

        The caller supplies already prepared records, including their immutable
        record references. The same projection interpreter used during replay
        determines the compact rows. Every candidate row and current pointer
        is charged as new, including rows an existing prefix may already own.
        This deliberate upper bound avoids relying on a cross-database lock or
        on the order in which outstanding candidates will be projected.
        """
        if not isinstance(fact, JournalFact) or not fact.stream_id:
            raise StratboxValueError('source_state.projection_batch_invalid')
        if fact.kind not in {'acceptance.committed', 'source.observed'}:
            return {'records': 0, 'bytes': 0, 'max_record_bytes': 0}
        if ((fact.kind == 'acceptance.committed' and records is None)
                or (fact.kind == 'source.observed' and data is None and fact.data.get('details_ref') is not None)):
            raise StratboxValueError('source_state.manifest_resolver_required')
        prepared = []
        for record in () if records is None else records:
            if len(prepared) == 10000:
                raise SourceStateCapacityExceeded('projection_records', current=10000, required=1, limit=10000)
            prepared.append(record)
        resolver = SimpleNamespace(
            acceptance_records=lambda _: iter(prepared),
            resolve_fact=lambda _: SimpleNamespace(data=fact.data if data is None else data),
        )
        from stratbox.core.observability.projections.source_state import project_page
        page = JournalPage(fact.stream_id, fact.sequence - 1, fact.sequence, (fact,), fact.sequence)
        batch = project_page(page, resolver)
        stream_size = len(fact.stream_id.encode('utf-8'))
        count, total, largest = 0, 0, 0

        def charge(identity, value):
            nonlocal count, total, largest
            size = stream_size + len(identity.encode('utf-8')) + len(encode(value).encode('utf-8'))
            if size > self.max_record_bytes:
                raise SourceStateCapacityExceeded('record_bytes', current=0, required=size, limit=self.max_record_bytes)
            count, total, largest = count + 1, total + size, max(largest, size)

        descriptors = {}
        for value in batch.results:
            charge(value.accepted_value_id, value)
            descriptors[value.accepted_value_id] = (value.fold_identity, value.accepted_at.isoformat())
        for identity, value in batch.coordinates:
            charge(identity, value)
        for value in batch.links:
            charge(value.link_id, value)
            descriptor, moment = descriptors[value.accepted_value_id]
            charge(link_fold(descriptor, value),
                ('link', value.link_id, value.accepted_value_id, moment, value.sequence))
        for value in batch.observations:
            identity = observation_id(value)
            charge(identity, value)
            charge(observation_fold(value),
                ('observation', identity, None, value.observed_at.isoformat(), value.sequence))
        for identity, _producer, _target, reference, _sequence, _represented in batch.representations:
            charge(identity, reference)
        return {'records': count, 'bytes': total, 'max_record_bytes': largest}
