"""Physical SQLite owner of canonical state, evidence and its compact fact stream."""
from __future__ import annotations

from contextlib import contextmanager, suppress
from collections.abc import Mapping
from dataclasses import replace
from datetime import datetime, timezone
from hashlib import sha256
from itertools import islice
import base64
import hmac
import json
import os
from pathlib import Path
import shutil
import sqlite3
from threading import RLock
from uuid import uuid4

from stratbox.core.storage.checkpoints import atomic_json
from stratbox.core.storage.evidence.capacity import StorageCapacity
from stratbox.core.storage.evidence.fact_stream import (
    _MAX_CONSUMERS, _Retention, _consumer, _preflight_metadata, _record_bytes)
from stratbox.core.storage.evidence.ledger import Ledger
from stratbox.core.storage.evidence.lifecycle import LifecycleJournal, basis_rows, prepare_basis
from stratbox.core.storage.evidence.products import ProductJournal, PRODUCT_TABLES, PRODUCT_EVENTS
from stratbox.core.storage.evidence.objects import ImmutableObjects, encode, decode, references, sync_directory
from stratbox.core.storage.evidence.proofs import (
    AUTHORITY_FIELD, ProofPlanner, ProofReadCache, expand_record, proof_item)
from stratbox.core.storage.evidence.reservations import CapacityEnvelope, WorkReservations
from stratbox.core.storage.schema import ensure_directory_schema, validate_directory_schema
from stratbox.core.storage.ownership_lock import held_anchor
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.codecs.immutable import immutable
from stratbox.shared.data.journal import JournalFact, JournalPage, _integer
from stratbox.shared.data.state_evidence import (
    ObjectRef, AcceptedUseRef, AuthorityQuery, AuthorityDecision, DependencyEdge, DependencyPage,
    MAX_RELIANCE_OBLIGATIONS,
)
from stratbox.shared.errors import StratboxValueError, StratboxRuntimeError

_GROWING = frozenset({'fulfillment', 'origin_uses', 'source_uses', 'trusted_source_uses', 'assessment',
    'findings', 'coverage', 'certificate_dependencies', 'certificate_ids', 'graph',
    'nodes', 'edges', 'outputs', 'outcomes', 'members', 'diagnostics', 'processing_basis',
    'dependencies', 'required_scopes', 'statuses', 'diagnostic'})
_AUTHORITY_READ_BYTES = 1024**2


def _fact(raw):
    value = json.loads(raw)
    value['data'] = decode(json.dumps(value['data']).encode())
    value['occurred_at'] = datetime.fromisoformat(value['occurred_at'])
    return JournalFact(**value)


def _bounded_items(values, maximum):
    result = tuple(islice(iter(values), maximum + 1))
    if len(result) > maximum:
        raise StratboxValueError('evidence.query_invalid')
    return result


