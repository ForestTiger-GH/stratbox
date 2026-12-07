"""Restore an explicitly selected accepted occurrence before actual admission."""
from __future__ import annotations

from collections.abc import Mapping
from contextlib import ExitStack
from types import MappingProxyType

from stratbox.actions.model.contracts import canonical_input_refs
from stratbox.core.execution.coordinator.synchronization import outside
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.state_evidence import AcceptedUseRef, AuthorityQuery
from stratbox.shared.errors import StratboxValueError


# The canonical qualifications API admits one finite page of up to 10,000
# claims. Input reference cardinality has its separate 1,000-reference bound.
_QUALIFICATION_WINDOW = 10000
_QUALIFICATION_MAX_BYTES = 1024**3


def canonical_references(task, inputs, run):
    """Only authored input bindings and input guards request restoration."""
    from stratbox.core.execution.graph.expressions import resolve
    found = []
    for name, value in inputs.items():
        port = task.spec.command.inputs.get(name)
        if port is not None:
            found.extend(canonical_input_refs(value, port))
    for guard in getattr(task.spec, 'input_guards', ()):
        found.extend(canonical_input_refs(resolve(run, guard.value), guard.contract))
    refs = tuple(dict.fromkeys(found))
    if len(refs) > 1000:
        raise StratboxValueError('value.input_metadata_limit', context={
            'dimension': 'references', 'current': len(refs), 'limit': 1000,
            'subject': 'canonical_references'})
    return refs


def restore_binding(value, contract, restored, *, max_nodes=10000):
    """Replace graph-container leaves; scientific dataclasses remain opaque."""
    from stratbox.actions.plan.models import CanonicalValueRef
    refs = frozenset(canonical_input_refs(value, contract, max_nodes=max_nodes))
    if not refs:
        return value
    nodes = 0
    def visit(item, depth=0, path='input'):
        nonlocal nodes
        nodes += 1
        if nodes > max_nodes or depth > 64:
            from stratbox.shared.errors.context import safe_reference
            raise StratboxValueError('value.input_metadata_limit', context={
                'dimension': 'nodes' if nodes > max_nodes else 'depth',
                'current': nodes if nodes > max_nodes else depth,
                'limit': max_nodes if nodes > max_nodes else 64,
                'subject': 'restore_binding', 'path': safe_reference(path)})
        if isinstance(item, CanonicalValueRef):
            if item.reference not in restored:
                raise StratboxValueError('evidence.accepted_use_missing')
            return restored[item.reference]
        if isinstance(item, AcceptedUseRef) and item in refs:
            if item not in restored:
                raise StratboxValueError('evidence.accepted_use_missing')
            return restored[item]
        if isinstance(item, Mapping):
            return {key: visit(part, depth + 1, f'{path}.member.{index}')
                for index, (key, part) in enumerate(item.items())}
        if isinstance(item, (tuple, list)):
            return tuple(visit(part, depth + 1, f'{path}.{index}') for index, part in enumerate(item))
        return item
    return visit(value)


