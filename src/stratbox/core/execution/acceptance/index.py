"""Accepted logical uses and provenance-qualified input snapshots.

Content identifies payloads. It is only a search index here; an accepted use
retains the producing occurrence and qualification that actually established it.
"""
from __future__ import annotations

from collections import OrderedDict
from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from stratbox.actions.plan.models import ValueRef
from stratbox.shared.data.codecs.identity import fingerprint


class AcceptedIndex(OrderedDict):
    """One bounded authority registry with secondary content/origin indexes."""

    def __init__(self):
        super().__init__()
        self._content, self._origins = {}, {}

    def __setitem__(self, key, record):
        if key != record['id']:
            raise ValueError('Accepted records must be indexed by their logical use')
        if key in self:
            self.pop(key)
        super().__setitem__(key, record)
        self._content.setdefault(record['value_identity'], set()).add(key)
        self._origins.setdefault(record['origin'], set()).add(key)

    def pop(self, key, *default):
        if key not in self:
            return super().pop(key, *default)
        record = super().pop(key)
        for index, identity in ((self._content, record['value_identity']),
                                (self._origins, record['origin'])):
            index[identity].discard(key)
            if not index[identity]:
                del index[identity]
        return record

    def clear(self):
        super().clear()
        self._content.clear()
        self._origins.clear()

    def for_value(self, identity):
        return tuple(self[key] for key in sorted(self._content.get(identity, ())))

    def for_origin(self, origin):
        return tuple(self[key] for key in sorted(self._origins.get(tuple(origin), ())))


def _unique(records):
    return tuple({record['id']: record for record in records}.values())


def reference_records(index, values, run, reference, value):
    """Follow the declared reference before considering a literal content match."""
    if isinstance(reference, ValueRef):
        producer = run.tasks.get(reference.task_id)
        if producer is None:
            return ()
        use = producer.output_uses.get(reference.port)
        if use is None or use.disposition != 'accepted' or use.outcome not in {'succeeded', 'partial'}:
            return ()
        record = producer.output_records.get(reference.port)
        if record is not None:
            # A prepared record is private until the mandatory append succeeds.
            committed = index.get(record['id'])
            return (committed,) if committed is not None else ()
        return _unique(record for origin in (use.origins or (use.origin,))
            if origin[4] in {'succeeded', 'partial'} and origin[5] == 'accepted'
            for record in index.for_origin(origin[:4]))
    if isinstance(reference, Mapping) and isinstance(value, Mapping):
        return _unique(record for name, part in reference.items() if name in value
            for record in reference_records(index, values, run, part, value[name]))
    if isinstance(reference, (tuple, list)) and isinstance(value, (tuple, list)):
        return _unique(record for part, item in zip(reference, value)
            for record in reference_records(index, values, run, part, item))
    matches = index.for_value(values.identity(value))
    # A detached value without its input reference cannot choose between
    # several equal payloads with different logical producing occurrences.
    return matches if len(matches) == 1 else ()


def record_for_reference(index, values, run, reference, value):
    identity = values.identity(value)
    records = tuple(record for record in reference_records(index, values, run, reference, value)
        if record['value_identity'] == identity)
    return records[0] if len(records) == 1 else None


def _has_reference(value):
    if isinstance(value, ValueRef):
        return True
    parts = value.values() if isinstance(value, Mapping) else value if isinstance(value, (tuple, list)) else ()
    return any(_has_reference(part) for part in parts)


def _retained_evidence(value):
    """Expose only the exact acquisition witness carried by a retained request.

    Materials separately verifies the confirmed retention receipt, readable
    bytes, request identity and validators before sending conditional headers.
    This selector supplies its accepted acquisition witness, not source claims.
    """
    from stratbox.shared.data.materials.acquisition import RetainedRepresentation, FetchEvidence
    if not isinstance(value, RetainedRepresentation):
        return ()
    evidence = value.evidence
    if evidence is None:
        evidence = next((item for item in reversed(value.reference.lineage)
            if isinstance(item, FetchEvidence)), None)
    if (not isinstance(evidence, FetchEvidence)
            or evidence.material_identity != value.reference.identity
            or evidence.representation_identity != value.representation_identity):
        return ()
    return (evidence,)


@dataclass(frozen=True, slots=True)
class AcceptedSnapshot:
    """Immutable authority selected for a task's actual bound input uses."""

    inputs: Mapping
    value_ids: Mapping
    explicit: frozenset[str]

    @property
    def records(self):
        return _unique(record for records in self.inputs.values() for record in records)

    def single(self, name, identity=None):
        records = tuple(record for record in self.inputs.get(name, ())
            if identity is None or record['value_identity'] == identity)
        return records[0] if len(records) == 1 else None

    def verify(self, value, *, field=None, authorities=None, persistent=None):
        identity = fingerprint(value)
        if field is None:
            names = tuple(name for name, identities in self.value_ids.items() if identity in identities)
            related = _unique(record for name in names for record in self.inputs.get(name, ())
                if record['value_identity'] == identity)
            if related:
                return all(authorities is None or record['authority'] in authorities for record in related)
            if self.explicit.intersection(names):
                return False
        else:
            declared = 'source_use_ids' if field == 'trusted_source_use_ids' else 'certificate_ids'
            related = tuple(record for record in self.records if identity in record.get(declared, ()))
            if related:
                # Propagated certificates retain their accepted validation
                # witness without promoting the deriving command to a validator.
                trusted = 'trusted_validation_certificates' if field == 'validation_certificates' else field
                return all(identity in record.get(trusted, ()) for record in related)
        return bool(persistent and persistent(identity))


def snapshot_inputs(index, values, run, task, inputs=None):
    from stratbox.core.execution.values.owned import input_values
    inputs = task.owned_inputs if inputs is None else inputs
    references = task.spec.inputs
    selected, identities, explicit = {}, {}, set()
    for name, value in (inputs or {}).items():
        reference = references.get(name, value)
        selected[name] = reference_records(index, values, run, reference, value)
        embedded = _retained_evidence(value)
        embedded_ids = tuple(fingerprint(item) for item in embedded)
        selected[name] = _unique((*selected[name], *(record for identity in embedded_ids
            for record in index.for_value(identity))))
        identities[name] = frozenset((*embedded_ids, *(identity for item in input_values((value,))
            if (identity := values.identity(item)) is not None)))
        if _has_reference(reference):
            explicit.add(name)
    return AcceptedSnapshot(MappingProxyType(selected), MappingProxyType(identities), frozenset(explicit))
