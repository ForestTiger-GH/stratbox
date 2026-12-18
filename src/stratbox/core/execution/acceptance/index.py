"""Accepted logical uses and provenance-qualified input snapshots.

Content identifies payloads. It is only a search index here; an accepted use
retains the producing occurrence and qualification that actually established it.
"""
from __future__ import annotations

from collections import OrderedDict
from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from datetime import date, time, timedelta
from decimal import Decimal
from enum import Enum
from types import MappingProxyType

from stratbox.actions.plan.models import ValueRef
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.core.execution.acceptance.components import MAX_COMPONENT_LINKS, EvidenceScope, component_view
from stratbox.core.execution.graph.expressions import graph_member
from stratbox.core.execution.state.transitions import is_usable_completion


class AcceptedIndex(OrderedDict):
    """One bounded authority registry with secondary content/origin indexes."""

    def __init__(self, *, max_components=MAX_COMPONENT_LINKS):
        super().__init__()
        self._content, self._origins, self._components = {}, {}, {}
        self.component_count, self.max_components = 0, max_components

    def __setitem__(self, key, record):
        if key != record['id']:
            raise ValueError('Accepted records must be indexed by their logical use')
        previous = self.get(key)
        component_count = self.component_count + len(record.get('components', ())) - (
            len(previous.get('components', ())) if previous is not None else 0)
        if component_count > self.max_components:
            raise ExecutionFailure('value.acceptance_metadata_capacity_exhausted')
        if key in self:
            self.pop(key)
        super().__setitem__(key, record)
        self._content.setdefault(record['value_identity'], set()).add(key)
        self._origins.setdefault(record['origin'], set()).add(key)
        for identity in record.get('components', ()):
            self._components.setdefault(identity, set()).add(key)
        self.component_count = component_count

    def pop(self, key, *default):
        if key not in self:
            return super().pop(key, *default)
        record = super().pop(key)
        for index, identity in ((self._content, record['value_identity']),
                                (self._origins, record['origin'])):
            index[identity].discard(key)
            if not index[identity]:
                del index[identity]
        for identity in record.get('components', ()):
            self._components[identity].discard(key)
            if not self._components[identity]:
                del self._components[identity]
        self.component_count -= len(record.get('components', ()))
        return record

    def clear(self):
        super().clear()
        self._content.clear()
        self._origins.clear()
        self._components.clear()
        self.component_count = 0

    def for_value(self, identity):
        return tuple(self[key] for key in sorted(self._content.get(identity, ())))

    def for_origin(self, origin):
        return tuple(self[key] for key in sorted(self._origins.get(tuple(origin), ())))

    def for_component(self, identity):
        return tuple(component_view(self[key], identity)
            for key in sorted(self._components.get(identity, ())))


def _unique(records):
    return tuple({(record['id'], record.get('component_identity'), record.get('input_path', '')):
        record for record in records}.values())


def _project_records(records, values, value):
    """Keep whole selected values or exact members of the selected subtree."""
    identity, selected, projected = values.identity(value), None, []
    for record in records:
        if identity == record['value_identity']:
            projected.append(record)
            continue
        if selected is None:
            from stratbox.core.execution.values.owned import input_values
            selected = {item_identity for item in input_values((value,))
                if (item_identity := values.identity(item)) is not None}
        if record['value_identity'] in selected:
            projected.append(record)
            continue
        for component in record.get('components', {}):
            if component in selected:
                projected.append(component_view(record, component))
    return _unique(projected)


def _control_literal(value):
    """Bare control values cannot select scientific authority by coincidence."""
    if value is None or isinstance(value, (str, bytes, bool, int, float, Decimal,
                                          date, time, timedelta, Enum)):
        return True
    kind = type(value)
    if any(base.__module__ == 'numpy' and base.__name__ == 'generic' for base in kind.__mro__):
        return True
    return kind.__module__.partition('.')[0] == 'pandas' and kind.__name__ in {'NAType', 'NaTType'}


_UNSET = object()


def _binding_projection(binding, payload, path):
    """Follow structural membership before selecting an accepted occurrence."""
    parts = path.split('.') if path else ()
    for offset, part in enumerate(parts):
        if isinstance(binding, ValueRef):
            root = payload if not binding.path else _UNSET
            return replace(binding, path='.'.join(filter(None,
                (binding.path, '.'.join(parts[offset:]))))), root
        binding = graph_member(binding, part)
        if payload is not _UNSET:
            payload = graph_member(payload, part)
    return binding, payload if isinstance(binding, ValueRef) and not binding.path else _UNSET


