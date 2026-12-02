"""Explicit immutable dependency restoration with its own durable occurrence."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError

from dataclasses import replace
import json
from pathlib import Path

from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
from stratbox.shared.data.datasets.models import SnapshotRef
from stratbox.shared.data.codecs.portable import restore_tree
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.identity import ByteIdentity
from stratbox.core.storage.streams import open_provider, scan_identity, copy_stream
from stratbox.core.recovery.contracts import RecoveryLimits
from stratbox.core.recovery.verification import validate_recovery_package
from stratbox.core.recovery.io import _relative
from stratbox.core.storage.checkpoints import file_identity as _file_identity


def restore_recovery_artifacts(directory, *, providers, state_directory, occurrence_id, limits=None, admitted_types=None, payload_codecs=None):
    """Fulfil backed-up immutable dependencies in their original provider scopes.

    ``occurrence_id`` is explicit authorization for this restoration occurrence.
    A separate durable ledger records it; the original historical effect ledger
    is untouched. Unknown restoration attempts may replay only the qualified
    immutable create-if-absent operation. Named delivery destinations are absent
    from this protocol and require their ordinary explicit repair operation.
    """
    from stratbox.core.effects.contracts import EffectScope
    from stratbox.core.effects.execution import EffectOwner
    from stratbox.core.effects.state import FileEffectState
    from stratbox.core.observability.diagnostics import diagnostic_for, normalize_exception
    from stratbox.core.materials.references import provider_scope
    if not isinstance(occurrence_id, str) or not occurrence_id or len(occurrence_id) > 1024:
        raise StratboxValueError('recovery.occurrence_required')
    root, limits = Path(directory).resolve(), limits or RecoveryLimits()
    manifest = validate_recovery_package(root, limits=limits, admitted_types=admitted_types,payload_codecs=payload_codecs)
    ledger = FileEffectState(state_directory)
    effects = EffectOwner(lambda: ledger, capacity=256)
    restored = existing = count = size = 0
    with (root / 'dependencies.jsonl').open('rb') as index:
        while raw := index.readline(1024**2 + 1):
            count += 1; size += len(raw)
            if len(raw) > 1024**2 or count > limits.max_files or size > limits.max_index_bytes:
                raise StratboxValueError('recovery.dependency_index_limit')
            item = json.loads(raw)
            reference = restore_tree(item['reference'])
            expected = ByteIdentity(item['sha256'], item['size'])
            incoming = _relative(root, item['path'])
            if _file_identity(incoming, limits.max_file_bytes) != expected:
                raise StratboxValueError('recovery.dependency_identity_conflict')
            dataset_provider = None
            if isinstance(reference, ImmutableMaterialRef):
                provider = providers.get('filestore')
                if (provider is None or reference.provider_scope != provider_scope(provider, reference.location)
                        or expected != reference.identity):
                    raise StratboxValueError('recovery.artifact_scope_mismatch')
                location = reference.location
            elif isinstance(reference, SnapshotRef):
                dataset_provider = providers.get('datasets')
                if (dataset_provider is None or reference.provider_id != getattr(dataset_provider, 'provider_id', None)
                        or reference.provider_scope != getattr(dataset_provider, 'scope_id', None)):
                    raise StratboxValueError('recovery.dataset_scope_mismatch')
                provider, location = getattr(dataset_provider, 'store', None), reference.snapshot_id
            else:
                raise StratboxValueError('recovery.reference_invalid')
            if (not getattr(provider, 'immutable_content', False)
                    or not callable(getattr(provider, 'stage_write', None))
                    or Path(location).name != expected.sha256):
                raise StratboxValueError('recovery.immutable_restore_provider_required')
            effect_id = fingerprint(('recovery.immutable.restore', manifest['package_id'], occurrence_id,
                                     fingerprint(reference)))
            if isinstance(reference, ImmutableMaterialRef):
                action_reference = replace(reference, effect_id=effect_id)
                effect_kind, intent = 'storage.write', action_reference
            else:
                action_reference = reference
                effect_kind, intent = 'dataset.write', {'provider_id': reference.provider_id,
                    'provider_scope': reference.provider_scope, 'identity': reference.identity,
                    'destination': reference.snapshot_id}
            previous = effects.lookup(effect_id)
            if previous is not None and previous.status == 'confirmed':
                try:
                    with open_provider(provider, location) as stream:
                        actual = scan_identity(stream, limit=expected.size)
                except FileNotFoundError:
                    raise StratboxValueError('recovery.new_restore_occurrence_required') from None
                if actual != expected:
                    raise StratboxValueError('recovery.new_restore_occurrence_required')
                existing += 1
                continue
            failures, created_result = [], []
            def perform():
                # This qualified create-if-absent operation also reconciles a
                # lost immutable creation reply without overwriting any bytes.
                with incoming.open('rb') as source, provider.stage_write(location) as stage:
                    copy_stream(source, stage.stream, expected=expected, limit=expected.size)
                    created = stage.commit('immutable', None)
                    if type(created) is not bool:
                        raise StratboxValueError('recovery.commit_acknowledgement_invalid')
                with open_provider(provider, location) as stream:
                    if scan_identity(stream, limit=expected.size) != expected:
                        raise StratboxValueError('recovery.immutable_content_conflict')
                if dataset_provider is not None:
                    dataset_provider.query(reference, None)
                created_result.append(created)
                return action_reference

            def failure(error, **options):
                failures.append(error)
                return normalize_exception(error)[-1]

            def admit(request):
                if (request.effect_id != effect_id or request.kind != effect_kind
                        or request.resource != str(location)
                        or request.intent_identity != fingerprint(intent)):
                    raise StratboxValueError('effect.identity_conflict')

            def verify_provider():
                if isinstance(reference, ImmutableMaterialRef):
                    valid = reference.provider_scope == provider_scope(provider, location)
                else:
                    valid = (reference.provider_id == getattr(dataset_provider, 'provider_id', None)
                        and reference.provider_scope == getattr(dataset_provider, 'scope_id', None))
                if not valid:
                    raise StratboxValueError('recovery.artifact_scope_mismatch')

            scope = EffectScope(effect_id, checkpoint=lambda: None, admit=admit,
                verify_providers=verify_provider, record=lambda event, **data: None,
                failure=failure,
                diagnostic=lambda code, stage='effect', **options: diagnostic_for(code, **options),
                retain=lambda diagnostic: None, pin=lambda identity: None)
            try:
                receipt = effects.execute(scope, effect_kind, effect_id, perform,
                    reconcile=lambda previous: perform(), resource=str(location), intent=intent)
            finally:
                effects.release_scope(effect_id)
            if receipt.status != 'confirmed':
                if failures:
                    raise failures[0]
                raise StratboxValueError(receipt.finding or 'recovery.receipt_not_admitted')
            created = created_result[-1] if created_result else False
            ledger.archive((effect_id,))
            restored += int(created)
            existing += int(not created)
    return {'package_id': manifest['package_id'], 'occurrence_id': occurrence_id,
            'restored': restored, 'already_present': existing, 'ledger_scope_id': ledger.scope_id}
