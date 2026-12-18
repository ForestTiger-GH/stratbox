"""Canonical evidence queries bound to the physical owner's lock and read cut.

The reader owns no connection, writer or mutable cache. The caller's object
view also supplies the private validation cache during integrity checks.
"""
from __future__ import annotations

import base64
from collections.abc import Mapping
from dataclasses import dataclass, replace
from hashlib import sha256
import hmac
import json

from stratbox.core.storage.evidence.fact_stream import _fact, _record_bytes
from stratbox.core.storage.evidence.objects import decode, encode
from stratbox.core.storage.evidence.proofs import (
    AUTHORITY_FIELD, ProofReadCache, expand_record, proof_item,
)
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.journal import JournalFact, _integer
from stratbox.shared.data.state_evidence import (
    AcceptedUseRef, AuthorityDecision, AuthorityQuery, DependencyEdge, DependencyPage, ObjectRef,
)
from stratbox.shared.errors import StratboxValueError


_AUTHORITY_READ_BYTES = 1024**2


@dataclass(frozen=True, slots=True)
class ReadCut:
    stream_id: str
    generation: int
    tail: int

    @classmethod
    def capture(cls, owner):
        owner._require_confirmed_cut()
        return cls(owner.stream_id, owner._generation, owner._tail)


@dataclass(frozen=True, slots=True)
class PageBudget:
    limit: int
    scan_limit: int
    max_bytes: int

    def validate(self, *, maximum_scan):
        if (type(self.limit) is not int or not 1 <= self.limit <= 10000
                or type(self.scan_limit) is not int or not 1 <= self.scan_limit <= maximum_scan
                or type(self.max_bytes) is not int or self.max_bytes < 1):
            raise StratboxValueError('evidence.query_invalid')


class AcceptanceReads:
    """Stateless read methods on the same ledger as lifecycle and products."""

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
        budget = PageBudget(limit, scan_limit, max_bytes)
        budget.validate(maximum_scan=10000)
        with self._lock:
            return self._acceptance_page(ReadCut.capture(self), fact, budget, cursor)

    def _acceptance_page(self, cut, fact, budget, cursor):
        limit, scan_limit, max_bytes = budget.limit, budget.scan_limit, budget.max_bytes
        self._canonical_fact(fact)
        group = self._db.execute('SELECT commit_id,manifest,fact FROM acceptance_groups WHERE sequence=?',
            (fact.sequence,)).fetchone()
        if group is None or group[2] != _record_bytes(fact):
            raise StratboxValueError('evidence.fact_conflict')
        manifest_ref = decode(group[1])
        query = fingerprint(('acceptance.page', cut.stream_id, fact.sequence, group[0], manifest_ref))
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
                        or state['generation'] != cut.generation or type(state['offset']) is not int):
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
            raw = json.dumps(dict(query=query,generation=cut.generation,offset=next_index),
                sort_keys=True,separators=(',',':')).encode()
            token = base64.urlsafe_b64encode(raw).decode()+'.'+hmac.new(self._cursor_key,raw,sha256).hexdigest()
        return dict(stream_id=cut.stream_id, sequence=fact.sequence, commit_id=group[0], kind=fact.kind,
            manifest_ref=manifest_ref, entries=tuple(entries), offset=offset, total=total,
            next_cursor=token, complete=offset==0 and token is None, has_more=token is not None,
            scanned=scanned, bytes_used=used, generation=cut.generation)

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

    def retirement_records(self, fact):
        with self._lock:
            self._canonical_fact(fact)
            if fact.kind != 'accepted.retired':
                raise StratboxValueError('evidence.fact_conflict')
            for ref in self.objects.members(fact.data['retirement_ref']):
                if not isinstance(ref,AcceptedUseRef) or ref.stream_id != self.stream_id:
                    raise StratboxValueError('evidence.manifest_invalid')
                yield ref

    def dependencies(self, ref, *, reverse=False, limit=100, scan_limit=1000,
                     max_bytes=1024**2, cursor=None):
        budget = PageBudget(limit, scan_limit, max_bytes)
        budget.validate(maximum_scan=100000)
        if type(reverse) is not bool:
            raise StratboxValueError('evidence.query_invalid')
        with self._lock:
            return self._dependencies(ReadCut.capture(self), ref, reverse, budget, cursor)

    def _dependencies(self, cut, ref, reverse, budget, cursor):
        limit, scan_limit, max_bytes = budget.limit, budget.scan_limit, budget.max_bytes
        self._accepted_row(ref)
        query = fingerprint((ref, reverse))
        after, horizon = 0, cut.tail
        if cursor:
            try:
                if not isinstance(cursor, str) or len(cursor) > 4096:
                    raise ValueError()
                payload, signature = cursor.split('.')
                raw = base64.urlsafe_b64decode(payload.encode())
                if not hmac.compare_digest(signature, hmac.new(self._cursor_key, raw, sha256).hexdigest()):
                    raise ValueError()
                state = json.loads(raw)
                if (state['stream'] != cut.stream_id or state['query'] != query
                        or state['generation'] != cut.generation or not 0 <= state['horizon'] <= cut.tail):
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
            edge = DependencyEdge(AcceptedUseRef(cut.stream_id, row[1], row[2]),
                AcceptedUseRef(cut.stream_id, row[3], row[4]), row[5])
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
            raw = json.dumps(dict(stream=cut.stream_id,query=query,generation=cut.generation,
                horizon=horizon,after=last),sort_keys=True,separators=(',',':')).encode()
            token = base64.urlsafe_b64encode(raw).decode() + '.' + hmac.new(self._cursor_key,raw,sha256).hexdigest()
        return DependencyPage(cut.stream_id, tuple(selected), token, horizon, scanned, size)
