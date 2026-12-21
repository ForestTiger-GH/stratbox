"""Portable release manifests, never a copy of the writer database."""
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from stratbox.shared.data.space.layout import DATA_ROLES, SOURCE_ROLES, coordinate, check_members
from stratbox.shared.data.space.transfer import MAX_BYTES, MAX_MEMBERS
from stratbox.shared.identity import ByteIdentity, canonical_manifest_bytes
from .shared_directory import digest, observed, visible, versioned

INDEX = "_registry/stratbox/releases"
_NAME = re.compile(r"[0-9]{20}-([a-f0-9]{64})[.]json")
_LIMIT = 16 * 1024**2
# Export only source interpretation metadata. Local paths, run receipts,
# request headers, arbitrary URLs and user options stay in the local catalog.
_FIELDS = frozenset("""
target issue issue_id publication_id asset_id table tables schema source_sha256
slot source_id edition_id extension source_name filename original_names record_names member_filenames format partition
method method_id method_version parser_version source_revision interpretation
publication_channel naming_method as_of release_date publication_date
dataset_id unit period date_basis encoding columns delimiter row_count
""".split())


def _portable(value):
    if isinstance(value, dict):
        return all(_portable(k) and _portable(v) for k, v in value.items())
    if isinstance(value, list):
        return all(_portable(i) for i in value)
    if isinstance(value, str):
        return (value.isprintable() and not value.startswith("/") and "\\" not in value
                and "://" not in value and ":/" not in value and ".." not in value.split("/"))
    return True


def _basis(value):
    return value if re.fullmatch("[a-f0-9]{64}", value) else digest(value)


def describe(space, refs, routes):
    groups, used = [], set()
    for ref in refs:
        if ref.key in used:
            continue
        members = space.store.edition_members(ref)
        shown = [i for i in members if i.relative_path in routes and not i.relative_path.startswith(".")]
        if not shown or ref.role in SOURCE_ROLES and len(shown) != len(members):
            raise ValueError("directory.incomplete_edition")
        used.update(i.key for i in shown)
        meta = json.loads(canonical_manifest_bytes(ref.metadata))
        metadata = {k: v for k, v in meta.items() if k in _FIELDS and _portable(v)}
        items = []
        for i in shown:
            items.append(dict(name=i.member, path=routes[i.relative_path], public=i.relative_path,
                              display=i.display_name, sha256=i.sha256, size=i.size))
        groups.append(dict(role=ref.role, prefix=ref.prefix, basis=_basis(ref.basis),
                           metadata=metadata, members=items))
    return {"schema": 1, "groups": groups}


def _validate(doc):
    if doc.get("schema") != 1 or not doc.get("groups"):
        raise ValueError("directory.invalid_catalog")
    all_names, total = [], 0
    for group in doc["groups"]:
        role = group["role"]
        coordinate(group["prefix"])
        if (role not in DATA_ROLES or not group["members"] or not _portable(group["metadata"])
                or not set(group["metadata"]) <= _FIELDS
                or not re.fullmatch("[a-f0-9]{64}", group["basis"])):
            raise ValueError("directory.invalid_group")
        check_members([visible(i["name"]) for i in group["members"]])
        for item in group["members"]:
            identity = ByteIdentity(item["sha256"], item["size"])
            total += identity.size
            path, raw = visible(item["path"]), visible(item["public"])
            if (not path.startswith(role + "/") or not raw.startswith(role + "/")
                    or path != raw and path != versioned(raw, identity.sha256)):
                raise ValueError("directory.invalid_location")
            if item["display"] is not None:
                visible(item["display"])
            all_names.append(path)
    if total > MAX_BYTES or len(all_names) > MAX_MEMBERS:
        raise ValueError("directory.release_limit")
    check_members(all_names)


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
        directory.write_new(INDEX + "/" + saved, iter((data,)))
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
    return doc


def _restore(space, directory, doc, known):
    # A release becomes eligible for planning only after all missing cohorts
    # have been read and matched. No partial download enters the catalog.
    with TemporaryDirectory(prefix="stratbox-intake-") as tmp:
        pending = []
        count = 0
        for group in doc["groups"]:
            role, prefix = group["role"], group["prefix"]
            if role == "wiki":
                # A published report remains visible via the directory.
                # It is never treated as a local execution receipt.
                continue
            members = group["members"]
            key = (role, prefix)
            if key not in known:
                known[key] = set()
                checked = set()
                for r in space.store.list(role, prefix):
                    if r.prefix != prefix or r.key in checked:
                        continue
                    cohort = space.store.edition_members(r)
                    checked.update(m.key for m in cohort)
                    if all(space.store.probe(m) in ("ready", "restorable") for m in cohort):
                        known[key].add((None if role == "originals" else _basis(r.basis),
                                        frozenset((m.member, m.sha256, m.size) for m in cohort)))
            signature = (None if role == "originals" else group["basis"],
                         frozenset((i["name"], i["sha256"], i["size"]) for i in members))
            if signature in known[key]:
                continue
            files = {}
            for i in members:
                path = Path(tmp) / str(count)
                with path.open("xb") as out:
                    actual = observed(directory, i["path"], i["size"], out)
                if actual != ByteIdentity(i["sha256"], i["size"]):
                    raise ValueError("directory.payload_changed")
                files[i["name"]] = path
                count += 1
            pending.append((group, files, signature))
        for group, files, signature in pending:
            role, prefix = group["role"], group["prefix"]
            members = group["members"]
            display = {i["name"]: i["display"] for i in members if i["display"] is not None}
            meta = dict(group["metadata"], member_sha256={i["name"]: i["sha256"] for i in members})
            space.store.publish(role, prefix, files, metadata=meta, basis=group["basis"],
                                display=display if role == "readables" and display else None)
            known[(role, prefix)].add(signature)
    return count


def restore(space, directory):
    known = {}
    return sum(_restore(space, directory, read_release(directory, name), known)
               for name in listing(directory))
