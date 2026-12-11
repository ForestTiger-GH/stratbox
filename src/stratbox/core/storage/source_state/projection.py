"""Replay committed accepted uses once and index their compact source links."""
from __future__ import annotations

from collections import defaultdict
from collections.abc import Mapping
from dataclasses import replace

from stratbox.core.storage.source_state.errors import SourceStateCapacityExceeded
from stratbox.core.storage.source_state.ports import ProjectionBatch, encode, merge_observation, observation_id
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.models import SnapshotRef
from stratbox.shared.data.journal import JournalPage
from stratbox.shared.data.materials.acquisition import FetchEvidence, ReadEvidence
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
from stratbox.shared.data.processing import AcceptedUseSummary, SourceLink, SourceObservation, SourceStateKey
from stratbox.shared.data.source_context import SourceCoordinate, SourceUse
from stratbox.shared.data.state_evidence import AcceptedUseRef, ObjectRef
from stratbox.shared.errors import StratboxValueError


_OUTPUT_AUTHORITIES = frozenset({'none', 'acquisition', 'delivered_acquisition',
    'identification', 'inspection', 'validation', 'retention'})


def _output_authority(data):
    if (type(data.get('output_authority_epoch')) is not int or data['output_authority_epoch'] != 2
            or data.get('producer_authority') not in _OUTPUT_AUTHORITIES
            or not isinstance(data.get('producer_action_id'), str) or not data['producer_action_id']):
        raise StratboxValueError('source_state.output_authority_invalid')
    return data['producer_authority']


def _identities(values):
    values = tuple(values)
    if len(values) > 10000 or any(not isinstance(value, str) or not 0 < len(value) <= 8192 for value in values):
        raise StratboxValueError('source_state.manifest_invalid')
    return values


def _compact_reference(reference):
    if isinstance(reference, ImmutableMaterialRef):
        metadata = {key: value for key, value in reference.metadata.items()
            if key in {'source_id', 'issue_id', 'asset_id', 'media_type', 'charset'}
            and (value is None or isinstance(value, (str, int, bool)))}
        return replace(reference, lineage=(), source_uses=(), assessment=None, metadata=metadata)
    return reference if isinstance(reference, SnapshotRef) else None


def normalize_observation(data, fact, evidence_ref=None):
    if isinstance(data, SourceObservation):
        return replace(data, sequence=fact.sequence, retained_reference=_compact_reference(data.retained_reference))
    if not isinstance(data, Mapping) or not data.get('source_id') or not data.get('evidence_identity'):
        return None
    evidence = data.get('acquisition_evidence')
    if evidence is not None and (not isinstance(evidence, (FetchEvidence, ReadEvidence))
            or evidence.material_identity != data.get('material_identity')
            or fingerprint(evidence) != data['evidence_identity']):
        raise StratboxValueError('source_state.acquisition_binding_invalid')
    return SourceObservation(SourceStateKey(data['source_id'], data.get('issue_id') or '', data.get('asset_id')),
        data.get('observation_id') or fact.run_id, data.get('observed_at') or fact.occurred_at,
        data.get('comparison_scope', 'unspecified'), data['evidence_identity'], data.get('material_identity'),
        data.get('representation_identity'), _compact_reference(data.get('retained_reference')), fact.sequence,
        data.get('evidence_ref') or evidence_ref)


def _resolved_records(evidence, fact):
    if fact.kind == 'acceptance.committed':
        if evidence is None or not hasattr(evidence, 'acceptance_records'):
            raise StratboxValueError('source_state.manifest_resolver_required')
        for value in evidence.acceptance_records(fact):
            if hasattr(value, 'data'):
                yield value.data, value
            elif isinstance(value, Mapping):
                if isinstance(value.get('data'), Mapping):
                    yield value['data'], replace(fact, data=value['data'],
                        output_name=value.get('output_name'), command_id=value.get('command_id') or fact.command_id)
                else:
                    yield value, fact
            else:
                raise StratboxValueError('source_state.manifest_invalid')
    elif fact.kind == 'source.observed':
        resolved = evidence.resolve_fact(fact) if evidence is not None and hasattr(evidence, 'resolve_fact') else fact
        data = resolved.data if hasattr(resolved, 'data') else resolved
        yield data, fact
    elif fact.kind == 'output.accepted':
        # This event belongs to the retired storage epoch. Reading it as a new
        # atomic commitment could manufacture authority from a loose fact.
        raise StratboxValueError('source_state.acceptance_event_required')