def _graph_projection(root, path):
    if root is _UNSET or not path:
        return False
    try:
        for part in path.split('.'):
            root = graph_member(root, part)
    except (KeyError, ExecutionFailure):
        return False
    return True


def _provenance_projection(record, identity):
    """A graph member depends on its parent without inheriting typed proof."""
    return MappingProxyType({**record, 'component_identity': identity, 'authority': 'none',
        'source_uses': (), 'source_use_ids': (), 'trusted_source_uses': (),
        'trusted_source_use_ids': (), 'certificate_ids': (), 'validation_certificates': (),
        'trusted_validation_certificates': (), 'certificate_dependencies': (), 'components': {}})


def _select_records(index, values, run, reference, value, *, projection_root=_UNSET, restored=None,
                    qualification_bindings=None, path=(), exact_only=False):
    """Return committed uses and rejected ambiguous candidates separately."""
    from stratbox.shared.data.state_evidence import AcceptedUseRef
    from stratbox.actions.model.references import CanonicalValueRef

    def selected(records=(), rejected=(), *, exact=False):
        if qualification_bindings is not None and exact and records:
            qualification_bindings[path] = records
        return records, rejected

    forced = isinstance(reference, CanonicalValueRef)
    canonical_path = reference.path if forced else ''
    if forced:
        reference = reference.reference
    if isinstance(reference, AcceptedUseRef):
        # A literal reference in a control port remains a literal. Hydrated
        # body bindings select their exact historical occurrence first.
        if isinstance(value, AcceptedUseRef) and not forced:
            return selected()
        record = (restored or {}).get(reference)
        if (record is None or record.get('accepted_use_ref') != reference
                or record['id'] != reference.accepted_value_id
                or not canonical_path and values.identity(value) != reference.value_identity):
            raise ExecutionFailure('evidence.accepted_use_invalid')
        projected = _project_records((record,), values, value)
        if canonical_path:
            if not projected and (identity := values.identity(value)) is not None:
                projected = (_provenance_projection(record, identity),)
            projected = tuple(MappingProxyType({**item, 'input_path': canonical_path}) for item in projected)
        return selected(projected, exact=True)
    if isinstance(reference, ValueRef):
        seen = set()
        while isinstance(reference, ValueRef):
            key = (reference.task_id, reference.port, reference.path)
            if key in seen or len(seen) >= 100000:
                raise ExecutionFailure('value.input_metadata_limit', context={
                    'dimension': 'reference_chain', 'current': len(seen) + 1,
                    'limit': 100000, 'subject': 'accepted_reference_chain'})
            seen.add(key)
            producer = run.tasks.get(reference.task_id)
            if producer is None:
                return selected()
            use = producer.output_uses.get(reference.port)
            if use is None or use.disposition != 'accepted' or not is_usable_completion(use.outcome):
                return selected()
            record = producer.output_records.get(reference.port)
            if record is not None:
                # A prepared record is private until the mandatory append succeeds.
                committed = index.get(record['id'])
                if committed is None:
                    return selected()
                if exact_only and values.identity(value) == committed['value_identity']:
                    return selected((committed,), exact=True)
                projected = () if exact_only else _project_records((committed,), values, value)
                root = projection_root if projection_root is not _UNSET else getattr(
                    producer, 'outputs', {}).get(reference.port, _UNSET)
                if (not projected and _graph_projection(root, reference.path)
                        and values.identity(root) == committed['value_identity']
                        and (identity := values.identity(value)) is not None):
                    projected = (_provenance_projection(committed, identity),)
                if reference.path:
                    projected = tuple(MappingProxyType({**item, 'input_path': reference.path}) for item in projected)
                return selected(projected, exact=True)
            bindings = (getattr(producer, 'expansion', None) or {}).get('output_bindings', {})
            if reference.port in bindings:
                root = projection_root if projection_root is not _UNSET else getattr(
                    producer, 'outputs', {}).get(reference.port, _UNSET)
                try:
                    reference, projection_root = _binding_projection(bindings[reference.port], root, reference.path)
                except (KeyError, ExecutionFailure):
                    return selected()
                continue
            origins = _unique(record for origin in (use.origins or (use.origin,))
                if is_usable_completion(origin[4]) and origin[5] == 'accepted'
                for record in index.for_origin(origin[:4]))
            if exact_only:
                return selected(tuple(record for record in origins
                    if record['value_identity'] == values.identity(value)), exact=True)
            return selected(_project_records(origins, values, value), exact=True)
        return _select_records(index, values, run, reference, value, projection_root=projection_root,
            restored=restored, qualification_bindings=qualification_bindings, path=path,
            exact_only=exact_only)
    if exact_only:
        return selected()
    if isinstance(reference, Mapping) and isinstance(value, Mapping):
        children = tuple(_select_records(index, values, run, part, value[name], restored=restored,
            qualification_bindings=qualification_bindings, path=(*path, name))
            for name, part in reference.items() if name in value)
    elif isinstance(reference, (tuple, list)) and isinstance(value, (tuple, list)):
        children = tuple(_select_records(index, values, run, part, item, restored=restored,
            qualification_bindings=qualification_bindings, path=(*path, offset))
            for offset, (part, item) in enumerate(zip(reference, value)))
    else:
        if _control_literal(value):
            return selected()
        identity = values.identity(value)
        matches = _unique((*index.for_value(identity), *index.for_component(identity)))
        # Source and certificate evidence can resolve a unique content view.
        # A detached literal does not bind an occurrence for claim reliance.
        return selected(matches) if len(matches) == 1 else selected(rejected=matches)
    return tuple(_unique(record for pair in children for record in pair[side]) for side in (0, 1))



