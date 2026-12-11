"""Canonical lifecycle indexes and finite assessments in the existing ledger.

Indexes never establish a claim independently: every returned row is checked
against its exact accepted record or immutable canonical change proof.
"""
from __future__ import annotations

from collections import deque
from dataclasses import replace
from hashlib import sha256
import base64
import hmac
import json

from stratbox.core.storage.evidence.objects import encode, decode
from stratbox.core.storage.evidence.proofs import proof_item, expand_record, AUTHORITY_FIELD, ProofReadCache, IndexedProofReader
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.lifecycle import (
    KnowledgeCut, BasisQuery, BasisUseRecord, BasisPage, ChangeObservation,
    ChangeQuery, ChangeRecord, ChangePage, CurrentnessRequest,
    CurrentnessAssessment, ImpactRequest, ImpactMember, ImpactAssessment, QualificationPage,
)
from stratbox.shared.data.state_evidence import AcceptedUseRef
from stratbox.shared.errors import StratboxValueError, StratboxRuntimeError

SCHEMA = '''
CREATE TABLE IF NOT EXISTS basis_uses(
 accepted_id TEXT NOT NULL REFERENCES accepted_uses(accepted_id),ordinal INTEGER NOT NULL,
 kind TEXT NOT NULL,subject_kind TEXT NOT NULL,subject_key TEXT NOT NULL,
 exact_identity TEXT NOT NULL,scope_key TEXT NOT NULL,role TEXT NOT NULL,
 sequence INTEGER NOT NULL,PRIMARY KEY(accepted_id,ordinal));
CREATE INDEX IF NOT EXISTS basis_reverse ON basis_uses(subject_kind,subject_key,sequence,accepted_id,ordinal);
CREATE INDEX IF NOT EXISTS basis_exact ON basis_uses(subject_kind,subject_key,exact_identity,sequence,accepted_id,ordinal);
CREATE INDEX IF NOT EXISTS basis_forward ON basis_uses(accepted_id,ordinal);
CREATE TABLE IF NOT EXISTS change_observations(
 change_id TEXT PRIMARY KEY,identity TEXT NOT NULL,subject_kind TEXT NOT NULL,
 subject_key TEXT NOT NULL,scope_key TEXT NOT NULL,sequence INTEGER NOT NULL UNIQUE,
 proof_ref BLOB NOT NULL,evidence_id TEXT NOT NULL REFERENCES accepted_uses(accepted_id));
CREATE INDEX IF NOT EXISTS changes_subject ON change_observations(subject_kind,subject_key,sequence);
CREATE INDEX IF NOT EXISTS changes_result_incoming ON change_observations(subject_kind,evidence_id,sequence);
'''


class _ReadBudget:
    def __init__(self, objects, maximum, *, reader=None):
        self.objects, self.remaining, self.used = objects, maximum, 0
        self.reader = objects if reader is None else reader
        self.source_change_clocks = {}
        self.result_records = {}
        self.result_changes = {}
        self.result_scan_used = 0
        self.result_scan_limit = 100000
        self.on_scan = None
        self.on_remaining = None

    @property
    def remaining_scans(self):
        available=self.result_scan_limit-self.result_scan_used
        return available if self.on_remaining is None else min(available,self.on_remaining())

    def scan(self, count=1):
        if self.result_scan_used+count>self.result_scan_limit:
            raise StratboxValueError('evidence.scan_limit')
        if self.on_scan is not None:self.on_scan(count)
        self.result_scan_used+=count

    def spend(self, amount):
        if amount>self.remaining:raise StratboxValueError('evidence.object_limit')
        self.remaining-=amount;self.used+=amount

    @property
    def max_objects(self):return self.objects.max_objects

    @property
    def max_bytes(self):return self.remaining

    def members(self, ref, *, max_read_bytes=None):
        from stratbox.core.storage.evidence.objects import ImmutableObjects
        if self.remaining<1:raise StratboxValueError('evidence.object_limit')
        yield from ImmutableObjects.members(self,ref,max_read_bytes=min(self.remaining,
            self.remaining if max_read_bytes is None else max_read_bytes))

    def get(self, ref, *, max_bytes=None):
        if ref.size>self.remaining:
            raise StratboxValueError('evidence.object_limit')
        self.remaining-=ref.size
        self.used+=ref.size
        return self.reader.get(ref,max_bytes=min(ref.size,max_bytes) if max_bytes is not None else ref.size)


def basis_rows(item, sequence):
    return tuple((item['accepted_value_id'], ordinal, use.kind, use.subject_key.kind,
        use.subject_key.key, use.exact_identity, fingerprint(use.relevant_scope), use.role, sequence)
        for ordinal, use in enumerate(item.get('basis_uses', ())))


def prepare_basis(item):
    from stratbox.shared.data.processing.basis import BasisManifest, BasisUse, MAX_BASIS_USES
    manifest = item.pop('basis_manifest', None)
    if manifest is not None:
        if not isinstance(manifest, BasisManifest) or 'basis_uses' in item:
            raise StratboxValueError('evidence.manifest_invalid')
        item['basis_uses'] = manifest.uses
        item['basis_manifest_identity'] = manifest.identity
        item['basis_build_identity'] = manifest.build_identity
    uses = item.get('basis_uses', ())
    if not isinstance(uses, tuple) or len(uses) > MAX_BASIS_USES or any(not isinstance(use, BasisUse) for use in uses):
        raise StratboxValueError('evidence.manifest_invalid')
    if len({fingerprint(use) for use in uses}) != len(uses):
        raise StratboxValueError('evidence.manifest_invalid')
    if item.get('basis_complete') is not None and type(item['basis_complete']) is not bool:
        raise StratboxValueError('evidence.manifest_invalid')
    return item


