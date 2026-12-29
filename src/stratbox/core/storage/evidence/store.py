"""Compose narrowly scoped operations over a single canonical SQLite owner."""
from __future__ import annotations

from contextlib import contextmanager, suppress

from stratbox.core.storage.evidence.sqlite import SQLiteStateEvidence
from stratbox.shared.data.journal import _integer
from stratbox.shared.data.cuts import KnowledgeCut
from stratbox.shared.errors import StratboxRuntimeError, StratboxTypeError, StratboxValueError


class _View:
    def __init__(self, backend: SQLiteStateEvidence):
        self._backend = backend


class Journal(_View):
    """Record ordinary facts and consume verified, compact history."""

    @property
    def stream_id(self):
        return self._backend.stream_id

    def append(self, *, kind, run_id, **context):
        return self._backend.append(kind=kind, run_id=run_id, **context)

    def read(self, after=0, limit=1000, **bounds):
        return self._backend.read(after=after, limit=limit, **bounds)

    def read_page(self, after=0, limit=1000, **bounds):
        return self._backend.read_page(after=after, limit=limit, **bounds)

    def checkpoint(self):
        return self._backend.checkpoint()

    def refresh(self):
        return self._backend.refresh()

    def register_consumer(self, consumer_id, *, after=0):
        return self._backend.register_consumer(consumer_id, after=after)

    def acknowledge(self, consumer_id, page):
        return self._backend.acknowledge(consumer_id, page)

    def unregister_consumer(self, consumer_id):
        return self._backend.unregister_consumer(consumer_id)

    def archive(self, through=None, **bounds):
        return self._backend.archive(through, **bounds)

    def prune(self, through, **bounds):
        return self._backend.prune(through, **bounds)


class EvidenceReader(_View):
    """Read exact canonical occurrences, proofs, authority and lifecycle cuts."""

    @property
    def stream_id(self):
        return self._backend.stream_id

    def accepted_record(self, ref, **bounds):
        return self._backend.accepted_record(ref, **bounds)

    def accepted_summary(self, ref, **bounds):
        return self._backend.accepted_summary(ref, **bounds)

    def accepted_fact(self, ref):
        return self._backend.accepted_fact(ref)

    def value(self, accepted_use, **bounds):
        return self._backend.value(accepted_use, **bounds)

    def value_size(self, accepted_use, **bounds):
        return self._backend.value_size(accepted_use, **bounds)

    def read_object(self, ref, **bounds):
        return self._backend.read_object(ref, **bounds)

    def proof(self, ref, **bounds):
        return self._backend.proof(ref, **bounds)

    def observation_proof(self, ref, **bounds):
        return self._backend.observation_proof(ref, **bounds)

    def authority(self, query):
        return self._backend.authority(query)

    def dependencies(self, ref, **selection):
        return self._backend.dependencies(ref, **selection)

    def resolve_fact(self, fact, **bounds):
        return self._backend.resolve_fact(fact, **bounds)

    def acceptance_records(self, fact):
        return self._backend.acceptance_records(fact)

    def fulfillment(self, run_id, **selection):
        return self._backend.fulfillment(run_id, **selection)

    def acceptance_page(self, fact, **selection):
        return self._backend.acceptance_page(fact, **selection)

    def retirement_records(self, fact):
        return self._backend.retirement_records(fact)

    def verify_qualification_reliance(self, obligations, **bounds) -> KnowledgeCut | None:
        """Return the confirmed cut for a positive batch, or None for an empty batch."""
        return self._backend.verify_qualification_reliance(obligations, **bounds)

    def knowledge_cut(self):
        return self._backend.knowledge_cut()

    def validate_knowledge_cut(self, cut):
        return self._backend.validate_knowledge_cut(cut)

    def basis_uses(self, query):
        return self._backend.basis_uses(query)

    def changes(self, query):
        return self._backend.changes(query)

    def currentness(self, request):
        return self._backend.currentness(request)

    def impact(self, request):
        return self._backend.impact(request)

    def qualifications(self, ref, **selection):
        return self._backend.qualifications(ref, **selection)

    def supersession_candidate(self, previous, candidate, **selection):
        return self._backend.supersession_candidate(previous, candidate, **selection)


class Acceptance(_View):
    """Stage and pin value roots, and commit or resolve exact acceptance groups."""

    def commit_acceptance(self, *, commit_id, records, run_id, **context):
        return self._backend.commit_acceptance(commit_id=commit_id, records=records, run_id=run_id, **context)

    def resolve_commit(self, commit_id, **expected):
        return self._backend.resolve_commit(commit_id, **expected)

    def prepare_value(self, value, *, lease_id, shared_ref=None):
        return self._backend.prepare_value(value, lease_id=lease_id, shared_ref=shared_ref)

    def retain_prepared(self, ref, *, lease_id):
        return self._backend.retain_prepared(ref, lease_id=lease_id)

    def release_prepared(self, lease_id):
        return self._backend.release_prepared(lease_id)

    def pin(self, refs):
        return self._backend.pin(refs)


class Capacity(_View):
    """Reserve execution capacity and settle applied projection charges."""

    def reserve_work(self, lease_id, *, output_slots, **requirements):
        return self._backend.reserve_work(lease_id, output_slots=output_slots, **requirements)

    def release_work(self, lease_id):
        return self._backend.release_work(lease_id)

    def reconcile_projection_capacity(self, capacity):
        return self._backend.reconcile_projection_capacity(capacity)


class LifecycleOperations(_View):
    """Record a lifecycle change and resolve its confirmed occurrence."""

    def publication_summary(self, feed):
        return self._backend.publication_summary(feed)

    def publication_state(self, feed):
        return self._backend.publication_state(feed)

    def record_publication(self, update):
        return self._backend.record_publication(update)

    def observe_change(self, change, **context):
        return self._backend.observe_change(change, **context)

    def resolve_change(self, change, **bounds):
        return self._backend.resolve_change(change, **bounds)