def exact_control_records(index, values, run, reference, value):
    """Select provenance by concrete occurrence, never by equal literal content."""
    return _select_records(index, values, run, reference, value, exact_only=True)[0]


def reference_records(index, values, run, reference, value):
    """Follow the declared reference before considering a literal content match."""
    return _select_records(index, values, run, reference, value)[0]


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
    ambiguous_values: frozenset[str] = frozenset()
    ambiguous_source_uses: frozenset[str] = frozenset()
    ambiguous_certificates: frozenset[str] = frozenset()
    qualification_bindings: Mapping = field(default_factory=dict, repr=False)
    _evidence: EvidenceScope | None = field(default=None, init=False, repr=False, compare=False)

    @property
    def records(self):
        return _unique(record for records in self.inputs.values() for record in records)

    def restrict_to(self, names):
        return replace(self,
            inputs=MappingProxyType({name: self.inputs[name] for name in names if name in self.inputs}),
            value_ids=MappingProxyType({name: self.value_ids[name] for name in names if name in self.value_ids}),
            explicit=self.explicit.intersection(names),
            qualification_bindings=MappingProxyType({name: self.qualification_bindings[name]
                for name in names if name in self.qualification_bindings}))

    @property
    def evidence(self):
        if self._evidence is None:
            object.__setattr__(self, '_evidence', EvidenceScope(self.records))
        return self._evidence

    def single(self, name, identity=None, *, exact_qualification=False):
        candidates = (self.qualification_bindings.get(name, {}).get((), ())
            if exact_qualification else self.inputs.get(name, ()))
        records = tuple(record for record in candidates
            if identity is None or record['value_identity'] == identity)
        return records[0] if len(records) == 1 else None

    def qualification_view(self, record):
        """Expose only the bounded semantic fields represented by work_basis."""
        fields = ('value_identity', 'component_identity', 'produced_by', 'authority', 'basis',
            'source_uses', 'source_use_ids', 'trusted_source_uses', 'trusted_source_use_ids',
            'certificate_ids', 'trusted_validation_certificates', 'validation_certificates',
            'certificate_dependencies')
        return MappingProxyType({name: record[name] for name in fields if name in record})

    def work_basis(self):
        """Describe semantic authority without payloads or occurrence identity.

        Deterministic shared handlers cannot turn invocation IDs into data.
        Source, producer, processing and certificate qualifications remain exact.
        All identities here already belong to sealed accepted metadata.
        """
        def record_basis(record):
            return (record['value_identity'], record.get('component_identity', ''),
                record['authority'], record['produced_by'], tuple(record['basis']),
                tuple(record['source_use_ids']), tuple(record['trusted_source_use_ids']),
                tuple(record.get('certificate_ids', ())),
                tuple(record.get('trusted_validation_certificates', ())),
                tuple(record.get('validation_certificates', ())),
                tuple(record.get('certificate_dependencies', ())),
                tuple(fingerprint(claim) for claim in record.get('qualification_claims', ())))

        def claim_basis(record):
            return (record.get('component_identity', record['value_identity']), tuple(sorted(
                fingerprint((claim.kind, claim.scope, claim.rule, claim.outcome, claim.assumptions))
                for claim in record.get('qualification_claims', ()))))

        qualification_basis = tuple(sorted((name, fingerprint(path), tuple(sorted(map(claim_basis, records))))
            for name, bindings in self.qualification_bindings.items() for path, records in bindings.items()
            if any(record.get('qualification_claims') for record in records)))
        return (
            tuple((name, tuple(sorted(record_basis(record) for record in records)))
                for name, records in sorted(self.inputs.items())),
            tuple(sorted({record_basis(record) for record in self.evidence.records})),
            tuple((name, tuple(sorted(identities))) for name, identities in sorted(self.value_ids.items())),
            tuple(sorted(self.explicit)), tuple(sorted(self.ambiguous_values)),
            tuple(sorted(self.ambiguous_source_uses)), tuple(sorted(self.ambiguous_certificates)),
            qualification_basis)

    def verify(self, value, *, field=None, authorities=None, persistent=None, accepted_use_ref=None,
               value_identity=None):
        identity = fingerprint(value)
        evidence = self.evidence
        if value_identity is not None:
            selected = evidence.select(value_identity)
            if selected is not None:
                evidence = selected
            elif self.records:
                return False
        if field is None:
            if identity in self.ambiguous_values:
                return False
            names = tuple(name for name, identities in self.value_ids.items() if identity in identities)
            related = _unique(record for name in names for record in self.inputs.get(name, ())
                if identity in {record['value_identity'], record.get('component_identity')}
                and (value_identity is None or value_identity == record.get('component_identity', record['value_identity'])))
            if related:
                return (all(authorities is None or record['authority'] in authorities for record in related)
                    and (accepted_use_ref is None or any(record.get('accepted_use_ref') == accepted_use_ref
                        for record in related)))
            if self.explicit.intersection(names):
                return False
        else:
            blocked = self.ambiguous_source_uses if field == 'trusted_source_use_ids' else self.ambiguous_certificates
            if identity in blocked:
                return False
            if field == 'trusted_source_use_ids':
                if identity in evidence.sources:
                    return evidence.sources[identity][1] and (accepted_use_ref is None or any(
                        record.get('accepted_use_ref') == accepted_use_ref and identity in record['trusted_source_use_ids']
                        for record in evidence.records))
            elif identity in evidence.certificates:
                return evidence.certificates[identity] and (accepted_use_ref is None or any(
                    record.get('accepted_use_ref') == accepted_use_ref
                    and identity in record.get('trusted_validation_certificates', ())
                    for record in evidence.records))
        # A detached value cannot choose a historical producing occurrence by
        # content equality. Persistent lookup always carries an exact use.
        return bool(persistent and accepted_use_ref is not None and persistent(value, accepted_use_ref))


