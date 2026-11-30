"""Detached public evidence summaries; full scientific proof stays addressable."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from stratbox.shared.data.state_evidence import AcceptedUseRef, ObjectRef
from stratbox.shared.errors import StratboxValueError


@dataclass(frozen=True, slots=True)
class EvidenceSummary:
    record_ref: ObjectRef
    accepted_use_ref: AcceptedUseRef | None
    value_identity: str | None
    producer_action_id: str | None
    output_name: str | None
    output_role: str
    output_disposition: str
    data_stage: str | None
    forwarded: bool
    proof_refs: tuple[tuple[str, ObjectRef], ...]
    value_payload_ref: ObjectRef | None
    observation_proof_ref: ObjectRef | None
    payload_status: str
    payload_durability: str

    @classmethod
    def from_record(cls, record):
        if not isinstance(record, Mapping):
            raise StratboxValueError('evidence.manifest_invalid')
        proofs = record.get('proof_refs', {})
        if not isinstance(proofs, Mapping) or len(proofs) > 32:
            raise StratboxValueError('evidence.manifest_invalid')
        return cls(record_ref=record.get('record_ref'), accepted_use_ref=record.get('accepted_use_ref'),
            value_identity=record.get('value_identity'), producer_action_id=record.get('producer_action_id'),
            output_name=record.get('output_name'), output_role=record.get('output_role', 'data'),
            output_disposition=record.get('output_disposition', 'accepted'), data_stage=record.get('data_stage'),
            forwarded=record.get('forwarded', False), proof_refs=tuple(sorted(proofs.items())),
            value_payload_ref=record.get('value_payload_ref'), observation_proof_ref=record.get('observation_proof_ref'),
            payload_status=record.get('payload_status', 'session_only'),
            payload_durability=record.get('payload_durability', 'session_only'))

    def __post_init__(self):
        if (not isinstance(self.record_ref, ObjectRef)
                or self.accepted_use_ref is not None and not isinstance(self.accepted_use_ref, AcceptedUseRef)
                or type(self.forwarded) is not bool or not isinstance(self.proof_refs, tuple) or len(self.proof_refs) > 32
                or any(not isinstance(name, str) or not 0 < len(name) <= 128 or not isinstance(ref, ObjectRef)
                    for name, ref in self.proof_refs)
                or any(ref is not None and not isinstance(ref, ObjectRef)
                    for ref in (self.value_payload_ref, self.observation_proof_ref))
                or any(value is not None and (not isinstance(value, str) or len(value) > 512) for value in (
                    self.value_identity, self.producer_action_id, self.output_name, self.output_role,
                    self.output_disposition, self.data_stage, self.payload_status, self.payload_durability))):
            raise StratboxValueError('evidence.manifest_invalid')


@dataclass(frozen=True, slots=True)
class AcceptancePage:
    stream_id: str
    sequence: int
    commit_id: str
    kind: str
    manifest_ref: ObjectRef
    entries: tuple[EvidenceSummary, ...]
    offset: int
    total: int
    next_cursor: str | None
    complete: bool
    has_more: bool
    scanned: int
    bytes_used: int
    generation: int

    @classmethod
    def from_mapping(cls, page):
        return cls(**{name: page[name] for name in cls.__dataclass_fields__ if name != 'entries'},
            entries=tuple(EvidenceSummary.from_record(record) for record in page['entries']))

    def __post_init__(self):
        if (not isinstance(self.stream_id, str) or not self.stream_id or len(self.stream_id) > 512
                or not isinstance(self.commit_id, str) or not self.commit_id or len(self.commit_id) > 512
                or self.kind not in {'acceptance.committed', 'output.reported'}
                or not isinstance(self.manifest_ref, ObjectRef) or self.manifest_ref.realm != self.stream_id
                or any(type(value) is not int or value < 0 for value in
                    (self.sequence, self.offset, self.total, self.scanned, self.bytes_used, self.generation))
                or self.sequence < 1 or not 0 <= self.offset <= self.total <= 10000
                or not isinstance(self.entries, tuple) or len(self.entries) > self.total - self.offset
                or any(not isinstance(entry, EvidenceSummary) for entry in self.entries)
                or self.next_cursor is not None and (not isinstance(self.next_cursor, str) or not 0 < len(self.next_cursor) <= 4096)
                or type(self.complete) is not bool or type(self.has_more) is not bool
                or self.has_more != (self.next_cursor is not None)
                or self.has_more != (self.offset + len(self.entries) < self.total)
                or self.complete != (self.offset == 0 and not self.has_more)
                or self.scanned < len(self.entries)
                or any(entry.record_ref.realm != self.stream_id or entry.accepted_use_ref is not None
                    and entry.accepted_use_ref.stream_id != self.stream_id for entry in self.entries)):
            raise StratboxValueError('evidence.manifest_invalid')

    @property
    def truncated(self):
        return not self.complete
