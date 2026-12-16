"""Portable, immutable JSON editions for reviewed definitions and model snapshots."""

from __future__ import annotations

from hashlib import sha256
import json
import re

from stratbox.shared.data.space.layout import relative_path

KINDS = ("dictionaries", "mappings", "models")
_LIMIT = 32 * 1024 * 1024
_NAME = re.compile(r"[a-z0-9][a-z0-9-]{0,47}")


def encode(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True,
                      separators=(",", ":")).encode("utf-8")


def digest(value):
    return sha256(encode(value)).hexdigest()


def publish_once(store, directory: str, filename: str, value):
    """Make a complete file visible under the space's single-writer lease."""
    raw = encode(value)
    if len(raw) > _LIMIT:
        raise ValueError("universe.document_too_large")
    store.create_document(f"{directory}/{filename}", raw)


def _identity(kind, name, identity):
    if (kind not in KINDS or not isinstance(name, str) or not _NAME.fullmatch(name)
            or not re.fullmatch(r"[a-f0-9]{64}", identity)):
        raise ValueError("universe.edition_invalid")
    return f"_registry/{kind}/{name}/e{identity[:32]}"


def register(store, kind: str, name: str, document: dict, *, bundle=None) -> str:
    if not isinstance(document, dict) or not document:
        raise ValueError("universe.edition_invalid")
    edition = {"schema": 1, "kind": kind, "name": name, "data": document}
    identity = digest(edition)
    directory = _identity(kind, name, identity)
    if "reference_pack" in document:
        if bundle is None or kind != "dictionaries":
            raise ValueError("universe.packaged_reference_required")
        for asset in bundle.reference.assets:
            member = relative_path(asset.path)
            store.create_document(f"{directory}/assets/{member}", bundle.read(asset.role))
    publish_once(store, directory, "edition.json", edition)
    return f"{kind}/{name}/{identity}"


def edition(store, token: str, *, expected=None) -> dict:
    if not isinstance(token, str) or token.count("/") != 2:
        raise ValueError("universe.edition_invalid")
    kind, name, identity = token.split("/")
    if expected is not None and kind != expected:
        raise ValueError("universe.edition_invalid")
    directory = _identity(kind, name, identity)
    store.ensure_open()
    path = store.checked(f"{directory}/edition.json")
    if path.stat().st_size > _LIMIT:
        raise ValueError("universe.document_too_large")
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != identity:
        raise ValueError("universe.edition_changed")
    value = json.loads(raw)
    if (value.get("schema"), value.get("kind"), value.get("name")) != (1, kind, name):
        raise ValueError("universe.edition_invalid")
    document = value["data"]
    if "reference_pack" in document:
        for asset in document["reference_pack"]["assets"]:
            member = relative_path(asset["path"])
            path = store.checked(f"{directory}/assets/{member}")
            if (path.stat().st_size != asset["size"] or path.stat().st_size > _LIMIT
                    or sha256(path.read_bytes()).hexdigest() != asset["sha256"]):
                raise ValueError("universe.reference_changed")
    return document
