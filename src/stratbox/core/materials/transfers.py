"""Qualified conditional copies, retained prerequisites and named transition evidence."""
from __future__ import annotations
from collections.abc import Mapping
from dataclasses import replace
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.shared.identity import ByteIdentity
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
from stratbox.shared.data.materials.effects import NamedMaterialReceipt
from stratbox.core.observability.diagnostics import error_code
from stratbox.core.storage.filestore import MutationRejected
from stratbox.core.storage.streams import copy_stream, scan_identity
from stratbox.core.materials.access import open_material
from stratbox.core.materials.references import compact_reference, confirmed_reference, provider_scope, read_identity, require_file_read
from stratbox.core.formats.archives.members import ArchiveLimits, open_zip_stream
from stratbox.core.formats.archives.store import validate_output_names


def copy_source(value, stream, context, identity):
    with open_material(value, context) as source:
        return copy_stream(source, stream, expected=identity, limit=identity.size,
            checkpoint=context.checkpoint, budget=getattr(context, "budget", None), resource="temporary_bytes")

def missing(store, path):
    require_file_read(store, "stat")
    try:
        store.stat(path)
    except FileNotFoundError:
        return True
    return False

def verified_ancestor(reference, identity, context):
    if not isinstance(reference, ImmutableMaterialRef) or reference.identity != identity:
        raise ExecutionFailure("storage.retained_ancestor_identity_mismatch")
    with open_material(reference, context):
        pass
    return reference


def retained_observation(store, expected, context, *, if_missing=None):
    if (not getattr(store, 'immutable_content', False)
            or expected.provider_scope != provider_scope(store, expected.location)):
        return None
    require_file_read(store, 'read')
    try:
        actual = read_identity(store, expected.location, expected.identity, checkpoint=context.checkpoint)
    except FileNotFoundError:
        return if_missing() if if_missing is not None else None
    except (OSError, ValueError):
        return None
    return expected if actual == expected.identity else None

def require_named_copy(store, policy):
    """Check the adapter's required copy capabilities before claiming an effect."""
    require_file_read(store, "read")
    if not callable(getattr(store, "stage_write", None)):
        raise ExecutionFailure("storage.conditional_staging_required")
    if policy == "replace_if_matches":
        require_file_read(store, "inspect")
        if not callable(getattr(store, "guard_directory", None)):
            raise ExecutionFailure("storage.conditional_provider_required")


def copy_named(value, intent, context, *, update_intent=None, source_opener=None, effect_id=None):
    store = context.provider("filestore")
    if store.supports_read("validate_destination"):
        store.validate_named_destination(intent.destination)
    if intent.policy == "create_only":
        try:
            existing = read_identity(store, intent.destination, intent.identity,
                                      checkpoint=context.checkpoint)
        except FileNotFoundError:
            existing = None
        except ValueError as error:
            raise MutationRejected("Destination differs from the requested bytes",
                                   code="storage.destination_conflict") from error
        if existing is not None:
            if existing != intent.identity:
                raise MutationRejected("Destination contains other bytes", code="storage.destination_conflict")
            return NamedMaterialReceipt(intent.destination, intent.identity, intent.provider_scope,
                guarantee="verified_existing_postcondition")
    revision = intent.expected_destination_revision
    if intent.policy == "replace_if_matches":
        try:
            observed = store.inspect_file(intent.destination)
        except FileNotFoundError:
            raise MutationRejected("Expected destination is absent", code="storage.destination_conflict") from None
        if observed.identity != intent.expected_destination or revision is not None and observed.revision != revision:
            raise MutationRejected("Destination changed", code="storage.destination_conflict")
        revision = observed.revision
        if update_intent is not None:
            intent = replace(intent, expected_destination_revision=revision)
            update_intent(intent)
    with store.stage_write(intent.destination) as stage:
        try:
            if source_opener is None:
                copy_source(value, stage.stream, context, intent.identity)
            else:
                # Maintenance supplies an identity-qualified local
                # source; named delivery still owns the one atomic writer.
                with source_opener() as source:
                    copy_stream(source, stage.stream, expected=intent.identity,
                        limit=intent.identity.size, checkpoint=context.checkpoint,
                        budget=getattr(context, "budget", None), resource="temporary_bytes")
        except Exception as error:
            raise MutationRejected("Input could not be copied and verified", code=error_code(error)) from error
        created = stage.commit("immutable" if intent.policy == "create_only" else "replace_expected_revision", revision)
    if not isinstance(created, bool):
        raise ExecutionFailure("storage.commit_protocol_invalid")
    if not created and intent.policy == 'replace_if_matches':
        raise MutationRejected('Conditional replacement rejected', code='storage.destination_conflict')
    try:
        actual = read_identity(store, intent.destination, intent.identity, checkpoint=context.checkpoint)
    except (OSError, ValueError) as error:
        if not created:
            raise MutationRejected("Destination differs from the requested bytes", code="storage.destination_conflict") from error
        raise
    if actual != intent.identity:
        if not created:
            raise MutationRejected("Destination contains other bytes", code="storage.destination_conflict")
        raise ExecutionFailure("storage.named_readback_mismatch")
    receipt = NamedMaterialReceipt(intent.destination, intent.identity, intent.provider_scope,
        guarantee=("atomic_create" if intent.policy == "create_only" else "compare_and_replace_under_directory_guard")
                  if created else "verified_existing_postcondition")
    record = getattr(store, 'record_named_transition', None)
    if intent.policy == 'replace_if_matches' and effect_id is not None and callable(record):
        try:
            record(effect_id, intent, receipt)
        except Exception as error:
            raise OSError('Conditional replacement acknowledgement is unavailable') from error
    return receipt

