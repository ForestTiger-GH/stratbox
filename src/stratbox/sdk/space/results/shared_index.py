"""Portable release manifests, never a copy of the writer database."""
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from stratbox.shared.data.space.layout import DATA_ROLES, SOURCE_ROLES, coordinate, check_members
from stratbox.shared.data.space.publication import projected
from stratbox.shared.data.space.transfer import MAX_BYTES, MAX_MEMBERS
from stratbox.shared.identity import ByteIdentity, canonical_manifest_bytes
from .shared_directory import digest, observed, visible, versioned
from .shared_metadata import LEGACY_FIELDS, check_routes, portable, project, validate

INDEX = "_registry/stratbox/releases"
_NAME = re.compile(r"[0-9]{20}-([a-f0-9]{64})[.]json")
_LIMIT = 16 * 1024**2
_HEX = re.compile("[a-f0-9]{64}")


def _basis(value):
    return value if _HEX.fullmatch(value) else digest(value)


def _pin(role, prefix, meta, name, sha, size):
    """Match the exact parent across different revision numbers and space IDs."""
    coordinates = {key: meta.get(key) for key in (
        "issue", "asset_id", "slot", "source_sha256", "policy", "dbf_inventory")}
    if role == "originals":
        coordinates["leaf"] = meta.get("original_names", {}).get(name)
    return digest(["source-member-v2", role, prefix, coordinates, name, sha, size])


def _metadata(refs):
    ref = refs[0]
    meta = project(ref.role, ref.metadata)
    # A migrated alias can override the spelling recorded on the original
    # receipt. Reconstruct the public mapping without copying local keys.
    if ref.role in ("originals", "records") and any(r.display_name for r in refs):
        field = "original_names" if ref.role == "originals" else "record_names"
        names = meta.setdefault(field, {})
        names.update({r.member: r.display_name for r in refs if r.display_name})
    return meta


def _display(ref):
    return ref.display_name if ref.role in ("readables", "technical", "wiki") else None


def _local_pin(ref):
    meta = ref.metadata
    if ref.role == "originals" and ref.display_name:
        meta = dict(meta, original_names={ref.member: ref.display_name})
    return _pin(ref.role, ref.prefix, meta, ref.member, ref.sha256, ref.size)


def _parent(space, ref, selected):
    if not ref.parent_path:
        return None
    try:
        parent = space.store.member(ref.parent_path)
    except KeyError:
        raise ValueError("directory.invalid_parent") from None
    if (parent.key != ref.parent_path or parent.prefix != ref.prefix
            or parent.metadata.get("issue") != ref.metadata.get("issue")
            or parent.metadata.get("source_sha256", parent.sha256) != ref.metadata.get("source_sha256")):
        raise ValueError("directory.invalid_parent")
    # Referencing an ancestor never adds the file to the authorized selection.
    return dict(role=parent.role, pin=_local_pin(parent), included=parent.key in selected)


def describe(space, refs, routes):
    refs = tuple(refs)
    groups, used = [], set()
    selected = {ref.key for ref in refs}
    for ref in refs:
        if ref.key in used:
            continue
        members = space.store.edition_members(ref)
        shown = [i for i in members if i.key in selected and i.relative_path in routes
                 and not i.relative_path.startswith(".")]
        if not shown or ref.role in SOURCE_ROLES and len(shown) != len(members):
            raise ValueError("directory.incomplete_edition")
        used.update(i.key for i in shown)
        items = [dict(name=i.member, path=routes[i.relative_path], public=i.relative_path,
                      display=_display(i), sha256=i.sha256, size=i.size) for i in shown]
        groups.append(dict(role=ref.role, prefix=ref.prefix, basis=_basis(ref.basis),
                           parent=_parent(space, ref, selected), metadata=_metadata(shown),
                           members=items))
    if used != selected:
        raise ValueError("directory.incomplete_edition")
    return {"schema": 2, "groups": groups}


def preview(space, refs):
    """Validate metadata before any directory mutation. Reserve version suffixes."""
    refs = tuple(refs)
    doc = describe(space, refs, {r.relative_path: r.relative_path for r in refs})
    _validate(doc)
    check_routes(space, doc["groups"])
    if len(canonical_manifest_bytes(doc)) + 14 * len(refs) > _LIMIT:
        raise ValueError("directory.manifest_limit")


def _check_links(groups):
    sources = {}
    for group in groups:
        role, prefix, meta = group["role"], group["prefix"], group["metadata"]
        if role in ("originals", "readables", "technical"):
            for item in group["members"]:
                pin = _pin(role, prefix, meta, item["name"], item["sha256"], item["size"])
                sources[pin] = (role, prefix, meta.get("issue"), meta.get("source_sha256", item["sha256"]))
    for group in groups:
        parent = group["parent"]
        if parent is None:
            continue
        allowed = {"readables": ("originals",), "technical": ("originals",), "records": ("originals", "readables", "technical")}
        if (set(parent) != {"role", "pin", "included"} or type(parent["included"]) is not bool
                or parent["role"] not in allowed.get(group["role"], ()) or not _HEX.fullmatch(parent["pin"])):
            raise ValueError("directory.invalid_parent")
        meta = group["metadata"]
        if parent["included"] and sources.get(parent["pin"]) != (
                parent["role"], group["prefix"], meta.get("issue"), meta.get("source_sha256")):
            raise ValueError("directory.invalid_parent")


