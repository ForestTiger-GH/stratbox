"""Reopen a complete managed DBF conversion for domain interpretation."""

from collections import defaultdict
from pathlib import PurePosixPath
import json

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.dbf import DBFPreservationPolicy
from stratbox.shared.data.space.layout import relative_path
from stratbox.shared.data.materials.carriers import Material
from stratbox.sdk.space.acquisition.sources import Source, invoke


_FEED = "cbr.reporting_forms.publications"


def dbf_inventory(space, *, access=None):
    """Read the whole reporting-forms collection once, in source delivery order."""
    prefix = space.routes.resolve("cbr.reporting_forms.f101").prefix
    refs = tuple(r for role in ("originals", "technical")
                 for r in (access.inventory(prefix, role) if access else space.store.list(role, prefix)))
    sequence = space.store.delivery_order(refs)
    grouped = defaultdict(list)
    for ref in sorted(refs, key=lambda r: (sequence.get(r.key, 0), r.revision, r.build, r.member)):
        grouped[ref.metadata["slot"][-3:], ref.metadata["issue"]].append(ref)
    return {key: tuple(value) for key, value in grouped.items()}


def _pairs(refs, *, role="technical"):
    files = {ref.member: ref for ref in refs}
    names = sorted(name for name in files if name.endswith(".csv"))
    if (len(files) != len(refs) or len({(r.space_id, r.prefix, r.revision, r.build, r.basis, r.parent_path)
                                           for r in refs}) != 1
            or any(r.role != role or r.metadata.get('schema') != 'dbf-csv.v1' for r in refs)):
        raise ValueError('DBF conversion members must belong to one verified build.')
    if not names or files.keys() != set(names) | {name + ".preservation.json" for name in names}:
        raise ValueError("Every technical DBF requires one CSV and one preservation sidecar.")
    return [(files[name], files[name + ".preservation.json"]) for name in names]


def _validate_pair(member_path, metadata, digest, size, evidence, policy):
    """Bind the attested physical counts, CSV bytes and original issue to one member."""
    scope = evidence["encoding"]["scope"]
    context = evidence["source_context"]
    native = dict(context["metadata"]["value"]["mapping"])
    ancestor = native.get("parent") or evidence["source"]["sha256"]
    asset_id = metadata["asset_id"]
    member = scope["member"]
    if (ancestor != metadata["source_sha256"] or scope["source_id"] != context["source_id"]
            or evidence["csv"]["sha256"] != digest or evidence["csv"]["size"] != size
            or scope["issue_id"] != metadata["issue"] or scope["asset_id"] != asset_id
            or scope["source_id"] not in {_FEED, "cbr.reporting_forms.f" + asset_id[-3:]}):
        raise ValueError("DBF preservation evidence belongs to another table.")
    if native.get("member"):
        path = PurePosixPath(relative_path(member.lower())).with_suffix(".csv").as_posix()
        if member != native["member"] or member_path != "tables/" + path.removeprefix("tables/"):
            raise ValueError("DBF member and preservation evidence disagree.")
    counts, layout = evidence["counts"], evidence["header"]
    total, deleted = layout["record_count"], evidence["deleted_record_ordinals"]
    written = total if policy.include_deleted else total - len(deleted)
    encoding, basis = policy.resolve(**scope)
    if (layout["integrity"] != "complete_original_verified" or evidence["encoding"]["errors"] != "strict"
            or total != counts["physical_records"] or written != counts["exported_records"]
            or written != evidence["csv"]["records"] or total < 0 or total > 5_000_000
            or counts["fields"] != len(evidence["fields"]) or counts["fields"] * total > 50_000_000
            or deleted != sorted(set(deleted)) or len(deleted) != counts["deleted_records"]
            or any(type(i) is not int or i < 1 or i > total for i in deleted)
            or evidence["preservation"]["record_order"] != "physical"
            or evidence["preservation"]["deleted_records"] != ("included" if policy.include_deleted else "excluded")
            or evidence["encoding"]["effective"] != encoding or evidence["encoding"]["basis"] != basis):
        raise ValueError("Incomplete or incompatible DBF preservation evidence.")


