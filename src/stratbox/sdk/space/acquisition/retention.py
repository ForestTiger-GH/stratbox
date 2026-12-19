"""Reconcile managed publication pins against the shared acquisition journal."""
from __future__ import annotations

from contextlib import contextmanager
from dataclasses import asdict, dataclass

from stratbox.core.materials.references import same_physical_reference
from stratbox.core.runtime.http_access import HttpOffer
from stratbox.core.storage.space import observations
from stratbox.sdk.analytical._retained import _unavailable_reason, retained_materials
from stratbox.sdk.space.session import current_run
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
from stratbox.shared.data.processing import SourceStateKey


# Reuse the established acquisition profile of managed workbook collections.
# Never import another task's accepted uses, even for an equal byte identity.
_WORKSPACE = '.stratbox/jobs/cbr_originals'


@contextmanager
def owner(space):
    """The enclosing space holds the writer lease. Never acquire a second job profile here."""
    from stratbox.sdk.analytical.workspace import AnalyticalWorkspace
    run = current_run(space)
    workspace = space.store.directory(_WORKSPACE)
    space.store.directory(_WORKSPACE + '/retained')
    space.store.directory(_WORKSPACE + '/profile')
    with space._scope.lease():
        job = AnalyticalWorkspace(workspace.parent, output_root=workspace.parent,
            mode=space.mode, settings=space._settings, limits=space._limits,
            providers=space._providers(), parallelism=space.parallelism, space=space)
        with job._profile(workspace, (), observer=space._observer(run.observe) if run else None) as profile:
            box = profile.box
            box._space_acquisition = True
            if run is not None:
                box._managed_run = run
            try:
                yield box
            finally:
                if run is not None:
                    del box._managed_run


def validation_pin(space, ref):
    """Inventory reads no provider and never opens a journal or updates SQLite."""
    pointer = observations.lookup(space.store, ref)
    return ref, pointer[0] if pointer else ''


def _matches(candidate, ref):
    return (candidate is not None and candidate.reference.identity.sha256 == ref.sha256
            and candidate.reference.identity.size == ref.size)


def _pointer(ref, key, candidate):
    if not _matches(candidate, ref) or candidate.acquisition is None:
        return None
    proof = candidate.acquisition
    evidence = proof.evidence
    material = candidate.reference
    return dict(version=1, space=ref.space_id, member=ref.key, target=ref.metadata['target'],
        issue=ref.metadata['issue'], slot=ref.metadata['slot'], sha256=ref.sha256, size=ref.size,
        source=key.source_id, publication_issue=key.issue_id, asset=key.asset_id, resource='asset',
        format=ref.metadata.get('format', ref.member.rsplit('.', 1)[-1]),
        effect=material.effect_id, provider_scope=material.provider_scope,
        accepted_use=asdict(candidate.accepted_use), evidence_use=asdict(proof.evidence_use),
        evidence=fingerprint(evidence), request=evidence.request_identity,
        representation=proof.representation_identity, validators=fingerprint(proof.validators),
        vary=list(proof.vary), http_status=evidence.status_code,
        received_at=ref.metadata.get('received_at'), observed_at=evidence.observed_at.isoformat(),
        **{name: getattr(evidence, name, None) for name in (
            'route_kind', 'route_policy_identity', 'effective_headers_identity', 'resource_identity',
            'scope_identity', 'actual_target_identity', 'logical_target_identity')})


def reconcile(space, ref, key, candidate):
    """A journal replay can repair a lost pointer, never a conflicting space member."""
    doc = _pointer(ref, key, candidate)
    if doc is None or space.store.probe(ref) not in {'ready', 'restorable'}:
        return None
    current = observations.lookup(space.store, ref)
    if current and current[1] == doc:
        return current[0]
    return observations.record(space.store, ref, doc)


def reusable(candidate):
    # A borrowed, unscoped network adapter can establish a fresh read but
    # cannot authorize use of another lease's validators. Core checks that
    # the current route, request and stable scope still match the old proof.
    return candidate.baseline is not None and bool(getattr(candidate.baseline.evidence, 'scope_identity', None))