def _validate(doc):
    try:
        _check_manifest(doc)
    except (TypeError, KeyError, AttributeError, IndexError, RecursionError, OverflowError):
        raise ValueError("directory.invalid_catalog") from None


def _aliases(group):
    role, meta, members = group["role"], group["metadata"], group["members"]
    if role == "wiki":
        return
    if "incoming" in group["prefix"].split("/"):
        raise ValueError("directory.invalid_location")
    aliases = meta.get("original_names" if role == "originals" else "record_names")
    displays = [m["display"] for m in members if m["display"] is not None]
    if displays and (role not in ("readables", "technical") or len(displays) != len(members)):
        raise ValueError("directory.invalid_location")
    for item in members:
        alias = aliases[item["name"]] if aliases is not None else item["display"]
        if alias is None:
            continue
        parts = visible(alias).split("/")
        expected = projected(role, group["prefix"], meta, alias)
        if (item["public"] != expected or len(parts) > 2
                or len(parts) == 2 and (role == "originals" or not re.fullmatch("[0-9]{4}", parts[0]))):
            raise ValueError("directory.invalid_location")


def _check_manifest(doc):
    if (set(doc) != {"schema", "groups"} or type(doc["schema"]) is not int
            or doc["schema"] not in (1, 2) or not isinstance(doc["groups"], list)
            or not 1 <= len(doc["groups"]) <= MAX_MEMBERS):
        raise ValueError("directory.invalid_catalog")
    all_names, total = [], 0
    fields = {"role", "prefix", "basis", "metadata", "members"}
    if doc["schema"] == 2:
        fields.add("parent")
    for group in doc["groups"]:
        role, meta, members = group["role"], group["metadata"], group["members"]
        coordinate(group["prefix"])
        if (set(group) != fields or role not in DATA_ROLES or not isinstance(meta, dict)
                or not isinstance(members, list) or not members or not _HEX.fullmatch(group["basis"])):
            raise ValueError("directory.invalid_group")
        check_members([visible(i["name"]) for i in members])
        for item in members:
            if set(item) != {"name", "path", "public", "display", "sha256", "size"}:
                raise ValueError("directory.invalid_member")
            identity = ByteIdentity(item["sha256"], item["size"])
            total += identity.size
            path, raw = visible(item["path"]), visible(item["public"])
            if (not path.startswith(role + "/") or not raw.startswith(role + "/")
                    or path != raw and path != versioned(raw, identity.sha256)):
                raise ValueError("directory.invalid_location")
            if item["display"] is not None:
                visible(item["display"])
            all_names.append(path)
        if doc["schema"] == 2:
            validate(group)
            _aliases(group)
        elif not set(meta) <= LEGACY_FIELDS or not portable(meta):
            raise ValueError("directory.invalid_group")
    if total > MAX_BYTES or len(all_names) > MAX_MEMBERS:
        raise ValueError("directory.release_limit")
    check_members(all_names)
    if doc["schema"] == 2:
        _check_links(doc["groups"])


def listing(directory):
    if directory.stat(INDEX) is None:
        return []
    return sorted(n for n in directory.listdir(INDEX) if _NAME.fullmatch(n))


def seal(directory, doc):
    _validate(doc)
    data = canonical_manifest_bytes(doc)
    if len(data) > _LIMIT:
        raise ValueError("directory.manifest_limit")
    identity = ByteIdentity.of(data)
    saved = next((name for name in listing(directory) if name.endswith(identity.sha256 + ".json")), None)
    if saved is None:
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S%f")
        saved = stamp + "-" + identity.sha256 + ".json"
        directory.ensure_parent(INDEX + "/" + saved)
        try:
            directory.write_new(INDEX + "/" + saved, iter((data,)))
        except FileExistsError:
            # Confirmation below still requires an exact byte match.
            pass
    if observed(directory, INDEX + "/" + saved, len(data)) != identity:
        raise ValueError("directory.manifest_changed")
    return saved


def read_release(directory, name):
    marker = _NAME.fullmatch(name)
    if marker is None:
        raise ValueError("directory.invalid_release")
    with directory.open_read(INDEX + "/" + name) as inp:
        data = bytearray()
        while block := inp.read(65536):
            data.extend(block)
            if len(data) > _LIMIT:
                raise ValueError("directory.manifest_limit")
    if sha256(data).hexdigest() != marker[1]:
        raise ValueError("directory.manifest_changed")
    doc = json.loads(data)
    _validate(doc)
    if canonical_manifest_bytes(doc) != data:
        raise ValueError("directory.invalid_catalog")
    return doc


