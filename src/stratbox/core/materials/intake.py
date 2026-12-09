"""Prepare requests, acquire and inspect supplied materials through explicit providers."""
from __future__ import annotations
from datetime import datetime, timezone
from pathlib import Path
from typing import Mapping
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.shared.data.materials.acquisition import ReadEvidence, RequestSpec
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef, Material
from stratbox.shared.data.publications import PublicationAsset
from stratbox.shared.data.configuration import field_value, parameter
from stratbox.core.materials.references import provider_scope as _provider_scope, read_bytes as _read
from stratbox.core.materials.references import require_retained_reference
from stratbox.core.storage.filestore.paths import child_path


def request_prepare(inputs, settings, parameters, context):
    locator = inputs.get("locator") or parameter(parameters, settings, "url")
    if hasattr(locator, "locator"):
        locator = locator.locator
    if isinstance(locator, Mapping):
        locator = locator.get("url", locator.get("locator"))
    if not isinstance(locator, str):
        raise ExecutionFailure("request.locator_required")
    return {"request": RequestSpec(locator, parameter(parameters, settings, "method", "GET"),
        field_value(settings, "headers", {}), field_value(settings, "body"), field_value(settings, "form"),
        parameter(parameters, settings, "max_bytes", 16 * 1024 * 1024), parameter(parameters, settings, "timeout", 60),
        source_id=field_value(settings, "source_id"), observation_id=context.run_id)}

def material_read(inputs, settings, parameters, context):
    location = inputs["location"]
    expected = getattr(location, "identity", None)
    path = getattr(location, "location", getattr(location, "locator", getattr(location, "path", location)))
    if isinstance(location, Mapping):
        path = location.get("location", location.get("path", location.get("locator")))
        expected = location.get("identity")
    metadata = {**dict(getattr(location, "metadata", {})), "location": str(path)}
    expected = expected or metadata.get("identity") or parameter(parameters, settings, "expected_identity")
    placement = parameter(parameters, settings, "placement", "buffered")
    if placement not in {"buffered", "staged"}:
        raise ExecutionFailure("material.placement_invalid")
    store = context.provider("filestore")
    scope = _provider_scope(store, path)
    if isinstance(location, ImmutableMaterialRef):
        require_retained_reference(location, context, store, scope=scope)
    if expected is None and placement == "staged" and store.supports_read("inspect"):
        expected = store.inspect_file(str(path)).identity
    if placement == "staged":
        from stratbox.core.storage.streams import open_provider, copy_stream
        limit = parameter(parameters, settings, "max_bytes", 16 * 1024**3)
        metadata.setdefault("filename", Path(str(path)).name)
        source_id = getattr(location, "source_id", None) or field_value(settings, "source_id", metadata.get("source_id"))
        if isinstance(location, PublicationAsset):
            metadata.update(dict(location.metadata), issue_id=location.issue_id, asset_id=location.asset_id, format=location.format)
        with context.stage(source_id=source_id, metadata=metadata,
                media_type=field_value(settings, "media_type", metadata.get("media_type", "application/octet-stream")),
                lineage=tuple(getattr(location, "lineage", ())),
                source_uses=tuple(getattr(location, "source_uses", ()))) as stage:
            with open_provider(store, path) as stream:
                identity = copy_stream(stream, stage.stream, limit=limit, expected=expected,
                    checkpoint=context.checkpoint, budget=context.budget, resource="input_bytes")
            evidence = ReadEvidence(str(path), identity, datetime.now(timezone.utc), scope,
                                    "identity_checked" if expected is not None else "observed_copy")
            material = stage.seal(lineage=(*tuple(getattr(location, "lineage", ())), evidence))
        return {"material": material, "evidence": evidence}
    data = _read(store, path, parameter(parameters, settings, "max_bytes", 128 * 1024 * 1024))
    if getattr(context, "budget", None): context.budget.charge("input_bytes", len(data))
    source_id = getattr(location, "source_id", field_value(settings, "source_id", getattr(location, "metadata", {}).get("source_id")))
    metadata.setdefault("filename", Path(str(path)).name)
    if isinstance(location, PublicationAsset):
        metadata.update(dict(location.metadata), issue_id=location.issue_id, asset_id=location.asset_id, format=location.format)
    value = Material(data, field_value(settings, "media_type", metadata.get("media_type", "application/octet-stream")), source_id, metadata=metadata,
        lineage=tuple(getattr(location, "lineage", ())))
    if expected is not None and expected != value.identity:
        raise ExecutionFailure("storage.identity_mismatch")
    evidence = ReadEvidence(str(path), value.identity, datetime.now(timezone.utc), scope,
                            "identity_checked" if expected is not None else "observed_copy")
    from dataclasses import replace
    return {"material": replace(value, lineage=(*value.lineage, evidence)), "evidence": evidence}

def material_list(inputs, settings, parameters, context):
    store, location = context.provider("filestore"), inputs["location"]
    limit = parameter(parameters, settings, "max_items", 10000)
    list_records = getattr(store, "list", None)
    rich = callable(list_records)
    listing = list_records if rich else getattr(store, "listdir", None)
    if not callable(listing):
        raise ExecutionFailure("storage.list_protocol")
    with_stat = not rich and store.supports_read("stat")
    result = []
    for item in listing(str(location)):
        context.checkpoint()
        if len(result) == limit:
            raise ExecutionFailure("storage.inventory_limit")
        if rich:
            result.append(dict(item))
        else:
            try:
                path = child_path(str(location), item)
            except ValueError as error:
                raise ExecutionFailure("storage.list_protocol") from error
            metadata = {"path": path, "filename": item}
            if with_stat:
                state = store.stat(path)
                metadata.update(size=state.size, mtime=state.mtime)
            result.append(metadata)
    return {"inventory": tuple(sorted(result, key=lambda item: item["path"]))}