def _baseline(space, box, key, pin, fmt):
    if pin is None:
        return None
    ref, _ = pin
    if (ref.space_id != space.space_id or ref.role != 'originals'
            or key.source_id not in {ref.metadata['target'], ref.metadata['publication_id']}
            or key.issue_id and key.issue_id != ref.metadata['issue']
            or fmt and fmt != 'unknown' and fmt != ref.member.rsplit('.', 1)[-1]):
        return None
    candidate = retained_materials(box, (key,)).get(key)
    if not _matches(candidate, ref) or not reusable(candidate):
        return None
    if reconcile(space, ref, key, candidate):
        return candidate.baseline
    return None


@dataclass
class Transfer:
    """One selected resource. An index never receives the attachment's baseline."""
    space: object
    box: object
    retain: bool
    pin: tuple | None
    key: SourceStateKey | None = None
    proof: object = None
    evidence: object = None
    path: object = None

    def binding(self, source, issue, asset, fmt):
        self.key = key = SourceStateKey(source, issue, asset)
        binding = {}
        if self.retain:
            destination = 'cbr-originals/' + source if not issue and asset == 'main' else 'assets/' + key.identity
            binding['destination'] = self.space.store.checked(_WORKSPACE + '/retained/' + destination).as_posix()
        baseline = _baseline(self.space, self.box, key, self.pin, fmt)
        if baseline is not None:
            binding['retained'] = baseline
        return binding

    def placement(self):
        if self.retain and HttpOffer.snapshot(self.box.session.resolve_provider('http')).streamed:
            return 'staged'
        return 'buffered'

    def verify(self, carrier, evidence):
        self.evidence = evidence
        if not isinstance(carrier, ImmutableMaterialRef):
            if self.retain or evidence.status_code == 304:
                raise ValueError('Missing retained carrier.')
            return
        store = self.box.session.resolve_provider('filestore')
        reason = _unavailable_reason(self.box, store, carrier)
        if reason:
            raise ValueError(reason)
        found = retained_materials(self.box, (self.key,)).get(self.key)
        if not found or not same_physical_reference(found.reference, carrier):
            raise ValueError('Unconfirmed acquisition material.')
        if found.acquisition is None:
            # Fresh bodies without an independent observation (e.g. a read-only
            # form POST) can be retained using their accepted physical seal.
            # They cannot authorize conditional reuse or issue an observation pin.
            if evidence.status_code != 200 or evidence not in found.reference.lineage:
                raise ValueError('Unconfirmed acquisition observation.')
        elif fingerprint(found.acquisition.evidence) != fingerprint(evidence):
            raise ValueError('Unconfirmed acquisition observation.')
        self.path = store.checked_file_path(carrier.location)
        self.proof = found if found.acquisition is not None else None

    def publish(self, ref):
        """Called only after capture and physical verification of the confirmed member."""
        if self.proof and ref is not None:
            return reconcile(self.space, ref, self.key, self.proof)
        return None


def audit(space, *, apply=False):
    """Dry inventory is read-only. Rebuilding the index reads only this space's owner journal."""
    refs = tuple(r for r in space.store.list('originals') if r.member.startswith('source.'))
    before = observations.installed(space.store)
    def report():
        return dict(originals=len(refs), installed=observations.installed(space.store),
                    indexed=sum(observations.lookup(space.store, r) is not None for r in refs))
    if not apply:
        return report()
    observations.install(space.store)
    repaired = 0
    if refs and space.store.checked(_WORKSPACE + '/profile').is_dir():
        with owner(space) as box:
            keys = {}
            for ref in refs:
                meta = ref.metadata
                target = meta['target']
                spec = box.sources.descriptor(target)
                if spec.delivery_mode == 'fixed_url':
                    options = (SourceStateKey(target, '', 'main'),)
                else:
                    # A physical feed slot may use a different key from the
                    # series' accepted publisher entry (e.g. form 101).
                    options = tuple(dict.fromkeys((
                        SourceStateKey(target, meta['issue'], 'main'),
                        SourceStateKey(target, meta['issue'], meta['asset_id']),
                        SourceStateKey(meta['publication_id'], meta['issue'], meta['asset_id']))))
                keys[ref.key] = options
            candidates = retained_materials(box, (key for group in keys.values() for key in group))
            for ref in refs:
                matches = [key for key in keys[ref.key] if _matches(candidates.get(key), ref)
                           and candidates[key].acquisition]
                if len(matches) != 1:
                    continue
                key, = matches
                old = validation_pin(space, ref)[1]
                updated = reconcile(space, ref, key, candidates[key])
                repaired += bool(updated and old != updated)
    return dict(report(), created=not before, repaired=repaired)