class LifecycleJournal:
    def _lifecycle_change_horizon(self):
        """The retained canonical change stream is independent of fact pruning.

        This owner never prunes change indexes or their proof roots. A separate
        monotonic committed count detects a missing index row, while reserved
        event admission prevents an unindexed change fact. Recovery verifies the
        complete retained proof closure before this horizon can be trusted.
        """
        values=dict(self._db.execute("SELECT key,value FROM ledger_meta WHERE key IN "
            "('lifecycle_change_floor','lifecycle_change_count')"))
        try:
            floor,count=int(values['lifecycle_change_floor']),int(values['lifecycle_change_count'])
        except (ValueError,TypeError,KeyError) as error:
            raise StratboxValueError('evidence.ledger_corrupt') from error
        if floor!=0 or count<0 or count!=self.ledger.usage('change_observations')[0]:
            raise StratboxValueError('evidence.ledger_corrupt')
        return floor,self._tail

    def verify_qualification_reliance(self, obligations, *, max_scan=10000, max_bytes=4*1024**2) -> KnowledgeCut | None:
        """Return the exact cut used to verify a nonempty reliance batch."""
        from stratbox.core.storage.evidence.reliance import verify_qualification_reliance
        return verify_qualification_reliance(self, obligations, max_scan=max_scan, max_bytes=max_bytes)

    def knowledge_cut(self):
        with self._lock:
            self._require_confirmed_cut()
            return KnowledgeCut(self.stream_id, self._tail, self._generation, self._floor)

    def validate_knowledge_cut(self, cut):
        with self._lock:
            self._require_confirmed_cut()
            return self._lifecycle_cut(cut)

    def _lifecycle_cut(self, cut):
        cut = cut or self.knowledge_cut()
        if (not isinstance(cut, KnowledgeCut) or cut.stream_id != self.stream_id
                or cut.generation != self._generation or cut.retained_floor != self._floor
                or not self._floor <= cut.sequence <= self._tail):
            raise StratboxValueError('evidence.cursor_invalid')
        return cut

    def _lifecycle_query_cut(self, cut, cursor):
        if cursor is not None and cut is None:
            try:
                payload, signature=cursor.split('.')
                raw=base64.b64decode(payload.encode(),altchars=b'-_',validate=True)
                if not hmac.compare_digest(signature,hmac.new(self._cursor_key,raw,sha256).hexdigest()):
                    raise ValueError()
                values=json.loads(raw)['cut']
                if not isinstance(values,list) or len(values)!=4:raise ValueError()
                cut=KnowledgeCut(*values)
            except (ValueError,TypeError,KeyError) as error:
                raise StratboxValueError('evidence.cursor_invalid') from error
        return self._lifecycle_cut(cut)

    def _lifecycle_token(self, query, cut, position):
        raw = json.dumps(dict(query=query,cut=[cut.stream_id,cut.sequence,cut.generation,cut.retained_floor],
            position=position), sort_keys=True,separators=(',',':')).encode()
        if len(raw) > 45000:
            raise StratboxValueError('evidence.page_limit')
        return base64.urlsafe_b64encode(raw).decode() + '.' + hmac.new(self._cursor_key,raw,sha256).hexdigest()

    def _lifecycle_position(self, cursor, query, cut, default):
        if cursor is None:
            return default
        try:
            if not isinstance(cursor,str) or len(cursor)>65536:
                raise ValueError()
            payload,signature=cursor.split('.')
            raw=base64.b64decode(payload.encode(),altchars=b'-_',validate=True)
            if not hmac.compare_digest(signature,hmac.new(self._cursor_key,raw,sha256).hexdigest()):
                raise ValueError()
            value=json.loads(raw)
            if value['query'] != query or value['cut'] != [cut.stream_id,cut.sequence,cut.generation,cut.retained_floor]:
                raise ValueError()
            return value['position']
        except (ValueError,KeyError,TypeError) as error:
            raise StratboxValueError('evidence.cursor_invalid') from error

    def _basis_witness(self, row, budget):
        # The complete immutable record is unnecessary for a point lookup:
        # verify one position in its bounded fanout proof path.
        accepted_id,ordinal,kind,subject_kind,subject_key,identity,scope,role,sequence=row
        record=self._db.execute('SELECT value_identity,sequence,record_ref,retired FROM accepted_uses WHERE accepted_id=?',
            (accepted_id,)).fetchone()
        if record is None or record[1] != sequence:
            raise StratboxValueError('evidence.ledger_corrupt')
        ref=decode(record[2])
        if ref.size>budget:
            raise StratboxValueError('evidence.page_limit')
        class Meter:
            def __init__(inner): inner.used = 0
            def get(inner, part, *, max_bytes=None):
                if inner.used + part.size > budget:
                    raise StratboxValueError('evidence.page_limit')
                inner.used += part.size
                return self.objects.get(part, max_bytes=max_bytes)
        meter = Meter()
        compact=meter.get(ref,max_bytes=budget)
        proof=compact.get('proof_refs',{}).get('basis_uses')
        if proof is None:
            raise StratboxValueError('evidence.ledger_corrupt')
        use=proof_item(proof,ordinal,meter,max_bytes=budget-ref.size)
        expected=(accepted_id,ordinal,use.kind,use.subject_key.kind,use.subject_key.key,
            use.exact_identity,fingerprint(use.relevant_scope),use.role,sequence)
        if row != expected:
            raise StratboxValueError('evidence.ledger_corrupt')
        return BasisUseRecord(AcceptedUseRef(self.stream_id,accepted_id,record[0]),use,sequence,ordinal), meter.used

    def basis_uses(self, query):
        if not isinstance(query,BasisQuery):
            raise StratboxValueError('evidence.query_invalid')
        with self._lock:
            cut=self._lifecycle_query_cut(query.cut,query.cursor)
            if query.accepted_use is not None:
                self._accepted_row(query.accepted_use)
            identity=fingerprint(replace(query,cursor=None,cut=cut))
            after=self._lifecycle_position(query.cursor,identity,cut,[-1,'',-1])
            if not isinstance(after,list) or len(after)!=3 or type(after[0]) is not int or not isinstance(after[1],str) or type(after[2]) is not int:
                raise StratboxValueError('evidence.cursor_invalid')
            clauses=['b.sequence<=?','(b.sequence,b.accepted_id,b.ordinal)>(?,?,?)']
            args=[cut.sequence,*after]
            if query.subject_key is not None:
                clauses.extend(['b.subject_kind=?','b.subject_key=?'])
                args.extend((query.subject_key.kind,query.subject_key.key))
            if query.accepted_use is not None:
                clauses.append('b.accepted_id=?');args.append(query.accepted_use.accepted_value_id)
            if query.exact_identity is not None:
                clauses.append('b.exact_identity=?');args.append(query.exact_identity)
            rows=self._db.execute('SELECT b.* FROM basis_uses b JOIN accepted_uses a USING(accepted_id) WHERE '+
                ' AND '.join(clauses)+' ORDER BY b.sequence,b.accepted_id,b.ordinal LIMIT ?',(*args,query.scan_limit+1))
            records,size,scanned,last,more=[],0,0,after,False
            for row in rows:
                if scanned==query.scan_limit or len(records)==query.limit:
                    more=True;break
                retired=self._db.execute('SELECT retired FROM accepted_uses WHERE accepted_id=?',(row[0],)).fetchone()
                if retired is None:raise StratboxValueError('evidence.ledger_corrupt')
                if retired[0]:
                    scanned+=1;last=[row[8],row[0],row[1]]
                    continue
                try:
                    record,read_bytes=self._basis_witness(row,query.max_bytes-size)
                except StratboxValueError as error:
                    if error.code not in {'evidence.page_limit','evidence.object_limit'} or not records:
                        raise
                    more=True;break
                count=max(len(encode(record)),read_bytes)
                if size+count>query.max_bytes:
                    if not records: raise StratboxValueError('evidence.page_limit')
                    more=True;break
                scanned+=1;last=[row[8],row[0],row[1]]
                size+=count
                if query.scope is not None and not record.use.relevant_scope.overlaps(query.scope):
                    continue
                records.append(record)
            return BasisPage(tuple(records),cut,self._lifecycle_token(identity,cut,last) if more else None,scanned,size)

    def _lifecycle_authority(self, compact, ref, kind, subject, meter, *, proof_reader=None):
        witness=self._db.execute('SELECT coordinate,witness FROM authority WHERE accepted_id=? '
            'AND kind=? AND subject=? AND value_binding=?',
            (ref.accepted_value_id,kind,subject,ref.value_identity)).fetchone()
        if witness is None:return False
        actual=(proof_reader.item(witness[1]) if proof_reader is not None else
            proof_item(compact.get('proof_refs',{}).get(AUTHORITY_FIELD),witness[1],meter,
                max_bytes=meter.remaining))
        if actual!=(kind,subject,witness[0],ref.value_identity):
            raise StratboxValueError('evidence.ledger_corrupt')
        return True

    def qualifications(self, ref, *, limit=100, scan_limit=1000, max_bytes=1024**2, cursor=None, cut=None):
        if (any(type(value) is not int or value < 1 for value in (limit,scan_limit,max_bytes))
                or limit>10000 or scan_limit>100000 or max_bytes>1024**3):
            raise StratboxValueError('evidence.query_invalid')
        with self._lock:
            cut=self._lifecycle_query_cut(cut,cursor)
            row=self._accepted_row(ref)
            if row[3]>cut.sequence:
                raise StratboxValueError('evidence.accepted_use_missing')
            query=fingerprint(('qualifications',ref,limit,scan_limit,max_bytes))
            after=self._lifecycle_position(cursor,query,cut,0)
            if type(after) is not int or after<0:raise StratboxValueError('evidence.cursor_invalid')
            meter=_ReadBudget(self.objects,max_bytes,reader=ProofReadCache(self.objects))
            compact=meter.get(decode(row[4]))
            proof=compact.get('proof_refs',{}).get('qualification_claims')
            count=self._db.execute("SELECT count(*) FROM authority WHERE accepted_id=? AND kind='qualification_claim'",
                (ref.accepted_value_id,)).fetchone()[0]
            if count and proof is None or after>count:raise StratboxValueError('evidence.ledger_corrupt')
            claims,scanned=[],0
            item_limit=min(limit,scan_limit)
            claim_reader=(IndexedProofReader(proof,meter,max_bytes=meter.remaining,owner=self.objects,
                max_items=item_limit) if count else None)
            authority_reader=(IndexedProofReader(compact.get('proof_refs',{}).get(AUTHORITY_FIELD),meter,
                max_bytes=meter.remaining,owner=self.objects,max_items=item_limit) if count else None)
            position=after
            while position<count and len(claims)<limit and scanned<scan_limit:
                try:
                    claim=claim_reader.item(position)
                    if (claim.subject.accepted_use!=ref or not self._lifecycle_authority(
                            compact,ref,'qualification_claim',fingerprint(claim),meter,proof_reader=authority_reader)):
                        raise StratboxValueError('evidence.ledger_corrupt')
                except StratboxValueError as error:
                    if error.code not in {'evidence.object_limit','evidence.page_limit'} or not claims:raise
                    break
                claims.append(claim);scanned+=1;position+=1
            return QualificationPage(ref,tuple(claims),cut,
                self._lifecycle_token(query,cut,position) if position<count else None,scanned,meter.used)

    def _change_record(self, row, maximum, *, objects=None):
        if isinstance(objects,_ReadBudget) and row in objects.result_changes:
            return objects.result_changes[row]
        change_id,identity,kind,key,scope,sequence,raw,evidence_id=row
        ref=decode(raw)
        change=(objects or self.objects).get(ref,max_bytes=maximum)
        if (not isinstance(change,ChangeObservation) or change.change_id!=change_id or fingerprint(change)!=identity
                or change.subject_key.kind!=kind or change.subject_key.key!=key or fingerprint(change.scope)!=scope
                or change.evidence.accepted_value_id!=evidence_id):
            raise StratboxValueError('evidence.ledger_corrupt')
        evidence=self._accepted_row(change.evidence,allow_retired=True)
        if evidence[3]>=sequence:
            raise StratboxValueError('evidence.ledger_corrupt')
        reader=objects or self.objects
        if change.kind=='result_superseded':
            from stratbox.core.storage.evidence.result_relations import verify_result_change
            meter=reader if isinstance(reader,_ReadBudget) else _ReadBudget(reader,maximum)
            try:
                witness=verify_result_change(self,change,meter,historical=True,sequence=sequence)
            except StratboxValueError as error:
                if error.code in {'evidence.object_limit','evidence.page_limit','evidence.scan_limit'}:raise
                raise StratboxValueError('evidence.ledger_corrupt') from error
            for protected in (ref,*witness.roots):
                root=self._db.execute("SELECT ref FROM roots WHERE owner_type='change' AND owner_id=? AND digest=?",
                    (change_id,protected.digest)).fetchone()
                if root is None or decode(root[0])!=protected:raise StratboxValueError('evidence.ledger_corrupt')
            result=ChangeRecord(change,sequence,ref)
            meter.result_changes[row]=result
            return result
        compact=reader.get(decode(evidence[4]),max_bytes=maximum)
        receipt_ref=compact.get('proof_refs',{}).get('change_receipts')
        selected={name:part for name,part in compact.get('proof_refs',{}).items()
            if name in {'change_receipts','basis_uses','qualification_claims'}}
        evidence_record=expand_record({'proof_refs':selected},reader,max_bytes=maximum)
        receipts=evidence_record.get('change_receipts',())
        if (not self._competent_change_candidate(change,evidence_record)
                or (change.subject_key,change.scope,change.rule_identity) not in receipts
                or not self._change_producer_authorized(change,evidence[2],evidence_record,compact=compact,objects=objects,
                    historical=bool(evidence[5]))):
            raise StratboxValueError('evidence.ledger_corrupt')
        from stratbox.core.storage.evidence.source_changes import verify_asset_change
        meter=reader if isinstance(reader,_ReadBudget) else _ReadBudget(reader,maximum)
        try:
            source_witness=verify_asset_change(self,change,meter,historical=True)
        except StratboxValueError as error:
            if error.code in {'evidence.object_limit','evidence.page_limit'}:raise
            raise StratboxValueError('evidence.ledger_corrupt') from error
        if source_witness.candidate_clock is not None:
            meter.source_change_clocks[change.change_id]=source_witness.candidate_clock
        for source_root in source_witness.roots:
            protected=self._db.execute("SELECT ref FROM roots WHERE owner_type='change' AND owner_id=? AND digest=?",
                (change_id,source_root.digest)).fetchone()
            if protected is None or decode(protected[0])!=source_root:
                raise StratboxValueError('evidence.ledger_corrupt')
        roots=self._db.execute("SELECT ref FROM roots WHERE owner_type='change' AND owner_id=? AND digest=?",
            (change_id,ref.digest)).fetchone()
        if roots is None or decode(roots[0])!=ref:
            raise StratboxValueError('evidence.ledger_corrupt')
        return ChangeRecord(change,sequence,ref)

    @staticmethod
    def _competent_change_candidate(change, record):
        # Key-level changes cannot grant an exact product-successor relation.
        # Such a relation needs its own qualified per-result contract.
        if change.replacement is not None:return False
        if change.candidate_identity is not None and not any(use.subject_key==change.subject_key
                and use.exact_identity==change.candidate_identity and use.relevant_scope.contains(change.scope)
                for use in record.get('basis_uses',())):
            return False
        outcome={'qualification_invalidated':'fail','qualification_disputed':'conflicted'}.get(change.kind)
        if outcome is not None and not any(claim.outcome==outcome and claim.scope.contains(change.scope)
                for claim in record.get('qualification_claims',())):
            return False
        return True

    def _change_producer_authorized(self, change, authority, record, *, compact=None, objects=None, historical=False):
        if authority in {'lifecycle','source_observation','validation','acquisition','delivered_acquisition'}:
            return True
        # A presentation or neutral producer can establish the identity of its
        # actually consumed method/profile through its own scoped canonical
        # qualification. A record label or caller-supplied receipt is insufficient.
        claims=tuple(claim for claim in record.get('qualification_claims',())
            if claim.subject.accepted_use==change.evidence and claim.rule.identity==change.rule_identity
            and claim.scope.contains(change.scope) and claim.outcome in {'pass','conditional'})
        if not claims:return False
        meter=objects if isinstance(objects,_ReadBudget) else _ReadBudget(self.objects,self.max_value_bytes)
        if compact is None:
            row=self._accepted_row(change.evidence,allow_retired=True)
            compact=meter.get(decode(row[4]))
        if historical:
            witness_ref=compact.get('proof_refs',{}).get(AUTHORITY_FIELD)
            witnesses=expand_record({'proof_refs':{AUTHORITY_FIELD:witness_ref}},meter,
                max_bytes=meter.remaining).get(AUTHORITY_FIELD,())
            return any(('qualification_claim',fingerprint(claim),fingerprint(claim.scope),
                change.evidence.value_identity) in witnesses for claim in claims)
        return any(self._lifecycle_authority(compact,change.evidence,'qualification_claim',fingerprint(claim),meter)
            for claim in claims)

    def resolve_change(self, change, *, max_bytes=4*1024**2):
        """Resolve one exact canonical change, without repeating its mutation."""
        if (not isinstance(change, ChangeObservation) or type(max_bytes) is not int
                or not 1 <= max_bytes <= 1024**3):
            raise StratboxValueError('evidence.query_invalid')
        with self._lock:
            row = self._db.execute('SELECT * FROM change_observations WHERE change_id=?',
                (change.change_id,)).fetchone()
            if row is None:
                return None
            meter = _ReadBudget(self.objects, max_bytes)
            record = self._change_record(row, meter.remaining, objects=meter)
            if record.change != change:
                raise StratboxValueError('evidence.commit_conflict')
            return record

    def supersession_candidate(self, previous, candidate, *, observed_at=None,max_scan=10000,max_bytes=4*1024**2):
        """Build a read-only candidate between exact qualified computations."""
        from stratbox.core.storage.evidence.result_relations import supersession_candidate
        return supersession_candidate(self,previous,candidate,observed_at=observed_at,
            max_scan=max_scan,max_bytes=max_bytes)

    def observe_change(self, change, *, run_id='lifecycle', scope_id='', reservation_id=None):
        """Record an established change backed by an exact competent occurrence.

        The evidence must be an admitted observation or lifecycle producer, and
        its own immutable record must bind the change's subject, rule and scope.
        An arbitrary caller supplied hash never establishes a change.
        """
        if not isinstance(change,ChangeObservation):
            raise StratboxValueError('evidence.query_invalid')
        with self._lock, self._reservation_scope(reservation_id),self._object_allocation() as charge_objects:
            self._before_mutation()
            old=self._db.execute('SELECT * FROM change_observations WHERE change_id=?',(change.change_id,)).fetchone()
            if old:
                record=self._change_record(old,self.objects.max_object_bytes)
                if record.change!=change: raise StratboxValueError('evidence.commit_conflict')
                return record
            evidence=self._accepted_row(change.evidence)
            record=self.accepted_record(change.evidence,max_bytes=self.max_value_bytes)
            result_roots=()
            if change.kind=='result_superseded':
                from stratbox.core.storage.evidence.result_relations import validate_candidate
                result_witness=validate_candidate(self,change,_ReadBudget(self.objects,self.max_value_bytes))
                result_roots=result_witness.roots
            # The executor attests a finite selected rule receipt. Direct callers
            # cannot assign this receipt to an already accepted occurrence.
            receipts=record.get('change_receipts',())
            expected=(change.subject_key,change.scope,change.rule_identity)
            if change.kind!='result_superseded' and (not self._competent_change_candidate(change,record) or expected not in receipts
                    or not self._change_producer_authorized(change,evidence[2],record)):
                raise StratboxValueError('evidence.authority_query_invalid')
            from stratbox.core.storage.evidence.source_changes import verify_asset_change,observed_asset_frontier
            source_meter=_ReadBudget(self.objects,self.max_value_bytes)
            source_witness=(verify_asset_change(self,change,source_meter) if change.kind!='result_superseded' else None)
            if change.subject_key.kind=='source_asset':
                from datetime import datetime,timezone
                from stratbox.shared.data.qualifications import QualificationRequirement
                needed=QualificationRequirement('source_attribution',change.scope)
                for reference in (change.evidence,change.previous_evidence):
                    if reference is None:continue
                    suitable=self.currentness(CurrentnessRequest(reference,change.scope,self.knowledge_cut(),
                        datetime.now(timezone.utc),qualification_only=True,required_qualifications=(needed,),
                        max_bytes=self.max_value_bytes))
                    if not suitable.complete or suitable.status!='current':
                        raise StratboxValueError('evidence.authority_query_invalid')
                observations,_,closed=observed_asset_frontier(self,source_witness.use,
                    self.knowledge_cut(),source_meter,10000)
                if not closed or any(clock>source_witness.candidate_clock
                        or clock==source_witness.candidate_clock and identity!=change.candidate_identity
                        for _,identity,clock in observations):
                    raise StratboxValueError('evidence.authority_query_invalid')
            if change.replacement is not None:
                self._accepted_row(change.replacement)
                if change.kind!='result_superseded' and change.replacement==change.evidence:
                    raise StratboxValueError('evidence.accepted_use_invalid')
            ref=self.objects.put('lifecycle.change',change)
            fact=self._new_fact(kind='lifecycle.change_observed',run_id=run_id,scope_id=scope_id,
                data={'change_id':change.change_id,'change_ref':ref,'change_kind':change.kind,
                    'change_identity':fingerprint(change)})
            raw=self._admit_fact(fact)
            charge_objects()
            delta=self._projection_delta(fact)
            from stratbox.core.storage.evidence.reservations import CapacityEnvelope
            envelope=CapacityEnvelope(records=1,bytes=len(raw),projection_records=delta['records'],projection_bytes=delta['bytes'])
            before=self.ledger.physical_bytes()
            with self._exact_reservation(envelope) as identity,self.ledger.transaction():
                if self.ledger.usage('change_observations')[0]>=self.max_changes:
                    raise StratboxRuntimeError('evidence.capacity_exhausted')
                self._db.execute('INSERT INTO change_observations VALUES(?,?,?,?,?,?,?,?)',(
                    change.change_id,fingerprint(change),change.subject_key.kind,change.subject_key.key,
                    fingerprint(change.scope),fact.sequence,encode(ref),change.evidence.accepted_value_id))
                self._db.execute("UPDATE ledger_meta SET value=CAST(value AS INTEGER)+1 WHERE key='lifecycle_change_count'")
                self._root('change',change.change_id,ref)
                # Preserve the exact evidence witness while the change is promised
                # readable, independently of scientific invalidation/retirement.
                self._root('change',change.change_id,decode(evidence[4]))
                for source_root in (() if source_witness is None else source_witness.roots):
                    self._root('change',change.change_id,source_root)
                for result_root in result_roots:self._root('change',change.change_id,result_root)
                self._insert_fact(fact,raw);self._remember_projection(fact,delta)
                self._consume_commit(identity,envelope,before)
            self._tail,self._bytes=fact.sequence,self._bytes+len(raw)
            return ChangeRecord(change,fact.sequence,ref)

    def changes(self, query):
        if not isinstance(query,ChangeQuery):raise StratboxValueError('evidence.query_invalid')
        with self._lock:
            cut=self._lifecycle_query_cut(query.cut,query.cursor);identity=fingerprint(replace(query,cursor=None,cut=cut))
            after=self._lifecycle_position(query.cursor,identity,cut,query.after)
            if type(after) is not int or after<query.after:raise StratboxValueError('evidence.cursor_invalid')
            rows=self._db.execute('SELECT * FROM change_observations WHERE subject_kind=? AND subject_key=? '
                'AND sequence>? AND sequence<=? ORDER BY sequence LIMIT ?',
                (query.subject_key.kind,query.subject_key.key,after,cut.sequence,query.scan_limit+1))
            records,scanned,last,more=[],0,after,False
            meter=_ReadBudget(self.objects,query.max_bytes)
            for row in rows:
                if scanned==query.scan_limit or len(records)==query.limit:more=True;break
                try:
                    record=self._change_record(row,meter.remaining,objects=meter)
                except StratboxValueError as error:
                    if error.code not in {'evidence.object_limit','evidence.page_limit'} or not records:raise
                    more=True;break
                records.append(record);scanned+=1;last=row[5]
            return ChangePage(tuple(records),cut,self._lifecycle_token(identity,cut,last) if more else None,scanned,meter.used)

    def currentness(self, request):
        return self._currentness(request)

    def _currentness(self, request, *, _relation_stack=(), _historical=False, _skip_own_relation=False):
        """Assess exact root and operand basis under one total proof/scan budget."""
        if not isinstance(request,CurrentnessRequest):raise StratboxValueError('evidence.query_invalid')
        with self._lock:
            cut=self._lifecycle_cut(request.knowledge_cut)
            change_floor,change_tail=self._lifecycle_change_horizon()
            scanned,changed,status=0,[],None
            successor=None
            relied_assumptions=set()
            meter=None
            def answer(outcome,reasons=(),complete=False):
                return CurrentnessAssessment(request.accepted_use,outcome,cut,request.evaluated_at,
                    request.scope,request.policy,tuple(reasons),tuple(dict.fromkeys(changed)),complete,scanned,0 if meter is None else meter.used,tuple(sorted(relied_assumptions)),request.qualification_only,
                    successor if outcome=='superseded' and complete else None)
            if request.policy=='latest' and cut.sequence!=self._tail:
                return answer('unknown',('canonical_tail_advanced',))
            meter=_ReadBudget(self.objects,request.max_bytes)
            def charge_scan(count):
                nonlocal scanned
                if scanned+count>request.max_scan:raise StratboxValueError('evidence.scan_limit')
                scanned+=count
            meter.on_scan=charge_scan
            meter.on_remaining=lambda:request.max_scan-scanned
            def evaluate(reference, *, qualification_only=False, historical=False, requirements=None,
                    intrinsic=False, scope=None, same_goal=True, allow_self=False):
                nonlocal scanned
                if not qualification_only and not allow_self and reference in (*_relation_stack,request.accepted_use):
                    raise StratboxValueError('evidence.dependency_cycle')
                if scanned>=request.max_scan or meter.remaining<1:
                    raise StratboxValueError('evidence.scan_limit')
                sub=replace(request,accepted_use=reference,max_scan=request.max_scan-scanned,
                    max_bytes=meter.remaining,qualification_only=qualification_only,scope=request.scope if scope is None else scope,
                    required_basis=() if qualification_only or not same_goal else request.required_basis,
                    required_qualifications=(request.required_qualifications if same_goal else ()) if requirements is None else requirements)
                result=self._currentness(sub,_relation_stack=(*_relation_stack,request.accepted_use),
                    _historical=historical,_skip_own_relation=intrinsic)
                charge_scan(result.scanned);meter.spend(result.bytes_used)
                changed.extend(result.changes);relied_assumptions.update(result.assumptions)
                return result
            pending=deque(((request.accepted_use,request.scope,0),));seen=set()
            priority={'stale':0,'superseded':1,'disputed':2,'invalidated':3}
            try:
                while pending:
                    ref,scope,depth=pending.popleft()
                    marker=(ref,scope)
                    if marker in seen:continue
                    if depth>1000:return answer('unknown',('dependency_depth_limit',))
                    seen.add(marker);scanned+=1
                    if scanned>=request.max_scan:return answer('unknown',('scan_limit',))
                    row=self._accepted_row(ref,allow_retired=True)
                    if row[3]>cut.sequence:return answer('unknown',('accepted_after_cut',))
                    if not request.qualification_only and request.policy=='latest' and not (_skip_own_relation and depth==0):
                        from stratbox.core.storage.evidence.result_relations import relation_component,scientific_witness
                        relation=relation_component(self,ref,scope,cut,meter,evaluated_at=request.evaluated_at)
                        changed.extend(relation.changes)
                        if relation.status is not None:
                            if relation.status=='cycle':return answer('unknown',('result_relation_cycle',))
                            terminal_states=tuple((candidate,evaluate(candidate,intrinsic=True,scope=scope,
                                same_goal=depth==0,allow_self=depth==0 and candidate==request.accepted_use))
                                for candidate in relation.terminals)
                            eligible=tuple(candidate for candidate,state in terminal_states
                                if state.complete and state.status=='current')
                            unresolved=any(not state.complete or state.status=='unknown' for _,state in terminal_states)
                            if depth>0:
                                if unresolved:return answer('unknown',('successor_not_current',))
                                if relation.replaced or len(eligible)>1:
                                    if status is None:status='stale'
                            else:
                                if ref in _relation_stack:return answer('unknown',('result_relation_cycle',))
                                if relation.replaced or len(eligible)>1:
                                    old=scientific_witness(self,ref,meter,historical=True,scope=scope)
                                    from stratbox.shared.data.qualifications import QualificationRequirement
                                    primary={}
                                    for claim in sorted(old.claims,key=lambda item:(item.rule.rule_id,item.rule.identity)):
                                        primary.setdefault(claim.kind,claim)
                                    requirements=tuple(QualificationRequirement(claim.kind,scope,rule=claim.rule)
                                        for claim in primary.values())
                                    suitability=evaluate(ref,qualification_only=True,historical=True,requirements=requirements)
                                    outcomes=(suitability,*(state for candidate,state in terminal_states
                                        if not eligible and candidate in relation.reachable))
                                    for negative in ('invalidated','disputed'):
                                        if any(item.complete and item.status==negative for item in outcomes):
                                            return answer(negative,('scientific_qualification_overrides_successor',),True)
                                    if not suitability.complete or suitability.status!='current':
                                        return answer('unknown',('result_qualification_not_proven',))
                                    if len(eligible)>1:return answer('disputed',('competing_result_successors',),True)
                                    if unresolved or not eligible or eligible[0] not in relation.reachable:
                                        return answer('unknown',('successor_not_current',))
                                    successor=eligible[0]
                                    return answer('superseded',('qualified_exact_result_successor',),True)
                                if unresolved:return answer('unknown',('successor_not_current',))
                    if row[5] and not (_historical and request.qualification_only):
                        return answer('unknown',('retired_authority',))
                    compact=meter.get(decode(row[4]))
                    if compact.get('accepted_use_ref')!=ref:
                        raise StratboxValueError('evidence.ledger_corrupt')
                    record=expand_record(self._public_record(compact),meter,max_bytes=meter.remaining)
                    if (not record.get('basis_uses') or not request.qualification_only
                            and record.get('basis_complete') is not True):
                        return answer('unknown',('actual_basis_not_proven',))
                    claims=record.get('qualification_claims',())
                    relevant=[claim for claim in claims if claim.scope.contains(scope)]
                    if depth==0 and request.required_qualifications:
                        if any(not any(requirement.matches(claim) for claim in relevant)
                                for requirement in request.required_qualifications):
                            return answer('unknown',('required_qualification_not_proven',))
                        relevant=[claim for claim in relevant if any(requirement.matches(claim)
                            for requirement in request.required_qualifications)]
                    negative=[claim for claim in claims if claim.outcome in {'fail','conflicted'}
                        and claim.scope.overlap_status(scope)!='disjoint' and claim not in relevant]
                    if not relevant:
                        from stratbox.core.storage.evidence.source_changes import _authority, historical_acquisition_witness
                        physical=False
                        if depth>0 and record.get('producer_authority') in {'acquisition','delivered_acquisition'}:
                            acquisition_identity=record.get('acquisition_evidence_id')
                            if acquisition_identity:
                                physical=_authority(self,ref,compact,'acquisition',acquisition_identity,meter,
                                    retired=bool(row[5]))
                            elif request.policy in {'pinned','as_of'} and not request.qualification_only:
                                physical=historical_acquisition_witness(self,record,sequence=row[3],
                                    evaluated_at=request.evaluated_at,meter=meter)
                        # Freshness of an intermediate is distinct from the
                        # scientific competence established at the relying root.
                        # A neutral transformation must have its actual method
                        # and exact admitted data operands, all traversed below.
                        neutral=(depth>0 and any(use.kind=='method' for use in record['basis_uses'])
                            and any(use.kind=='data' for use in record['basis_uses']))
                        control=(depth>0 and record.get('basis_role')=='control'
                            and record.get('value_kind')=='stratbox.shared.data.materials.acquisition:RequestSpec'
                            and any(use.kind=='method' for use in record['basis_uses']))
                        if not physical and not neutral and not control and not (request.qualification_only and depth>0):
                            return answer('unknown',('qualification_not_proven',))
                    for claim in (*relevant,*negative):
                        if scanned>=request.max_scan:return answer('unknown',('scan_limit',))
                        scanned+=1
                        from stratbox.core.storage.evidence.source_changes import _authority
                        if claim.subject.accepted_use!=ref or not _authority(self,ref,compact,
                                'qualification_claim',fingerprint(claim),meter,retired=bool(row[5])):
                            return answer('unknown',('qualification_authority_not_proven',))
                        if claim in negative and claim.scope.overlap_status(scope)=='unknown':
                            return answer('unknown',('negative_qualification_scope_unproven',))
                        if claim.outcome=='fail':return answer('invalidated',('failed_qualification',),True)
                        if claim.outcome=='conflicted':return answer('disputed',('conflicted_qualification',),True)
                        if claim.outcome=='conditional' and set(claim.assumptions)<=set(request.permitted_assumptions):
                            relied_assumptions.update(claim.assumptions)
                        elif claim.outcome!='pass':return answer('unknown',('qualification_requires_assumptions',))
                    basis_cut=record.get('basis_cut')
                    if not request.qualification_only and (not isinstance(basis_cut,KnowledgeCut)
                            or basis_cut.stream_id!=self.stream_id or basis_cut.sequence>row[3]):
                        return answer('unknown',('basis_observation_cut_not_proven',))
                    if (cut.sequence>change_tail or not request.qualification_only and basis_cut.sequence<change_floor):
                        return answer('unknown',('basis_observation_horizon_retired',))
                    actual=record['basis_uses']
                    self._validate_basis_dependencies(record,objects=meter)
                    if len(actual)>request.max_scan-scanned:
                        scanned=request.max_scan
                        return answer('unknown',('scan_limit',))
                    indexed=tuple(self._db.execute('SELECT * FROM basis_uses WHERE accepted_id=? ORDER BY ordinal LIMIT ?',
                        (ref.accepted_value_id,request.max_scan-scanned+1)))
                    scanned+=len(indexed)
                    if indexed!=basis_rows(record,row[3]):raise StratboxValueError('evidence.ledger_corrupt')
                    if not request.qualification_only and depth==0 and request.required_basis and any(use not in actual for use in request.required_basis):
                        return answer('stale',('required_basis_differs',),True)
                    for use in actual:
                        if scanned>=request.max_scan:return answer('unknown',('scan_limit',))
                        if use.kind=='data':pending.append((use.accepted_use,use.relevant_scope,depth+1))
                        # A fresh execution cut cannot make a superseded basis
                        # current. The selected identity is compared with the
                        # qualified head of the entire retained scoped history.
                        rows=self._db.execute('SELECT * FROM change_observations WHERE subject_kind=? AND subject_key=? '
                            'AND sequence>? AND sequence<=? ORDER BY sequence LIMIT ?',
                            (use.subject_key.kind,use.subject_key.key,change_floor,cut.sequence,request.max_scan-scanned+1))
                        head,head_proven,head_change=None,False,None
                        source_head_clock=None
                        head_unknown,head_disputed=False,False
                        transitions=set()
                        for entry in rows:
                            if scanned>=request.max_scan:return answer('unknown',('scan_limit',))
                            scanned+=1
                            change=self._change_record(entry,meter.remaining,objects=meter).change
                            overlap=change.scope.overlap_status(use.relevant_scope)
                            if overlap=='disjoint' or change.kind=='source_unavailable':continue
                            negative_kind=change.kind in {'qualification_disputed','qualification_invalidated'}
                            if negative_kind and change.previous_identity is not None and change.previous_identity!=use.exact_identity:
                                continue
                            if request.qualification_only and not negative_kind:continue
                            if (change.observed_at>request.evaluated_at
                                    or change.effective_at is not None and change.effective_at>request.evaluated_at):
                                if request.policy=='latest':
                                    return answer('unknown',('relevant_change_clock_not_qualified_for_latest',))
                                continue
                            if change.kind=='result_superseded':
                                if request.policy in {'pinned','as_of'}:continue
                                if overlap=='unknown':return answer('unknown',('basis_scope_overlap_unproven',))
                                changed.append(change.change_id)
                                if status is None:status='stale'
                                continue
                            if negative_kind:
                                if overlap=='unknown':return answer('unknown',('basis_scope_overlap_unproven',))
                                changed.append(change.change_id)
                                candidate='invalidated' if change.kind=='qualification_invalidated' else 'disputed'
                                if status is None or priority[candidate]>priority[status]:status=candidate
                                continue
                            if request.policy in {'pinned','as_of'}:continue
                            if overlap=='unknown':
                                if change.candidate_identity!=use.exact_identity:head_unknown=True
                                continue
                            candidate=change.candidate_identity
                            if candidate is None:
                                head_unknown=True;continue
                            source_clock=meter.source_change_clocks.get(change.change_id)
                            if use.kind=='source_asset' and source_head_clock is not None:
                                if source_clock<source_head_clock:continue
                                if source_clock==source_head_clock and head!=candidate:
                                    head_disputed=True;continue
                            changed.append(change.change_id)
                            if change.kind in {'initial_observation','unchanged'}:
                                if head is None:
                                    head=candidate
                                elif head!=candidate:
                                    head_unknown=True
                                if use.kind=='source_asset' and head==candidate:source_head_clock=source_clock
                                continue
                            edge=(change.previous_identity,candidate)
                            if head is None or change.previous_identity==head:
                                head,head_proven,head_change=candidate,True,change
                                if use.kind=='source_asset':head_unknown=False
                            elif candidate==head and (not head_proven or edge in transitions):
                                head_proven=True;head_change=change
                            elif change.previous_identity is None:
                                head_unknown=True
                            else:
                                head_disputed=True
                            if use.kind=='source_asset':source_head_clock=source_clock
                            transitions.add(edge)
                        if head_disputed:
                            if status is None or priority['disputed']>priority[status]:status='disputed'
                        elif head_unknown:
                            return answer('unknown',('basis_head_not_proven',))
                        elif head is not None and head!=use.exact_identity:
                            if not head_proven:return answer('unknown',('observed_basis_differs_without_transition_proof',))
                            candidate='stale'
                            if status is None or priority[candidate]>priority[status]:status=candidate
                        if use.kind=='source_asset' and not request.qualification_only and request.policy=='latest':
                            from stratbox.core.storage.evidence.source_changes import observed_asset_frontier
                            observations,work,closed=observed_asset_frontier(self,use,cut,meter,request.max_scan-scanned)
                            scanned+=work
                            if not closed:return answer('unknown',('scan_limit',))
                            editions={identity for _,identity,_ in observations}
                            frontier=max((clock for _,_,clock in observations),default=None)
                            newest={identity for _,identity,clock in observations if clock==frontier}
                            if frontier is not None and frontier>request.evaluated_at:
                                return answer('unknown',('source_observation_clock_not_qualified_for_latest',))
                            if len(newest)>1:
                                return answer('unknown',('observed_source_frontier_disputed',))
                            if len(editions)>1 and (not head_proven or head not in newest):
                                return answer('unknown',('observed_source_editions_not_reconciled',))
                if status in {'invalidated','disputed'}:return answer(status,('relevant_change',),True)
                if request.qualification_only:
                    return answer('current',('qualification_suitability_closed_at_canonical_cut',),True)
                if request.policy in {'pinned','as_of'}:
                    return answer('historical',('exact_historical_basis',),True)
                if status:return answer(status,('relevant_basis_changed',),True)
                return answer('current',('basis_closed_at_canonical_cut',),True)
            except StratboxValueError as error:
                if error.code in {'evidence.object_limit','evidence.page_limit'}:
                    return answer('unknown',('proof_read_budget',))
                reasons={'evidence.scan_limit':'scan_limit','evidence.relation_index_unavailable':'result_relation_index_unavailable',
                    'evidence.relation_scope_unproven':'result_relation_scope_unproven',
                    'evidence.relation_clock_unproven':'result_relation_clock_unproven',
                    'evidence.dependency_cycle':'result_relation_cycle'}
                if error.code not in reasons:raise
                return answer('unknown',(reasons[error.code],))

    def impact(self, request):
        """Breadth first reverse lineage; finite work and authenticated frontier."""
        if not isinstance(request,ImpactRequest):raise StratboxValueError('evidence.query_invalid')
        with self._lock:
            cut=self._lifecycle_cut(request.knowledge_cut)
            row=self._db.execute('SELECT * FROM change_observations WHERE change_id=? AND sequence<=?',
                (request.change_id,cut.sequence)).fetchone()
            if row is None:raise StratboxValueError('evidence.query_invalid')
            meter=_ReadBudget(self.objects,request.max_bytes)
            change=self._change_record(row,meter.remaining,objects=meter).change
            identity=fingerprint(replace(request,cursor=None))
            state=self._lifecycle_position(request.cursor,identity,cut,dict(seeds=None,frontier=[],seen=[],seed_cursor=None))
            if not isinstance(state,dict) or set(state)!={'seeds','frontier','seen','seed_cursor'}:
                raise StratboxValueError('evidence.cursor_invalid')
            if (not isinstance(state['frontier'],list) or not isinstance(state['seen'],list)
                    or any(not isinstance(item,list) or len(item)!=4 or not isinstance(item[0],str)
                        or type(item[1]) is not int or item[1]<0 or type(item[2]) is not int or item[2]<0
                        or type(item[3]) is not bool for item in state['frontier'])):
                raise StratboxValueError('evidence.cursor_invalid')
            frontier=deque(tuple(item) for item in state['frontier']);seen=set(state['seen'])
            if len(frontier)>10000 or len(seen)>10000:raise StratboxValueError('evidence.cursor_invalid')
            scanned,affected,size=0,[],meter.used
            seed_cursor=state['seed_cursor']
            seeds_done=state['seeds'] is True
            if not seeds_done and not frontier and change.kind=='result_superseded':
                # The replaced occurrence has no self-data basis row. Start
                # from its exact identity, then use the normal reverse walk.
                frontier.append((change.previous_evidence.accepted_value_id,0,0,False))
                scanned+=1;seeds_done=True
            elif not seeds_done and not frontier:
                page=self.basis_uses(BasisQuery(change.subject_key,exact_identity=change.previous_identity,
                    cut=cut,limit=request.max_nodes,scan_limit=request.max_edges,max_bytes=request.max_bytes-size,cursor=seed_cursor))
                scanned+=page.scanned;size+=page.bytes_used
                for item in page.records:
                    if change.scope.overlaps(item.use.relevant_scope) and (
                            change.candidate_identity!=item.use.exact_identity or change.kind in {
                                'qualification_disputed','qualification_invalidated'}):
                        frontier.append((item.accepted_use.accepted_value_id,0,0,change.scope.overlap_status(item.use.relevant_scope)=='unknown' or change.kind in {
                            'initial_observation','unchanged','source_unavailable'}))
                seed_cursor=page.cursor;seeds_done=page.complete
            stopped=''
            while frontier and len(affected)<request.max_nodes and scanned<request.max_edges:
                accepted_id,depth,edge_after,possible=frontier.popleft()
                if accepted_id in seen and edge_after==0:continue
                if depth>request.max_depth:
                    frontier.appendleft((accepted_id,depth,edge_after,possible));stopped='depth_limit';break
                node=self._db.execute('SELECT value_identity,sequence,retired FROM accepted_uses WHERE accepted_id=?',(accepted_id,)).fetchone()
                if node is None:raise StratboxValueError('evidence.ledger_corrupt')
                if node[1]>cut.sequence or node[2]:continue
                if accepted_id not in seen:
                    member=ImpactMember(AcceptedUseRef(self.stream_id,accepted_id,node[0]),
                        'invalidated_scope' if depth==0 and not possible and change.kind=='qualification_invalidated' else
                        'affected' if depth==0 and not possible else 'potentially_affected',depth,'changed_basis' if depth==0 else 'direct_lineage')
                    count=len(encode(member))
                    if size+count>request.max_bytes:
                        frontier.appendleft((accepted_id,depth,edge_after,possible));stopped='byte_limit';break
                    affected.append(member);size+=count;seen.add(accepted_id)
                    if len(seen)>10000:
                        stopped='visited_limit';break
                rows=self._db.execute('SELECT e.rowid,e.dependent,a.sequence FROM edges e INDEXED BY edges_reverse_page '
                    'JOIN accepted_uses a ON a.accepted_id=e.dependent WHERE e.dependency=? AND e.rowid>? '
                    'ORDER BY e.rowid LIMIT ?',(accepted_id,edge_after,request.max_edges-scanned+1))
                more=False
                for edge_id,dependent,sequence in rows:
                    if scanned==request.max_edges:
                        frontier.appendleft((accepted_id,depth,edge_after,possible));more=True;break
                    scanned+=1;edge_after=edge_id
                    if sequence<=cut.sequence and dependent not in seen:
                        if len(frontier)>=10000:
                            stopped='frontier_limit';more=True;frontier.appendleft((accepted_id,depth,edge_after-1,possible));break
                        frontier.append((dependent,depth+1,0,True))
                if more:break
            complete=not frontier and seeds_done and not stopped
            cursor=None
            if not complete and stopped not in {'frontier_limit','visited_limit','depth_limit'}:
                try:
                    cursor=self._lifecycle_token(identity,cut,dict(seeds=seeds_done,
                        frontier=list(frontier),seen=sorted(seen),seed_cursor=seed_cursor))
                except StratboxValueError:
                    stopped='continuation_limit'
            return ImpactAssessment(change.change_id,cut,tuple(affected),complete,cursor,scanned,
                stopped or ('' if complete else 'work_limit'),size)

    def _validate_lifecycle_integrity(self):
        self._lifecycle_change_horizon()
        for accepted_id,identity,sequence,raw,retired in self._db.execute(
                'SELECT accepted_id,value_identity,sequence,record_ref,retired FROM accepted_uses'):
            if retired:continue
            record=self._record_body(decode(raw))
            actual=tuple(self._db.execute('SELECT * FROM basis_uses WHERE accepted_id=? ORDER BY ordinal',(accepted_id,)))
            if actual!=basis_rows(record,sequence):raise StratboxValueError('evidence.ledger_corrupt')
            self._validate_basis_dependencies(record)
        result_edges={}
        for row in self._db.execute('SELECT * FROM change_observations'):
            change=self._change_record(row,self.max_value_bytes).change
            if change.kind=='result_superseded':
                result_edges.setdefault(change.previous_evidence.accepted_value_id,set()).add(change.replacement.accepted_value_id)
        from stratbox.core.storage.evidence.result_relations import acyclic_relations
        if not acyclic_relations(result_edges):raise StratboxValueError('evidence.ledger_corrupt')

    def _validate_basis_dependencies(self, item, *, objects=None):
        basis_cut=item.get('basis_cut')
        if basis_cut is not None and (not isinstance(basis_cut,KnowledgeCut) or basis_cut.stream_id!=self.stream_id
                or basis_cut.sequence>self._tail or basis_cut.generation>self._generation):
            raise StratboxValueError('evidence.manifest_invalid')
        dependencies=set(item.get('dependency_uses',()))
        for use in item.get('basis_uses',()):
            if use.kind=='data':
                if use.accepted_use not in dependencies:raise StratboxValueError('evidence.manifest_invalid')
                self._accepted_row(use.accepted_use,allow_retired=True)
            if use.proof_ref is not None:
                (objects or self.objects).get(use.proof_ref,max_bytes=self.max_value_bytes)