def project_page(page, evidence=None, *, max_records=100000, max_bytes=64 * 1024 * 1024):
    if not isinstance(page, JournalPage) or page.filters:
        raise StratboxValueError('source_state.unfiltered_page_required')
    if any(type(value) is not int or value < 1 for value in (max_records, max_bytes)):
        raise StratboxValueError('source_state.limits_invalid')
    results, links, observations, coordinates, representations, retired = [], [], {}, {}, [], []
    used_bytes = 0
    def admit(value):
        nonlocal used_bytes
        required = len(encode(value).encode())
        if used_bytes + required > max_bytes:
            raise SourceStateCapacityExceeded('projection_bytes', current=used_bytes, required=required, limit=max_bytes)
        used_bytes += required
        count = len(results) + len(links) + len(observations) + len(coordinates) + len(representations) + len(retired)
        if count > max_records:
            raise SourceStateCapacityExceeded('projection_records', current=count - 1, required=1, limit=max_records)
    def add_observation(value):
        identity = observation_id(value)
        observations[identity] = merge_observation(observations[identity], value) if identity in observations else value
        admit(value)
    for fact in page.facts:
        if fact.kind == 'accepted.retired':
            if evidence is None or not hasattr(evidence, 'retirement_records'):
                raise StratboxValueError('source_state.manifest_resolver_required')
            for reference in evidence.retirement_records(fact):
                if not isinstance(reference, AcceptedUseRef) or reference.stream_id != page.stream_id:
                    raise StratboxValueError('source_state.manifest_invalid')
                retired.append((reference, fact.sequence))
                admit(reference)
            continue
        for data, record_fact in _resolved_records(evidence, fact):
            if not isinstance(data, Mapping):
                raise StratboxValueError('source_state.manifest_invalid')
            manifest_ref = (data.get('record_ref') or data.get('manifest_ref')
                or fact.data.get('manifest_ref') or fact.data.get('details_ref'))
            if fact.kind == 'source.observed':
                observation = normalize_observation(data, fact, data.get('observation_proof_ref') or manifest_ref)
                if observation is not None:
                    add_observation(observation)
                continue
            if data.get('forwarded') is True:
                continue
            if (data.get('output_disposition', 'accepted') != 'accepted' or data.get('output_role') == 'diagnostic'):
                continue
            if not data.get('accepted_value_id') or not data.get('value_identity'):
                record_ref = data.get('record_ref')
                # A successful group may also report a native session carrier
                # with no portable identity. Its verified output.record is
                # retained group metadata, not a canonical accepted use.
                if (isinstance(record_ref, ObjectRef) and record_ref.kind == 'output.record'
                        and data.get('payload_status') == 'session_only'
                        and data.get('payload_durability') in {None, 'session_only'}
                        and data.get('output_disposition') == 'accepted'
                        and data.get('producer_outcome') in {'succeeded', 'partial'}
                        and type(data.get('output_authority_epoch')) is int
                        and data['output_authority_epoch'] == 2
                        and isinstance(data.get('value_kind'), str) and data['value_kind']
                        and all(data.get(name) is None for name in ('accepted_value_id',
                            'value_identity', 'accepted_use_ref', 'value_payload_ref'))):
                    continue
                raise StratboxValueError('source_state.manifest_invalid')
            authority = _output_authority(data)
            proof_identity = data.get('observation', {}).get('evidence_identity') if isinstance(data.get('observation'), Mapping) else None
            proof_ref = data.get('observation_proof_ref') or (manifest_ref if data.get('acquisition_evidence_id') == proof_identity else None)
            observation = normalize_observation(data.get('observation'), fact, proof_ref)
            if observation is not None:
                add_observation(replace(observation, retained_reference=None))
            uses = tuple(data.get('source_uses', ()))
            if any(not isinstance(use, SourceUse) for use in uses):
                raise StratboxValueError('source_state.manifest_invalid')
            if not uses and data.get('source_id'):
                uses = (SourceUse(SourceCoordinate(data['source_id'], issue_id=data.get('issue_id') or None,
                    asset_id=data.get('asset_id'))),)
            accepted_id = data['accepted_value_id']
            material_coordinates = tuple(sorted({fingerprint(use.coordinate) for use in uses
                if use.coordinate.material_identity is not None}))
            result_links, slots = [], defaultdict(int)
            for ordinal, use in enumerate(uses):
                coordinate = use.coordinate
                coordinate_id = fingerprint(coordinate)
                if coordinate_id not in coordinates:
                    coordinates[coordinate_id] = coordinate
                    admit(coordinate)
                key = SourceStateKey(coordinate.source_id, coordinate.issue_id or '', coordinate.asset_id) if coordinate.source_id else None
                slot_key = (key or coordinate_id, use.input_role, use.qualification)
                slot, slots[slot_key] = slots[slot_key], slots[slot_key] + 1
                source_use_id = fingerprint(use)
                result_links.append(SourceLink(accepted_id, fingerprint((accepted_id, ordinal, source_use_id)),
                    key, source_use_id, fact.sequence, coordinate_id, use.input_role, use.qualification,
                    use.evidence_ref, coordinate.material_identity, ordinal, slot))
                admit(result_links[-1])
            reference = _compact_reference(data.get('retained_reference')) if data.get('persistent') is True else None
            dependencies = tuple(dict.fromkeys((*_identities(data.get('certificate_dependencies', ())),
                *(_identities(data.get('certificate_ids', ())) if authority == 'validation' else ()))))
            assessment = data.get('assessment')
            effects = _identities(data.get('effect_ids', ()))
            summary = AcceptedUseSummary(
                accepted_value_id=accepted_id, value_identity=data['value_identity'], stage=data.get('data_stage'),
                action_id=data.get('action_id') or data['producer_action_id'],
                basis_identity=fingerprint(_identities(data.get('processing_basis', ()))),
                accepted_at=data.get('accepted_at') or fact.occurred_at, sequence=fact.sequence,
                source_link_count=len(result_links), manifest_ref=manifest_ref, accepted_use_ref=data.get('accepted_use_ref'),
                assessment_ref=data.get('assessment_ref') or (manifest_ref if isinstance(assessment, Assessment) else None),
                assessment_complete=assessment.complete if isinstance(assessment, Assessment) else None,
                retained_reference=reference, persistent=reference is not None,
                selection_identity=data.get('selection_identity'), observation_ref=data.get('observation_ref'),
                material_basis_identity=fingerprint(material_coordinates), material_count=len(material_coordinates),
                effect_ids=effects[:16], effect_count=len(effects), effects_complete=len(effects) <= 16,
                destination_identity=data.get('destination_identity'), certificate_count=len(dependencies),
                certificate_ref=manifest_ref if dependencies else None,
                represents_value_identity=reference.identity if isinstance(reference, SnapshotRef) else data.get('represents_value_identity'),
                represents_accepted_id=data.get('represents_accepted_id'), restore_via=data.get('restore_via'),
                output_name=data.get('output_name') or record_fact.output_name, output_role=data.get('output_role', 'data'),
                value_payload_ref=data.get('value_payload_ref'), payload_status=data.get('payload_status', 'session_only'),
                payload_durability=data.get('payload_durability', 'session_only'))
            results.append(summary)
            links.extend(result_links)
            admit(summary)
            # A relation targets an accepted use explicitly. A matching value hash
            # alone is deliberately insufficient to create a reusable entrance.
            target = getattr(reference, 'accepted_value_id', None) or data.get('represents_accepted_id')
            if target:
                representations.append((fingerprint((accepted_id, target, reference)), accepted_id, target,
                    reference, fact.sequence, data.get('represents_value_identity')))
                admit(representations[-1])
    return ProjectionBatch(tuple(results), tuple(links), tuple(observations.values()), tuple(coordinates.items()), tuple(representations), tuple(retired))