def verify_edition(space, refs, policy=None, *, dry_run=False, states=None, _role="technical"):
    """Return one whole attested conversion, never a partial set or a mix of builds."""
    if not refs:
        return ()
    policy = policy or DBFPreservationPolicy()
    meta = refs[0].metadata
    if meta.get("schema") != "dbf-csv.v1" or meta.get("policy") != fingerprint(policy):
        return ()
    pairs = _pairs(refs, role=_role)
    if ("dbf_inventory" in meta and meta["dbf_inventory"] != fingerprint(
            {ref.member: ref.sha256 for ref in refs}) or "dbf_inventory" not in meta and not space.store.check_members(refs)):
        raise ValueError("DBF preservation evidence belongs to another table or an incomplete inventory.")
    restore = []
    for ref in refs:
        state = space.store.probe(ref) if states is None else states[ref.key]
        if state == "missing":
            return ()
        if state == "conflict":
            raise ValueError(f"Data-space member changed: {ref.relative_path}")
        if state == "restorable":
            restore.append(ref)
    try:
        for ref, companion in pairs:
            evidence = json.loads(space.store.read(companion, fallback=True))
            _validate_pair(ref.member, meta, ref.sha256, ref.size, evidence, policy)
    except (AttributeError, KeyError, TypeError) as exc:
        raise ValueError("Malformed DBF preservation evidence.") from exc
    if not dry_run:
        for ref in restore:
            space.store.restore(ref)
    return tuple(refs)


def verified_technical(space, code, issue, policy=None, *, source_sha256=None, inventory=None, dry_run=False):
    """Resolve the latest build for the requested source and technical policy."""
    inventory = dbf_inventory(space) if inventory is None else inventory
    refs = inventory.get((str(code)[-3:], str(issue)), ())
    if not refs:
        return ()
    digest = source_sha256 or refs[-1].metadata.get("source_sha256", refs[-1].sha256)
    signature = fingerprint(policy or DBFPreservationPolicy())
    latest = next((r for r in reversed(refs) if r.role == "technical"
                   and r.metadata.get("source_sha256") == digest and r.metadata.get("policy") == signature), None)
    if not latest:
        return ()
    selected = tuple(r for r in refs if r.role == "technical" and r.prefix == latest.prefix
                     and r.revision == latest.revision and r.build == latest.build)
    return verify_edition(space, selected, policy, dry_run=dry_run)


def analytical_fit(space, refs):
    """A verified delivery can still have lost physical records required for replay."""
    if not refs:
        return False
    for _, companion in _pairs(refs):
        evidence = json.loads(space.store.read(companion, fallback=True))
        if (evidence['counts']['physical_records'] != evidence['counts']['exported_records']
                or evidence['preservation']['record_order'] != 'physical'):
            return False
    return True


def technical_physical(space, route, refs, *, box):
    """Reconstruct qualified physical evidence only on explicit downstream demand."""
    pairs = _pairs(refs)
    if not space.store.check_members(refs):
        raise ValueError("DBF preservation evidence belongs to another table or an incomplete inventory.")
    physical = []
    for ref, companion in pairs:
        info = ref.metadata
        if info['asset_id'] != route.asset_id:
            raise ValueError('DBF preservation evidence belongs to another table.')
        claim = dict(target=route.target, publication_id=route.publication_id, asset_id=route.asset_id,
                     issue=info['issue'], source_sha256=info['source_sha256'], member=ref.member,
                     csv_sha256=ref.sha256, companion_sha256=companion.sha256)
        result = invoke(box, 'operation.technical.restore_dbf', {
            'csv': Material(space.read(ref), 'text/csv', route.target),
            'companion': Material(space.read(companion), 'application/json', route.target),
            'claim': claim})
        physical.append(result['physical'])
    return tuple(physical)


def technical_dataset(space, box, route, refs, parameters):
    """Use the same geometry, interpretation and validation actions as a physical DBF."""
    physical = technical_physical(space, route, refs, box=box)
    first = _pairs(refs)[0][0]
    issue = first.metadata["issue"]
    source = Source(physical[0].material, issue, first.metadata.get("filename", first.member),
                    "csv", dict(first.metadata), first)
    tables = invoke(box, "command.table.extract", {"physical": physical}, route.target,
                    issue_id=issue)["tables"]
    args = {"tables": tables, "issue": {"issue_id": issue, "as_of": issue}}
    dataset = invoke(box, "operation.series.extract_any", args, route.target, **parameters)["dataset"]
    return source, dataset
