"""Canonical product indexes and transitions in the State & Evidence ledger.

Edition authority comes from ordinary accepted occurrences.  The indexes here
are checked against their immutable records; publication and delivery history
use the journal's existing writer, reservation and transaction boundaries.
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import replace

from stratbox.core.storage.evidence.objects import encode, decode
from stratbox.core.storage.evidence.reservations import CapacityEnvelope
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.state_evidence import AcceptedUseRef
from stratbox.shared.errors import StratboxValueError, StratboxRuntimeError


SCHEMA = '''
CREATE TABLE IF NOT EXISTS product_editions(
 accepted_id TEXT PRIMARY KEY REFERENCES accepted_uses(accepted_id),
 slot_key TEXT NOT NULL,definition_identity TEXT NOT NULL,manifest_identity TEXT NOT NULL,
 sequence INTEGER NOT NULL,header_ref BLOB NOT NULL);
CREATE INDEX IF NOT EXISTS product_editions_slot ON product_editions(slot_key,sequence,accepted_id);
CREATE INDEX IF NOT EXISTS product_editions_definition ON product_editions(definition_identity,sequence,accepted_id);
CREATE TABLE IF NOT EXISTS product_slots(
 slot_key TEXT PRIMARY KEY,slot_ref BLOB NOT NULL,generation INTEGER NOT NULL CHECK(generation>0),
 current_id TEXT REFERENCES product_editions(accepted_id),last_transition_id TEXT NOT NULL,
 sequence INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS product_transitions(
 transition_id TEXT PRIMARY KEY,identity TEXT NOT NULL,slot_key TEXT NOT NULL,
 generation INTEGER NOT NULL,operation TEXT NOT NULL,edition_id TEXT NOT NULL REFERENCES product_editions(accepted_id),
 previous_id TEXT REFERENCES product_editions(accepted_id),current_id TEXT REFERENCES product_editions(accepted_id),
 sequence INTEGER NOT NULL UNIQUE,proof_ref BLOB NOT NULL,
 UNIQUE(slot_key,generation));
CREATE INDEX IF NOT EXISTS product_transitions_history ON product_transitions(slot_key,sequence);
CREATE INDEX IF NOT EXISTS product_transitions_edition ON product_transitions(edition_id,sequence);
CREATE TABLE IF NOT EXISTS product_delivery_intents(
 delivery_id TEXT PRIMARY KEY,identity TEXT NOT NULL,edition_id TEXT NOT NULL REFERENCES product_editions(accepted_id),
 sequence INTEGER NOT NULL UNIQUE,intent_ref BLOB NOT NULL);
CREATE INDEX IF NOT EXISTS product_delivery_editions ON product_delivery_intents(edition_id,sequence,delivery_id);
CREATE TABLE IF NOT EXISTS product_delivery_outcomes(
 delivery_id TEXT NOT NULL REFERENCES product_delivery_intents(delivery_id),
 identity TEXT NOT NULL,outcome TEXT NOT NULL,sequence INTEGER NOT NULL UNIQUE,proof_ref BLOB NOT NULL,
 PRIMARY KEY(delivery_id,identity));
CREATE INDEX IF NOT EXISTS product_delivery_latest ON product_delivery_outcomes(delivery_id,sequence);
'''

PRODUCT_TABLES = ('product_editions', 'product_slots', 'product_transitions',
    'product_delivery_intents', 'product_delivery_outcomes')
PRODUCT_EVENTS = frozenset({'product.published', 'product.replaced', 'product.withdrawn',
    'product.delivery_requested', 'product.delivery_recorded'})


class _ProductBudget:
    """One aggregate budget for a complete product read or commitment check."""
    def __init__(self, maximum, scan_limit=10000):
        if (type(maximum) is not int or not 1 <= maximum <= 1024**3
                or type(scan_limit) is not int or not 1 <= scan_limit <= 1000000):
            raise StratboxValueError('evidence.query_invalid')
        self.remaining, self.used, self.scanned, self.scan_limit = maximum, 0, 0, scan_limit

    def spend(self, amount):
        if amount > self.remaining:
            raise StratboxValueError('evidence.page_limit')
        self.remaining -= amount
        self.used += amount

    def scan(self):
        if self.scanned >= self.scan_limit:
            raise StratboxValueError('evidence.scan_limit')
        self.scanned += 1

    def object(self, objects, ref):
        self.spend(ref.size)
        return objects.get(ref, max_bytes=ref.size)


def edition_selectors(value):
    """Small immutable selectors embedded in the accepted edition record."""
    return dict(slot=value.slot, definition_identity=value.manifest.definition.definition_identity,
        manifest_identity=value.manifest_identity, member_count=len(value.manifest.members),
        candidate=value.candidate, assessment=value.assessment,
        qualification=value.qualification.outcome)


class ProductRecoverySnapshot:
    """Product proof inventory for reconciliation against an immutable Effects cut."""

    def __init__(self, backend):
        self._backend = backend
        self.stream_id = backend.stream_id
        self._max_bytes = min(backend.max_value_bytes, 64 * 1024**2)

    def publications(self):
        backend = self._backend
        for row in backend._db.execute('SELECT * FROM product_transitions ORDER BY sequence'):
            yield backend._product_transition(row, _ProductBudget(self._max_bytes))

    def publication(self, transition_id):
        backend = self._backend
        row = backend._db.execute('SELECT * FROM product_transitions WHERE transition_id=?',
            (transition_id,)).fetchone()
        if row is not None:
            return backend._product_transition(row, _ProductBudget(self._max_bytes))
        return None

    def delivery_registrations(self):
        from stratbox.shared.data.product_lifecycle import ProductDeliveryRecord
        backend = self._backend
        for row in backend._db.execute('SELECT * FROM product_delivery_intents ORDER BY sequence'):
            intent = backend._delivery_intent(row, _ProductBudget(self._max_bytes))
            yield ProductDeliveryRecord(intent, None, row[3], None)

    def delivery_outcomes(self):
        from stratbox.shared.data.product_lifecycle import ProductDeliveryRecord
        backend = self._backend
        for delivery_id, _, _, sequence, raw in backend._db.execute(
                'SELECT * FROM product_delivery_outcomes ORDER BY sequence'):
            proof = backend.objects.get(decode(raw), max_bytes=self._max_bytes)
            row = backend._db.execute('SELECT * FROM product_delivery_intents WHERE delivery_id=?',
                (delivery_id,)).fetchone()
            intent = backend._delivery_intent(row, _ProductBudget(self._max_bytes))
            yield ProductDeliveryRecord(intent, proof['receipt'], row[3], sequence), proof['effects']

    def resolve_delivery(self, intent, receipt):
        return self._backend.resolve_product_delivery(intent, receipt, max_bytes=self._max_bytes)


class ProductJournal:
    """Typed product operations sharing the enclosing canonical journal."""
    def _product_horizon(self):
        for table in PRODUCT_TABLES:
            if table == 'product_slots':
                continue
            row = self._db.execute('SELECT value FROM ledger_meta WHERE key=?',
                (table + '_count',)).fetchone()
            try:
                count = int(row[0])
            except (TypeError, ValueError, IndexError) as error:
                raise StratboxValueError('evidence.ledger_corrupt') from error
            if count < 0 or count != self.ledger.usage(table)[0]:
                raise StratboxValueError('evidence.ledger_corrupt')

    def _product_added(self, table, count=1):
        self._db.execute('UPDATE ledger_meta SET value=CAST(value AS INTEGER)+? WHERE key=?',
            (count, table + '_count'))

    def _product_value(self, reference, budget, *, allow_retired=False):
        from stratbox.core.storage.evidence.payloads import read_payload, decoded_size
        budget.scan()
        row = self._accepted_row(reference, allow_retired=allow_retired)
        compact = budget.object(self.objects, decode(row[4]))
        payload = compact.get('value_payload_ref')
        if payload is None:
            raise StratboxValueError('product.edition_invalid')
        size = decoded_size(payload, self.objects)
        budget.spend(size)
        from stratbox.core.storage.evidence.validation_reads import ValidationReads
        reader = self.objects if isinstance(self.objects, ValidationReads) else None
        if reader is not None and payload.kind == 'value.canonical':
            cached = reader.product_value(payload, reference.value_identity)
            if not reader.missing(cached):
                return cached, compact
        value = read_payload(payload, self.objects, max_bytes=size)
        if fingerprint(value) != reference.value_identity:
            raise StratboxValueError('evidence.object_corrupt')
        if reader is not None:
            from stratbox.shared.data.product_lifecycle import ProductCandidate, ProductAssessment
            if isinstance(value, (ProductCandidate, ProductAssessment)):
                reader.remember_product_value(payload, reference.value_identity, value)
        return value, compact

    def _prepare_product_editions(self, prepared):
        """Verify actual edition values before the acceptance transaction."""
        if not any(item.get('product_edition') or str(item.get('value_kind','')).endswith(':ProductEdition')
                for item,_ in prepared):
            return ()
        from stratbox.shared.data.product_lifecycle import ProductEdition
        from stratbox.core.publication.qualification import validate_product_edition
        result = []
        budget = _ProductBudget(min(self.max_value_bytes, 64 * 1024**2))
        kind = ProductEdition.__module__ + ':' + ProductEdition.__qualname__
        for item, record_ref in prepared:
            if item.get('forwarded') or not item.get('accepted_value_id'):
                continue
            if item.get('value_kind') != kind:
                if 'product_edition' in item:
                    raise StratboxValueError('product.edition_invalid')
                continue
            from stratbox.core.storage.evidence.payloads import read_payload, decoded_size
            payload = item.get('value_payload_ref')
            if payload is None:
                raise StratboxValueError('product.edition_invalid')
            budget.scan()
            size = decoded_size(payload, self.objects)
            budget.spend(size)
            edition = read_payload(payload, self.objects, max_bytes=size)
            if (not isinstance(edition, ProductEdition)
                    or fingerprint(edition) != item.get('value_identity')
                    or item.get('producer_action_id') != 'command.product.seal'
                    or item.get('output_name') != 'edition'
                    or item.get('product_edition') != edition_selectors(edition)
                    or edition.candidate not in item.get('dependency_uses', ())
                    or edition.assessment not in item.get('dependency_uses', ())):
                raise StratboxValueError('product.edition_invalid')
            validate_product_edition(self, edition, cut=self.knowledge_cut())
            header = {**edition_selectors(edition), 'accepted_use':item['accepted_use_ref'],
                'record_digest':record_ref.digest, 'producer_action_id':item['producer_action_id']}
            header_ref = self.objects.put('product.edition_header', header)
            result.append((item, edition, header_ref))
        return tuple(result)

    def _install_product_editions(self, editions, sequence):
        if not editions:
            return
        from stratbox.core.publication.qualification import validate_product_edition
        for item, edition, header_ref in editions:
            validate_product_edition(self,edition,cut=self.knowledge_cut())
            self._db.execute('INSERT INTO product_editions VALUES(?,?,?,?,?,?)', (
                item['accepted_value_id'], edition.slot.identity,
                edition.manifest.definition.definition_identity, edition.manifest_identity,
                sequence, encode(header_ref)))
            self._root('product.header', item['accepted_value_id'], header_ref)
        self._product_added('product_editions', len(editions))

    def _product_header(self, row, budget):
        from stratbox.shared.data.product_lifecycle import ProductEditionRecord, ProductSlotKey
        accepted_id, slot_key, definition_identity, manifest_identity, sequence, raw = row
        budget.scan()
        header_ref = decode(raw)
        if header_ref.kind!='product.edition_header':
            raise StratboxValueError('evidence.ledger_corrupt')
        header = budget.object(self.objects, header_ref)
        accepted = self._db.execute('SELECT value_identity,producer,sequence,record_ref,retired '
            'FROM accepted_uses WHERE accepted_id=?', (accepted_id,)).fetchone()
        reference = header.get('accepted_use') if isinstance(header, Mapping) else None
        slot = header.get('slot') if isinstance(header, Mapping) else None
        if (accepted is None or not isinstance(reference, AcceptedUseRef)
                or reference != AcceptedUseRef(self.stream_id, accepted_id, accepted[0])
                or not isinstance(slot, ProductSlotKey) or slot.identity != slot_key
                or header.get('definition_identity') != definition_identity
                or header.get('manifest_identity') != manifest_identity
                or accepted[2] != sequence or accepted[1] != 'command.product.seal'
                or header.get('producer_action_id') != accepted[1]
                or header.get('record_digest') != decode(accepted[3]).digest
                or self._db.execute("SELECT 1 FROM roots WHERE owner_type='product.header' AND owner_id=? AND digest=?",
                    (accepted_id, header_ref.digest)).fetchone() is None):
            raise StratboxValueError('evidence.ledger_corrupt')
        if not accepted[4]:
            compact = budget.object(self.objects, decode(accepted[3]))
            expected = {key:value for key,value in header.items()
                if key not in {'accepted_use','record_digest','producer_action_id'}}
            if compact.get('product_edition') != expected:
                raise StratboxValueError('evidence.ledger_corrupt')
        return ProductEditionRecord(reference, slot, definition_identity, manifest_identity,
            sequence, bool(accepted[4]))

    def product_edition(self, reference, *, max_bytes=4 * 1024**2):
        from stratbox.shared.data.product_lifecycle import ProductEdition
        with self._lock:
            self._product_horizon()
            row = self._db.execute('SELECT * FROM product_editions WHERE accepted_id=?',
                (reference.accepted_value_id if isinstance(reference,AcceptedUseRef) else None,)).fetchone()
            if row is None:
                raise StratboxValueError('product.edition_missing')
            budget = _ProductBudget(max_bytes)
            header = self._product_header(row, budget)
            if header.accepted_use != reference or header.retired:
                raise StratboxValueError('product.edition_missing')
            value, _ = self._product_value(reference, budget)
            if (not isinstance(value,ProductEdition) or value.slot != header.slot
                    or value.manifest_identity != header.manifest_identity):
                raise StratboxValueError('evidence.ledger_corrupt')
            return value

    def product_edition_record(self, reference, *, max_bytes=4*1024**2):
        with self._lock:
            self._product_horizon()
            return self._product_edition_record(reference, max_bytes=max_bytes)

    def _product_edition_record(self, reference, *, max_bytes):
        """Read exact header after the caller has checked its locked horizon."""
        row=self._db.execute('SELECT * FROM product_editions WHERE accepted_id=?',
            (reference.accepted_value_id if isinstance(reference,AcceptedUseRef) else None,)).fetchone()
        if row is None:
            raise StratboxValueError('product.edition_missing')
        record=self._product_header(row,_ProductBudget(max_bytes))
        if record.accepted_use!=reference:
            raise StratboxValueError('product.edition_missing')
        return record

    def product_editions(self, query):
        from stratbox.shared.data.product_lifecycle import ProductEditionQuery, ProductEditionPage
        if not isinstance(query,ProductEditionQuery):
            raise StratboxValueError('evidence.query_invalid')
        with self._lock:
            self._product_horizon()
            cut = self._lifecycle_query_cut(query.cut, query.cursor)
            identity = fingerprint(replace(query, cut=cut, cursor=None))
            after = self._lifecycle_position(query.cursor, identity, cut, [0,''])
            if (not isinstance(after,list) or len(after)!=2 or type(after[0]) is not int
                    or not isinstance(after[1],str)):
                raise StratboxValueError('evidence.cursor_invalid')
            clauses, args = ['sequence<=?', '(sequence,accepted_id)>(?,?)'], [cut.sequence,*after]
            if query.slot is not None:
                clauses.append('slot_key=?'); args.append(query.slot.identity)
            if query.definition_identity is not None:
                clauses.append('definition_identity=?'); args.append(query.definition_identity)
            rows = self._db.execute('SELECT * FROM product_editions WHERE ' + ' AND '.join(clauses) +
                ' ORDER BY sequence,accepted_id LIMIT ?', (*args,query.scan_limit+1))
            budget = _ProductBudget(query.max_bytes,query.scan_limit)
            records, last, more = [], after, False
            for row in rows:
                if len(records)>=query.limit or budget.scanned>=query.scan_limit:
                    more=True; break
                try:
                    record = self._product_header(row,budget)
                except StratboxValueError as error:
                    if error.code not in {'evidence.page_limit','evidence.scan_limit'} or not records:
                        raise
                    more=True; break
                if query.slot is not None and record.slot != query.slot:
                    raise StratboxValueError('evidence.ledger_corrupt')
                records.append(record); last=[row[4],row[0]]
            cursor = self._lifecycle_token(identity,cut,last) if more else None
            return ProductEditionPage(tuple(records),cut,cursor,budget.scanned,budget.used)

    def _product_transition(self, row, budget):
        from stratbox.shared.data.product_lifecycle import ProductPublicationIntent, ProductPublicationReceipt
        budget.scan()
        ref = decode(row[9])
        if ref.kind!='product.transition':
            raise StratboxValueError('evidence.ledger_corrupt')
        proof = budget.object(self.objects,ref)
        intent = proof.get('intent') if isinstance(proof,Mapping) else None
        receipt = proof.get('receipt') if isinstance(proof,Mapping) else None
        if not isinstance(intent,ProductPublicationIntent) or not isinstance(receipt,ProductPublicationReceipt):
            raise StratboxValueError('evidence.ledger_corrupt')
        expected = (intent.transition_id,intent.identity,intent.slot.identity,receipt.current.generation,
            intent.operation,intent.edition.accepted_value_id,
            receipt.previous.current.accepted_value_id if receipt.previous.current is not None else None,
            receipt.current.current.accepted_value_id if receipt.current.current is not None else None,
            receipt.sequence,encode(ref))
        if (row!=expected or receipt.transition_identity!=intent.identity
                or receipt.transition_id!=intent.transition_id or receipt.operation!=intent.operation
                or receipt.previous!=intent.expected or receipt.current.slot!=intent.slot
                or receipt.current.stream_id!=self.stream_id or receipt.edition!=intent.edition
                or receipt.current.generation!=receipt.previous.generation+1
                or receipt.current.last_transition_id!=intent.transition_id
                or receipt.confirmation!='confirmed'
                or self._db.execute("SELECT 1 FROM roots WHERE owner_type='product.transition' AND owner_id=? AND digest=?",
                    (intent.transition_id,ref.digest)).fetchone() is None):
            raise StratboxValueError('evidence.ledger_corrupt')
        for reference in dict.fromkeys((intent.edition,receipt.previous.current,receipt.current.current)):
            if reference is None:
                continue
            header_row=self._db.execute('SELECT * FROM product_editions WHERE accepted_id=?',
                (reference.accepted_value_id,)).fetchone()
            if header_row is None:
                raise StratboxValueError('evidence.ledger_corrupt')
            header=self._product_header(header_row,budget)
            if header.accepted_use!=reference or header.slot!=intent.slot or header.sequence>=receipt.sequence:
                raise StratboxValueError('evidence.ledger_corrupt')
        return intent,receipt

    def product_token(self, slot, *, cut=None, max_bytes=4*1024**2):
        from stratbox.shared.data.product_lifecycle import ProductSlotKey, PublicationToken
        if not isinstance(slot,ProductSlotKey):
            raise StratboxValueError('evidence.query_invalid')
        with self._lock:
            self._product_horizon()
            budget = _ProductBudget(max_bytes)
            cut=self._lifecycle_cut(cut)
            if cut.sequence<self._tail:
                historical=self._db.execute('SELECT * FROM product_transitions WHERE slot_key=? AND sequence<=? '
                    'ORDER BY generation DESC LIMIT 1',(slot.identity,cut.sequence)).fetchone()
                if historical is None:
                    return PublicationToken(self.stream_id,slot,0,None,None)
                intent,receipt=self._product_transition(historical,budget)
                if intent.slot!=slot:
                    raise StratboxValueError('evidence.ledger_corrupt')
                return receipt.current
            row = self._db.execute('SELECT * FROM product_slots WHERE slot_key=?',(slot.identity,)).fetchone()
            latest = self._db.execute('SELECT * FROM product_transitions WHERE slot_key=? '
                'ORDER BY generation DESC LIMIT 1',(slot.identity,)).fetchone()
            if row is None:
                if latest is not None:
                    raise StratboxValueError('evidence.ledger_corrupt')
                return PublicationToken(self.stream_id,slot,0,None,None)
            slot_ref = decode(row[1])
            if (budget.object(self.objects,slot_ref)!=slot or latest is None
                    or self._db.execute("SELECT ref FROM roots WHERE owner_type='product.slot' AND owner_id=?",
                        (slot.identity,)).fetchall()!=[(row[1],)]):
                raise StratboxValueError('evidence.ledger_corrupt')
            _,receipt = self._product_transition(latest,budget)
            token = receipt.current
            expected = (slot.identity,row[1],token.generation,
                token.current.accepted_value_id if token.current is not None else None,
                token.last_transition_id,receipt.sequence)
            if row!=expected:
                raise StratboxValueError('evidence.ledger_corrupt')
            current_roots=self._db.execute("SELECT ref FROM roots WHERE owner_type='product.current' AND owner_id=?",
                (slot.identity,)).fetchall()
            if token.current is not None:
                current_row=self._accepted_row(token.current)
                if current_roots!=[(current_row[4],)]:
                    raise StratboxValueError('evidence.ledger_corrupt')
            elif current_roots:
                raise StratboxValueError('evidence.ledger_corrupt')
            return token

    def resolve_product_transition(self, intent, *, max_bytes=4*1024**2):
        from stratbox.shared.data.product_lifecycle import ProductPublicationIntent
        if not isinstance(intent,ProductPublicationIntent):
            raise StratboxValueError('product.transition_invalid')
        with self._lock:
            self._product_horizon()
            row = self._db.execute('SELECT * FROM product_transitions WHERE transition_id=?',
                (intent.transition_id,)).fetchone()
            if row is None:
                return None
            previous,receipt = self._product_transition(row,_ProductBudget(max_bytes))
            if previous!=intent:
                raise StratboxValueError('product.transition_conflict')
            return receipt

    def product_transition_detail(self, transition_id, *, max_bytes=4*1024**2):
        """Read exact historical intent and receipt from their one durable proof."""
        from stratbox.shared.data.codecs.immutable import immutable
        if (type(transition_id) is not str or not 1<=len(transition_id)<=4096
                or '\x00' in transition_id):
            raise StratboxValueError('product.query_invalid')
        budget=_ProductBudget(max_bytes)
        with self._lock:
            self._product_horizon()
            row=self._db.execute('SELECT * FROM product_transitions WHERE transition_id=?',
                (transition_id,)).fetchone()
            if row is None:
                return None
            intent,receipt=self._product_transition(row,budget)
            return immutable({'intent':intent,'receipt':receipt,'proof_ref':decode(row[9])})

    def commit_product_transition(self, intent, *, run_id='product', scope_id='', action_id='', reservation_id=None):
        """Expose known refusals only after proving this intent did not commit."""
        try:
            return self._commit_product_transition(intent,run_id=run_id,scope_id=scope_id,action_id=action_id,
                reservation_id=reservation_id)
        except (StratboxValueError,StratboxRuntimeError) as error:
            from stratbox.core.storage.filestore import MutationRejected
            with self._lock:
                row=self._db.execute('SELECT identity FROM product_transitions WHERE transition_id=?',
                    (getattr(intent,'transition_id',None),)).fetchone()
                if row is not None and row[0]==getattr(intent,'identity',None):
                    raise
                if self._db.in_transaction:
                    raise
            raise MutationRejected(error.code,code=error.code) from error

    def _commit_product_transition(self, intent, *, run_id='product', scope_id='', action_id='', reservation_id=None):
        from stratbox.shared.data.product_lifecycle import ProductPublicationIntent, PublicationToken, ProductPublicationReceipt
        from stratbox.core.publication.qualification import validate_product_edition
        if not isinstance(intent,ProductPublicationIntent) or intent.edition is None:
            raise StratboxValueError('product.transition_invalid')
        with self._lock, self._reservation_scope(reservation_id),self._object_allocation() as charge_objects:
            self._before_mutation()
            previous = self.resolve_product_transition(intent)
            if previous is not None:
                return previous
            token = self.product_token(intent.slot)
            if token!=intent.expected:
                raise StratboxValueError('product.publication_conflict')
            header_row = self._db.execute('SELECT * FROM product_editions WHERE accepted_id=?',
                (intent.edition.accepted_value_id,)).fetchone()
            if header_row is None:
                raise StratboxValueError('product.edition_missing')
            header = self._product_header(header_row,_ProductBudget(4*1024**2))
            if header.accepted_use!=intent.edition or header.slot!=intent.slot:
                raise StratboxValueError('product.edition_invalid')
            withdrawn = self._db.execute("SELECT 1 FROM product_transitions WHERE edition_id=? AND operation='withdraw' LIMIT 1",
                (intent.edition.accepted_value_id,)).fetchone() is not None
            published = self._db.execute("SELECT 1 FROM product_transitions WHERE current_id=? AND operation IN ('publish','replace') LIMIT 1",
                (intent.edition.accepted_value_id,)).fetchone() is not None
            if (withdrawn or intent.operation=='publish' and token.current is not None
                    or intent.operation=='replace' and (token.current is None or token.current==intent.edition)
                    or intent.operation=='withdraw' and not published
                    or intent.operation!='withdraw' and published
                    or intent.operation!='publish' and intent.predecessor is not None and intent.predecessor!=token.current):
                raise StratboxValueError('product.transition_invalid')
            if intent.operation=='publish' and intent.predecessor is not None:
                predecessor=self.product_edition_record(intent.predecessor)
                if (predecessor.slot!=intent.slot or self._db.execute("SELECT 1 FROM product_transitions "
                        "WHERE edition_id=? AND operation='withdraw' LIMIT 1",
                        (intent.predecessor.accepted_value_id,)).fetchone() is None):
                    raise StratboxValueError('product.transition_invalid')
            edition = None
            if intent.operation!='withdraw':
                edition = self.product_edition(intent.edition,
                    max_bytes=min(self.max_value_bytes,64*1024**2))
                validate_product_edition(self,edition,cut=self.knowledge_cut())
                if (intent.operation=='replace' and not edition.manifest.requirements.policy.allow_partial_replacement
                        and edition.manifest.coverage.status!='complete'):
                    raise StratboxValueError('product.qualification_required')
            current = (None if token.current==intent.edition else token.current) if intent.operation=='withdraw' else intent.edition
            new_token = PublicationToken(self.stream_id,intent.slot,token.generation+1,current,intent.transition_id)
            receipt = ProductPublicationReceipt(intent.identity,intent.transition_id,intent.operation,
                token,new_token,intent.edition,self._tail+1,'confirmed')
            proof_ref = self.objects.put('product.transition',dict(intent=intent,receipt=receipt))
            slot_ref = self.objects.put('product.slot',intent.slot)
            kind = {'publish':'product.published','replace':'product.replaced','withdraw':'product.withdrawn'}[intent.operation]
            fact = self._new_fact(kind=kind,run_id=run_id,scope_id=scope_id,command_id=action_id,
                data={'product_id':intent.slot.product_id,'slot_identity':intent.slot.identity,'action_id':action_id,
                    'transition_id':intent.transition_id,'edition':intent.edition,'generation':new_token.generation,
                    'transition_ref':proof_ref,'operation':intent.operation})
            raw = self._admit_fact(fact)
            charge_objects()
            delta = self._projection_delta(fact)
            envelope = CapacityEnvelope(records=1,bytes=len(raw),product_transitions=1,
                product_slots=int(token.generation==0),projection_records=delta['records'],projection_bytes=delta['bytes'])
            physical_before = self.ledger.physical_bytes()
            with self._exact_reservation(envelope) as identity,self.ledger.transaction():
                if self.product_token(intent.slot)!=token:
                    raise StratboxValueError('product.publication_conflict')
                if edition is not None:
                    validate_product_edition(self,edition,cut=self.knowledge_cut())
                self._db.execute('INSERT INTO product_transitions VALUES(?,?,?,?,?,?,?,?,?,?)', (
                    intent.transition_id,intent.identity,intent.slot.identity,new_token.generation,intent.operation,
                    intent.edition.accepted_value_id,token.current.accepted_value_id if token.current is not None else None,
                    current.accepted_value_id if current is not None else None,fact.sequence,encode(proof_ref)))
                self._db.execute('INSERT INTO product_slots VALUES(?,?,?,?,?,?) ON CONFLICT(slot_key) DO UPDATE SET '
                    'slot_ref=excluded.slot_ref,generation=excluded.generation,current_id=excluded.current_id,'
                    'last_transition_id=excluded.last_transition_id,sequence=excluded.sequence', (
                    intent.slot.identity,encode(slot_ref),new_token.generation,
                    current.accepted_value_id if current is not None else None,intent.transition_id,fact.sequence))
                self._root('product.transition',intent.transition_id,proof_ref)
                self._root('product.slot',intent.slot.identity,slot_ref)
                self._db.execute("DELETE FROM roots WHERE owner_type='product.current' AND owner_id=?",(intent.slot.identity,))
                if current is not None:
                    self._root('product.current',intent.slot.identity,decode(self._accepted_row(current)[4]))
                self._product_added('product_transitions')
                self._insert_fact(fact,raw)
                self._remember_projection(fact,delta)
                self._consume_commit(identity,envelope,physical_before)
            self._tail,self._bytes=fact.sequence,self._bytes+len(raw)
            return receipt

    def product_history(self, query):
        from stratbox.shared.data.product_lifecycle import ProductHistoryQuery, ProductHistoryPage
        if not isinstance(query,ProductHistoryQuery):
            raise StratboxValueError('evidence.query_invalid')
        with self._lock:
            self._product_horizon()
            cut = self._lifecycle_query_cut(query.cut,query.cursor)
            identity = fingerprint(replace(query,cut=cut,cursor=None))
            after = self._lifecycle_position(query.cursor,identity,cut,0)
            if type(after) is not int or after<0:
                raise StratboxValueError('evidence.cursor_invalid')
            rows = self._db.execute('SELECT * FROM product_transitions WHERE slot_key=? AND sequence>? AND sequence<=? '
                'ORDER BY sequence LIMIT ?',(query.slot.identity,after,cut.sequence,query.scan_limit+1))
            budget = _ProductBudget(query.max_bytes,query.scan_limit)
            records,last,more = [],after,False
            for row in rows:
                if len(records)>=query.limit or budget.scanned>=query.scan_limit:
                    more=True;break
                try:
                    intent,receipt = self._product_transition(row,budget)
                except StratboxValueError as error:
                    if error.code not in {'evidence.page_limit','evidence.scan_limit'} or not records:
                        raise
                    more=True;break
                if intent.slot!=query.slot:
                    raise StratboxValueError('evidence.ledger_corrupt')
                records.append(receipt);last=row[8]
            cursor=self._lifecycle_token(identity,cut,last) if more else None
            return ProductHistoryPage(tuple(records),cut,cursor,budget.scanned,budget.used)

    def _delivery_intent(self, row, budget):
        from stratbox.shared.data.product_lifecycle import DeliveryIntent
        budget.scan()
        ref=decode(row[4])
        if ref.kind!='product.delivery_intent':
            raise StratboxValueError('evidence.ledger_corrupt')
        intent=budget.object(self.objects,ref)
        if (not isinstance(intent,DeliveryIntent)
                or row!=(intent.delivery_id,intent.identity,intent.edition.accepted_value_id,row[3],encode(ref))
                or intent.edition.stream_id!=self.stream_id
                or self._db.execute("SELECT 1 FROM roots WHERE owner_type='product.delivery' AND owner_id=? AND digest=?",
                    (intent.delivery_id,ref.digest)).fetchone() is None):
            raise StratboxValueError('evidence.ledger_corrupt')
        self._accepted_row(intent.edition,allow_retired=True)
        return intent

    def _delivery_outcome(self, row, intent, budget):
        from stratbox.shared.data.product_lifecycle import ProductDeliveryReceipt
        budget.scan()
        ref=decode(row[4])
        if ref.kind!='product.delivery_outcome':
            raise StratboxValueError('evidence.ledger_corrupt')
        proof=budget.object(self.objects,ref)
        receipt=proof.get('receipt') if isinstance(proof,Mapping) else None
        if (not isinstance(receipt,ProductDeliveryReceipt)
                or row!=(intent.delivery_id,receipt.identity,receipt.outcome,row[3],encode(ref))
                or receipt.delivery_id!=intent.delivery_id or receipt.delivery_identity!=intent.identity
                or receipt.edition!=intent.edition or receipt.provider_scope!=intent.provider_scope
                or self._db.execute("SELECT 1 FROM roots WHERE owner_type='product.delivery.outcome' AND owner_id=? AND digest=?",
                    (str(row[3]),ref.digest)).fetchone() is None):
            raise StratboxValueError('evidence.ledger_corrupt')
        self._verify_delivery_aggregate(intent,receipt)
        self._validate_delivery_effect_proofs(intent,receipt,proof.get('effects',()),budget=budget)
        return receipt

    def _delivery_record(self, row, budget, *, cut=None):
        from stratbox.shared.data.product_lifecycle import ProductDeliveryRecord
        intent=self._delivery_intent(row,budget)
        tail=self._tail if cut is None else cut.sequence
        outcome=self._db.execute('SELECT * FROM product_delivery_outcomes WHERE delivery_id=? AND sequence<=? '
            'ORDER BY sequence DESC LIMIT 1',(intent.delivery_id,tail)).fetchone()
        receipt=self._delivery_outcome(outcome,intent,budget) if outcome is not None else None
        return ProductDeliveryRecord(intent,receipt,row[3],outcome[3] if outcome is not None else None)

    def product_delivery(self, delivery_id, *, max_bytes=4*1024**2, cut=None):
        if not isinstance(delivery_id,str) or not 0<len(delivery_id)<=1024:
            raise StratboxValueError('product.delivery_invalid')
        with self._lock:
            self._product_horizon()
            cut=self._lifecycle_cut(cut)
            row=self._db.execute('SELECT * FROM product_delivery_intents WHERE delivery_id=? AND sequence<=?',
                (delivery_id,cut.sequence)).fetchone()
            return self._delivery_record(row,_ProductBudget(max_bytes),cut=cut) if row is not None else None

    def resolve_product_delivery(self, intent, receipt=None, *, max_bytes=4*1024**2):
        from stratbox.shared.data.product_lifecycle import DeliveryIntent, ProductDeliveryReceipt, ProductDeliveryRecord
        if (not isinstance(intent,DeliveryIntent)
                or receipt is not None and not isinstance(receipt,ProductDeliveryReceipt)):
            raise StratboxValueError('product.delivery_invalid')
        with self._lock:
            self._product_horizon()
            row=self._db.execute('SELECT * FROM product_delivery_intents WHERE delivery_id=?',
                (intent.delivery_id,)).fetchone()
            if row is None:
                return None
            budget=_ProductBudget(max_bytes)
            original=self._delivery_intent(row,budget)
            if original!=intent:
                raise StratboxValueError('product.delivery_conflict')
            if receipt is None:
                return ProductDeliveryRecord(original,None,row[3],None)
            outcome=self._db.execute('SELECT * FROM product_delivery_outcomes WHERE delivery_id=? AND identity=?',
                (intent.delivery_id,receipt.identity)).fetchone()
            if outcome is None:
                return None
            recorded=self._delivery_outcome(outcome,original,budget)
            if recorded!=receipt:
                raise StratboxValueError('product.delivery_conflict')
            return ProductDeliveryRecord(original,recorded,row[3],outcome[3])

    def _validate_delivery_intent(self, intent):
        from stratbox.core.publication.qualification import validate_product_edition
        edition=self.product_edition(intent.edition,max_bytes=min(self.max_value_bytes,64*1024**2))
        if intent.purpose=='current' and self.product_token(edition.slot)!=intent.expected:
            raise StratboxValueError('product.publication_conflict')
        if intent.purpose!='historical' and self._db.execute("SELECT 1 FROM product_transitions "
                "WHERE edition_id=? AND operation='withdraw' LIMIT 1",(intent.edition.accepted_value_id,)).fetchone():
            raise StratboxValueError('product.delivery_invalid')
        validate_product_edition(self,edition,cut=self.knowledge_cut(),
            policy='pinned' if intent.purpose=='historical' else None)
        members={member.key:member for member in edition.manifest.members}
        if (any(member.key not in members or members[member.key].artifact!=member.artifact
                for member in intent.members)
                or sum(member.artifact.byte_identity.size for member in intent.members)>intent.max_bytes):
            raise StratboxValueError('product.delivery_invalid')
        if intent.prior_delivery_id is not None:
            prior=self.product_delivery(intent.prior_delivery_id)
            if prior is None or prior.delivery_intent.edition==intent.edition:
                raise StratboxValueError('product.delivery_invalid')
            prior_edition=self.product_edition_record(prior.delivery_intent.edition)
            if prior_edition.slot!=edition.slot:
                raise StratboxValueError('product.delivery_invalid')
        return edition

    def register_product_delivery(self, intent, *, run_id='product', scope_id='', action_id='', reservation_id=None):
        try:
            return self._register_product_delivery(intent,run_id=run_id,scope_id=scope_id,
                action_id=action_id,reservation_id=reservation_id)
        except (StratboxValueError,StratboxRuntimeError) as error:
            from stratbox.core.storage.filestore import MutationRejected
            with self._lock:
                row=self._db.execute('SELECT identity FROM product_delivery_intents WHERE delivery_id=?',
                    (getattr(intent,'delivery_id',None),)).fetchone()
                if self._db.in_transaction or row is not None and row[0]==getattr(intent,'identity',None):
                    raise
            raise MutationRejected(error.code,code=error.code) from error

    def _register_product_delivery(self, intent, *, run_id='product', scope_id='', action_id='', reservation_id=None):
        from stratbox.shared.data.product_lifecycle import DeliveryIntent, ProductDeliveryRecord
        if not isinstance(intent,DeliveryIntent):
            raise StratboxValueError('product.delivery_invalid')
        with self._lock,self._reservation_scope(reservation_id),self._object_allocation() as charge_objects:
            self._before_mutation()
            previous=self.product_delivery(intent.delivery_id,max_bytes=min(self.max_value_bytes,64*1024**2))
            if previous is not None:
                if previous.delivery_intent!=intent:
                    raise StratboxValueError('product.delivery_conflict')
                return ProductDeliveryRecord(intent,None,previous.created_sequence,None)
            edition=self._validate_delivery_intent(intent)
            ref=self.objects.put('product.delivery_intent',intent)
            fact=self._new_fact(kind='product.delivery_requested',run_id=run_id,scope_id=scope_id,command_id=action_id,
                data={'delivery_id':intent.delivery_id,'delivery_identity':intent.identity,'action_id':action_id,
                    'product_id':edition.slot.product_id,'slot_identity':edition.slot.identity,
                    'edition':intent.edition,'intent_ref':ref,'member_count':len(intent.members),
                    'purpose':intent.purpose})
            raw=self._admit_fact(fact)
            charge_objects()
            delta=self._projection_delta(fact)
            envelope=CapacityEnvelope(records=1,bytes=len(raw),product_delivery_intents=1,
                projection_records=delta['records'],projection_bytes=delta['bytes'])
            physical_before=self.ledger.physical_bytes()
            with self._exact_reservation(envelope) as identity,self.ledger.transaction():
                self._validate_delivery_intent(intent)
                self._db.execute('INSERT INTO product_delivery_intents VALUES(?,?,?,?,?)', (
                    intent.delivery_id,intent.identity,intent.edition.accepted_value_id,fact.sequence,encode(ref)))
                self._root('product.delivery',intent.delivery_id,ref)
                self._root('product.delivery.pending',intent.delivery_id,decode(self._accepted_row(intent.edition)[4]))
                self._product_added('product_delivery_intents')
                self._insert_fact(fact,raw)
                self._remember_projection(fact,delta)
                self._consume_commit(identity,envelope,physical_before)
            self._tail,self._bytes=fact.sequence,self._bytes+len(raw)
            return ProductDeliveryRecord(intent,None,fact.sequence,None)

    @staticmethod
    def _verify_delivery_aggregate(intent,receipt):
        from stratbox.shared.data.expectations import evaluate_coverage
        if (receipt.delivery_id!=intent.delivery_id or receipt.delivery_identity!=intent.identity
                or receipt.edition!=intent.edition or receipt.provider_scope!=intent.provider_scope
                or {member.key for member in receipt.members}!={member.key for member in intent.members}):
            raise StratboxValueError('product.delivery_invalid')
        coverage=evaluate_coverage(intent.expectation,
            (member.key for member in receipt.members if member.status=='confirmed'),
            phase='delivered',observation_closed=True)
        if receipt.outcome=='confirmed' and (coverage.status!='complete'
                or intent.marker_destination is not None and receipt.marker_effect_id is None):
            raise StratboxValueError('product.delivery_invalid')
        if receipt.outcome=='rejected' and any(member.status in {'confirmed','unknown'} for member in receipt.members):
            raise StratboxValueError('product.delivery_invalid')
        if receipt.marker_effect_id is not None and (intent.marker_destination is None
                or coverage.status!='complete'):
            raise StratboxValueError('product.delivery_invalid')

    @staticmethod
    def _effect_snapshot(effect):
        return {key:getattr(effect,key) for key in ('effect_id','kind','status','resource','intent','value','revision')}

    def _validate_delivery_effect_proofs(self,intent,receipt,proofs,*,budget=None):
        from stratbox.shared.data.materials.effects import NamedEffectIntent, NamedMaterialReceipt
        from stratbox.core.materials.references import compact_reference
        if not isinstance(proofs,tuple) or len(proofs)>len(intent.members)+1:
            raise StratboxValueError('product.delivery_invalid')
        indexed={proof.get('effect_id'):proof for proof in proofs if isinstance(proof,Mapping)}
        if len(indexed)!=len(proofs):
            raise StratboxValueError('product.delivery_invalid')
        members={member.key:member for member in intent.members}
        used=set()
        for outcome in receipt.members:
            if outcome.effect_id is None:
                if outcome.status not in {'not_attempted','rejected','unknown'}:
                    raise StratboxValueError('product.delivery_invalid')
                continue
            member=members[outcome.key]
            effect=indexed.get(outcome.effect_id)
            expected_id=fingerprint(('product.delivery.member',intent.identity,member.key.identity))
            if (effect is None or outcome.effect_id!=expected_id or effect.get('status')!=outcome.status
                    or effect.get('kind')!='storage.write' or effect.get('resource')!=member.destination):
                raise StratboxValueError('product.delivery_invalid')
            request=effect.get('intent')
            expected=NamedEffectIntent('copy',member.destination_provider_scope,member.destination,
                member.artifact.byte_identity,source=member.artifact.reference.location,
                expected_source=member.artifact.byte_identity,expected_destination=member.expected_identity,
                policy=intent.policy,retained_ancestor=compact_reference(member.artifact.reference),
                source_provider_scope=member.artifact.reference.provider_scope)
            if (not isinstance(request,NamedEffectIntent) or request.operation!='copy'
                    or replace(request,expected_destination_revision=None)!=expected):
                raise StratboxValueError('product.delivery_invalid')
            if outcome.status=='confirmed':
                value=effect.get('value')
                if (not isinstance(value,NamedMaterialReceipt) or value.status!='confirmed'
                        or value.guarantee!=('verified_postcondition' if intent.policy=='create_only'
                            else 'compare_and_replace_under_directory_guard') or value.operation!='copy'
                        or value.destination!=member.destination or value.provider_scope!=member.destination_provider_scope
                        or value.identity!=member.artifact.byte_identity):
                    raise StratboxValueError('product.delivery_invalid')
            used.add(outcome.effect_id)
        if receipt.marker_effect_id is not None:
            from stratbox.core.publication.marker import marker_material
            budget=budget or _ProductBudget(min(self.max_value_bytes,64*1024**2))
            edition_row=self._db.execute('SELECT * FROM product_editions WHERE accepted_id=?',
                (intent.edition.accepted_value_id,)).fetchone()
            if edition_row is None:
                raise StratboxValueError('evidence.ledger_corrupt')
            edition=self._product_header(edition_row,budget)
            marker_identity=marker_material(intent,edition).identity
            expected_id=fingerprint(('product.delivery.marker',intent.identity))
            effect=indexed.get(receipt.marker_effect_id)
            request=effect.get('intent') if effect is not None else None
            value=effect.get('value') if effect is not None else None
            expected=NamedEffectIntent('copy',intent.marker_provider_scope,intent.marker_destination,
                marker_identity,expected_source=marker_identity,policy='create_only')
            if (receipt.marker_effect_id!=expected_id or effect is None or effect.get('kind')!='storage.write'
                    or effect.get('resource')!=intent.marker_destination
                    or request!=expected
                    or receipt.outcome=='confirmed' and (effect.get('status')!='confirmed'
                        or not isinstance(value,NamedMaterialReceipt) or value.destination!=intent.marker_destination
                        or value.provider_scope!=intent.marker_provider_scope or value.identity!=request.identity
                        or value.operation!='copy'
                        or value.guarantee!='verified_postcondition' or value.status!='confirmed')):
                raise StratboxValueError('product.delivery_invalid')
            used.add(receipt.marker_effect_id)
        if used!=set(indexed):
            raise StratboxValueError('product.delivery_invalid')

    def record_product_delivery(self, intent, receipt, *, effect_reader=None, run_id='product',
                                scope_id='', action_id='', reservation_id=None):
        try:
            return self._record_product_delivery(intent,receipt,effect_reader=effect_reader,
                run_id=run_id,scope_id=scope_id,action_id=action_id,reservation_id=reservation_id)
        except (StratboxValueError,StratboxRuntimeError) as error:
            from stratbox.core.storage.filestore import MutationRejected
            with self._lock:
                row=self._db.execute('SELECT 1 FROM product_delivery_outcomes WHERE delivery_id=? AND identity=?',
                    (getattr(intent,'delivery_id',None),getattr(receipt,'identity',None))).fetchone()
                if self._db.in_transaction or row is not None:
                    raise
            raise MutationRejected(error.code,code=error.code) from error

    def _record_product_delivery(self, intent, receipt, *, effect_reader=None, run_id='product',
                                 scope_id='', action_id='', reservation_id=None):
        from stratbox.shared.data.product_lifecycle import DeliveryIntent, ProductDeliveryReceipt, ProductDeliveryRecord
        if not isinstance(intent,DeliveryIntent) or not isinstance(receipt,ProductDeliveryReceipt):
            raise StratboxValueError('product.delivery_invalid')
        with self._lock,self._reservation_scope(reservation_id),self._object_allocation() as charge_objects:
            self._before_mutation()
            previous=self.product_delivery(intent.delivery_id,max_bytes=min(self.max_value_bytes,64*1024**2))
            if previous is None or previous.delivery_intent!=intent:
                raise StratboxValueError('product.delivery_conflict')
            old=self._db.execute('SELECT * FROM product_delivery_outcomes WHERE delivery_id=? AND identity=?',
                (intent.delivery_id,receipt.identity)).fetchone()
            if old is not None:
                original=self._delivery_outcome(old,intent,_ProductBudget(min(self.max_value_bytes,64*1024**2)))
                if original!=receipt:
                    raise StratboxValueError('product.delivery_conflict')
                return ProductDeliveryRecord(intent,original,previous.created_sequence,old[3])
            self._verify_delivery_aggregate(intent,receipt)
            if previous.receipt is not None:
                if previous.receipt.outcome in {'confirmed','rejected'}:
                    raise StratboxValueError('product.delivery_conflict')
                incoming={member.key:member for member in receipt.members}
                if any(member.status=='confirmed' and incoming[member.key]!=member for member in previous.receipt.members):
                    raise StratboxValueError('product.delivery_conflict')
            ids=tuple(member.effect_id for member in receipt.members if member.effect_id is not None)
            if receipt.marker_effect_id is not None:
                ids=(*ids,receipt.marker_effect_id)
            if ids and not callable(effect_reader):
                raise StratboxValueError('product.delivery_invalid')
            effects=[]
            for effect_id in ids:
                effect=effect_reader(effect_id)
                if effect is None:
                    raise StratboxValueError('product.delivery_invalid')
                effects.append(self._effect_snapshot(effect))
            effects=tuple(effects)
            self._validate_delivery_effect_proofs(intent,receipt,effects)
            effect_by_id={effect['effect_id']:effect for effect in effects}
            for outcome in receipt.members:
                if outcome.receipt_ref is not None:
                    if self.objects.get(outcome.receipt_ref,max_bytes=min(self.max_value_bytes,4*1024**2))!=effect_by_id.get(outcome.effect_id):
                        raise StratboxValueError('product.delivery_invalid')
            ref=self.objects.put('product.delivery_outcome',dict(receipt=receipt,effects=effects))
            edition=self.product_edition_record(intent.edition)
            fact=self._new_fact(kind='product.delivery_recorded',run_id=run_id,scope_id=scope_id,command_id=action_id,
                data={'delivery_id':intent.delivery_id,'delivery_identity':intent.identity,'edition':intent.edition,
                    'product_id':edition.slot.product_id,'slot_identity':edition.slot.identity,'action_id':action_id,
                    'outcome':receipt.outcome,'outcome_ref':ref,'member_count':len(receipt.members)})
            raw=self._admit_fact(fact)
            charge_objects()
            delta=self._projection_delta(fact)
            envelope=CapacityEnvelope(records=1,bytes=len(raw),product_delivery_outcomes=1,
                projection_records=delta['records'],projection_bytes=delta['bytes'])
            physical_before=self.ledger.physical_bytes()
            with self._exact_reservation(envelope) as identity,self.ledger.transaction():
                self._db.execute('INSERT INTO product_delivery_outcomes VALUES(?,?,?,?,?)', (
                    intent.delivery_id,receipt.identity,receipt.outcome,fact.sequence,encode(ref)))
                self._root('product.delivery.outcome',str(fact.sequence),ref)
                if receipt.outcome in {'confirmed','rejected'}:
                    self._db.execute("DELETE FROM roots WHERE owner_type='product.delivery.pending' AND owner_id=?",
                        (intent.delivery_id,))
                self._product_added('product_delivery_outcomes')
                self._insert_fact(fact,raw)
                self._remember_projection(fact,delta)
                self._consume_commit(identity,envelope,physical_before)
            self._tail,self._bytes=fact.sequence,self._bytes+len(raw)
            return ProductDeliveryRecord(intent,receipt,previous.created_sequence,fact.sequence)

    def product_deliveries(self, query):
        from stratbox.shared.data.product_lifecycle import ProductDeliveryQuery, ProductDeliveryPage
        if not isinstance(query,ProductDeliveryQuery):
            raise StratboxValueError('evidence.query_invalid')
        with self._lock:
            self._product_horizon()
            cut=self._lifecycle_query_cut(query.cut,query.cursor)
            identity=fingerprint(replace(query,cut=cut,cursor=None))
            after=self._lifecycle_position(query.cursor,identity,cut,[0,''])
            if (not isinstance(after,list) or len(after)!=2 or type(after[0]) is not int
                    or not isinstance(after[1],str)):
                raise StratboxValueError('evidence.cursor_invalid')
            clauses,args=['sequence<=?', '(sequence,delivery_id)>(?,?)'],[cut.sequence,*after]
            if query.edition is not None:
                self._accepted_row(query.edition,allow_retired=True)
                clauses.append('edition_id=?');args.append(query.edition.accepted_value_id)
            rows=self._db.execute('SELECT * FROM product_delivery_intents WHERE '+' AND '.join(clauses)+
                ' ORDER BY sequence,delivery_id LIMIT ?',(*args,query.scan_limit+1))
            budget=_ProductBudget(query.max_bytes,query.scan_limit)
            records,last,more=[],after,False
            for row in rows:
                if len(records)>=query.limit or budget.scanned>=query.scan_limit:
                    more=True;break
                try:
                    record=self._delivery_record(row,budget,cut=cut)
                except StratboxValueError as error:
                    if error.code not in {'evidence.page_limit','evidence.scan_limit'} or not records:
                        raise
                    more=True;break
                records.append(record);last=[row[3],row[0]]
            cursor=self._lifecycle_token(identity,cut,last) if more else None
            return ProductDeliveryPage(tuple(records),cut,cursor,budget.scanned,budget.used)

    def _product_retirement_protected(self, reference):
        if self._db.execute('SELECT 1 FROM product_slots WHERE current_id=? LIMIT 1',
                (reference.accepted_value_id,)).fetchone():
            return True
        return self._db.execute("SELECT 1 FROM product_delivery_intents d JOIN roots r "
            "ON r.owner_type='product.delivery.pending' AND r.owner_id=d.delivery_id "
            "WHERE d.edition_id=? LIMIT 1",(reference.accepted_value_id,)).fetchone() is not None

    def _validate_product_integrity(self):
        """Reconstruct product meaning from immutable accepted and transition proofs."""
        from stratbox.shared.data.product_lifecycle import ProductEdition, ProductCandidate, ProductAssessment, PublicationToken
        self._product_horizon()
        kind=ProductEdition.__module__+':'+ProductEdition.__qualname__
        for row in self._db.execute('SELECT * FROM product_editions ORDER BY sequence,accepted_id'):
            budget=_ProductBudget(min(self.max_value_bytes,64*1024**2))
            record=self._product_header(row,budget)
            if not record.retired:
                edition,compact=self._product_value(record.accepted_use,budget)
                if (not isinstance(edition,ProductEdition) or compact.get('value_kind')!=kind
                        or compact.get('product_edition')!=edition_selectors(edition)
                        or compact.get('output_name')!='edition'):
                    raise StratboxValueError('evidence.ledger_corrupt')
                candidate,_=self._product_value(edition.candidate,budget)
                assessment,_=self._product_value(edition.assessment,budget)
                if (not isinstance(candidate,ProductCandidate) or candidate.manifest!=edition.manifest
                        or not isinstance(assessment,ProductAssessment) or assessment!=edition.qualification
                        or assessment.candidate!=edition.candidate or assessment.outcome not in {'pass','conditional'}):
                    raise StratboxValueError('evidence.ledger_corrupt')
                dependencies=self._db.execute('SELECT dependency FROM edges WHERE dependent=?',
                    (record.accepted_use.accepted_value_id,))
                ids={item[0] for item in dependencies}
                if {edition.candidate.accepted_value_id,edition.assessment.accepted_value_id}-ids:
                    raise StratboxValueError('evidence.ledger_corrupt')
        if self._db.execute("SELECT 1 FROM accepted_uses a LEFT JOIN product_editions p USING(accepted_id) "
                "WHERE a.producer='command.product.seal' AND p.accepted_id IS NULL LIMIT 1").fetchone():
            raise StratboxValueError('evidence.ledger_corrupt')
        slot_key,last,slot_count=None,None,0
        for row in self._db.execute('SELECT * FROM product_transitions ORDER BY slot_key,generation'):
            intent,receipt=self._product_transition(row,_ProductBudget(min(self.max_value_bytes,64*1024**2)))
            if slot_key!=row[2]:
                if last is not None:
                    self._validate_product_slot(last)
                slot_key=row[2]
                last=PublicationToken(self.stream_id,intent.slot,0,None,None)
                slot_count+=1
            if receipt.previous!=last or receipt.sequence>self._tail:
                raise StratboxValueError('evidence.ledger_corrupt')
            for ref in (intent.edition,receipt.previous.current,receipt.current.current,intent.predecessor):
                if ref is None:
                    continue
                header=self._product_edition_record(ref,max_bytes=min(self.max_value_bytes,4*1024**2))
                if header.slot!=intent.slot or header.sequence>=receipt.sequence:
                    raise StratboxValueError('evidence.ledger_corrupt')
            previously=self._db.execute("SELECT 1 FROM product_transitions WHERE current_id=? "
                "AND operation IN ('publish','replace') AND sequence<? LIMIT 1",
                (intent.edition.accepted_value_id,receipt.sequence)).fetchone()
            withdrawn=self._db.execute("SELECT 1 FROM product_transitions WHERE edition_id=? "
                "AND operation='withdraw' AND sequence<? LIMIT 1",
                (intent.edition.accepted_value_id,receipt.sequence)).fetchone()
            if (withdrawn or intent.operation=='withdraw' and not previously
                    or intent.operation!='withdraw' and previously):
                raise StratboxValueError('evidence.ledger_corrupt')
            if intent.operation=='publish' and intent.predecessor is not None:
                if not self._db.execute("SELECT 1 FROM product_transitions WHERE edition_id=? AND operation='withdraw' "
                        "AND sequence<? LIMIT 1",(intent.predecessor.accepted_value_id,receipt.sequence)).fetchone():
                    raise StratboxValueError('evidence.ledger_corrupt')
            self._validate_product_fact(receipt.sequence,{'publish':'product.published','replace':'product.replaced',
                'withdraw':'product.withdrawn'}[intent.operation], 'transition_ref',decode(row[9]))
            last=receipt.current
        if last is not None:
            self._validate_product_slot(last)
        if slot_count!=self.ledger.usage('product_slots')[0]:
            raise StratboxValueError('evidence.ledger_corrupt')
        for row in self._db.execute('SELECT * FROM product_delivery_intents ORDER BY sequence'):
            budget=_ProductBudget(min(self.max_value_bytes,64*1024**2))
            intent=self._delivery_intent(row,budget)
            edition=self.product_edition_record(intent.edition)
            if edition.sequence>=row[3] or row[3]>self._tail:
                raise StratboxValueError('evidence.ledger_corrupt')
            self._validate_product_fact(row[3],'product.delivery_requested','intent_ref',decode(row[4]))
            previous=None
            for outcome in self._db.execute('SELECT * FROM product_delivery_outcomes WHERE delivery_id=? ORDER BY sequence',
                    (intent.delivery_id,)):
                receipt=self._delivery_outcome(outcome,intent,_ProductBudget(min(self.max_value_bytes,64*1024**2)))
                if outcome[3]<=row[3] or outcome[3]>self._tail:
                    raise StratboxValueError('evidence.ledger_corrupt')
                if previous is not None:
                    current={member.key:member for member in receipt.members}
                    if (previous.outcome in {'confirmed','rejected'}
                            or any(member.status=='confirmed' and current[member.key]!=member for member in previous.members)):
                        raise StratboxValueError('evidence.ledger_corrupt')
                self._validate_product_fact(outcome[3],'product.delivery_recorded','outcome_ref',decode(outcome[4]))
                previous=receipt
            pending=previous is None or previous.outcome not in {'confirmed','rejected'}
            roots=tuple(self._db.execute("SELECT ref FROM roots WHERE owner_type='product.delivery.pending' AND owner_id=?",
                (intent.delivery_id,)))
            if pending:
                expected=decode(self._accepted_row(intent.edition)[4])
                if roots!=((encode(expected),),):
                    raise StratboxValueError('evidence.ledger_corrupt')
            elif roots:
                raise StratboxValueError('evidence.ledger_corrupt')
        for sequence,kind,raw in self._db.execute("SELECT sequence,kind,payload FROM facts WHERE kind LIKE 'product.%'"):
            if kind not in PRODUCT_EVENTS:
                continue
            table=('product_transitions' if kind in {'product.published','product.replaced','product.withdrawn'} else
                'product_delivery_intents' if kind=='product.delivery_requested' else 'product_delivery_outcomes')
            if self._db.execute('SELECT 1 FROM '+table+' WHERE sequence=?',(sequence,)).fetchone() is None:
                raise StratboxValueError('evidence.ledger_corrupt')

    def _validate_product_slot(self, token):
        row=self._db.execute('SELECT * FROM product_slots WHERE slot_key=?',(token.slot.identity,)).fetchone()
        if row is None or self.product_token(token.slot)!=token:
            raise StratboxValueError('evidence.ledger_corrupt')
        slot_ref=decode(row[1])
        if self._db.execute("SELECT ref FROM roots WHERE owner_type='product.slot' AND owner_id=? AND digest=?",
                (token.slot.identity,slot_ref.digest)).fetchone()!=(encode(slot_ref),):
            raise StratboxValueError('evidence.ledger_corrupt')
        roots=tuple(self._db.execute("SELECT ref FROM roots WHERE owner_type='product.current' AND owner_id=?",
            (token.slot.identity,)))
        if token.current is None:
            if roots:
                raise StratboxValueError('evidence.ledger_corrupt')
        elif roots!=((self._accepted_row(token.current)[4],),):
            raise StratboxValueError('evidence.ledger_corrupt')

    def _validate_product_fact(self, sequence, kind, field, ref):
        if sequence<=self._floor:
            return
        fact=self._fact_at(sequence)
        if fact is None:
            raise StratboxValueError('evidence.ledger_corrupt')
        if fact.kind!=kind or fact.data.get(field)!=ref:
            raise StratboxValueError('evidence.ledger_corrupt')
