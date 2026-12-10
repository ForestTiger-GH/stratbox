"""Reopen exact retained originals and their qualified HTTP validators."""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass

from stratbox.core.materials.references import provider_scope, provider_scope_id, same_physical_reference
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.materials.acquisition import FetchEvidence, RetainedRepresentation
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
from stratbox.shared.data.processing import SourceStateKey
from stratbox.shared.data.state_evidence import AcceptedUseRef, AuthorityQuery
from stratbox.shared.errors import StratboxRuntimeError, StratboxValueError


@dataclass(frozen=True, slots=True)
class RetainedMaterial:
    reference: ImmutableMaterialRef
    baseline: RetainedRepresentation | None
    accepted_use: AcceptedUseRef
    acquisition: RetainedRepresentation | None = None


def _read_pages(box, keys, horizon):
    cursor = None
    while True:
        page = box.state.read(keys, minimum_applied_through=horizon,
                              limit=1000, max_bytes=8 * 1024**2, cursor=cursor)
        if not page.checkpoint.coverage_complete or page.checkpoint.applied_through < horizon:
            raise StratboxRuntimeError('source_state.canonical_cut_incomplete')
        yield page
        cursor = page.next_cursor
        if cursor is None:
            return


def _unavailable_reason(box, store, reference):
    receipt = box.session.lookup_effect(reference.effect_id) if reference.effect_id else None
    if (receipt is None or receipt.status != 'confirmed'
            or not same_physical_reference(reference, receipt.value)):
        return 'retained_receipt_unconfirmed'
    if not getattr(store, 'immutable_content', False):
        return 'retained_provider_mismatch'
    try:
        if (reference.provider_id != provider_scope_id(store)
                or reference.provider_scope != provider_scope(store, reference.location)):
            return 'retained_provider_mismatch'
        if store.inspect_file(reference.location).identity != reference.identity:
            return 'retained_identity_mismatch'
    except FileNotFoundError:
        return 'retained_file_missing'
    except (OSError, ValueError):
        return 'retained_file_unreadable'
    return None


def _available(box, store, reference):
    return _unavailable_reason(box, store, reference) is None


def _acquisition(box, observation, reference):
    if observation is None or observation.evidence_ref is None or not observation.representation_identity:
        return None
    try:
        proof = box.evidence.read(observation.evidence_ref)
    except StratboxValueError as error:
        if error.code == 'evidence.object_missing':
            return None
        raise
    evidence = proof.get('observation', {}).get('acquisition_evidence')
    use = proof.get('accepted_use_ref')
    if not isinstance(evidence, FetchEvidence) or not isinstance(use, AcceptedUseRef):
        return None
    if (fingerprint(evidence) != observation.evidence_identity
            or evidence.material_identity != reference.identity
            or evidence.representation_identity != observation.representation_identity
            or evidence.retained_effect_id is not None and evidence.retained_effect_id != reference.effect_id):
        return None
    validators = {name: value for name, value in evidence.headers.items() if name in {'etag', 'last-modified'}}
    vary = tuple(sorted({name.strip().lower() for name in evidence.headers.get('vary', '').split(',') if name.strip()}))
    if not box.evidence.authority(AuthorityQuery('acquisition', observation.evidence_identity, use)).authorized:
        return None
    return RetainedRepresentation(reference, observation.representation_identity, validators,
        observation.observed_at, vary, evidence.request_identity, evidence=evidence, evidence_use=use)


def _retained_at_cut(box, store, keys, horizon, failures):
    selected = frozenset(keys)
    candidates, observations = defaultdict(dict), {}
    for page in _read_pages(box, keys, horizon):
        results = {item.accepted_value_id: item for item in page.results}
        for link in page.matching_links:
            if link.key not in selected:
                continue
            result = results[link.accepted_value_id]
            reference = result.retained_reference
            if (result.persistent and result.stage in {'raw', 'original', 'retained'}
                    and isinstance(result.accepted_use_ref, AcceptedUseRef)
                    and isinstance(reference, ImmutableMaterialRef)
                    and reference.identity == link.material_identity):
                candidates[link.key][result.accepted_value_id] = result
        for value in page.observations:
            if value.key not in selected or value.material_identity is None:
                continue
            previous = observations.get(value.key)
            if previous is None or (value.observed_at, value.sequence) > (previous.observed_at, previous.sequence):
                observations[value.key] = value
    for key in keys:
        observation = observations.get(key)
        revisions = sorted(candidates[key].values(), key=lambda item: item.sequence, reverse=True)
        identity = (observation.material_identity if observation is not None else
                    revisions[0].retained_reference.identity if revisions else None)
        checked = set()
        reason = None
        for candidate in revisions:
            compact = candidate.retained_reference
            if compact.identity != identity:
                # When a revision is known, only its bytes may be reopened as
                # the retained original for this issue. Older receipts can
                # still serve a newer observation of exactly the same bytes.
                continue
            if compact.effect_id in checked:
                continue
            checked.add(compact.effect_id)
            unavailable = _unavailable_reason(box, store, compact)
            if unavailable is not None:
                reason = reason or unavailable
                continue
            record = box.evidence.accepted(candidate.accepted_use_ref)
            reference = record.get('retained_reference')
            # The state can resolve an exact representation relation through a
            # different accepted record. Use richer metadata only when it
            # belongs to this occurrence and preserves the same physical seal.
            if not same_physical_reference(compact, reference):
                reference = compact
            acquisition = _acquisition(box, observation, reference)
            baseline = acquisition if acquisition and acquisition.validators and '*' not in acquisition.vary else None
            yield key, RetainedMaterial(reference, baseline, candidate.accepted_use_ref, acquisition)
            break
        else:
            failures[key] = reason or ('retained_file_missing' if identity is not None else
                                       'retained_original_unavailable')


def retained_materials(box, keys, *, failures=None) -> dict[SourceStateKey, RetainedMaterial]:
    """Return physically available originals for exact requested issue/asset keys.

    An empty issue string addresses a rolling publication. Omitted coordinates
    are not wildcard selections. A persistent local original remains usable
    when no admissible conditional HTTP evidence exists.

    The optional failures mapping receives a reason for each unavailable key.
    """
    requested = tuple(keys)
    if any(not isinstance(key, SourceStateKey) for key in requested):
        raise StratboxValueError('source_state.keys_invalid')
    if not requested:
        return {}
    exact = tuple(dict.fromkeys(SourceStateKey(key.source_id, key.issue_id or '', key.asset_id)
                               for key in requested))
    horizon = box.session.journal.checkpoint().tail
    box.state.advance(page_limit=256, max_pages=1000)
    store = box.session.resolve_provider('filestore')
    retained, unavailable = {}, {}
    for offset in range(0, len(exact), 250):
        retained.update(_retained_at_cut(box, store, exact[offset:offset + 250], horizon, unavailable))
    if failures is not None:
        failures.update({key: unavailable[coordinate] for key in requested
                         if (coordinate := SourceStateKey(key.source_id, key.issue_id or '', key.asset_id))
                         in unavailable})
    return {key: retained[coordinate] for key in requested
            if (coordinate := SourceStateKey(key.source_id, key.issue_id or '', key.asset_id)) in retained}