def named_observation(effect_id, intent, context):
    store = context.provider("filestore")
    if intent.provider_scope != provider_scope(store, intent.destination):
        return None
    if intent.source is not None and intent.source_provider_scope is not None and intent.source_provider_scope != provider_scope(store, intent.source):
        return None
    if intent.operation in {"copy", "move"}:
        require_file_read(store, "read")
        try:
            if read_identity(store, intent.destination, intent.identity, checkpoint=context.checkpoint) != intent.identity:
                return None
        except (OSError, ValueError):
            return None
    if intent.operation == "copy" and intent.policy == 'create_only':
        return NamedMaterialReceipt(intent.destination, intent.identity, intent.provider_scope,
                                    guarantee="verified_current_postcondition")
    if intent.operation in {'move', 'delete'} and not missing(store, intent.source):
        return None
    if intent.prerequisites:
        verify_prerequisites(intent.prerequisites, context)
    known = context.lookup_effect(effect_id)
    if known is not None and known.status == "confirmed" and isinstance(known.value, NamedMaterialReceipt):
        proof = known.value
        if (proof.operation, proof.destination, proof.provider_scope, proof.identity) == (
                intent.operation, intent.destination, intent.provider_scope, intent.identity):
            return proof
    if not store.supports_read("observe_transition"):
        return None
    proof = store.inspect_named_transition(effect_id, intent)
    if (not isinstance(proof, NamedMaterialReceipt) or proof.operation != intent.operation
            or proof.destination != intent.destination or proof.provider_scope != intent.provider_scope
            or proof.identity != intent.identity):
        return None
    return proof

def prerequisite(requirement):
    if isinstance(requirement, ImmutableMaterialRef):
        return {"reference": compact_reference(requirement)}
    if not isinstance(requirement, Mapping) or not isinstance(requirement.get("reference"), ImmutableMaterialRef):
        raise ExecutionFailure("maintenance.retained_prerequisite_required")
    result = {"reference": compact_reference(requirement["reference"])}
    if "archive_members" in requirement:
        members = tuple(requirement["archive_members"])
        if not members or len(members) > 10000:
            raise ExecutionFailure("maintenance.archive_prerequisite_limit")
        if any(not isinstance(member, Mapping) or not isinstance(member.get("identity"), ByteIdentity)
               or not isinstance(member.get("name"), str) for member in members):
            raise ExecutionFailure("maintenance.archive_prerequisite_invalid")
        validate_output_names(tuple(member["name"] for member in members))
        result["archive_members"] = tuple({"name": member["name"], "identity": member["identity"]} for member in members)
    return result

def verify_prerequisites(requirements, context):
    """Read exact archived members; metadata alone never permits deletion."""
    if not isinstance(requirements, (tuple, list)) or len(requirements) > 1000:
        raise ExecutionFailure("maintenance.prerequisite_limit")
    preserved = set()
    for raw in requirements:
        requirement = prerequisite(raw)
        reference = confirmed_reference(requirement["reference"], context)
        expected = requirement.get("archive_members")
        if expected is None:
            preserved.add(reference.identity)
            continue
        total = sum(item["identity"].size for item in expected)
        limits = ArchiveLimits(10000, max(1, total),
            max(1, max(item["identity"].size for item in expected)), max(1, reference.identity.size))
        with open_material(reference, context) as stream, open_zip_stream(
                stream, reference.identity.size, limits, budget=getattr(context, "budget", None)) as archive:
            actual = tuple(info.filename for info in archive.infolist() if not info.is_dir())
            if actual != tuple(item["name"] for item in expected):
                raise ExecutionFailure("maintenance.archive_plan_mismatch")
            for item in expected:
                with archive.open(item["name"]) as member:
                    observed = scan_identity(member, limit=item["identity"].size,
                        checkpoint=context.checkpoint, budget=getattr(context, "budget", None), resource="decoded_bytes")
                if observed != item["identity"]:
                    raise ExecutionFailure("maintenance.archive_member_mismatch")
                preserved.add(observed)
    return preserved