class SourceStateIndex:
    def __init__(self, store, *, consumer_id='source-state'):
        self.store, self.consumer_id = store, consumer_id

    def advance(self, journal, *, evidence, reconcile_capacity, max_pages=10, page_limit=1000,
                through=None, check_cancelled=None):
        if type(max_pages) is not int or not 1 <= max_pages <= 1000 or type(page_limit) is not int or not 1 <= page_limit <= 10000:
            raise StratboxValueError('source_state.advance_limit_invalid')
        head = journal.checkpoint()
        if through is not None and (type(through) is not int or not 0 <= through <= head.tail):
            raise StratboxValueError('source_state.horizon_invalid')
        checkpoint = self.store.checkpoint(head.stream_id)
        applied = checkpoint.applied_through if checkpoint else 0
        if head.retained_after > applied:
            raise StratboxValueError('source_state.history_missing')
        cursor = journal.register_consumer(self.consumer_id, after=head.consumers.get(self.consumer_id, applied))
        if cursor > applied:
            raise StratboxValueError('source_state.acknowledgement_ahead')
        for _ in range(max_pages):
            if check_cancelled is not None:
                check_cancelled()
            if through is not None and cursor >= through:
                break
            limit = page_limit if through is None else min(page_limit, through - cursor)
            page = journal.read_page(after=cursor, limit=limit, scan_limit=limit)
            batch = project_page(page, evidence)
            checkpoint = self.store.apply_page(page, batch)
            cursor = journal.acknowledge(self.consumer_id, page)
            if self.consumer_id == 'source-state':
                reconcile_capacity(self.store.projection_capacity(head.stream_id))
            if not page.has_more:
                break
        return checkpoint