def snapshot_inputs(index, values, run, task, inputs=None):
    from stratbox.core.execution.values.owned import input_values
    inputs = task.owned_inputs if inputs is None else inputs
    references = task.spec.inputs
    selected, identities, qualification_bindings, explicit, rejected = {}, {}, {}, set(), []
    for name, value in (inputs or {}).items():
        reference = references.get(name, value)
        bindings = {}
        selected[name], ambiguous = _select_records(index, values, run, reference, value,
            restored=getattr(task, 'restored_input_records', {}), qualification_bindings=bindings)
        qualification_bindings[name] = MappingProxyType(bindings)
        rejected.extend(ambiguous)
        embedded = _retained_evidence(value)
        embedded_ids = tuple(fingerprint(item) for item in embedded)
        selected[name] = _unique((*selected[name], *(record for identity in embedded_ids
            for record in index.for_value(identity))))
        identities[name] = frozenset((*embedded_ids, *(identity for item in input_values((value,))
            if (identity := values.identity(item)) is not None)))
        if _has_reference(reference):
            explicit.add(name)
    return AcceptedSnapshot(MappingProxyType(selected), MappingProxyType(identities), frozenset(explicit),
        frozenset(record.get('component_identity', record['value_identity']) for record in rejected),
        frozenset(identity for record in rejected for identity in record.get('source_use_ids', ())),
        frozenset(identity for record in rejected for identity in record.get('certificate_ids', ())),
        MappingProxyType(qualification_bindings))
