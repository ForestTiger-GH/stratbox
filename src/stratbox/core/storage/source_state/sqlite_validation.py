"""Bounded verification of retained projection rows against canonical evidence."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import replace
from types import SimpleNamespace

from stratbox.core.storage.source_state.errors import SourceStateCapacityExceeded
from stratbox.core.storage.source_state.ports import decode, encode, link_fold, observation_fold, observation_id
from stratbox.core.storage.source_state.projection import normalize_observation, project_page
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.journal import JournalFact, JournalPage
from stratbox.shared.data.processing import AcceptedUseSummary, SourceObservation
from stratbox.shared.data.source_context import SourceCoordinate
from stratbox.shared.data.state_evidence import AcceptedUseRef, ObjectRef
from stratbox.shared.errors import StratboxValueError


def _require(condition):
    if not condition:
        raise StratboxValueError('source_state.canonical_conflict')


class SQLiteValidation:
    def validate_against(self, journal, *, evidence, max_records=None, max_bytes=None, max_object_bytes=64 * 1024**2):
        """Check a quiescent, fully replayed cut without materializing its history.

        Each accepted record is read once and normalized independently. Temporary
        memory is limited to one admitted immutable object and its finite batch.
        Retention can remove complete groups; surviving rows must still match
        their exact canonical occurrence. A stale seed must replay its suffix
        before this check, including any accepted-use retirement events.
        """
        from stratbox.core.storage.evidence.proofs import expand_record

        record_limit = self.max_records + self.max_archive_records if max_records is None else max_records
        byte_limit = self.max_bytes + self.max_archive_bytes if max_bytes is None else max_bytes
        if any(type(value) is not int or value < 1 for value in (record_limit, byte_limit, max_object_bytes)):
            raise StratboxValueError('source_state.limits_invalid')
        with self._lock:
            self._db.execute('BEGIN')
            try:
                head = journal.checkpoint()
                checkpoint = self.checkpoint(head.stream_id)
                if (checkpoint is None or checkpoint.applied_through != head.tail or not checkpoint.coverage_complete
                        or self._db.execute('SELECT 1 FROM projection_meta WHERE stream<>? LIMIT 1',
                            (head.stream_id,)).fetchone()):
                    raise StratboxValueError('source_state.canonical_cut_incomplete')
                count, used_bytes = self._db.execute('SELECT sum(count),sum(bytes) FROM usage').fetchone()
                if count > record_limit:
                    raise SourceStateCapacityExceeded('validation_records', current=0, required=count, limit=record_limit)
                if used_bytes > byte_limit:
                    raise SourceStateCapacityExceeded('validation_bytes', current=0, required=used_bytes, limit=byte_limit)
                self.validate_integrity()

                def admit_bytes(size):
                    nonlocal used_bytes
                    if used_bytes + size > byte_limit:
                        raise SourceStateCapacityExceeded('validation_bytes', current=used_bytes,
                            required=size, limit=byte_limit)
                    used_bytes += size

                def admit_object(reference):
                    _require(isinstance(reference, ObjectRef) and reference.realm == head.stream_id)
                    if reference.size > max_object_bytes:
                        raise SourceStateCapacityExceeded('validation_object_bytes', current=0,
                            required=reference.size, limit=max_object_bytes)
                    remaining = byte_limit - used_bytes
                    admit_bytes(reference.size)
                    return min(max_object_bytes, remaining)

                rows = self._db.execute('''SELECT id,sequence,stage,basis_identity,producer,fold_identity,
                    accepted_at,persistent,value_identity,payload FROM result_index WHERE stream=? ORDER BY id''',
                    (head.stream_id,))
                for row in rows:
                    value = decode(row[-1])
                    _require(isinstance(value, AcceptedUseSummary) and isinstance(value.accepted_use_ref, AcceptedUseRef)
                        and value.accepted_use_ref == AcceptedUseRef(head.stream_id, value.accepted_value_id, value.value_identity))
                    object_limit = admit_object(value.manifest_ref)
                    _require(value.manifest_ref.kind == 'accepted.record')
                    compact = evidence.accepted_summary(value.accepted_use_ref, max_bytes=object_limit)
                    _require(isinstance(compact, Mapping) and compact.get('record_ref') == value.manifest_ref)
                    def read_proof(reference, *, max_bytes=None):
                        allowance = admit_object(reference)
                        return evidence.read_object(reference, max_bytes=min(allowance, max_bytes or allowance))
                    record = expand_record(compact, SimpleNamespace(get=read_proof),
                        max_bytes=max(0, max_object_bytes - value.manifest_ref.size))
                    _require(isinstance(record, Mapping) and record.get('record_ref') == value.manifest_ref)
                    fact = evidence.accepted_fact(value.accepted_use_ref)
                    _require(fact.kind == 'acceptance.committed' and fact.sequence <= checkpoint.applied_through)
                    admit_bytes(len(encode(fact).encode()))
                    if fact.data.get('details_ref') is not None:
                        admit_object(fact.data['details_ref'])
                    common = dict(evidence.resolve_fact(fact, max_bytes=max_object_bytes).data)
                    for name in ('manifest_ref', 'member_count', 'accepted_count', 'details_ref', 'context_ref'):
                        common.pop(name, None)
                    record = {**common, **record}
                    resolver = SimpleNamespace(acceptance_records=lambda _fact: (record,))
                    page = JournalPage(head.stream_id, fact.sequence - 1, fact.sequence, (fact,), fact.sequence)
                    expected = project_page(page, resolver, max_records=100000, max_bytes=max_object_bytes)
                    _require(len(expected.results) == 1)
                    summary = expected.results[0]
                    _require(row == (summary.accepted_value_id, summary.sequence, summary.stage, summary.basis_identity,
                        summary.action_id, summary.fold_identity, summary.accepted_at.isoformat(), int(summary.persistent),
                        summary.value_identity, encode(summary)))
                    self._validate_canonical_links(head.stream_id, summary, expected)
                    self._validate_canonical_representations(head.stream_id, expected)

                for row in self._db.execute('''SELECT id,sequence,source_id,issue_id,asset_id,fold_key,observed_at,
                        evidence_ref_key,payload FROM observations WHERE stream=? ORDER BY id''', (head.stream_id,)):
                    value = decode(row[-1])
                    _require(isinstance(value, SourceObservation))
                    admit_object(value.evidence_ref)
                    proof = evidence.observation_proof(value.evidence_ref, max_bytes=max_object_bytes)
                    _require(isinstance(proof, Mapping))
                    details = proof.get('observation')
                    _require(isinstance(details, Mapping) and type(proof.get('sequence')) is int
                        and proof['sequence'] == value.sequence)
                    # The proof owns observation identity and time. A separately
                    # retained physical representation belongs to its exact AV.
                    _require(details.get('observation_id') and details.get('observed_at'))
                    fact = JournalFact(proof['sequence'], 'source.observed', details['observation_id'], '', None,
                        None, None, None, {}, details['observed_at'], head.stream_id)
                    expected = normalize_observation(details, fact, value.evidence_ref)
                    if value.evidence_ref.kind == 'source.observation':
                        expected = replace(expected, retained_reference=None)
                    _require(value == expected)
                    _require(row == (observation_id(expected), expected.sequence, expected.key.source_id,
                        expected.key.issue_id or '', expected.key.asset_id, observation_fold(expected),
                        expected.observed_at.isoformat(), fingerprint(expected.evidence_ref), encode(expected)))

                # Unreferenced coordinates can survive a bounded maintenance
                # page. They expose no provenance, but their indexes must agree.
                for identity, source, issue, asset, payload in self._db.execute('''SELECT id,source_id,issue_id,
                        asset_id,payload FROM source_coordinates WHERE stream=? ORDER BY id''', (head.stream_id,)):
                    value = decode(payload)
                    _require(isinstance(value, SourceCoordinate))
                    _require((identity, source, issue, asset) == (fingerprint(value), value.source_id,
                        value.issue_id or '', value.asset_id))
                self._validate_canonical_pointers(head.stream_id)
                if journal.checkpoint() != head:
                    raise StratboxValueError('source_state.canonical_cut_incomplete')
                self._db.execute('COMMIT')
                return True
            except BaseException:
                self._db.execute('ROLLBACK')
                raise

    def _validate_canonical_links(self, stream, summary, expected):
        for link in expected.links:
            row = self._db.execute('''SELECT accepted_id,coordinate_id,sequence,fold_key,source_use_id,payload
                FROM source_links WHERE stream=? AND id=?''', (stream, link.link_id)).fetchone()
            _require(row == (link.accepted_value_id, link.coordinate_id, link.sequence,
                link_fold(summary.fold_identity, link), link.source_use_id, encode(link)))
        for identity, coordinate in expected.coordinates:
            row = self._db.execute('SELECT source_id,issue_id,asset_id,payload FROM source_coordinates WHERE stream=? AND id=?',
                (stream, identity)).fetchone()
            _require(row == (coordinate.source_id, coordinate.issue_id or '', coordinate.asset_id, encode(coordinate)))

    def _validate_canonical_representations(self, stream, expected):
        producer = expected.results[0].accepted_value_id
        count = 0
        for identity, producer_id, target, reference, sequence, value_identity in expected.representations:
            # Retirement can remove an exact target and its incoming relation
            # while the producer remains independently retained.
            if self._db.execute('SELECT 1 FROM result_index WHERE stream=? AND id=?', (stream, target)).fetchone() is None:
                continue
            row = self._db.execute('''SELECT producer_id,target_id,sequence,value_identity,payload
                FROM representation_index WHERE stream=? AND id=?''', (stream, identity)).fetchone()
            _require(row == (producer_id, target, sequence, value_identity, encode(reference)))
            count += 1
        _require(self._db.execute('SELECT count(*) FROM representation_index WHERE stream=? AND producer_id=?',
            (stream, producer)).fetchone()[0] == count)

    def _validate_canonical_pointers(self, stream):
        for identity, kind, target, accepted, moment, sequence, payload in self._db.execute('''SELECT id,kind,
                target_id,accepted_id,observed_at,sequence,payload FROM current_pointers WHERE stream=? ORDER BY id''', (stream,)):
            _require(payload == encode((kind, target, accepted, moment, sequence)))
            if kind == 'link':
                row = self._db.execute('''SELECT l.fold_key,l.accepted_id,r.accepted_at,l.sequence FROM source_links l
                    JOIN result_index r ON r.stream=l.stream AND r.id=l.accepted_id WHERE l.stream=? AND l.id=?''',
                    (stream, target)).fetchone()
                _require(row == (identity, accepted, moment, sequence))
                newer = self._db.execute('''SELECT 1 FROM source_links l JOIN result_index r ON r.stream=l.stream
                    AND r.id=l.accepted_id WHERE l.stream=? AND l.fold_key=? AND l.id<>?
                    AND (r.accepted_at,l.sequence)>=(?,?) LIMIT 1''',
                    (stream, identity, target, moment, sequence)).fetchone()
            else:
                _require(kind == 'observation' and accepted is None)
                row = self._db.execute('SELECT fold_key,observed_at,sequence FROM observations WHERE stream=? AND id=?',
                    (stream, target)).fetchone()
                _require(row == (identity, moment, sequence))
                newer = self._db.execute('''SELECT 1 FROM observations WHERE stream=? AND fold_key=? AND id<>?
                    AND (observed_at,sequence)>=(?,?) LIMIT 1''', (stream, identity, target, moment, sequence)).fetchone()
            _require(newer is None)