def _runtime_record(journal, reference, record, *, claims):
    """Translate verified canonical fields into the existing evidence view."""
    uses = tuple(record.get('source_uses', ()))
    use_set = frozenset(uses)
    trusted = tuple(use for use in record.get('trusted_source_uses', ())
        if use in use_set and journal.authority(AuthorityQuery('source_use', fingerprint(use),
            accepted_use=reference, source_coordinate=use.coordinate, value_identity=reference.value_identity)).authorized)
    certificates = tuple(dict.fromkeys((*record.get('certificate_ids', ()),
        *record.get('trusted_validation_certificates', ()))))
    certificate_set = frozenset(certificates)
    trusted_certificates = tuple(identity for identity in record.get('trusted_validation_certificates', ())
        if identity in certificate_set and journal.authority(AuthorityQuery('validation_certificate', identity,
            accepted_use=reference, value_identity=reference.value_identity)).authorized)
    authority = record.get('producer_authority', 'none')
    components = {}
    component_bindings = tuple(record.get('component_bindings', ()))
    known_sources = {fingerprint(use): use for use in uses}
    known_sources.update((fingerprint(use), use) for component in component_bindings
        for use in component.get('trusted_source_uses', ()))
    for component in component_bindings:
        identity = component['value_identity']
        source_ids = tuple(component.get('source_use_ids', ()))
        source_uses = tuple(known_sources[identity] for identity in source_ids if identity in known_sources)
        trusted_ids = tuple(identity for identity in component.get('trusted_source_use_ids', ())
            if identity in source_ids and journal.authority(AuthorityQuery('source_use', identity,
                accepted_use=reference, value_identity=component['value_identity'])).authorized)
        component_certificates = tuple(dict.fromkeys((*component.get('certificate_ids', ()),
            *component.get('trusted_validation_certificates', ()))))
        component_certificate_set = frozenset(component_certificates)
        component_trusted = tuple(identity for identity in component.get('trusted_validation_certificates', ())
            if identity in component_certificate_set and journal.authority(AuthorityQuery('validation_certificate', identity,
                accepted_use=reference, value_identity=component['value_identity'])).authorized)
        components[identity] = MappingProxyType({'component_identity': identity, 'authority': 'none',
            'source_uses': source_uses, 'source_use_ids': tuple(fingerprint(use) for use in source_uses),
            'trusted_source_uses': tuple(use for use in source_uses if fingerprint(use) in trusted_ids),
            'trusted_source_use_ids': trusted_ids, 'certificate_ids': component_certificates,
            'trusted_validation_certificates': component_trusted, 'validation_certificates': ()})
    return MappingProxyType({**record,
        'id': reference.accepted_value_id, 'accepted_use_ref': reference,
        'origin': (record.get('run_id', ''), record.get('scope_id', ''),
            record.get('command_id', ''), record.get('output_name', '')),
        'value_identity': reference.value_identity, 'produced_by': record.get('producer_action_id', ''),
        'authority': authority, 'basis': tuple(record.get('processing_basis', ())),
        'source_uses': uses, 'source_use_ids': tuple(fingerprint(use) for use in uses),
        'trusted_source_uses': trusted, 'trusted_source_use_ids': tuple(fingerprint(use) for use in trusted),
        'certificate_ids': certificates, 'trusted_validation_certificates': trusted_certificates,
        'validation_certificates': certificates if authority == 'validation' else (),
        'certificate_dependencies': tuple(record.get('certificate_dependencies', ())),
        'components': MappingProxyType(components), 'qualification_claims': tuple(claims)})


def restore_canonical_inputs(journal, task, inputs, run, *, max_bytes, meter):
    """Read exact bodies and proof under a task-local canonical root lease."""
    from stratbox.core.storage.evidence.objects import encode
    refs = canonical_references(task, inputs, run)
    if not refs:
        return inputs, {}, {}, None
    if any(not callable(getattr(journal, name, None)) for name in (
            'accepted_record', 'value_size', 'value', 'qualifications', 'authority', 'pin')):
        raise StratboxValueError('evidence.provider_unsupported')
    remaining = max_bytes
    records, restored, raw_records = {}, {}, {}
    pins = ExitStack()
    try:
        for reference in refs:
            if remaining <= 0:
                raise StratboxValueError('evidence.page_limit')
            record = journal.accepted_record(reference, max_bytes=remaining)
            if record.get('accepted_use_ref') != reference or record.get('value_identity') != reference.value_identity:
                raise StratboxValueError('evidence.accepted_use_invalid')
            remaining -= len(encode(record))
            raw_records[reference] = record
        pins.enter_context(journal.pin(tuple(record['record_ref'] for record in raw_records.values())))
        for reference, record in raw_records.items():
            payload = record.get('value_payload_ref')
            if payload is None or remaining <= 0:
                raise StratboxValueError('evidence.payload_unavailable')
            if payload.size > remaining:
                raise StratboxValueError('evidence.object_limit')
            size = journal.value_size(reference, max_bytes=remaining)
            allowance = min([remaining, *(value for value in (
                meter.remaining('decoded_bytes'), meter.remaining('input_bytes')) if value is not None)])
            if size > allowance:
                raise StratboxValueError('evidence.object_limit')
            meter.charge('decoded_bytes', size)
            value = journal.value(reference, max_bytes=allowance)
            remaining -= size
            page = journal.qualifications(reference, limit=_QUALIFICATION_WINDOW,
                scan_limit=_QUALIFICATION_WINDOW, max_bytes=max(1, min(remaining, _QUALIFICATION_MAX_BYTES)))
            remaining -= page.bytes_used
            restored[reference] = value
            records[reference] = _runtime_record(journal, reference, record, claims=page.claims if page.complete else ())
        expanded = {name: restore_binding(value, task.spec.command.inputs[name], restored)
            if name in task.spec.command.inputs else value for name, value in inputs.items()}
        return expanded, records, restored, pins
    except BaseException:
        pins.close()
        raise


def release_restored_inputs(task, *, condition):
    runtime = task.runtime
    pins, runtime.restored_input_pins = runtime.restored_input_pins, None
    runtime.restored_input_records.clear()
    runtime.restored_input_values.clear()
    if pins is not None:
        with outside(condition):
            pins.close()
