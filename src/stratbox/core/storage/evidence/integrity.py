"""Continuity and relational checks on one already locked canonical cut."""
from __future__ import annotations

from stratbox.core.storage.evidence.fact_stream import _fact, _record_bytes
from stratbox.core.storage.evidence.objects import decode
from stratbox.core.storage.evidence.proofs import AUTHORITY_FIELD, expand_record
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.state_evidence import AcceptedUseRef
from stratbox.shared.errors import StratboxValueError


def verify_continuity(owner):
    """Common inexpensive opening and deep validation prerequisite."""
    count, first, last = owner._db.execute('SELECT COUNT(*),MIN(sequence),MAX(sequence) FROM facts').fetchone()
    if (not 0 <= owner._floor <= owner._archived <= owner._tail
            or count != owner._tail - owner._floor
            or count and (first != owner._floor + 1 or last != owner._tail)
            or any(not owner._floor <= cursor <= owner._tail for cursor in owner._consumers.values())):
        raise StratboxValueError('journal.coverage_gap')


def validate_relations(owner):
    """Use the caller's ValidationReads, capacity limits and transaction."""
    if owner.directory is not None:
        from stratbox.core.storage.evidence.value_codecs import read_payload_codec_requirements
        if read_payload_codec_requirements(owner.directory,owner.payload_codecs)!=owner._payload_codec_requirements:
            raise StratboxValueError('evidence.payload_codec_conflict')
    owner.ledger.validate()
    owner._load_state()
    owner._verify_continuity()
    owner._validate_capacity()
    from stratbox.core.storage.evidence.publications import validate_heads
    validate_heads(owner._db, owner._tail)
    _validate_facts(owner)
    closure = tuple(owner.objects.closure(owner._roots()))
    payloads, payload_bytes = _validate_payloads(owner, closure)
    group_members = _validate_groups(owner)
    _validate_occurrences(owner, payloads, group_members)
    owner._validate_lifecycle_integrity()
    owner._validate_product_integrity()
    return {'stream_id': owner.stream_id, 'tail': owner._tail, 'verified_objects': len(closure),
            'verified_payloads': len(payloads), 'validated_payload_bytes': payload_bytes}


def _validate_facts(owner):
    for sequence, raw, size in owner._db.execute('SELECT sequence,payload,size FROM facts ORDER BY sequence'):
        fact = _fact(raw)
        if (len(raw) != size or len(raw) > owner.max_record_bytes or fact.sequence != sequence
                or fact.stream_id != owner.stream_id or _record_bytes(fact) != raw):
            raise StratboxValueError('evidence.ledger_corrupt')


def _validate_payloads(owner, closure):
    payloads, payload_bytes = {}, 0
    from stratbox.core.storage.evidence.payloads import decoded_size, validate_payload
    for payload_ref in closure:
        if payload_ref.kind not in {'value.canonical', 'value.manifest'}:
            continue
        size = decoded_size(payload_ref, owner.objects)
        if size > owner.max_value_bytes or payload_bytes + size > owner.max_payload_validation_bytes:
            raise StratboxValueError('evidence.object_limit')
        verified = validate_payload(payload_ref, owner.objects, max_bytes=size)
        payloads[payload_ref] = verified['identity']
        payload_bytes += size
    for record_ref in closure:
        if record_ref.kind not in {'accepted.record', 'output.record'}:
            continue
        compact = owner.objects.get(record_ref)
        payload_ref = compact.get('value_payload_ref')
        if payload_ref is not None and payloads.get(payload_ref) != compact.get('value_identity'):
            # Surviving historical groups keep the same binding
            # guarantees after the active authority row is retired.
            raise StratboxValueError('evidence.object_corrupt')
    return payloads, payload_bytes


