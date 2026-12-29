"""Narrow command capability for canonical change observation."""

class LifecycleProvider:
    def __init__(self, evidence, *, observe_change=None, resolve_change=None,
                 advance_source_state=None, providers=None, effect_lookup=None, publications=None):
        self.__evidence = evidence
        self.__publications = publications
        self.__observe_change, self.__resolve_change = observe_change, resolve_change
        self.__advance_source_state = advance_source_state
        self.__provider = providers if callable(providers) else dict(providers or {}).get
        self.__effect_lookup = effect_lookup

    def processing_evidence(self, goal, state, policy, *, evaluation_time, max_bytes, basis=None, checkpoint=None):
        from stratbox.core.processing.evidence import resolve_processing_evidence

        return resolve_processing_evidence(self, goal, state, policy,
            evaluation_time=evaluation_time, max_bytes=max_bytes, basis=basis, checkpoint=checkpoint)

    def storage_scope(self):
        return self.__evidence.stream_id

    def publication_state(self, feed):
        return self.__publications.publication_state(feed)

    def record_publication(self, update):
        return self.__publications.record_publication(update)

    def observe_change(self, change):
        return self.__observe_change(change)

    def resolve_change(self, change, *, effect_id, intent, max_bytes=4*1024**2):
        """Return scoped positive evidence only for an identical committed change."""
        from datetime import datetime, timezone
        from collections.abc import Mapping
        from stratbox.core.effects.contracts import EffectEvidence
        from stratbox.shared.data.codecs.identity import fingerprint
        from stratbox.shared.data.lifecycle import ChangeObservation
        from stratbox.shared.errors import StratboxValueError
        scope = self.__evidence.stream_id
        if (not isinstance(change, ChangeObservation) or not isinstance(intent, Mapping)
                or dict(intent) != {'change_identity': fingerprint(change), 'provider_scope': scope}
                or effect_id != 'lifecycle:' + fingerprint((scope, change.change_id, change))):
            raise StratboxValueError('effect.evidence_binding_conflict')
        record = self.__resolve_change(change, max_bytes=max_bytes)
        if record is None:
            return None
        return EffectEvidence(effect_id, 'lifecycle.change', scope, fingerprint(intent),
            'confirmed', 'canonical_change_record', fingerprint(record), datetime.now(timezone.utc), record)

    def knowledge_cut(self):
        return self.__evidence.knowledge_cut()

    def validate_knowledge_cut(self, cut):
        return self.__evidence.validate_knowledge_cut(cut)

    def qualifications(self, reference, **budget):
        return self.__evidence.qualifications(reference, **budget)

    def currentness(self, request):
        return self.__evidence.currentness(request)

    def accepted_record(self, reference, **budget):
        return self.__evidence.accepted_record(reference, **budget)

    def dependencies(self, reference, **budget):
        return self.__evidence.dependencies(reference, **budget)

    def proof(self, reference, *, max_bytes):
        return self.__evidence.proof(reference, max_bytes=max_bytes)


    def available(self, reference, *, max_bytes):
        """Verify exact physical content within a finite read allowance.

        Small canonical bodies charge exact encoded reads. Chunked payloads
        retain bounded decoded and packed traversals and reserve their full
        supplied allowance; external bytes charge their exact scan size.
        """
        from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
        from stratbox.shared.data.datasets.models import SnapshotRef
        from stratbox.shared.data.state_evidence import AcceptedUseRef
        from stratbox.shared.errors import StratboxError, StratboxValueError
        from stratbox.core.runtime.capabilities import available_provider
        from stratbox.core.materials.references import provider_scope
        if type(max_bytes) is not int or not 1 <= max_bytes <= 1024**3:
            raise StratboxValueError('evidence.query_invalid')
        if isinstance(reference, AcceptedUseRef):
            try:
                from stratbox.shared.data.codecs.identity import fingerprint
                record = self.__evidence.accepted_summary(reference, max_bytes=max_bytes)
                remaining = max_bytes - record['record_ref'].size
                payload = record.get('value_payload_ref')
                if payload is None or remaining <= 0:
                    return {'status': 'unknown', 'bytes_used': max_bytes}
                # Small canonical bodies have an exact encoded read charge.
                # Chunked values retain the conservative whole allowance.
                charge = record['record_ref'].size + payload.size
                if payload.kind == 'value.canonical' and payload.size > remaining:
                    return {'status': 'unknown', 'bytes_used': record['record_ref'].size}
                value = self.__evidence.proof(payload, max_bytes=remaining)
                if fingerprint(value) != reference.value_identity:
                    return {'status': 'unknown', 'bytes_used': max_bytes}
            except StratboxError as error:
                return {'status': 'missing' if error.code in {'evidence.object_missing', 'evidence.payload_unavailable'} else 'unknown',
                        'bytes_used': max_bytes}
            except OSError:
                return {'status': 'unknown', 'bytes_used': max_bytes}
            return {'status': 'available', 'bytes_used': charge if payload.kind == 'value.canonical' else max_bytes}
        if isinstance(reference, SnapshotRef):
            if any(not isinstance(value, str) or not value for value in (
                    reference.provider_id, reference.provider_scope, reference.snapshot_id, reference.identity)):
                return {'status': 'unknown', 'bytes_used': 0}
            store = available_provider(self.__provider(reference.provider_id))
            if store is None:
                candidate = available_provider(self.__provider('datasets'))
                if candidate is not None and getattr(candidate, 'provider_id', None) == reference.provider_id:
                    store = candidate
            if (store is None or reference.provider_scope != getattr(store, 'scope_id', None)
                    or not callable(getattr(store, 'available', None))):
                return {'status': 'unknown', 'bytes_used': 0}
            return store.available(reference, max_bytes=max_bytes)
        if not isinstance(reference, ImmutableMaterialRef):
            return {'status': 'unknown', 'bytes_used': 0}
        from stratbox.shared.identity import ByteIdentity
        if (not isinstance(reference.identity, ByteIdentity)
                or not isinstance(reference.provider_id, str) or not reference.provider_id):
            return {'status': 'unknown', 'bytes_used': 0}
        store = available_provider(self.__provider(reference.provider_id))
        if store is None:
            candidate = available_provider(self.__provider('filestore'))
            if candidate is not None and (reference.provider_id == 'filestore'
                    or getattr(candidate, 'provider_id', None) == reference.provider_id):
                store = candidate
        if store is None:
            return {'status': 'unavailable', 'bytes_used': 0}
        if (reference.guarantee != 'immutable_content'
                or not getattr(store, 'immutable_content', False) or not reference.provider_scope
                or reference.provider_scope != provider_scope(store, reference.location)
                or reference.identity.size + 1 > max_bytes):
            return {'status': 'unknown', 'bytes_used': 0}
        try:
            from stratbox.core.storage.streams import open_provider, scan_identity
            with open_provider(store, reference.location) as stream:
                actual = scan_identity(stream, limit=max_bytes - 1)
        except FileNotFoundError:
            return {'status': 'missing', 'bytes_used': 0}
        except PermissionError:
            return {'status': 'denied', 'bytes_used': 0}
        except StratboxError as error:
            if error.code == 'storage.streaming_read_required':
                return {'status': 'unavailable', 'bytes_used': 0}
            return {'status': 'unknown', 'bytes_used': max_bytes}
        except OSError:
            return {'status': 'unknown', 'bytes_used': max_bytes}
        return {'status': 'available' if actual == reference.identity else 'changed',
                'bytes_used': actual.size, 'observed_identity': actual}


    def source_state(self, keys, *, cut, check_cancelled=None,
                     limit=1000, max_bytes=1024**2, scan_limit=10000, view='history'):
        """Read a projection at the canonical sequence, within finite replay bounds."""
        from stratbox.core.runtime.capabilities import available_provider
        from stratbox.shared.data.processing import SourceStateQuery, SourceStateReadBudget, StateProjectionCheckpoint
        from stratbox.shared.errors import StratboxValueError
        store = available_provider(self.__provider('source_state'))
        if store is None:
            raise StratboxValueError('processing.canonical_state_mismatch')
        self.__evidence.validate_knowledge_cut(cut)
        self.__advance_source_state(store, page_limit=1000, max_pages=8, through=cut.sequence,
            check_cancelled=check_cancelled)
        checkpoint = store.checkpoint(cut.stream_id) or StateProjectionCheckpoint(cut.stream_id, 0,
            coverage_complete=False)
        if checkpoint.applied_through > cut.sequence:
            raise StratboxValueError('source_state.cursor_expired')
        query = SourceStateQuery(keys, cut.stream_id, minimum_applied_through=cut.sequence, view=view)
        budget = SourceStateReadBudget(min(limit, 10000), max_bytes, scan_limit)
        return store.query(query, horizon=checkpoint, budget=budget)

    def confirmed_effects(self, identities, *, scan_limit=1000):
        """Confirm only receipts returned by the execution effect owner."""
        from stratbox.core.effects.contracts import EffectReceipt
        from stratbox.shared.errors import StratboxError, StratboxValueError
        if (not isinstance(identities, (tuple, list)) or type(scan_limit) is not int
                or not 1 <= scan_limit <= 1000 or len(identities) > scan_limit
                or any(not isinstance(value, str) or not 0 < len(value) <= 4096 for value in identities)):
            raise StratboxValueError('processing.policy_conflict')
        if self.__effect_lookup is None:
            return ()
        confirmed = []
        for identity in identities:
            try:
                receipt = self.__effect_lookup(identity)
            except (OSError, StratboxError):
                continue
            if isinstance(receipt, EffectReceipt) and receipt.effect_id == identity and receipt.status == 'confirmed':
                confirmed.append(identity)
        return tuple(dict.fromkeys(confirmed))