class _Inventory:
    """Compare evidence as well as payloads. Keep immutable local receipts intact."""

    def __init__(self):
        self.loaded = set()
        self.parents = {}
        self.editions = set()
        self.bodies = set()

    def remember(self, refs):
        ref = refs[0]
        if ref.role in ("originals", "readables", "technical"):
            for member in refs:
                self.parents[_local_pin(member)] = member
        meta = _metadata(refs)
        files = [(r.member, r.sha256, r.size, _display(r)) for r in refs]
        body = _body(ref.role, ref.prefix, meta, files)
        key = body, None if ref.role == "originals" else _basis(ref.basis)
        self.bodies.add(key)
        self.editions.add((key, _proof(ref.role, meta, ref.parent_path, files)))

    def load(self, store, role, prefix):
        key = role, prefix
        if key in self.loaded:
            return
        seen = set()
        for ref in store.list(role, prefix):
            if ref.prefix != prefix or ref.key in seen:
                continue
            cohort = store.edition_members(ref)
            seen.update(r.key for r in cohort)
            if all(store.probe(r) in ("ready", "restorable") for r in cohort):
                self.remember(cohort)
        self.loaded.add(key)

    def match(self, store, group):
        role, prefix, meta = group["role"], group["prefix"], group["metadata"]
        self.load(store, role, prefix)
        link = group.get("parent")
        parent = None
        if link:
            self.load(store, link["role"], prefix)
            parent = self.parents.get(link["pin"])
            if parent is not None and (
                    parent.prefix != prefix or parent.metadata.get("issue") != meta.get("issue")
                    or parent.metadata.get("source_sha256", parent.sha256) != meta.get("source_sha256")):
                raise ValueError("directory.invalid_parent")
        files = [(i["name"], i["sha256"], i["size"], i["display"]) for i in group["members"]]
        body = _body(role, prefix, meta, files)
        basis = group["basis"]
        key = body, None if role == "originals" else basis
        proof = _proof(role, meta, parent.key if parent else None, files)
        if key in self.bodies and (key, proof) not in self.editions and role != "originals":
            # A schema-1 cache may hold identical bytes under this basis but lack
            # the reader contract. The store deduplicates by intent, so make a
            # distinct immutable build when the interpretation proof changes.
            basis = digest(["shared-requalification-v2", basis, proof])
            key = body, basis
        hit = (key, proof) in self.editions and not (link and link["included"] and parent is None)
        return hit, basis, parent


def _body(role, prefix, meta, files):
    return digest([role, prefix, meta.get("issue"), meta.get("source_sha256"),
                   meta.get("original_names"), sorted(f[:3] for f in files)])


def _proof(role, meta, parent, files):
    # The receipt timestamp is not an interpretation change. Identical originals
    # keep their actual local receipt. Their interpretation belongs to descendants.
    if role == "originals":
        return None
    return digest([parent, sorted(files), {key: value for key, value in meta.items() if key != "received_at"}])


def _restore(space, directory, doc, known, collections=None):
    # Validate every missing body before admitting the first edition. A release
    # may list its children first. Parent IDs always resolve to local references.
    groups = [g for g in doc["groups"] if g["role"] in SOURCE_ROLES
              and (collections is None or "/".join(g["prefix"].split("/")[:4]) in collections)]
    if not groups:
        return 0
    with TemporaryDirectory(prefix="stratbox-intake-") as tmp:
        pending, count = [], 0
        if doc["schema"] == 2:
            check_routes(space, groups)
        for group in sorted(groups, key=lambda g: SOURCE_ROLES.index(g["role"])):
            if doc["schema"] == 1 and group["role"] != "originals":
                # Old releases remain inspectable. Their truncated metadata
                # cannot establish a typed local edition or a parent relation.
                continue
            hit, _, _ = known.match(space.store, group)
            if hit:
                continue
            files = {}
            for item in group["members"]:
                path = Path(tmp) / str(count)
                with path.open("xb") as out:
                    actual = observed(directory, item["path"], item["size"], out)
                if actual != ByteIdentity(item["sha256"], item["size"]):
                    raise ValueError("directory.payload_changed")
                files[item["name"]] = path
                count += 1
            pending.append((group, files))
        for group, files in pending:
            hit, basis, parent = known.match(space.store, group)
            if hit:
                continue
            link = group.get("parent")
            if link and link["included"] and parent is None:
                raise ValueError("directory.invalid_parent")
            members = group["members"]
            display = {i["name"]: i["display"] for i in members if i["display"] is not None}
            meta = dict(group["metadata"], member_sha256={i["name"]: i["sha256"] for i in members})
            refs = space.store.publish(group["role"], group["prefix"], files, metadata=meta,
                                       basis=basis, parent=parent,
                                       display=display if group["role"] in ("readables", "technical") and display else None)
            known.remember(refs)
            if not known.match(space.store, group)[0]:
                raise ValueError("directory.local_evidence_mismatch")
        return count


def restore(space, directory, *, releases=None, collections=None):
    known = _Inventory()
    names = listing(directory) if releases is None else releases
    return sum(_restore(space, directory, read_release(directory, name), known, collections)
               for name in names)