class ProductOperations(_View):
    """Read and commit qualified editions, slots and delivery outcomes."""

    def product_edition(self, reference, **bounds):
        return self._backend.product_edition(reference, **bounds)

    def product_edition_record(self, reference, **bounds):
        return self._backend.product_edition_record(reference, **bounds)

    def product_editions(self, query):
        return self._backend.product_editions(query)

    def product_token(self, slot, **selection):
        return self._backend.product_token(slot, **selection)

    def resolve_product_transition(self, intent, **bounds):
        return self._backend.resolve_product_transition(intent, **bounds)

    def product_transition_detail(self, transition_id, **bounds):
        return self._backend.product_transition_detail(transition_id, **bounds)

    def commit_product_transition(self, intent, **context):
        return self._backend.commit_product_transition(intent, **context)

    def product_history(self, query):
        return self._backend.product_history(query)

    def product_delivery(self, delivery_id, **selection):
        return self._backend.product_delivery(delivery_id, **selection)

    def resolve_product_delivery(self, intent, receipt=None, **bounds):
        return self._backend.resolve_product_delivery(intent, receipt, **bounds)

    def register_product_delivery(self, intent, **context):
        return self._backend.register_product_delivery(intent, **context)

    def record_product_delivery(self, intent, receipt, **context):
        return self._backend.record_product_delivery(intent, receipt, **context)

    def product_deliveries(self, query):
        return self._backend.product_deliveries(query)


class StateEvidenceStore:
    """Own the SQLite backend lifetime and the views used by one composition."""

    def __init__(self, backend: SQLiteStateEvidence, *, _immutable_checkpoint=False):
        self._backend = backend
        self._immutable_checkpoint = _immutable_checkpoint
        self._default_source_state = None
        self.journal = Journal(backend)
        self.evidence = EvidenceReader(backend)
        self.acceptance = Acceptance(backend)
        self.capacity = Capacity(backend)
        self.lifecycle = LifecycleOperations(backend)
        self.products = ProductOperations(backend)

    @classmethod
    def open(cls, directory, **limits):
        return cls(SQLiteStateEvidence(directory, **limits))

    @classmethod
    def memory(cls, capacity=10000, **limits):
        _integer(capacity, 'journal.invalid_capacity', minimum=1)
        return cls(SQLiteStateEvidence(None, capacity=capacity, minimum_free_bytes=0, **limits))

    @classmethod
    @contextmanager
    def checkpoint_view(cls, directory, *, immutable=True, **limits):
        with SQLiteStateEvidence.checkpoint_view(directory, immutable=immutable, **limits) as backend:
            yield cls(backend, _immutable_checkpoint=immutable)

    @property
    def directory(self):
        return self._backend.directory

    @property
    def max_object_bytes(self):
        return self._backend.objects.max_object_bytes

    @property
    def payload_codecs(self):
        return self._backend.payload_codecs

    def bind_payload_codecs(self, codecs):
        return self._backend.bind_payload_codecs(codecs)

    @property
    def bound_source_state(self):
        return self._backend.bound_source_state

    def bind_source_state(self, state, *, catch_up=None):
        return self._backend.bind_source_state(state, catch_up=catch_up)

    def ensure_default_source_state(self, factory, bind):
        """Bind and own the automatic projection for the lifetime of this store."""
        with self._backend._lock:
            if self._backend._closed:
                raise StratboxRuntimeError('journal.closed')
            bound = self.bound_source_state
            if bound is not None:
                return bound
            if self._backend._readonly:
                raise StratboxValueError('evidence.readonly')
            owned = self._default_source_state
            candidate = factory() if owned is None else owned
            try:
                bind(self, candidate)
                if self.bound_source_state is not candidate:
                    raise StratboxTypeError('evidence.provider_unsupported')
            except BaseException:
                if owned is None:
                    with suppress(Exception):
                        candidate.close()
                raise
            self._default_source_state = candidate
            return candidate

    def record_source_observation(self, *, run_id, **context):
        return self._backend.record_source_observation(run_id=run_id, **context)

    def acquire_writer(self):
        return self._backend.acquire_writer()

    def usage(self):
        return self._backend.usage()

    def validate_integrity(self):
        return self._backend.validate_integrity()

    def recovery_metadata(self):
        return self._backend.recovery_metadata()

    def export_checkpoint(self, destination, **limits):
        return self._backend.export_checkpoint(destination, **limits)

    def import_suffix(self, live, *, after, **limits):
        return self._backend.import_suffix(live._backend, after=after, **limits)

    def product_recovery_snapshot(self):
        from stratbox.core.storage.evidence.products import ProductRecoverySnapshot

        if not self._immutable_checkpoint:
            raise StratboxValueError('recovery.journal_checkpoint_conflict')
        return ProductRecoverySnapshot(self._backend)

    def retire_accepted(self, refs):
        return self._backend.retire_accepted(refs)

    def retire_group(self, commit_id):
        return self._backend.retire_group(commit_id)

    def retire_observation_proofs(self, refs):
        return self._backend.retire_observation_proofs(refs)

    def collect_objects(self, **bounds):
        return self._backend.collect_objects(**bounds)

    def retained_references(self):
        return self._backend.retained_references()

    def close(self):
        with self._backend._lock:
            projection, self._default_source_state = self._default_source_state, None
            backend_closed = False
            try:
                self._backend.close()
                backend_closed = True
            finally:
                if projection is not None:
                    try:
                        projection.close()
                    except BaseException:
                        if backend_closed:
                            raise

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()