class SQLiteStateEvidence(_Retention, StorageCapacity, LifecycleJournal, ProductJournal):
    """Single cooperating writer, durable CAS, one acceptance transaction.

    Journal pages are compact. Rich metadata is read explicitly through verified
    references. Source State is a derivative consumer, never an authority owner.
    """
    def __init__(self, directory, *, capacity=100000, max_record_bytes=16384,
                 max_bytes=64 * 1024**2, max_object_bytes=64 * 1024**2,
                 max_objects_bytes=512 * 1024**2, max_objects=100000, max_value_bytes=512 * 1024**2,
                 max_payload_validation_bytes=4 * 1024**3,
                 max_accepted_uses=100000, max_acceptance_groups=100000, max_edges=1000000,
                 max_authority_rows=1000000, max_basis_uses=1000000, max_changes=100000, max_ledger_bytes=512 * 1024**2,
                 max_product_editions=100000, max_product_slots=100000, max_product_transitions=1000000,
                 max_product_delivery_intents=100000, max_product_delivery_outcomes=1000000,
                 settlement_reserve_records=0, payload_codecs=None,
                 minimum_free_bytes=16 * 1024**2, _readonly=False, _immutable=False):
        for value in (capacity, max_record_bytes, max_bytes, max_object_bytes,
                      max_objects_bytes, max_objects, max_value_bytes, max_payload_validation_bytes,
                      max_accepted_uses, max_acceptance_groups,
                      max_edges, max_authority_rows, max_basis_uses, max_changes, max_ledger_bytes,
                      max_product_editions, max_product_slots, max_product_transitions,
                      max_product_delivery_intents, max_product_delivery_outcomes):
            _integer(value, 'journal.invalid_limits', minimum=1)
        _integer(minimum_free_bytes, 'journal.invalid_limits')
        _integer(settlement_reserve_records, 'journal.invalid_limits')
        if settlement_reserve_records >= capacity or settlement_reserve_records * max_record_bytes >= max_bytes:
            raise StratboxValueError('evidence.reservation_invalid')
        self.directory = Path(directory) if directory is not None else None
        from stratbox.core.storage.evidence.value_codecs import PayloadCodecs,read_payload_codec_requirements
        self.payload_codecs=PayloadCodecs(payload_codecs or ())
        self._payload_codecs_bound=payload_codecs is not None
        self._payload_codec_requirements=()
        if self.directory is not None and self.directory.exists():
            validate_directory_schema(self.directory,'journal')
            self._payload_codec_requirements=read_payload_codec_requirements(self.directory,self.payload_codecs)
        self.capacity, self.max_record_bytes, self.max_bytes = capacity, max_record_bytes, max_bytes
        self.max_accepted_uses, self.max_edges = max_accepted_uses, max_edges
        self.max_acceptance_groups = max_acceptance_groups
        self.max_authority_rows = max_authority_rows
        self.max_basis_uses, self.max_changes = max_basis_uses, max_changes
        self.max_product_editions, self.max_product_slots = max_product_editions, max_product_slots
        self.max_product_transitions = max_product_transitions
        self.max_product_delivery_intents = max_product_delivery_intents
        self.max_product_delivery_outcomes = max_product_delivery_outcomes
        self.max_value_bytes = max_value_bytes
        self.max_payload_validation_bytes = max_payload_validation_bytes
        self.minimum_free_bytes = minimum_free_bytes
        self.settlement_reserve_records = settlement_reserve_records
        self._work_reservations = WorkReservations()
        self._settlement_allocated = {}
        self._settled_terminal = set()
        self._active_reservation, self._publication_depth = None, 0
        self._source_state, self._projection_binding_status = None, 'unavailable'
        self._lock, self._writer, self._closed, self._readonly = RLock(), None, False, _readonly
        self._reopen_required = False
        self._pins, self._prepared = {}, {}
        self._shared_payload_feature = False
        self._gc_state = None
        if self.directory is not None:
            if _readonly:
                validate_directory_schema(self.directory, 'journal')
            else:
                ensure_directory_schema(self.directory, 'journal')
            identity = self.directory / 'stream-id'
            if identity.is_symlink():
                raise StratboxValueError('evidence.path_invalid')
            if identity.exists():
                self.stream_id = identity.read_text().strip()
            elif _readonly or (self.directory / 'ledger.sqlite').exists():
                raise StratboxValueError('journal.stream_identity_missing')
            else:
                self.stream_id = uuid4().hex
                with identity.open('x') as stream:
                    stream.write(self.stream_id)
                    stream.flush()
                    os.fsync(stream.fileno())
                sync_directory(self.directory)
            if len(self.stream_id) != 32 or any(c not in '0123456789abcdef' for c in self.stream_id):
                raise StratboxValueError('journal.stream_identity_invalid')
        else:
            self.stream_id = uuid4().hex
        self.ledger = Ledger(self.directory / 'ledger.sqlite' if self.directory else None,
            readonly=_readonly, immutable=_immutable, max_bytes=max_ledger_bytes)
        self._db = self.ledger.db
        # A terminal envelope includes its maximum fact, duplicate index keys,
        # root metadata and bounded B-tree page growth. Actual allocation is
        # checked again inside the transaction before a durable claim exists.
        self._service_record_bytes = 4 * max_record_bytes + 32 * self._db.execute('PRAGMA page_size').fetchone()[0]
        self._settlement_pool = CapacityEnvelope(records=settlement_reserve_records,
            bytes=settlement_reserve_records * max_record_bytes,
            ledger_bytes=settlement_reserve_records * self._service_record_bytes)
        try:
            self.objects = ImmutableObjects(self.directory / 'objects' if self.directory else None,
                self.stream_id, max_object_bytes=max_object_bytes, max_bytes=max_objects_bytes,
                max_objects=max_objects, readonly=_readonly, minimum_free_bytes=minimum_free_bytes,
                staging_guard=None if _readonly else self._staging_guard)
            self.objects.payload_codecs=self.payload_codecs
            self.objects.payload_codec_requirements=self._payload_codec_requirements
            self.objects.require_payload_codec=self._require_payload_codec
        except BaseException:
            if self._writer is not None:
                self._writer.__exit__(None, None, None)
                self._writer = None
            self.ledger.close()
            raise
        self._proof_planner = ProofPlanner(self.objects)
        if self._db.execute('SELECT COUNT(*) FROM ledger_meta').fetchone()[0] == 0:
            if _readonly:
                raise StratboxValueError('evidence.ledger_corrupt')
            with self.ledger.transaction():
                self._db.executemany('INSERT INTO ledger_meta VALUES(?,?)', (
                    ('stream_id', self.stream_id), ('tail', '0'), ('floor', '0'),
                    ('archived', '0'), ('generation', '0'), ('cursor_key', uuid4().hex),
                    ('lifecycle_change_floor','0'),('lifecycle_change_count','0'),
                    *((table + '_count','0') for table in PRODUCT_TABLES if table!='product_slots')))
        try:
            self._load_state()
            self._verify_continuity()
            self._validate_capacity()
            self.objects.reserved_capacity = lambda: (self._reserved().objects, self._reserved().object_bytes)
            self.ledger.reserved_bytes = lambda: self._capacity_reserved(include_active=True,
                protect_service=self._publication_depth > 0).ledger_bytes
            self.ledger.capacity_guard = lambda: self._validate_capacity(include_reservations=True,
                include_active=True, protect_service=self._publication_depth > 0, deep=False)
        except BaseException:
            if self._writer is not None:
                self._writer.__exit__(None, None, None)
                self._writer = None
            self.ledger.close()
            raise

    @contextmanager
    def _staging_guard(self):
        """Retain the writer fence while reclaiming an interrupted stage name."""
        if self.directory is None or self._readonly:
            raise StratboxValueError('evidence.readonly')
        if (self.directory / 'writer-closed.json').exists():
            raise StratboxRuntimeError('journal.writer_namespace_closed')
        if self._writer is None:
            guard = held_anchor(self.directory / 'writer.lock')
            try:
                guard.__enter__()
            except OSError as error:
                raise StratboxRuntimeError('journal.writer_already_owned') from error
            self._writer = guard
        yield

    def bind_payload_codecs(self,codecs):
        """Freeze trusted catalog callbacks before the service starts work."""
        from stratbox.core.storage.evidence.value_codecs import PayloadCodecs
        selected=PayloadCodecs(codecs)
        with self._lock:
            if self._payload_codecs_bound:
                if selected.descriptors!=self.payload_codecs.descriptors:
                    raise StratboxValueError('evidence.payload_codec_conflict')
                return
            selected.validate_requirements(self._payload_codec_requirements)
            self.payload_codecs=selected
            self.objects.payload_codecs=selected
            self._payload_codecs_bound=True

    def _require_payload_codec(self,descriptor):
        self.payload_codecs.resolve(descriptor)
        if descriptor in self._payload_codec_requirements:
            return
        self._before_mutation()
        declared={item['codec_id']:item for item in self._payload_codec_requirements}
        if descriptor['codec_id'] in declared:
            raise StratboxValueError('evidence.payload_codec_conflict')
        declared[descriptor['codec_id']]=dict(descriptor)
        selected=tuple(declared[key] for key in sorted(declared))
        if self.directory is not None:
            atomic_json(self.directory/'payload-codecs.json',
                {'schema':'stratbox.payload-codecs/1','codecs':selected})
        self._payload_codec_requirements=selected
        self.objects.payload_codec_requirements=selected
        self._payload_codecs_bound=True

    @classmethod
    @contextmanager
    def checkpoint_view(cls, directory, *, immutable=True, **limits):
        view = cls(directory, _readonly=True, _immutable=immutable, **limits)
        try:
            yield view
        finally:
            view.close()

    def _load_state(self):
        data = dict(self._db.execute('SELECT key,value FROM ledger_meta'))
        if data.get('stream_id') != self.stream_id:
            raise StratboxValueError('journal.stream_identity_conflict')
        try:
            self._tail, self._floor, self._archived, self._generation = (
                int(data[name]) for name in ('tail', 'floor', 'archived', 'generation'))
            self._cursor_key = data['cursor_key'].encode()
        except (ValueError, KeyError) as error:
            raise StratboxValueError('evidence.ledger_corrupt') from error
        self._consumers = dict(self._db.execute('SELECT name,sequence FROM consumers'))
        self._bytes = self.ledger.usage('facts')[1]

    def _verify_continuity(self):
        count, first, last = self._db.execute('SELECT COUNT(*),MIN(sequence),MAX(sequence) FROM facts').fetchone()
        if (not 0 <= self._floor <= self._archived <= self._tail
                or count != self._tail - self._floor
                or count and (first != self._floor + 1 or last != self._tail)
                or any(not self._floor <= cursor <= self._tail for cursor in self._consumers.values())):
            raise StratboxValueError('journal.coverage_gap')

    def _validate_capacity(self, *, include_reservations=False, include_active=False, protect_service=False, deep=True):
        """Check declared owner limits even when opening an existing snapshot."""
        reserved = self._capacity_reserved(include_active=include_active, protect_service=protect_service) if include_reservations else CapacityEnvelope()
        count, size = self.ledger.usage('facts')
        if deep:
            self.ledger.validate_usage()
            if self._db.execute('SELECT 1 FROM projection_charges WHERE sequence<1 OR sequence>? OR records<0 OR bytes<0 '
                    'OR (records=0 AND bytes=0) LIMIT 1', (self._tail,)).fetchone():
                raise StratboxValueError('evidence.ledger_corrupt')
        if (self.ledger.physical_bytes() + reserved.ledger_bytes > self.ledger.max_bytes
                or count + reserved.records > self.capacity or size + reserved.bytes > self.max_bytes
                or len(self.objects._sizes) + reserved.objects > self.objects.max_objects
                or self.objects.bytes_used + reserved.object_bytes > self.objects.max_bytes
                or deep and self._db.execute('SELECT coalesce(max(size),0) FROM facts').fetchone()[0] > self.max_record_bytes
                or len(self._consumers) > _MAX_CONSUMERS):
            raise StratboxRuntimeError('evidence.capacity_exhausted')
        for name in self._consumers:
            _consumer(name)
        for table, maximum, held in (('accepted_uses', self.max_accepted_uses, reserved.accepted_uses),
                ('acceptance_groups', self.max_acceptance_groups, reserved.acceptance_groups),
                ('authority', self.max_authority_rows, reserved.authority_rows), ('edges', self.max_edges, reserved.edges),
                ('basis_uses', self.max_basis_uses, reserved.basis_uses), ('change_observations', self.max_changes, 0),
                *((table,getattr(self,'max_'+table),getattr(reserved,table)) for table in PRODUCT_TABLES)):
            if self.ledger.usage(table)[0] + held > maximum:
                raise StratboxRuntimeError('evidence.capacity_exhausted')

    def _before_mutation(self):
        self._require_confirmed_cut()
        if self._closed:
            raise StratboxRuntimeError('journal.closed')
        if self._readonly:
            raise StratboxValueError('evidence.readonly')
        if self.directory is None:
            return
        if (self.directory / 'writer-closed.json').exists():
            raise StratboxRuntimeError('journal.writer_namespace_closed')
        if self._writer is None:
            guard = held_anchor(self.directory / 'writer.lock')
            try:
                guard.__enter__()
            except OSError as error:
                raise StratboxRuntimeError('journal.writer_already_owned') from error
            old = (self._tail, self._floor, self._archived, self._consumers)
            self._load_state()
            if old != (self._tail, self._floor, self._archived, self._consumers):
                guard.__exit__(None, None, None)
                raise StratboxRuntimeError('journal.writer_state_stale_reopen_required')
            self._writer = guard
        if shutil.disk_usage(self.directory).free < self.minimum_free_bytes:
            raise StratboxRuntimeError('evidence.physical_capacity_exhausted')

    def _require_confirmed_cut(self):
        if self._reopen_required:
            raise StratboxRuntimeError('journal.writer_state_stale_reopen_required')

    def acquire_writer(self):
        with self._lock:
            self._before_mutation()

    def checkpoint(self):
        with self._lock:
            self._require_confirmed_cut()
            return super().checkpoint()

    def refresh(self):
        with self._lock:
            if self._closed:
                raise StratboxRuntimeError('journal.closed')
            self._load_state()
            self._verify_continuity()
            return self.checkpoint()

    def _save_checkpoint(self):
        try:
            with self.ledger.transaction():
                self._db.executemany('UPDATE ledger_meta SET value=? WHERE key=?', (
                    (str(self._floor), 'floor'), (str(self._archived), 'archived'), (str(self._tail), 'tail')))
                self._db.execute('DELETE FROM consumers')
                self._db.executemany('INSERT INTO consumers VALUES(?,?)', self._consumers.items())
        except BaseException:
            self._load_state()
            raise

    def _root(self, owner_type, owner_id, ref):
        self._db.execute('INSERT OR IGNORE INTO roots VALUES(?,?,?,?)',
            (owner_type, str(owner_id), ref.digest, encode(ref)))

    def _compact(self, data):
        if not data:
            return {}
        _preflight_metadata(data, self.objects.max_object_bytes)
        compact, used, external = {}, 0, False
        for key, value in data.items():
            size = len(encode(value))
            if key not in _GROWING and size <= 512 and used + size + len(key) <= 2048:
                compact[key] = value
                used += size + len(key)
            else:
                external = True
        if external:
            compact['details_ref'] = self.objects.put('fact.details', data)
        return compact

    def _new_fact(self, *, kind, run_id, scope_id='', command_id=None, output_name=None,
                  physical_work_id=None, attempt_id=None, data=None):
        return JournalFact(self._tail + 1, kind, run_id, scope_id, command_id, output_name,
            physical_work_id, attempt_id, data or {}, datetime.now(timezone.utc), self.stream_id)

    def _admit_fact(self, fact):
        # The root closure is verified before the transaction can reference it.
        # Publication and collection share the same held owner lock.
        self.objects.verify_owned_closure(references(fact.data))
        raw = _record_bytes(fact)
        if len(raw) > self.max_record_bytes:
            raise StratboxValueError('journal.record_limit', context={
                'actual_bytes': len(raw), 'limit_bytes': self.max_record_bytes, 'event_kind': fact.kind})
        if self._tail - self._floor >= self.capacity:
            raise StratboxRuntimeError('journal.capacity_exhausted', context={
                'dimension':'records', 'current':self._tail-self._floor, 'required':1,
                'projected':self._tail-self._floor+1, 'limit':self.capacity, 'event_kind':fact.kind})
        if self._bytes + len(raw) > self.max_bytes:
            raise StratboxRuntimeError('journal.byte_capacity_exhausted', context={
                'dimension':'bytes', 'current':self._bytes, 'required':len(raw),
                'projected':self._bytes+len(raw), 'limit':self.max_bytes, 'event_kind':fact.kind})
        return raw

    def _insert_fact(self, fact, raw):
        self._db.execute('INSERT INTO facts VALUES(?,?,?,?,?)',
            (fact.sequence, fact.kind, fact.run_id, raw, len(raw)))
        for ref in references(fact.data):
            self._root('fact', fact.sequence, ref)
        self._db.execute("UPDATE ledger_meta SET value=? WHERE key='tail'", (str(fact.sequence),))

    def append(self, *, kind, run_id, scope_id='', command_id=None, output_name=None,
               physical_work_id=None, attempt_id=None, data=None, reservation_id=None):
        return self._append(kind=kind, run_id=run_id, scope_id=scope_id, command_id=command_id,
            output_name=output_name, physical_work_id=physical_work_id, attempt_id=attempt_id,
            data=data, reservation_id=reservation_id)

    def record_source_observation(self, *, run_id, scope_id='', command_id=None, output_name=None,
                                  physical_work_id=None, attempt_id=None, data=None, reservation_id=None):
        return self._append(kind='source.observed', run_id=run_id, scope_id=scope_id, command_id=command_id,
            output_name=output_name, physical_work_id=physical_work_id, attempt_id=attempt_id,
            data=data, reservation_id=reservation_id, source_observation=True)

    def _append(self, *, kind, run_id, scope_id, command_id, output_name,
                physical_work_id, attempt_id, data, reservation_id, source_observation=False):
        with self._publication_owner(), self._reservation_scope(reservation_id), self._object_allocation() as charge_objects:
            self._before_mutation()
            if (kind in {'acceptance.committed', 'output.reported', 'accepted.retired', 'output.accepted',
                        'lifecycle.change_observed', *PRODUCT_EVENTS}
                    or (kind == 'source.observed' and not source_observation)):
                raise StratboxValueError('evidence.reserved_event')
            if source_observation:
                data = dict(data or {})
                data.setdefault('observation_id',run_id)
                data.setdefault('observed_at',datetime.now(timezone.utc))
                data['observation_sequence'] = self._tail + 1
            if self._is_reserved_service(kind):
                # Admitted lifecycle records use a bounded scalar/reference
                # schema. Their terminal guarantee must not require another
                # immutable-object slot after output publication fills CAS.
                _preflight_metadata(data or {}, self.max_record_bytes, event_kind=kind)
                compact = dict(data or {})
            else:
                compact = self._compact(data or {})
            if source_observation:
                compact['details_ref'] = self.objects.put('fact.details',data or {})
            fact = self._new_fact(kind=kind, run_id=run_id, scope_id=scope_id, command_id=command_id,
                output_name=output_name, physical_work_id=physical_work_id, attempt_id=attempt_id, data=compact)
            raw = self._admit_fact(fact)
            charge_objects()
            delta = self._projection_delta(fact, data=data)
            envelope = CapacityEnvelope(records=1, bytes=len(raw),
                projection_records=delta['records'], projection_bytes=delta['bytes'])
            physical_before = self.ledger.physical_bytes()
            terminal = self._is_reserved_terminal(kind)
            with self._exact_reservation(envelope, terminal=terminal) as identity, self.ledger.transaction():
                self._insert_fact(fact, raw)
                self._remember_projection(fact, delta)
                if source_observation and (data or {}).get('observation_id'):
                    self._root('observation',data['observation_id'],compact['details_ref'])
                self._consume_commit(identity, envelope, physical_before, terminal=terminal)
            if terminal:
                self._settled_terminal.add(reservation_id)
            self._tail, self._bytes = fact.sequence, self._bytes + len(raw)
            return fact

    def _prepared_item(self, incoming, *, run_id, scope_id='', command_id=None):
        item = prepare_basis(dict(incoming))
        if AUTHORITY_FIELD in item:
            raise StratboxValueError('evidence.manifest_invalid')
        item.update(run_id=run_id, scope_id=scope_id, command_id=command_id)
        accepted_id = item.get('accepted_value_id')
        if item.get('value_payload_ref') is not None:
            item['payload_durability'] = 'durable' if self.directory is not None else 'volatile'
        elif accepted_id and not item.get('forwarded'):
            item['payload_durability'] = 'session_only'
        if accepted_id:
            if not item.get('forwarded'):
                item['accepted_use_ref'] = AcceptedUseRef(self.stream_id, accepted_id, item['value_identity'])
            item['output_authority_epoch'] = 2
            if not item.get('forwarded'):
                from stratbox.shared.data.qualifications import QualificationClaim
                claims = item.get('qualification_claims', ())
                if (not isinstance(claims, tuple) or len(claims)>10000
                        or len({fingerprint(claim) for claim in claims})!=len(claims)):
                    raise StratboxValueError('evidence.manifest_invalid')
                bound = []
                for claim in claims:
                    if (not isinstance(claim, QualificationClaim)
                            or claim.basis_identity!=item.get('basis_manifest_identity')):
                        raise StratboxValueError('evidence.manifest_invalid')
                    if claim.subject.pending_member is not None:
                        if claim.subject.pending_member != item.get('output_name'):
                            raise StratboxValueError('evidence.accepted_use_invalid')
                        claim = replace(claim, subject=claim.subject.bind(item['accepted_use_ref']))
                    if claim.subject.accepted_use != item['accepted_use_ref']:
                        raise StratboxValueError('evidence.accepted_use_invalid')
                    if claim.proof_ref is not None:
                        self.objects.get(claim.proof_ref, max_bytes=self.max_value_bytes)
                    bound.append(claim)
                if claims:
                    item['qualification_claims'] = tuple(bound)
                # The occurrence binds an immutable sorted authority vector.
                # Rows omit only this AV id, allowing equal proof bodies to
                # share bytes without sharing an accepted-use claim.
                witnesses = tuple(row[1:] for row in sorted(self._authority_rows(item)))
                if witnesses:
                    item[AUTHORITY_FIELD] = witnesses
        return item

    def _prepared_members(self, records, *, run_id,scope_id='',command_id=None):
        evidence = {item['acquisition_evidence_id']:AcceptedUseRef(self.stream_id,item['accepted_value_id'],item['value_identity'])
            for item in records if item.get('acquisition_evidence_id') and item.get('accepted_value_id')
            and item.get('producer_authority') in {'acquisition','delivered_acquisition'}}
        for incoming in records:
            item = self._prepared_item(incoming,run_id=run_id,scope_id=scope_id,command_id=command_id)
            proof = None
            if item.get('observation'):
                observation = item['observation']
                proof = {'observation':{key:value for key,value in observation.items() if key != 'retained_reference'},
                    'accepted_use_ref':evidence.get(observation.get('evidence_identity')),
                    'producer_use_ref':evidence.get(observation.get('evidence_identity')) or item.get('accepted_use_ref')}
                item['observation_proof_ref'] = self.objects.reference('source.observation',proof)
            yield item,proof

    def _commit_context(self, *, kind='acceptance.committed', run_id, scope_id='', command_id=None,
                        physical_work_id=None, attempt_id=None, data=None):
        return dict(kind=kind,run_id=run_id,scope_id=scope_id,command_id=command_id,
            physical_work_id=physical_work_id,attempt_id=attempt_id,data_identity=fingerprint(data or {}))

    def _commit_digest(self, records, **context):
        records = _bounded_items(records, 10000)
        _preflight_metadata((records, context), self.objects.max_object_bytes,
            event_kind=context.get('kind', 'acceptance.committed'))
        refs = tuple(self.objects.reference('accepted.record' if item.get('accepted_value_id') else 'output.record',
                self._proof_planner.record(item)[0])
            for item,_ in self._prepared_members(records,run_id=context['run_id'],
                scope_id=context.get('scope_id',''),command_id=context.get('command_id')))
        context_ref = self.objects.reference('commit.context',self._commit_context(**context))
        return fingerprint((refs,context_ref))

    @staticmethod
    def _authority_rows(item):
        accepted_id, binding = item['accepted_value_id'], item['value_identity']
        sources = {fingerprint(use):use for use in (*item.get('source_uses',()),*item.get('trusted_source_uses',()))}
        rows = {(accepted_id,'source_use',fingerprint(use),fingerprint(use.coordinate),binding)
            for use in item.get('trusted_source_uses',())}
        certificates = set(item.get('trusted_validation_certificates',()))
        if item.get('producer_authority') == 'validation':
            certificates.update(item.get('certificate_ids',()))
        rows.update((accepted_id,'validation_certificate',subject,'',binding) for subject in certificates)
        if item.get('producer_authority') in {'acquisition','delivered_acquisition'} and item.get('acquisition_evidence_id'):
            rows.add((accepted_id,'acquisition',item['acquisition_evidence_id'],'',binding))
        for component in item.get('component_bindings',()):
            child = component['value_identity']
            sources.update((fingerprint(use),use) for use in component.get('trusted_source_uses',()))
            rows.update((accepted_id,'source_use',subject,fingerprint(sources[subject].coordinate),child)
                for subject in component.get('trusted_source_use_ids',()) if subject in sources)
            rows.update((accepted_id,'validation_certificate',subject,'',child)
                for subject in component.get('trusted_validation_certificates',()))
        rows.update((accepted_id, 'qualification_claim', fingerprint(claim), fingerprint(claim.scope), binding)
            for claim in item.get('qualification_claims', ()))
        return rows

    @staticmethod
    def _authority_entries(item):
        return tuple((item['accepted_value_id'], *witness, ordinal)
            for ordinal, witness in enumerate(item.get(AUTHORITY_FIELD, ())))

    def resolve_commit(self, commit_id, **expected):
        with self._lock:
            self._require_confirmed_cut()
            if self._db.in_transaction:
                raise StratboxRuntimeError('journal.writer_state_stale_reopen_required')
            row = self._db.execute('SELECT digest,fact FROM acceptance_groups WHERE commit_id=?', (commit_id,)).fetchone()
            if row is None:
                return None
            if expected and row[0] != self._commit_digest(**expected):
                raise StratboxValueError('evidence.commit_conflict')
            return _fact(row[1])

    def _read_acceptance_cut(self, commit_id, digest, sequence, raw):
        if self._db.in_transaction:
            raise StratboxRuntimeError('journal.writer_state_stale_reopen_required')
        group = self._db.execute('SELECT digest,sequence,fact FROM acceptance_groups WHERE commit_id=?',
            (commit_id,)).fetchone()
        fact = self._db.execute('SELECT payload FROM facts WHERE sequence=?', (sequence,)).fetchone()
        tail = self._db.execute("SELECT value FROM ledger_meta WHERE key='tail'").fetchone()
        if group is None and fact is None and tail == (str(self._tail),):
            return None
        if group != (digest, sequence, raw) or fact != (raw,) or tail != (str(sequence),):
            raise StratboxValueError('evidence.ledger_corrupt')
        return sequence, self.ledger.usage('facts')[1]

    @contextmanager
    def _publication_owner(self):
        with self._lock:
            self._require_confirmed_cut()
            try:
                yield
            except BaseException:
                if self._reopen_required:
                    # Reservations and object accounting have already unwound.
                    # Preserve the cut failure if retiring the writer also fails.
                    with suppress(Exception):
                        self.close()
                raise

    @contextmanager
    def _acceptance_transaction(self, envelope, commit_id, digest, sequence, raw):
        cut = (sequence, self._bytes + len(raw))
        interruption = None
        with self._exact_reservation(envelope) as identity:
            try:
                with self.ledger.transaction():
                    yield identity
            except BaseException as error:
                try:
                    recovered = self._read_acceptance_cut(commit_id, digest, sequence, raw)
                except BaseException as verification:
                    self._reopen_required = True
                    if not isinstance(verification, Exception):
                        raise
                    if not isinstance(error, Exception):
                        raise error from None
                    raise StratboxRuntimeError('journal.writer_state_stale_reopen_required') from verification
                if recovered is None:
                    raise
                # The durable commit also owns its original reservation debit.
                cut = recovered
                if not isinstance(error, Exception):
                    interruption = error
        self._tail, self._bytes = cut
        if interruption is not None:
            raise interruption

    def commit_acceptance(self, *, commit_id, records, run_id, scope_id='', command_id=None,
                          physical_work_id=None, attempt_id=None, kind='acceptance.committed', data=None,
                          reservation_id=None):
        if kind not in {'acceptance.committed','output.reported'}:
            raise StratboxValueError('evidence.reserved_event')
        records = _bounded_items(records, 10000)
        if not isinstance(commit_id, str) or not 0 < len(commit_id) <= 512 or len(records) > 10000:
            raise StratboxValueError('evidence.query_invalid')
        expected = dict(records=records, run_id=run_id, scope_id=scope_id, command_id=command_id,
            physical_work_id=physical_work_id, attempt_id=attempt_id, kind=kind, data=data)
        _preflight_metadata((records, {key:value for key,value in expected.items() if key != 'records'}),
            self.objects.max_object_bytes, event_kind=kind)
        records, data = immutable(records), immutable(data or {})
        expected.update(records=records, data=data)
        with self._publication_owner(), self._reservation_scope(reservation_id), self._object_allocation() as charge_objects:
            self._before_mutation()
            existing = self.resolve_commit(commit_id, **expected)
            if existing is not None:
                return existing
            from stratbox.core.storage.evidence.fulfillment import validate_fulfillment_group
            validate_fulfillment_group(self, data, run_id=run_id, scope_id=scope_id,
                kind=kind, sequence=self._tail + 1)
            # A claim's immutable witness remains historical evidence after
            # revocation. A new strict use must still be suitable at this exact
            # atomic publication boundary, including changes after preparation.
            required_qualifications = []
            for record in records:
                required = record.get('required_input_qualifications', ())
                if (not isinstance(required, tuple)
                        or len(required_qualifications) + len(required) > MAX_RELIANCE_OBLIGATIONS):
                    raise StratboxValueError('qualification.authority_required')
                required_qualifications.extend(required)
            self.verify_qualification_reliance(tuple(required_qualifications))
            if self.ledger.usage('acceptance_groups')[0] >= self.max_acceptance_groups:
                raise StratboxRuntimeError('evidence.capacity_exhausted')
            accepted_count = self.ledger.usage('accepted_uses')[0]
            additions = sum(bool(record.get('accepted_value_id')) and not record.get('forwarded', False) for record in records)
            if accepted_count + additions > self.max_accepted_uses:
                raise StratboxRuntimeError('evidence.capacity_exhausted')
            authority_count = self.ledger.usage('authority')[0]
            for record in records:
                if record.get('accepted_value_id') and not record.get('forwarded', False):
                    authority_count += len(self._authority_rows(record))
                    if authority_count > self.max_authority_rows:
                        raise StratboxRuntimeError('evidence.capacity_exhausted')
            basis_count = self.ledger.usage('basis_uses')[0] + sum(len(record.get('basis_manifest').uses)
                if record.get('basis_manifest') is not None else len(record.get('basis_uses', ()))
                for record in records if record.get('accepted_value_id') and not record.get('forwarded'))
            if basis_count > self.max_basis_uses:
                raise StratboxRuntimeError('evidence.capacity_exhausted')
            if set(data or {}) & {'commit_id','manifest_ref','member_count','accepted_count','output_authority_epoch','context_ref','details_ref'}:
                raise StratboxValueError('evidence.commit_conflict')
            prepared, refs, identities = [], [], set()
            for item,observation_proof in self._prepared_members(records,run_id=run_id,scope_id=scope_id,command_id=command_id):
                if observation_proof is not None:
                    self.objects.put('source.observation',observation_proof)
                accepted_id = item.get('accepted_value_id')
                if accepted_id:
                    if item.get('forwarded'):
                        ref = item.get('accepted_use_ref')
                        self._accepted_row(ref)
                        if accepted_id != ref.accepted_value_id or item.get('value_identity') != ref.value_identity:
                            raise StratboxValueError('evidence.accepted_use_invalid')
                    else:
                        if accepted_id in identities:
                            raise StratboxValueError('evidence.accepted_use_conflict')
                        identities.add(accepted_id)
                        ref = AcceptedUseRef(self.stream_id, accepted_id, item['value_identity'])
                        item['accepted_use_ref'] = ref
                    item['output_authority_epoch'] = 2
                compact_record, proofs = self._proof_planner.record(item)
                self._proof_planner.publish(proofs)
                record_ref = self.objects.put('accepted.record' if accepted_id else 'output.record', compact_record)
                # The public rich-record budget must also admit this complete
                # traversal. Its captured proof bodies already passed envelope
                # publication; reuse that immutable snapshot for the exact
                # canonical indexes and projection, then verify the full live
                # closure at the atomic fact boundary below.
                compact_record = self.objects.get(record_ref, max_bytes=self.objects.max_object_bytes)
                item = self._proof_planner.expand(compact_record, proofs,
                    max_bytes=self.objects.max_object_bytes-record_ref.size)
                refs.append(record_ref)
                prepared.append((item, record_ref))
            product_editions = self._prepare_product_editions(prepared)
            manifest = self.objects.manifest('acceptance.manifest', refs)
            context_ref = self.objects.put('commit.context', self._commit_context(**{key:value for key,value in expected.items() if key != 'records'}))
            digest = fingerprint((tuple(refs), context_ref))
            compact = self._compact(data or {})
            compact.update(commit_id=commit_id, manifest_ref=manifest, context_ref=context_ref, member_count=len(records),
                accepted_count=additions, output_authority_epoch=2)
            fact = self._new_fact(kind=kind, run_id=run_id, scope_id=scope_id, command_id=command_id,
                physical_work_id=physical_work_id, attempt_id=attempt_id, data=compact)
            raw = self._admit_fact(fact)
            charge_objects()
            delta = self._projection_delta(fact, records=tuple({**(data or {}), **item, 'record_ref': ref}
                for item, ref in prepared))
            envelope = CapacityEnvelope(records=1, bytes=len(raw), accepted_uses=additions, acceptance_groups=1,
                authority_rows=sum(len(item.get(AUTHORITY_FIELD, ())) for item, _ in prepared
                    if item.get('accepted_value_id') and not item.get('forwarded')),
                edges=len({(item['accepted_value_id'], dep.accepted_value_id, 'input') for item, _ in prepared
                    if item.get('accepted_value_id') and not item.get('forwarded') for dep in item.get('dependency_uses', ())}),
                basis_uses=sum(len(item.get('basis_uses', ())) for item, _ in prepared
                    if item.get('accepted_value_id') and not item.get('forwarded')),
                product_editions=len(product_editions),
                projection_records=delta['records'], projection_bytes=delta['bytes'])
            physical_before = self.ledger.physical_bytes()
            try:
                with self._acceptance_transaction(envelope, commit_id, digest, fact.sequence, raw) as identity:
                    # All canonical members, authority, direct edges, roots and
                    # the compact event share precisely this transaction.
                    for item, ref in prepared:
                        accepted_id = item.get('accepted_value_id')
                        if not accepted_id or item.get('forwarded'):
                            continue
                        previous = self._db.execute('SELECT record_ref FROM accepted_uses WHERE accepted_id=?', (accepted_id,)).fetchone()
                        if previous is not None:
                            raise StratboxValueError('evidence.accepted_use_conflict')
                        self._db.execute('INSERT INTO accepted_uses VALUES(?,?,?,?,?,?,0)', (
                            accepted_id, item['value_identity'], item.get('producer_action_id') or item.get('action_id') or '',
                            item.get('producer_authority') or '', fact.sequence, encode(ref)))
                        self._root('accepted', accepted_id, ref)
                        if item.get('observation_proof_ref'):
                            self._root('observation', fingerprint(tuple(item['observation'].get(key) for key in
                                ('source_id','issue_id','asset_id','observation_id','evidence_identity'))), item['observation_proof_ref'])
                        self._db.executemany('INSERT OR IGNORE INTO authority VALUES(?,?,?,?,?,?)', self._authority_entries(item))
                    if self.ledger.usage('authority')[0] > self.max_authority_rows:
                        raise StratboxRuntimeError('evidence.capacity_exhausted')
                    edges = []
                    for item, ref in prepared:
                        if not item.get('accepted_value_id') or item.get('forwarded'):
                            continue
                        for dependency in item.get('dependency_uses', ()):
                            self._accepted_row(dependency)
                            if dependency.accepted_value_id in identities:
                                # Inputs must precede this command's atomic group.
                                raise StratboxValueError('evidence.dependency_cycle')
                            edges.append((item['accepted_value_id'], dependency.accepted_value_id, 'input'))
                    if self.ledger.usage('edges')[0] + len(edges) > self.max_edges:
                        raise StratboxRuntimeError('evidence.capacity_exhausted')
                    self._db.executemany('INSERT OR IGNORE INTO edges VALUES(?,?,?)', edges)
                    for item, ref in prepared:
                        if item.get('accepted_value_id') and not item.get('forwarded'):
                            self._validate_basis_dependencies(item)
                            self._db.executemany('INSERT INTO basis_uses VALUES(?,?,?,?,?,?,?,?,?)', basis_rows(item, fact.sequence))
                    self._install_product_editions(product_editions,fact.sequence)
                    self._insert_fact(fact, raw)
                    self._remember_projection(fact, delta)
                    self._db.execute('INSERT INTO acceptance_groups VALUES(?,?,?,?,?,0)',
                        (commit_id, digest, fact.sequence, encode(manifest), raw))
                    self._root('group', commit_id, manifest)
                    self._root('group', commit_id, context_ref)
                    for root in references(fact.data):
                        self._root('group',commit_id,root)
                    self._consume_commit(identity, envelope, physical_before)
            except sqlite3.IntegrityError as error:
                raise StratboxValueError('evidence.commit_conflict') from error
            return fact

    def _canonical_fact(self, fact):
        if not isinstance(fact, JournalFact) or fact.stream_id != self.stream_id:
            raise StratboxValueError('journal.stream_identity_conflict')
        row = self._db.execute('SELECT payload FROM facts WHERE sequence=?', (fact.sequence,)).fetchone()
        if row is None:
            row = self._db.execute('SELECT fact FROM acceptance_groups WHERE sequence=?', (fact.sequence,)).fetchone()
        if row is None or row[0] != _record_bytes(fact):
            raise StratboxValueError('evidence.fact_conflict')
        return fact

    def _fact_at(self, sequence):
        """Decode one retained journal fact for canonical index validation."""
        row = self._db.execute('SELECT payload FROM facts WHERE sequence=?', (sequence,)).fetchone()
        return None if row is None else _fact(row[0])

    def resolve_fact(self, fact, *, max_bytes=None):
        with self._lock:
            self._canonical_fact(fact)
            ref = fact.data.get('details_ref')
            if ref is None:
                return fact
            details = self.objects.get(ref, max_bytes=max_bytes)
            # Commit envelope fields are canonical, never overwritten by details.
            data = dict(details)
            data.update({key: value for key, value in fact.data.items() if key != 'details_ref'})
            return replace(fact, data=data)

    def acceptance_records(self, fact):
        with self._lock:
            self._canonical_fact(fact)
            manifest = fact.data.get('manifest_ref')
            if manifest is None:
                return
            group = self._db.execute('SELECT fact,manifest FROM acceptance_groups WHERE sequence=?', (fact.sequence,)).fetchone()
            if group is None or group[0] != _record_bytes(fact) or decode(group[1]) != manifest:
                raise StratboxValueError('evidence.fact_conflict')
            common = dict(self.resolve_fact(fact).data)
            for key in ('manifest_ref', 'member_count', 'accepted_count', 'details_ref', 'context_ref'):
                common.pop(key, None)
            proof_cache = ProofReadCache(self.objects)
            for ref in self.objects.members(manifest):
                record = {**common, **self._record_body(ref, proof_objects=proof_cache)}
                record['record_ref'] = ref
                yield record

    def _accepted_row(self, ref, *, allow_retired=False):
        if not isinstance(ref, AcceptedUseRef) or ref.stream_id != self.stream_id:
            raise StratboxValueError('evidence.accepted_use_invalid')
        row = self._db.execute('SELECT value_identity,producer,authority,sequence,record_ref,retired '
            'FROM accepted_uses WHERE accepted_id=?', (ref.accepted_value_id,)).fetchone()
        if row is None or row[0] != ref.value_identity or row[5] and not allow_retired:
            raise StratboxValueError('evidence.accepted_use_missing')
        return row

    def accepted_record(self, ref, *, max_bytes=None, proof_fields=None, cut=None, report_bytes=False):
        """Resolve one exact occurrence and only explicitly requested proofs.

        Omitted proof fields are not negative evidence. Consumers needing a
        qualification use its canonical query rather than unrelated metadata.
        A composite reader can request the encoded charge for the returned
        compact record and every logical proof traversal.
        """
        with self._lock:
            if cut is not None:
                self._require_confirmed_cut()
                cut = self._lifecycle_cut(cut)
            row = self._accepted_row(ref)
            if cut is not None and row[3] > cut.sequence:
                raise StratboxValueError('evidence.accepted_use_missing')
            record_ref = decode(row[4])
            if proof_fields is None and not report_bytes:
                record = self._record_body(record_ref, max_bytes=max_bytes)
            else:
                from stratbox.core.storage.evidence.proofs import PROOF_FIELDS
                if proof_fields is not None and (not isinstance(proof_fields, tuple)
                        or any(not isinstance(name, str) or name not in PROOF_FIELDS for name in proof_fields)
                        or len(proof_fields) != len(set(proof_fields))):
                    raise StratboxValueError('evidence.query_invalid')
                maximum = self.objects.max_object_bytes if max_bytes is None else max_bytes
                _integer(maximum, 'journal.invalid_limits', minimum=1)
                compact = self._public_record(self.objects.get(record_ref, max_bytes=maximum))
                selected = {name: proof for name, proof in compact.get('proof_refs', {}).items()
                    if proof_fields is None or name in proof_fields}
                record, proof_bytes = expand_record({**compact, 'proof_refs': selected}, self.objects,
                    max_bytes=maximum - record_ref.size, report_bytes=True)
                if report_bytes:
                    return {**record, 'record_ref': record_ref}, record_ref.size + proof_bytes
            return {**record, 'record_ref': record_ref}

    def accepted_summary(self, ref, *, max_bytes=1024**2):
        """Read the compact occurrence and proof references without expanding them."""
        with self._lock:
            row = self._accepted_row(ref)
            record_ref = decode(row[4])
            return {**self._public_record(self.objects.get(record_ref, max_bytes=max_bytes)), 'record_ref': record_ref}

    def fulfillment(self, run_id, *, scope_id=None, cursor=None, limit=100,
                    scan_limit=1000, max_bytes=65536):
        from stratbox.core.storage.evidence.fulfillment import read_fulfillment
        return read_fulfillment(self, run_id, scope_id=scope_id, cursor=cursor,
            limit=limit, scan_limit=scan_limit, max_bytes=max_bytes, decode_fact=_fact)

    def acceptance_page(self, fact, *, limit=100, scan_limit=1000, max_bytes=1024**2, cursor=None):
        """Page compact group members without reading skipped records or proofs.

        Acceptance groups have at most 10,000 members. Their manifest therefore
        has one bounded index over 128-member leaves, permitting direct page
        access without scanning or hydrating the earlier prefix.
        """
        if (type(limit) is not int or not 1 <= limit <= 10000
                or type(scan_limit) is not int or not 1 <= scan_limit <= 10000
                or type(max_bytes) is not int or max_bytes < 1):
            raise StratboxValueError('evidence.query_invalid')
        with self._lock:
            self._canonical_fact(fact)
            group = self._db.execute('SELECT commit_id,manifest,fact FROM acceptance_groups WHERE sequence=?',
                (fact.sequence,)).fetchone()
            if group is None or group[2] != _record_bytes(fact):
                raise StratboxValueError('evidence.fact_conflict')
            manifest_ref = decode(group[1])
            query = fingerprint(('acceptance.page', self.stream_id, fact.sequence, group[0], manifest_ref))
            offset = 0
            if cursor is not None:
                try:
                    if not isinstance(cursor, str) or not 0 < len(cursor) <= 4096:
                        raise ValueError()
                    payload, signature = cursor.split('.')
                    raw = base64.urlsafe_b64decode(payload.encode())
                    if not hmac.compare_digest(signature, hmac.new(self._cursor_key, raw, sha256).hexdigest()):
                        raise ValueError()
                    state = json.loads(raw)
                    if (set(state) != {'query', 'generation', 'offset'} or state['query'] != query
                            or state['generation'] != self._generation or type(state['offset']) is not int):
                        raise ValueError()
                    offset = state['offset']
                except (ValueError, TypeError, KeyError) as error:
                    raise StratboxValueError('evidence.cursor_invalid') from error
            if manifest_ref.size > max_bytes:
                raise StratboxValueError('evidence.page_limit')
            manifest = self.objects.get(manifest_ref)
            if (not isinstance(manifest, Mapping)
                    or set(manifest) != {'count', 'depth', 'chunks'}
                    or type(manifest['count']) is not int or not 0 <= manifest['count'] <= 10000
                    or type(manifest['depth']) is not int or manifest['depth'] != 0
                    or not isinstance(manifest['chunks'], tuple)
                    or len(manifest['chunks']) != (manifest['count'] + 127)//128
                    or manifest['count'] != fact.data.get('member_count')):
                raise StratboxValueError('evidence.manifest_invalid')
            total = manifest['count']
            if not 0 <= offset <= total:
                raise StratboxValueError('evidence.cursor_invalid')
            entries, used, scanned, next_index = [], manifest_ref.size, 0, offset
            chunk_index, chunk = None, ()
            while next_index < total and len(entries) < limit and scanned < scan_limit:
                leaf = next_index//128
                if leaf != chunk_index:
                    chunk_ref = manifest['chunks'][leaf]
                    if not isinstance(chunk_ref, ObjectRef) or chunk_ref.kind != 'acceptance.manifest.chunk':
                        raise StratboxValueError('evidence.manifest_invalid')
                    if used + chunk_ref.size > max_bytes:
                        if not entries:
                            raise StratboxValueError('evidence.page_limit')
                        break
                    chunk = self.objects.get(chunk_ref)
                    used += chunk_ref.size
                    if not isinstance(chunk, tuple) or len(chunk) != min(128, total-leaf*128):
                        raise StratboxValueError('evidence.manifest_invalid')
                    chunk_index = leaf
                record_ref = chunk[next_index % 128]
                if not isinstance(record_ref, ObjectRef) or record_ref.kind not in {'accepted.record', 'output.record'}:
                    raise StratboxValueError('evidence.manifest_invalid')
                if used + record_ref.size > max_bytes:
                    if not entries:
                        raise StratboxValueError('evidence.page_limit')
                    break
                compact = {**self._public_record(self.objects.get(record_ref)), 'record_ref': record_ref}
                size = max(record_ref.size, len(encode(compact)))
                if used + size > max_bytes:
                    if not entries:
                        raise StratboxValueError('evidence.page_limit')
                    break
                entries.append(compact)
                used += size
                scanned += 1
                next_index += 1
            token = None
            if next_index < total:
                raw = json.dumps(dict(query=query,generation=self._generation,offset=next_index),
                    sort_keys=True,separators=(',',':')).encode()
                token = base64.urlsafe_b64encode(raw).decode()+'.'+hmac.new(self._cursor_key,raw,sha256).hexdigest()
            return dict(stream_id=self.stream_id, sequence=fact.sequence, commit_id=group[0], kind=fact.kind,
                manifest_ref=manifest_ref, entries=tuple(entries), offset=offset, total=total,
                next_cursor=token, complete=offset==0 and token is None, has_more=token is not None,
                scanned=scanned, bytes_used=used, generation=self._generation)

    @staticmethod
    def _public_record(compact):
        if not isinstance(compact, Mapping) or not isinstance(compact.get('proof_refs', {}), Mapping):
            raise StratboxValueError('evidence.ledger_corrupt')
        result = dict(compact)
        if AUTHORITY_FIELD in result.get('proof_refs', {}):
            proof_refs = dict(result['proof_refs'])
            proof_refs.pop(AUTHORITY_FIELD)
            if proof_refs:
                result['proof_refs'] = proof_refs
            else:
                result.pop('proof_refs')
        return result

    def _record_body(self, ref, *, max_bytes=None, proof_objects=None):
        maximum = self.objects.max_object_bytes if max_bytes is None else max_bytes
        _integer(maximum, 'journal.invalid_limits', minimum=1)
        compact = self._public_record(self.objects.get(ref, max_bytes=maximum))
        return expand_record(compact, proof_objects or self.objects, max_bytes=maximum-ref.size)

    def accepted_fact(self, ref):
        with self._lock:
            row = self._accepted_row(ref)
            group = self._db.execute('SELECT fact,retired FROM acceptance_groups WHERE sequence=?',(row[3],)).fetchone()
            if group is None or group[1]:
                raise StratboxValueError('evidence.ledger_corrupt')
            fact = _fact(group[0])
            self._canonical_fact(fact)
            return fact

    def observation_proof(self, ref, *, max_bytes=4*1024**2):
        with self._lock:
            if not isinstance(ref,ObjectRef) or ref.realm != self.stream_id:
                raise StratboxValueError('evidence.reference_invalid')
            roots = tuple(self._db.execute("SELECT ref FROM roots WHERE owner_type='observation' AND digest=?",(ref.digest,)))
            if not roots or any(decode(row[0]) != ref for row in roots):
                raise StratboxValueError('evidence.object_missing')
            proof = self.objects.get(ref,max_bytes=max_bytes)
            if ref.kind == 'source.observation':
                producer = proof.get('producer_use_ref') or proof.get('accepted_use_ref')
                row = self._accepted_row(producer,allow_retired=True)
                return {**proof,'sequence':row[3]}
            if ref.kind == 'fact.details':
                sequence = proof.get('observation_sequence')
                if type(sequence) is not int or not 0 < sequence <= self._tail:
                    raise StratboxValueError('evidence.ledger_corrupt')
                return {'observation':proof,'sequence':sequence}
            raise StratboxValueError('evidence.manifest_invalid')

    def authority(self, query):
        if not isinstance(query, AuthorityQuery):
            raise StratboxValueError('evidence.authority_query_invalid')
        with self._lock:
            if query.accepted_use is None:
                return AuthorityDecision('unproven', (), 'An exact accepted occurrence is required.')
            try:
                row = self._accepted_row(query.accepted_use, allow_retired=True)
            except StratboxValueError:
                return AuthorityDecision('mismatch', (), 'The accepted occurrence does not bind this stream and value.')
            if row[5]:
                return AuthorityDecision('retired', (), 'The accepted occurrence was explicitly retired.')
            if query.producer_action_id is not None and query.producer_action_id != row[1]:
                return AuthorityDecision('mismatch', (), 'The requested producer or value binding differs.')
            coordinate = fingerprint(query.source_coordinate) if query.source_coordinate is not None else None
            clauses = 'accepted_id=? AND kind=? AND subject=? AND value_binding=?'
            args = [query.accepted_use.accepted_value_id, query.kind, query.subject_identity, query.value_identity or row[0]]
            if coordinate is not None:
                clauses += ' AND coordinate=?'
                args.append(coordinate)
            found = self._db.execute('SELECT coordinate,witness FROM authority WHERE ' + clauses + ' LIMIT 1', args).fetchone()
            if found:
                record_ref = decode(row[4])
                maximum = min(self.objects.max_object_bytes, _AUTHORITY_READ_BYTES)
                if not isinstance(record_ref, ObjectRef) or record_ref.kind != 'accepted.record':
                    raise StratboxValueError('evidence.ledger_corrupt')
                record = self.objects.get(record_ref, max_bytes=maximum)
                if (not isinstance(record, Mapping) or not isinstance(record.get('proof_refs', {}), Mapping)
                        or record.get('accepted_value_id') != query.accepted_use.accepted_value_id
                        or record.get('accepted_use_ref') != query.accepted_use
                        or record.get('value_identity') != row[0]
                        or record.get('producer_action_id',record.get('action_id','')) != row[1]
                        or (record.get('producer_authority') or '') != row[2]
                        or record.get('output_authority_epoch') != 2
                        or type(found[1]) is not int or found[1] < 0):
                    raise StratboxValueError('evidence.ledger_corrupt')
                witness_ref = record.get('proof_refs', {}).get(AUTHORITY_FIELD)
                try:
                    witness = proof_item(witness_ref, found[1], self.objects,
                        max_bytes=maximum-record_ref.size)
                except StratboxValueError as error:
                    if error.code == 'evidence.manifest_invalid':
                        raise StratboxValueError('evidence.ledger_corrupt') from error
                    raise
                if witness != (query.kind, query.subject_identity, found[0], query.value_identity or row[0]):
                    raise StratboxValueError('evidence.ledger_corrupt')
            return AuthorityDecision('authorized', (query.accepted_use,), 'Exact committed authority.') if found else (
                AuthorityDecision('unproven', (), 'The accepted occurrence did not establish this subject.'))

    def read_page(self, after=0, limit=1000, *, run_id=None, scan_limit=10000, max_bytes=4 * 1024**2):
        _integer(max_bytes, 'journal.invalid_limits', minimum=1)
        with self._lock:
            self._require_confirmed_cut()
            self._load_state()
            # The query itself bounds physical scanning even for an empty filter.
            rows = self._db.execute('SELECT payload FROM facts WHERE sequence>? ORDER BY sequence LIMIT ?',
                (after, scan_limit))
            selected, size = [], 0
            def bounded():
                nonlocal size
                for (raw,) in rows:
                    fact = _fact(raw)
                    if run_id is None or fact.run_id == run_id:
                        if size + len(raw) > max_bytes:
                            if not selected:
                                raise StratboxValueError('evidence.page_limit')
                            return
                        size += len(raw)
                        selected.append(fact)
                    yield fact
            return self._page(bounded(), after, limit, run_id, scan_limit)

    def acknowledge(self, consumer_id, page):
        with self._lock:
            if (consumer_id == 'source-state' and self._source_state is not None
                    and isinstance(page, JournalPage) and page.stream_id == self.stream_id):
                owned = self._source_state.projection_capacity(self.stream_id)
                if page.scanned_through > owned['applied_through']:
                    raise StratboxValueError('evidence.projection_cut_invalid')
            return super().acknowledge(consumer_id, page)

    def archive(self, through=None, *, max_records=10000):
        with self._lock:
            self._before_mutation()
            through = self._tail if through is None else through
            _integer(through, 'journal.invalid_cursor')
            _integer(max_records, 'journal.invalid_limits', minimum=1)
            if through > self._tail:
                raise StratboxValueError('journal.cursor_ahead')
            self._archived = max(self._archived, min(through, self._archived + max_records))
            self._save_checkpoint()
            if self.directory is not None:
                self._db.execute('PRAGMA wal_checkpoint(PASSIVE)')
            return self.checkpoint()

    def prune(self, through, *, max_records=10000):
        with self._lock:
            self._before_mutation()
            self._prune_allowed(through)
            _integer(max_records, 'journal.invalid_limits', minimum=1)
            target = min(through, self._floor + max_records)
            if target <= self._floor:
                return self.checkpoint()
            with self.ledger.transaction():
                self._db.execute('DELETE FROM roots WHERE owner_type=? AND CAST(owner_id AS INTEGER)<=?', ('fact', target))
                self._db.execute('DELETE FROM facts WHERE sequence<=?', (target,))
                self._db.execute("UPDATE ledger_meta SET value=? WHERE key='floor'", (str(target),))
                self._db.execute("UPDATE ledger_meta SET value=? WHERE key='archived'", (str(max(target, self._archived)),))
            self._load_state()
            return self.checkpoint()

    def prepare_value(self, value, *, lease_id, shared_ref=None):
        """Stage an admitted payload under a finite preparation root lease."""
        from stratbox.core.storage.evidence.payloads import prepare_payload
        if not isinstance(lease_id, str) or not 0 < len(lease_id) <= 1024:
            raise StratboxValueError('evidence.query_invalid')
        with self._lock:
            self._before_mutation()
            if shared_ref is not None and not self._shared_payload_feature:
                if self.directory is not None:
                    from stratbox.core.storage.schema import require_directory_feature
                    require_directory_feature(self.directory, 'journal', 'disjoint-mapping/1')
                self._shared_payload_feature = True
            if lease_id not in self._prepared and len(self._prepared) >= 1000:
                raise StratboxRuntimeError('evidence.capacity_exhausted')
            active = lease_id if lease_id in self._work_reservations.entries else None
            with self._reservation_scope(active), self._object_allocation():
                ref = prepare_payload(value, self.objects, max_value_bytes=self.max_value_bytes,
                    shared_ref=shared_ref)
            if ref is None:
                return None
            roots = self._prepared.get(lease_id, set())
            if ref not in roots:
                if sum(map(len, self._prepared.values())) >= 10000:
                    raise StratboxRuntimeError('evidence.capacity_exhausted')
                self._prepared.setdefault(lease_id, set()).add(ref)
            return ref

    def retain_prepared(self, ref, *, lease_id):
        """Protect a previously prepared payload for one new logical consumer.

        An inventory miss is a collected cache entry, never an accepted-use
        claim. Surviving closure members are still checked, so partial GC is
        recoverable while unexpected loss and corruption remain typed errors.
        """
        if not isinstance(lease_id, str) or not 0 < len(lease_id) <= 1024:
            raise StratboxValueError('evidence.query_invalid')
        if not isinstance(ref, ObjectRef):
            raise StratboxValueError('evidence.reference_invalid')
        if ref.realm != self.stream_id:
            raise StratboxValueError('evidence.realm_mismatch')
        if ref.kind not in {'value.canonical', 'value.manifest'}:
            raise StratboxValueError('evidence.manifest_invalid')
        with self._lock:
            self._before_mutation()
            roots = self._prepared.get(lease_id, ())
            if ref in roots:
                # This exact lease already roots the verified closure. The
                # acceptance boundary independently checks its live stamps.
                return True
            if ((lease_id not in self._prepared and len(self._prepared) >= 1000)
                    or sum(map(len, self._prepared.values())) >= 10000):
                raise StratboxRuntimeError('evidence.capacity_exhausted')
            if not self.objects.verify_owned_closure((ref,), allow_collected=True):
                return False
            self._prepared.setdefault(lease_id, set()).add(ref)
            return True

    def release_prepared(self, lease_id):
        with self._lock:
            return self._prepared.pop(lease_id, None) is not None

    def value_size(self, accepted_use, *, max_bytes=4 * 1024**2):
        """Read the exact declared decode cost before restoring a body."""
        from stratbox.core.storage.evidence.payloads import decoded_size
        _integer(max_bytes, 'journal.invalid_limits', minimum=1)
        with self._lock:
            record = self.accepted_summary(accepted_use, max_bytes=max_bytes)
            reference = record.get('value_payload_ref')
            if reference is None:
                raise StratboxValueError('evidence.payload_unavailable')
            if reference.size > max_bytes:
                raise StratboxValueError('evidence.object_limit')
            return decoded_size(reference, self.objects)

    def value(self, accepted_use, *, max_bytes=4 * 1024**2):
        """Reconstruct one exact canonical value under an explicit read budget."""
        from stratbox.core.storage.evidence.payloads import read_payload
        _integer(max_bytes, 'journal.invalid_limits', minimum=1)
        with self._lock:
            record = self.accepted_summary(accepted_use, max_bytes=self.objects.max_object_bytes)
            ref = record.get('value_payload_ref')
            if ref is None:
                raise StratboxValueError('evidence.payload_unavailable')
            value = read_payload(ref, self.objects, max_bytes=min(max_bytes, self.max_value_bytes))
            if fingerprint(value) != accepted_use.value_identity:
                raise StratboxValueError('evidence.object_corrupt')
            return value

    def proof(self, ref, *, max_bytes=4*1024**2):
        """Decode an explicit immutable proof payload without granting authority."""
        from stratbox.core.storage.evidence.payloads import read_payload
        if type(max_bytes) is not int or not 1<=max_bytes<=1024**3:
            raise StratboxValueError('evidence.query_invalid')
        with self._lock:
            return read_payload(ref,self.objects,max_bytes=min(max_bytes,self.max_value_bytes))

    def read_object(self, ref, *, max_bytes=None):
        with self._lock:
            return self.objects.get(ref, max_bytes=max_bytes)

    @contextmanager
    def pin(self, refs):
        token = uuid4().hex
        with self._lock:
            refs = _bounded_items(refs, 1000)
            if len(self._pins) >= 128 or len(refs) > 1000:
                raise StratboxRuntimeError('evidence.capacity_exhausted')
            tuple(self.objects.closure(refs))
            self._pins[token] = refs
        try:
            yield token
        finally:
            with self._lock:
                self._pins.pop(token, None)

    def _roots(self):
        for (raw,) in self._db.execute('SELECT ref FROM roots ORDER BY owner_type,owner_id,digest'):
            yield decode(raw)
        for refs in (*self._pins.values(), *self._prepared.values()):
            yield from refs

    def collect_objects(self, *, limit=1000, max_scan=10000, max_read_bytes=64*1024**2):
        """Incremental mark and bounded sweep; a changed root cut restarts marking."""
        if any(type(value) is not int or value < 1 for value in (limit,max_scan,max_read_bytes)):
            raise StratboxValueError('evidence.query_invalid')
        with self._lock:
            self._before_mutation()
            signature = (self._tail,self._generation,
                tuple((key,tuple(ref.digest for ref in refs)) for key,refs in (*self._pins.items(),*self._prepared.items())))
            state = self._gc_state
            if state is None or state['signature'] != signature:
                state = dict(signature=signature,roots=iter(self._roots()),pending=[],seen={},complete=False)
                self._gc_state = state
            scanned, size = 0, 0
            while not state['complete'] and scanned < max_scan:
                if state['pending']:
                    ref = state['pending'].pop()
                else:
                    ref = next(state['roots'],None)
                    if ref is None:
                        state['complete'] = True
                        break
                if ref.digest in state['seen']:
                    if state['seen'][ref.digest] != ref:
                        raise StratboxValueError('evidence.object_corrupt')
                    continue
                if ref.size > max_read_bytes:
                    state['pending'].append(ref)
                    raise StratboxValueError('evidence.object_limit')
                if size + ref.size > max_read_bytes:
                    state['pending'].append(ref)
                    break
                value = self.objects.get(ref)
                size += ref.size
                scanned += 1
                state['seen'][ref.digest] = ref
                state['pending'].extend(references(value))
                if len(state['seen']) > self.objects.max_objects:
                    raise StratboxValueError('evidence.object_limit')
            result = (self.objects.collect(state['seen'],limit=limit) if state['complete'] else
                {'objects_deleted':0,'bytes_reclaimed':0})
            return {**result,'scan_complete':state['complete'],'objects_scanned':scanned,'bytes_read':size}

    def retirement_records(self, fact):
        with self._lock:
            self._canonical_fact(fact)
            if fact.kind != 'accepted.retired':
                raise StratboxValueError('evidence.fact_conflict')
            for ref in self.objects.members(fact.data['retirement_ref']):
                if not isinstance(ref,AcceptedUseRef) or ref.stream_id != self.stream_id:
                    raise StratboxValueError('evidence.manifest_invalid')
                yield ref

    def retire_accepted(self, refs):
        """Atomically retire authority and publish its replayable projection change."""
        refs = tuple(dict.fromkeys(_bounded_items(refs, 10000)))
        if len(refs) > 10000:
            raise StratboxValueError('evidence.query_invalid')
        with self._lock:
            self._before_mutation()
            ids = {ref.accepted_value_id for ref in refs}
            pinned = {ref.digest for ref in self.objects.closure(
                ref for group in self._pins.values() for ref in group)}
            newly = []
            for ref in refs:
                row = self._accepted_row(ref,allow_retired=True)
                if row[5]:
                    continue
                if self._product_retirement_protected(ref):
                    raise StratboxValueError('evidence.retention_protected')
                if (not self._consumers or min(self._consumers.values()) < row[3]
                        or decode(row[4]).digest in pinned):
                    raise StratboxValueError('evidence.retention_protected')
                dependents = self._db.execute('SELECT e.dependent FROM edges e JOIN accepted_uses a '
                    'ON e.dependent=a.accepted_id WHERE e.dependency=? AND a.retired=0',(ref.accepted_value_id,))
                if any(row[0] not in ids for row in dependents):
                    raise StratboxValueError('evidence.retention_protected')
                newly.append(ref)
            if not newly:
                return 0
            manifest = self.objects.manifest('retirement.manifest',newly)
            fact = self._new_fact(kind='accepted.retired',run_id='maintenance',
                data={'retirement_ref':manifest,'retired_count':len(newly)})
            raw = self._admit_fact(fact)
            with self.ledger.transaction():
                for ref in newly:
                    self._db.execute('UPDATE accepted_uses SET retired=1 WHERE accepted_id=?',(ref.accepted_value_id,))
                    self._db.execute('DELETE FROM authority WHERE accepted_id=?',(ref.accepted_value_id,))
                    self._db.execute("DELETE FROM roots WHERE owner_type='accepted' AND owner_id=?",(ref.accepted_value_id,))
                self._insert_fact(fact,raw)
                self._db.execute("UPDATE ledger_meta SET value=CAST(value AS INTEGER)+1 WHERE key='generation'")
            self._load_state()
            return len(newly)

    def retire_group(self, commit_id):
        """Release a retired group's proof only after every consumer passed its fact."""
        with self._lock:
            self._before_mutation()
            row = self._db.execute('SELECT sequence,retired FROM acceptance_groups WHERE commit_id=?', (commit_id,)).fetchone()
            if row is None or row[1]:
                return False
            if row[0] > self._floor or self._db.execute('SELECT 1 FROM accepted_uses WHERE sequence=? AND retired=0', (row[0],)).fetchone():
                raise StratboxValueError('evidence.retention_protected')
            with self.ledger.transaction():
                self._db.execute("DELETE FROM roots WHERE owner_type='group' AND owner_id=?", (commit_id,))
                # Keep a bounded idempotency tombstone; immutable history has an
                # explicit horizon, independent of current authority.
                self._db.execute('UPDATE acceptance_groups SET retired=1 WHERE commit_id=?', (commit_id,))
                self._db.execute("UPDATE ledger_meta SET value=CAST(value AS INTEGER)+1 WHERE key='generation'")
            self._load_state()
            return True

    def dependencies(self, ref, *, reverse=False, limit=100, scan_limit=1000,
                     max_bytes=1024**2, cursor=None):
        for bound in (limit, scan_limit, max_bytes):
            if type(bound) is not int or bound < 1:
                raise StratboxValueError('evidence.query_invalid')
        if limit > 10000 or scan_limit > 100000 or type(reverse) is not bool:
            raise StratboxValueError('evidence.query_invalid')
        with self._lock:
            self._accepted_row(ref)
            query = fingerprint((ref, reverse))
            after, horizon = 0, self._tail
            if cursor:
                try:
                    if not isinstance(cursor, str) or len(cursor) > 4096:
                        raise ValueError()
                    payload, signature = cursor.split('.')
                    raw = base64.urlsafe_b64decode(payload.encode())
                    if not hmac.compare_digest(signature, hmac.new(self._cursor_key, raw, sha256).hexdigest()):
                        raise ValueError()
                    state = json.loads(raw)
                    if (state['stream'] != self.stream_id or state['query'] != query
                            or state['generation'] != self._generation or not 0 <= state['horizon'] <= self._tail):
                        raise ValueError()
                    after, horizon = state['after'], state['horizon']
                except (ValueError, TypeError, KeyError) as error:
                    raise StratboxValueError('evidence.cursor_invalid') from error
            column = 'dependency' if reverse else 'dependent'
            page_index = 'edges_reverse_page' if reverse else 'edges_forward_page'
            # The prefix index also orders its implicit rowid suffix. Bound
            # raw candidates before applying the cursor's sequence horizon;
            # excluded newer edges consume the same finite scan allowance.
            rows = self._db.execute('SELECT e.rowid,e.dependent,d.value_identity,e.dependency,p.value_identity,e.relation,'
                'd.sequence,p.sequence FROM edges e INDEXED BY ' + page_index + ' '
                'JOIN accepted_uses d ON d.accepted_id=e.dependent '
                'JOIN accepted_uses p ON p.accepted_id=e.dependency WHERE e.' + column + '=? AND e.rowid>? '
                'ORDER BY e.rowid LIMIT ?', (ref.accepted_value_id, after, scan_limit + 1))
            selected, size, scanned, last, more = [], 0, 0, after, False
            for row in rows:
                if scanned == scan_limit or len(selected) == limit:
                    more = True
                    break
                if row[6] > horizon or row[7] > horizon:
                    scanned += 1
                    last = row[0]
                    continue
                edge = DependencyEdge(AcceptedUseRef(self.stream_id, row[1], row[2]),
                    AcceptedUseRef(self.stream_id, row[3], row[4]), row[5])
                count = len(encode(edge))
                if size + count > max_bytes:
                    if not selected:
                        raise StratboxValueError('evidence.page_limit')
                    more = True
                    break
                selected.append(edge)
                size += count
                scanned += 1
                last = row[0]
            token = None
            if more:
                raw = json.dumps(dict(stream=self.stream_id,query=query,generation=self._generation,
                    horizon=horizon,after=last),sort_keys=True,separators=(',',':')).encode()
                token = base64.urlsafe_b64encode(raw).decode() + '.' + hmac.new(self._cursor_key,raw,sha256).hexdigest()
            return DependencyPage(self.stream_id, tuple(selected), token, horizon, scanned, size)

    def retained_references(self):
        from collections.abc import Mapping
        from dataclasses import fields,is_dataclass
        from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
        from stratbox.shared.data.datasets.models import SnapshotRef
        seen = set()
        def walk(value):
            if isinstance(value,(ImmutableMaterialRef,SnapshotRef)):
                identity = fingerprint(value)
                if identity not in seen:
                    seen.add(identity)
                    yield value
            if isinstance(value,Mapping):
                for item in value.values():
                    yield from walk(item)
            elif isinstance(value,(tuple,list,set,frozenset)):
                for item in value:
                    yield from walk(item)
            elif is_dataclass(value) and not isinstance(value,type):
                for field in fields(value):
                    yield from walk(getattr(value,field.name))
        with self._lock:
            from stratbox.core.storage.evidence.payloads import payload_dependencies
            # Every surviving canonical root contributes to recovery, including
            # historical group members and observation proofs after retirement.
            for ref in self.objects.closure(self._roots()):
                if ref.kind in {'value.canonical', 'value.manifest'}:
                    for dependency in payload_dependencies(ref, self.objects):
                        yield from walk(dependency)
                elif ref.kind != 'value.chunk':
                    yield from walk(self.objects.get(ref))

    def retire_observation_proofs(self, refs):
        refs = tuple(dict.fromkeys(_bounded_items(refs, 10000)))
        with self._lock:
            self._before_mutation()
            if not self._consumers or min(self._consumers.values()) != self._tail:
                raise StratboxValueError('evidence.retention_protected')
            pinned = {ref.digest for ref in self.objects.closure(ref for group in self._pins.values() for ref in group)}
            removed = 0
            with self.ledger.transaction():
                for ref in refs:
                    if not isinstance(ref,ObjectRef) or ref.realm != self.stream_id:
                        raise StratboxValueError('evidence.reference_invalid')
                    rows = tuple(self._db.execute("SELECT ref FROM roots WHERE owner_type='observation' AND digest=?",(ref.digest,)))
                    if not rows:
                        continue
                    if ref.digest in pinned or any(decode(row[0]) != ref for row in rows):
                        raise StratboxValueError('evidence.retention_protected')
                    self.objects.get(ref)
                    removed += self._db.execute("DELETE FROM roots WHERE owner_type='observation' AND digest=?",(ref.digest,)).rowcount
                if removed:
                    self._db.execute("UPDATE ledger_meta SET value=CAST(value AS INTEGER)+1 WHERE key='generation'")
            self._load_state()
            return removed

    def usage(self):
        with self._lock:
            accepted = self._db.execute('SELECT COUNT(*) FROM accepted_uses WHERE retired=0').fetchone()[0]
            accepted_total = self.ledger.usage('accepted_uses')[0]
            groups, retired_groups = self._db.execute('SELECT count(*),coalesce(sum(retired),0) FROM acceptance_groups').fetchone()
            authority = self.ledger.usage('authority')[0]
            edges = self.ledger.usage('edges')[0]
            return dict(records=self._tail-self._floor, bytes=self._bytes, objects=len(self.objects._sizes),
                object_bytes=self.objects.bytes_used, accepted_uses=accepted, edges=edges,
                accepted_uses_total=accepted_total, accepted_uses_retired=accepted_total-accepted,
                authority_rows=authority, basis_uses=self.ledger.usage('basis_uses')[0],
                changes=self.ledger.usage('change_observations')[0], ledger_bytes=self.ledger.physical_bytes(),
                **{table:self.ledger.usage(table)[0] for table in PRODUCT_TABLES},
                **{'max_'+table:getattr(self,'max_'+table) for table in PRODUCT_TABLES},
                acceptance_groups=groups, acceptance_groups_retired=retired_groups,
                max_records=self.capacity, max_bytes=self.max_bytes, max_objects=self.objects.max_objects,
                max_object_bytes=self.objects.max_object_bytes, max_objects_bytes=self.objects.max_bytes,
                max_accepted_uses=self.max_accepted_uses,max_edges=self.max_edges,max_value_bytes=self.max_value_bytes,
                max_payload_validation_bytes=self.max_payload_validation_bytes,
                max_acceptance_groups=self.max_acceptance_groups,
                max_authority_rows=self.max_authority_rows, max_basis_uses=self.max_basis_uses, max_changes=self.max_changes, max_ledger_bytes=self.ledger.max_bytes,
                projection_backlog=self._tail-self._consumers.get('source-state',self._tail),
                **{'proof_plan_' + key:value for key,value in self._proof_planner.usage().items()},
                **self._reservation_usage())

    def recovery_metadata(self):
        result = dict(checkpoint=self.checkpoint(), generation=self._generation, limits=dict(max_record_bytes=self.max_record_bytes,
            capacity=self.capacity, max_bytes=self.max_bytes, max_object_bytes=self.objects.max_object_bytes,
            max_objects_bytes=self.objects.max_bytes, max_objects=self.objects.max_objects,
            max_accepted_uses=self.max_accepted_uses, max_edges=self.max_edges, max_value_bytes=self.max_value_bytes,
            max_payload_validation_bytes=self.max_payload_validation_bytes,
            max_acceptance_groups=self.max_acceptance_groups,
            max_authority_rows=self.max_authority_rows, max_basis_uses=self.max_basis_uses, max_changes=self.max_changes, max_ledger_bytes=self.ledger.max_bytes,
            **{'max_'+table:getattr(self,'max_'+table) for table in PRODUCT_TABLES},
            minimum_free_bytes=self.minimum_free_bytes, settlement_reserve_records=self.settlement_reserve_records))
        result['payload_codecs']=tuple(dict(item) for item in self._payload_codec_requirements)
        if self.directory is not None:
            result['directory'] = str(self.directory.resolve())
        return result

    def validate_integrity(self):
        """Verify every relation with private reads scoped to one locked cut."""
        from stratbox.core.storage.evidence.validation_reads import ValidationReads
        with self._lock:
            self._load_state()
            original = self.objects
            reads = ValidationReads(original, current_cut=lambda: (
                self.stream_id, self._tail, self._generation, self._floor))
            self.objects = reads
            try:
                result = self._validate_integrity()
                reads._check_cut()
                if self.objects is not reads:
                    raise StratboxValueError('evidence.ledger_corrupt')
                return result
            finally:
                self.objects = original

    def _validate_integrity(self):
        with self._lock:
            if self.directory is not None:
                from stratbox.core.storage.evidence.value_codecs import read_payload_codec_requirements
                if read_payload_codec_requirements(self.directory,self.payload_codecs)!=self._payload_codec_requirements:
                    raise StratboxValueError('evidence.payload_codec_conflict')
            self.ledger.validate()
            self._load_state()
            self._verify_continuity()
            self._validate_capacity()
            for sequence, raw, size in self._db.execute('SELECT sequence,payload,size FROM facts ORDER BY sequence'):
                fact = _fact(raw)
                if (len(raw) != size or len(raw) > self.max_record_bytes or fact.sequence != sequence
                        or fact.stream_id != self.stream_id or _record_bytes(fact) != raw):
                    raise StratboxValueError('evidence.ledger_corrupt')
            closure = tuple(self.objects.closure(self._roots()))
            payloads, payload_bytes = {}, 0
            from stratbox.core.storage.evidence.payloads import decoded_size, validate_payload
            for payload_ref in closure:
                if payload_ref.kind not in {'value.canonical', 'value.manifest'}:
                    continue
                size = decoded_size(payload_ref, self.objects)
                if size > self.max_value_bytes or payload_bytes + size > self.max_payload_validation_bytes:
                    raise StratboxValueError('evidence.object_limit')
                verified = validate_payload(payload_ref, self.objects, max_bytes=size)
                payloads[payload_ref] = verified['identity']
                payload_bytes += size
            for record_ref in closure:
                if record_ref.kind not in {'accepted.record', 'output.record'}:
                    continue
                compact = self.objects.get(record_ref)
                payload_ref = compact.get('value_payload_ref')
                if payload_ref is not None and payloads.get(payload_ref) != compact.get('value_identity'):
                    # Surviving historical groups keep the same binding
                    # guarantees after the active authority row is retired.
                    raise StratboxValueError('evidence.object_corrupt')
            group_members = {}
            for commit_id,digest,sequence,manifest_raw,fact_raw,retired in self._db.execute('SELECT * FROM acceptance_groups'):
                if retired and not self._db.execute('SELECT 1 FROM facts WHERE sequence=?',(sequence,)).fetchone():
                    continue
                fact, manifest = _fact(fact_raw), decode(manifest_raw)
                if (fact.sequence != sequence or fact.stream_id != self.stream_id
                        or fact.data.get('commit_id') != commit_id or fact.data.get('manifest_ref') != manifest
                        or fact.kind not in {'acceptance.committed','output.reported'}):
                    raise StratboxValueError('evidence.ledger_corrupt')
                refs = tuple(self.objects.members(manifest))
                context_ref = fact.data.get('context_ref')
                context = self.objects.get(context_ref)
                common = dict(self.resolve_fact(fact).data)
                for name in ('commit_id','manifest_ref','context_ref','member_count','accepted_count','output_authority_epoch'):
                    common.pop(name,None)
                from stratbox.core.storage.evidence.fulfillment import validate_fulfillment_group
                validate_fulfillment_group(self, common, run_id=fact.run_id, scope_id=fact.scope_id,
                    kind=fact.kind, sequence=sequence, historical=True)
                expected_context = self._commit_context(kind=fact.kind,run_id=fact.run_id,scope_id=fact.scope_id,
                    command_id=fact.command_id,physical_work_id=fact.physical_work_id,attempt_id=fact.attempt_id,data=common)
                if context != expected_context or digest != fingerprint((refs,context_ref)) or len(refs) != fact.data.get('member_count'):
                    raise StratboxValueError('evidence.ledger_corrupt')
                group_members[sequence] = {ref.digest for ref in refs}
            for accepted_id, identity, producer, authority, sequence, raw, retired in self._db.execute('SELECT * FROM accepted_uses'):
                if retired:
                    if self._db.execute('SELECT 1 FROM authority WHERE accepted_id=?',(accepted_id,)).fetchone():
                        raise StratboxValueError('evidence.ledger_corrupt')
                    continue
                ref = decode(raw)
                record = self._record_body(ref)
                if (record.get('accepted_use_ref') != AcceptedUseRef(self.stream_id,accepted_id,identity)
                        or record.get('value_identity') != identity or record.get('accepted_value_id') != accepted_id
                        or record.get('producer_action_id',record.get('action_id','')) != producer
                        or (record.get('producer_authority') or '') != authority or record.get('output_authority_epoch') != 2
                        or ref.digest not in group_members.get(sequence,set())):
                    raise StratboxValueError('evidence.ledger_corrupt')
                if (record.get('value_payload_ref') is not None
                        and payloads.get(record['value_payload_ref']) != identity):
                    raise StratboxValueError('evidence.object_corrupt')
                semantic_authority = sorted(self._authority_rows(record))
                compact = self.objects.get(ref)
                witness_ref = compact.get('proof_refs', {}).get(AUTHORITY_FIELD)
                witnessed = (() if witness_ref is None else
                    expand_record({'proof_refs':{AUTHORITY_FIELD:witness_ref}}, self.objects,
                        max_bytes=self.objects.max_object_bytes).get(AUTHORITY_FIELD))
                if witnessed != tuple(row[1:] for row in semantic_authority):
                    raise StratboxValueError('evidence.ledger_corrupt')
                actual_authority = set(self._db.execute('SELECT * FROM authority WHERE accepted_id=?',(accepted_id,)))
                if actual_authority != {(*row, ordinal) for ordinal, row in enumerate(semantic_authority)}:
                    raise StratboxValueError('evidence.ledger_corrupt')
                expected_edges = {(accepted_id,dependency.accepted_value_id,'input') for dependency in record.get('dependency_uses',())}
                actual_edges = set(self._db.execute('SELECT * FROM edges WHERE dependent=?',(accepted_id,)))
                if actual_edges != expected_edges:
                    raise StratboxValueError('evidence.ledger_corrupt')
                for dependency in record.get('dependency_uses',()):
                    dependency_row = self._accepted_row(dependency,allow_retired=True)
                    if dependency_row[3] >= sequence:
                        raise StratboxValueError('evidence.ledger_corrupt')
            self._validate_lifecycle_integrity()
            self._validate_product_integrity()
            return {'stream_id':self.stream_id,'tail':self._tail,'verified_objects':len(closure),
                'verified_payloads':len(payloads),'validated_payload_bytes':payload_bytes}

    def export_checkpoint(self, destination, *, max_bytes=None, max_files=None, max_file_bytes=None):
        destination = Path(destination).resolve()
        if destination.exists() or self.directory is not None and destination.is_relative_to(self.directory.resolve()):
            raise StratboxValueError('journal.checkpoint_destination_invalid')
        for value in (max_bytes,max_files,max_file_bytes):
            if value is not None and (type(value) is not int or value < 1):
                raise StratboxValueError('journal.checkpoint_limit_invalid')
        with self._lock:
            if self._work_reservations.entries:
                raise StratboxValueError('evidence.reservations_active')
            self.validate_integrity()
            roots = tuple(self.objects.closure(self._roots()))
            total, files = 0, 0
            def charge(size):
                nonlocal total, files
                total += size
                files += 1
                if (max_bytes is not None and total > max_bytes or max_files is not None and files > max_files
                        or max_file_bytes is not None and size > max_file_bytes):
                    raise StratboxValueError('journal.checkpoint_size_limit')
            try:
                ensure_directory_schema(destination,'journal')
                source_features = (json.loads((self.directory/'schema.json').read_bytes()).get('features', ())
                    if self.directory is not None else ())
                if self._shared_payload_feature or 'disjoint-mapping/1' in source_features:
                    from stratbox.core.storage.schema import require_directory_feature
                    require_directory_feature(destination, 'journal', 'disjoint-mapping/1')
                identity = destination/'stream-id'
                identity.write_text(self.stream_id)
                codec_files=[]
                if self._payload_codec_requirements:
                    codec_path=destination/'payload-codecs.json'
                    atomic_json(codec_path,{'schema':'stratbox.payload-codecs/1','codecs':self._payload_codec_requirements})
                    codec_files.append(codec_path)
                database_bytes = self._db.execute('PRAGMA page_count').fetchone()[0] * self._db.execute('PRAGMA page_size').fetchone()[0]
                overhead = (destination/'schema.json').stat().st_size + identity.stat().st_size + sum(path.stat().st_size for path in codec_files)
                if (max_file_bytes is not None and database_bytes > max_file_bytes
                        or max_bytes is not None and database_bytes + overhead + sum(ref.size for ref in roots) > max_bytes
                        or max_files is not None and len(roots) + 3 + len(codec_files) > max_files):
                    raise StratboxValueError('journal.checkpoint_size_limit')
                database = sqlite3.connect(destination/'ledger.sqlite')
                try:
                    def progress(status,remaining,total_pages):
                        if max_file_bytes is not None and total_pages * self._db.execute('PRAGMA page_size').fetchone()[0] > max_file_bytes:
                            raise StratboxValueError('journal.checkpoint_size_limit')
                    self._db.backup(database,pages=256,progress=progress)
                    database.execute('PRAGMA journal_mode=DELETE')
                finally:
                    database.close()
                for path in (destination/'schema.json',identity,destination/'ledger.sqlite',*codec_files):
                    charge(path.stat().st_size)
                    with path.open('rb') as stream:
                        os.fsync(stream.fileno())
                objects = ImmutableObjects(destination/'objects',self.stream_id,
                    max_object_bytes=self.objects.max_object_bytes,max_bytes=self.objects.max_bytes,
                    max_objects=self.objects.max_objects)
                for ref in roots:
                    charge(ref.size)
                    objects.put_raw(ref,self.objects._read(ref))
                sync_directory(destination)
            except BaseException:
                shutil.rmtree(destination,ignore_errors=True)
                raise
            return self.recovery_metadata()

    def import_suffix(self, live, *, after, max_bytes=None, max_files=None, max_file_bytes=None):
        """Install one monotonic canonical cut and its exact fact suffix.

        Objects publish before the transaction. Failure can leave charged
        orphans, but never partially installed authority or a partial horizon.
        Earlier saved facts retain only their own historical roots.
        """
        _integer(after, 'journal.invalid_cursor')
        for limit in (max_bytes, max_files, max_file_bytes):
            if limit is not None and (type(limit) is not int or limit < 1):
                raise StratboxValueError('journal.checkpoint_limit_invalid')
        if live is self:
            raise StratboxValueError('journal.stream_identity_conflict')
        locks = sorted((self._lock, live._lock), key=id)
        with locks[0], locks[1]:
            self.payload_codecs.validate_requirements(live._payload_codec_requirements)
            if any(item not in live._payload_codec_requirements for item in self._payload_codec_requirements):
                raise StratboxValueError('evidence.payload_codec_conflict')
            if self._work_reservations.entries or live._work_reservations.entries:
                raise StratboxValueError('evidence.reservations_active')
            self._before_mutation()
            for descriptor in live._payload_codec_requirements:
                self._require_payload_codec(descriptor)
            self.validate_integrity()
            if live._db.in_transaction:
                raise StratboxValueError('evidence.query_invalid')
            tables = ('accepted_uses', 'acceptance_groups', 'authority', 'edges', 'roots', 'facts', 'consumers', 'projection_charges', 'basis_uses', 'change_observations', *PRODUCT_TABLES)
            temporary = {table: 'recovery_suffix_' + table for table in tables}
            live._db.execute('BEGIN')
            try:
                live.validate_integrity()
                if (live.stream_id != self.stream_id or self._tail != after
                        or live._tail < after or live._floor > after
                        or live._generation < self._generation or live._cursor_key != self._cursor_key):
                    raise StratboxValueError('journal.stream_identity_conflict')
                # Temporary SQLite relations bound resident memory during exact
                # overlap checks and a large, independently owned suffix copy.
                for table in tables:
                    name = temporary[table]
                    self._db.execute('DROP TABLE IF EXISTS temp.' + name)
                    self._db.execute('CREATE TEMP TABLE ' + name + ' AS SELECT * FROM main.' + table + ' WHERE 0')
                    columns = self._db.execute('PRAGMA main.table_info(' + table + ')').fetchall()
                    statement = 'INSERT INTO ' + name + ' VALUES(' + ','.join('?' for _ in columns) + ')'
                    rows = live._db.execute('SELECT * FROM ' + table)
                    while page := rows.fetchmany(256):
                        self._db.executemany(statement, page)
                for table, columns in (('accepted_uses', 'accepted_id'), ('acceptance_groups', 'commit_id'),
                        ('facts', 'sequence'), ('consumers', 'name'), ('roots', 'owner_type,owner_id,digest'),
                        ('product_editions','accepted_id'),('product_transitions','transition_id'),
                        ('product_slots','slot_key'),('product_delivery_intents','delivery_id'),
                        ('product_delivery_outcomes','delivery_id,identity')):
                    self._db.execute('CREATE UNIQUE INDEX temp.' + temporary[table] + '_identity ON ' +
                        temporary[table] + '(' + columns + ')')
                for table, identity in (('accepted_uses', 'accepted_id'), ('acceptance_groups', 'commit_id')):
                    name = temporary[table]
                    columns = [row[1] for row in self._db.execute('PRAGMA main.table_info(' + table + ')')]
                    immutable_columns = [column for column in columns if column != 'retired']
                    conflict = ' OR '.join('a."' + column + '" IS NOT b."' + column + '"' for column in immutable_columns)
                    if (self._db.execute('SELECT 1 FROM main.' + table + ' a LEFT JOIN ' + name + ' b ON a.' + identity + '=b.' + identity +
                            ' WHERE b.' + identity + ' IS NULL OR (' + conflict + ') OR a.retired>b.retired LIMIT 1').fetchone()
                            or self._db.execute('SELECT 1 FROM ' + name + ' b LEFT JOIN main.' + table + ' a ON a.' + identity + '=b.' + identity +
                                ' WHERE b.retired NOT IN (0,1) OR (a.' + identity + ' IS NULL AND b.sequence<=?) LIMIT 1', (after,)).fetchone()):
                        raise StratboxValueError('evidence.commit_conflict')
                for table,keys in (('product_editions',('accepted_id',)),('product_transitions',('transition_id',)),
                        ('product_delivery_intents',('delivery_id',)),('product_delivery_outcomes',('delivery_id','identity'))):
                    name=temporary[table]
                    columns=[row[1] for row in self._db.execute('PRAGMA main.table_info('+table+')')]
                    match=' AND '.join('a."'+key+'"=b."'+key+'"' for key in keys)
                    conflict=' OR '.join('a."'+column+'" IS NOT b."'+column+'"' for column in columns)
                    if (self._db.execute('SELECT 1 FROM main.'+table+' a LEFT JOIN '+name+' b ON '+match+
                            ' WHERE b."'+keys[0]+'" IS NULL OR ('+conflict+') LIMIT 1').fetchone()
                            or self._db.execute('SELECT 1 FROM '+name+' b LEFT JOIN main.'+table+' a ON '+match+
                                ' WHERE a."'+keys[0]+'" IS NULL AND b.sequence<=? LIMIT 1',(after,)).fetchone()):
                        raise StratboxValueError('evidence.commit_conflict')
                if self._db.execute('''SELECT 1 FROM main.facts a LEFT JOIN recovery_suffix_facts b USING(sequence)
                        WHERE a.sequence>? AND a.sequence<=? AND
                        (b.sequence IS NULL OR a.payload IS NOT b.payload OR a.kind IS NOT b.kind OR a.run_id IS NOT b.run_id)
                        LIMIT 1''', (live._floor, after)).fetchone():
                    raise StratboxValueError('evidence.fact_conflict')
                if self._db.execute('''SELECT 1 FROM main.consumers a JOIN recovery_suffix_consumers b USING(name)
                        WHERE a.name<>'source-state' AND b.sequence<a.sequence LIMIT 1''').fetchone():
                    raise StratboxValueError('journal.consumer_regression')
                if self._db.execute('''SELECT 1 FROM main.roots a JOIN recovery_suffix_roots b
                        ON a.owner_type=b.owner_type AND a.owner_id=b.owner_id AND a.digest=b.digest
                        WHERE a.ref IS NOT b.ref LIMIT 1''').fetchone():
                    raise StratboxValueError('evidence.object_corrupt')
                accepted_count = self._db.execute('SELECT count(*) FROM recovery_suffix_accepted_uses').fetchone()[0]
                group_count = self._db.execute('SELECT count(*) FROM recovery_suffix_acceptance_groups').fetchone()[0]
                authority_count = self._db.execute('SELECT count(*) FROM recovery_suffix_authority').fetchone()[0]
                edge_count = self._db.execute('SELECT count(*) FROM recovery_suffix_edges').fetchone()[0]
                fact_bytes = self._bytes + self._db.execute(
                    'SELECT coalesce(sum(size),0) FROM recovery_suffix_facts WHERE sequence>?', (after,)).fetchone()[0]
                if (accepted_count > self.max_accepted_uses or group_count > self.max_acceptance_groups or edge_count > self.max_edges
                        or authority_count > self.max_authority_rows
                        or live._tail - self._floor > self.capacity or fact_bytes > self.max_bytes):
                    raise StratboxRuntimeError('evidence.capacity_exhausted')
                if any(self._db.execute('SELECT count(*) FROM '+temporary[table]).fetchone()[0]>
                        getattr(self,'max_'+table) for table in PRODUCT_TABLES):
                    raise StratboxRuntimeError('evidence.capacity_exhausted')
                refs = tuple(live.objects.closure(live._roots()))
                additions = tuple(ref for ref in refs if ref.digest not in self.objects._sizes)
                object_bytes = self.objects.bytes_used + sum(ref.size for ref in additions)
                object_count = len(self.objects._sizes) + len(additions)
                page_size = self._db.execute('PRAGMA main.page_size').fetchone()[0]
                initial_database_bytes = self._db.execute('PRAGMA main.page_count').fetchone()[0] * page_size
                if object_bytes > self.objects.max_bytes or object_count > self.objects.max_objects:
                    raise StratboxRuntimeError('evidence.capacity_exhausted')
                if (max_files is not None and object_count + 3 > max_files
                        or max_bytes is not None and initial_database_bytes + object_bytes > max_bytes
                        or max_file_bytes is not None and (initial_database_bytes > max_file_bytes
                            or any(ref.size > max_file_bytes for ref in additions))):
                    raise StratboxValueError('journal.checkpoint_size_limit')
                for ref in refs:
                    self.objects.put_raw(ref, live.objects._read(ref))
                try:
                    with self.ledger.transaction():
                        for table, identity in (('accepted_uses', 'accepted_id'), ('acceptance_groups', 'commit_id')):
                            name = temporary[table]
                            self._db.execute('UPDATE main.' + table + ' SET retired=(SELECT b.retired FROM ' + name +
                                ' b WHERE b.' + identity + '=main.' + table + '.' + identity + ')')
                            self._db.execute('INSERT INTO main.' + table + ' SELECT b.* FROM ' + name +
                                ' b WHERE NOT EXISTS(SELECT 1 FROM main.' + table + ' a WHERE a.' + identity + '=b.' + identity + ')')
                        # A surviving owner is authoritative for active grants
                        # and edges. Unioning these would revive retired grants.
                        for table in ('authority', 'edges', 'basis_uses', 'change_observations'):
                            self._db.execute('DELETE FROM main.' + table)
                            self._db.execute('INSERT INTO main.' + table + ' SELECT * FROM ' + temporary[table])
                        for table,keys in (('product_editions',('accepted_id',)),('product_transitions',('transition_id',)),
                                ('product_delivery_intents',('delivery_id',)),('product_delivery_outcomes',('delivery_id','identity'))):
                            match=' AND '.join('a."'+key+'"=b."'+key+'"' for key in keys)
                            self._db.execute('INSERT INTO main.'+table+' SELECT b.* FROM '+temporary[table]+
                                ' b WHERE NOT EXISTS(SELECT 1 FROM main.'+table+' a WHERE '+match+')')
                        self._db.execute('DELETE FROM main.product_slots')
                        self._db.execute('INSERT INTO main.product_slots SELECT * FROM recovery_suffix_product_slots')
                        self._db.execute("DELETE FROM roots WHERE owner_type<>'fact' OR CAST(owner_id AS INTEGER)>?", (after,))
                        self._db.execute('INSERT OR IGNORE INTO roots SELECT * FROM recovery_suffix_roots')
                        self._db.execute('INSERT INTO facts SELECT * FROM recovery_suffix_facts WHERE sequence>? ORDER BY sequence', (after,))
                        # Saved pending charges remain conservative until the
                        # recovered seed replays and acknowledges this union.
                        self._db.execute('INSERT INTO projection_charges SELECT * FROM recovery_suffix_projection_charges WHERE true '
                            'ON CONFLICT(sequence) DO UPDATE SET records=max(records,excluded.records),bytes=max(bytes,excluded.bytes)')
                        self._db.execute("UPDATE ledger_meta SET value=? WHERE key='tail'", (str(live._tail),))
                        self._db.execute("UPDATE ledger_meta SET value=? WHERE key='archived'", (str(max(self._archived, live._archived)),))
                        self._db.execute("UPDATE ledger_meta SET value=? WHERE key='generation'", (str(live._generation),))
                        for key in ('lifecycle_change_floor','lifecycle_change_count',
                                *(table+'_count' for table in PRODUCT_TABLES if table!='product_slots')):
                            value=live._db.execute('SELECT value FROM ledger_meta WHERE key=?',(key,)).fetchone()
                            if value is None:raise StratboxValueError('evidence.ledger_corrupt')
                            self._db.execute('UPDATE ledger_meta SET value=? WHERE key=?',(value[0],key))
                        for name, cursor in self._db.execute("SELECT name,sequence FROM recovery_suffix_consumers WHERE name<>'source-state'"):
                            self._db.execute('INSERT INTO consumers VALUES(?,?) ON CONFLICT(name) DO UPDATE SET sequence=excluded.sequence', (name, cursor))
                        self.validate_integrity()
                        database_bytes = self._db.execute('PRAGMA main.page_count').fetchone()[0] * page_size
                        if (max_file_bytes is not None and database_bytes > max_file_bytes
                                or max_bytes is not None and database_bytes + object_bytes > max_bytes):
                            raise StratboxValueError('journal.checkpoint_size_limit')
                except BaseException:
                    self._load_state()
                    raise
                self._load_state()
                return self._tail
            finally:
                live._db.execute('ROLLBACK')
                for name in temporary.values():
                    self._db.execute('DROP TABLE IF EXISTS temp.' + name)

    def close(self):
        with self._lock:
            if not self._closed:
                self._work_reservations.entries.clear()
                self._settlement_allocated.clear()
                self._settled_terminal.clear()
                self._prepared.clear()
                self._proof_planner.clear()
                writer, self._writer = self._writer, None
                self._closed = True
                ledger_closed = False
                try:
                    self.ledger.close()
                    ledger_closed = True
                finally:
                    if writer is not None:
                        try:
                            writer.__exit__(None, None, None)
                        except BaseException:
                            if ledger_closed:
                                raise

    def __enter__(self):
        return self

    def __exit__(self,*_):
        self.close()