def _validate_groups(owner):
    group_members = {}
    for commit_id,digest,sequence,manifest_raw,fact_raw,retired in owner._db.execute('SELECT * FROM acceptance_groups'):
        if retired and not owner._db.execute('SELECT 1 FROM facts WHERE sequence=?',(sequence,)).fetchone():
            continue
        fact, manifest = _fact(fact_raw), decode(manifest_raw)
        if (fact.sequence != sequence or fact.stream_id != owner.stream_id
                or fact.data.get('commit_id') != commit_id or fact.data.get('manifest_ref') != manifest
                or fact.kind not in {'acceptance.committed','output.reported'}):
            raise StratboxValueError('evidence.ledger_corrupt')
        refs = tuple(owner.objects.members(manifest))
        context_ref = fact.data.get('context_ref')
        context = owner.objects.get(context_ref)
        common = dict(owner.resolve_fact(fact).data)
        for name in ('commit_id','manifest_ref','context_ref','member_count','accepted_count','output_authority_epoch'):
            common.pop(name,None)
        from stratbox.core.storage.evidence.fulfillment import validate_fulfillment_group
        validate_fulfillment_group(owner, common, run_id=fact.run_id, scope_id=fact.scope_id,
            kind=fact.kind, sequence=sequence, historical=True)
        expected_context = owner._commit_context(kind=fact.kind,run_id=fact.run_id,scope_id=fact.scope_id,
            command_id=fact.command_id,physical_work_id=fact.physical_work_id,attempt_id=fact.attempt_id,data=common)
        if context != expected_context or digest != fingerprint((refs,context_ref)) or len(refs) != fact.data.get('member_count'):
            raise StratboxValueError('evidence.ledger_corrupt')
        group_members[sequence] = {ref.digest for ref in refs}
    return group_members


def _validate_occurrences(owner, payloads, group_members):
    for accepted_id, identity, producer, authority, sequence, raw, retired in owner._db.execute('SELECT * FROM accepted_uses'):
        if retired:
            if owner._db.execute('SELECT 1 FROM authority WHERE accepted_id=?',(accepted_id,)).fetchone():
                raise StratboxValueError('evidence.ledger_corrupt')
            continue
        ref = decode(raw)
        record = owner._record_body(ref)
        if (record.get('accepted_use_ref') != AcceptedUseRef(owner.stream_id,accepted_id,identity)
                or record.get('value_identity') != identity or record.get('accepted_value_id') != accepted_id
                or record.get('producer_action_id',record.get('action_id','')) != producer
                or (record.get('producer_authority') or '') != authority or record.get('output_authority_epoch') != 2
                or ref.digest not in group_members.get(sequence,set())):
            raise StratboxValueError('evidence.ledger_corrupt')
        if (record.get('value_payload_ref') is not None
                and payloads.get(record['value_payload_ref']) != identity):
            raise StratboxValueError('evidence.object_corrupt')
        semantic_authority = sorted(owner._authority_rows(record))
        compact = owner.objects.get(ref)
        witness_ref = compact.get('proof_refs', {}).get(AUTHORITY_FIELD)
        witnessed = (() if witness_ref is None else
            expand_record({'proof_refs':{AUTHORITY_FIELD:witness_ref}}, owner.objects,
                max_bytes=owner.objects.max_object_bytes).get(AUTHORITY_FIELD))
        if witnessed != tuple(row[1:] for row in semantic_authority):
            raise StratboxValueError('evidence.ledger_corrupt')
        actual_authority = set(owner._db.execute('SELECT * FROM authority WHERE accepted_id=?',(accepted_id,)))
        if actual_authority != {(*row, ordinal) for ordinal, row in enumerate(semantic_authority)}:
            raise StratboxValueError('evidence.ledger_corrupt')
        expected_edges = {(accepted_id,dependency.accepted_value_id,'input') for dependency in record.get('dependency_uses',())}
        actual_edges = set(owner._db.execute('SELECT * FROM edges WHERE dependent=?',(accepted_id,)))
        if actual_edges != expected_edges:
            raise StratboxValueError('evidence.ledger_corrupt')
        for dependency in record.get('dependency_uses',()):
            dependency_row = owner._accepted_row(dependency,allow_retired=True)
            if dependency_row[3] >= sequence:
                raise StratboxValueError('evidence.ledger_corrupt')
