"""Publish and reopen a complete pair on a single source revision."""
from stratbox.domains.rosstat.common.population.records import MEMBERS, SCHEMAS, table_metadata, rows
from stratbox.domains.rosstat.common.population.editions import ASSETS, CHANNELS, LAYOUTS
from stratbox.shared.data.codecs.identity import fingerprint
from hashlib import sha256
from stratbox.sdk.space.acquisition.sources import invoke
from stratbox.sdk.space.planning.requirements import thaw
from stratbox.shared.data.assessment import Assessment


# Version the rules independently of both the physical layout and CSV schema.
_METHOD = "rosstat.population.encode/2"
_READER = "rosstat.population.observations/2"


def _method_id(target, issue):
    layout = LAYOUTS[target, issue]
    return fingerprint((_METHOD, target, issue, vars(layout), SCHEMAS))


def eligible_pair(refs):
    """Only reuse the interpretation matching the current reviewed layout."""
    if not qualified(refs):
        return False
    meta = refs[0].metadata
    return (meta.get("method_identity") == _method_id(meta["target"], meta["issue"])
            and meta.get("reader_identity") == _READER)


def qualified(refs):
    if len(refs) != 2 or {r.member for r in refs} != set(MEMBERS.values()):
        return False
    if len({(r.prefix, r.revision, r.build, r.basis, r.parent_path) for r in refs}) != 1:
        return False
    master = refs[0].metadata
    target, issue = master.get("target"), master.get("issue")
    if (target, issue) not in LAYOUTS or not refs[0].parent_path:
        return False
    if (set(master.get("tables", ())) != set(MEMBERS.values())
            or master.get("layout_id") != f"{CHANNELS[target]}-{issue}"
            or not master.get("source_sha256")):
        return False
    for ref in refs:
        if (ref.metadata != master or ref.space_id != refs[0].space_id
                or master["tables"][ref.member].get("sha256") != ref.sha256):
            return False
        table_metadata(ref)
    return True


def publish(space, box, route, item, outputs):
    if item is not None:
        parent = item.parent
        target = route.target
        if (parent is None or parent.role != "originals"
                or parent.metadata.get("target") != target
                or parent.metadata.get("issue") != item.issue
                or route.asset_id != ASSETS[target]
                or parent.sha256 != item.material.identity.sha256
                or space.store.probe(parent) not in {"ready", "restorable"}):
            raise ValueError("population.parent_mismatch")
        from stratbox.sdk.space.session import current_run
        run = current_run(space)
        if run is not None:
            run.check_cancelled()
        result = invoke(box, "operation.rosstat.population.extract",
            {"material": item.material, "issue": {"issue_id": item.issue, "source_name": item.filename}},
            route.target, format=item.format)
        metadata = thaw(result["metadata"])
        metadata["member_sha256"] = {name: info["sha256"] for name, info in metadata["tables"].items()}
        if item.parent is None or item.parent.sha256 != metadata["source_sha256"]:
            raise ValueError("population.parent_mismatch")
        metadata.update(method_identity=_method_id(target, item.issue), reader_identity=_READER)
        # Revalidate the exact serialized members before the single atomic capture.
        for role, name in MEMBERS.items():
            raw = result[role]
            info = metadata["tables"][name]
            if (len(raw) != info["size"] or info["sha256"] != sha256(raw).hexdigest()
                    or info.get("schema") != SCHEMAS[role] or info.get("coverage") != "complete"):
                raise ValueError("population.record_metadata_invalid")
            for n, _ in enumerate(rows(raw, role, target, item.issue, source_hash=parent.sha256, metadata=info)):
                if run is not None and n % 512 == 0:
                    run.check_cancelled()
        if run is not None:
            run.check_cancelled()
        outputs["records_refs"] = space.capture(route.target, item.issue, role="records",
            members={name: result[role] for role, name in MEMBERS.items()},
            asset_id=route.asset_id, parent=item.parent, metadata=metadata,
            basis=("rosstat.population.extract", metadata["layout_id"], metadata["method_identity"],
                   parent.key, parent.sha256, _READER))
    refs = outputs["records_refs"]
    if not eligible_pair(refs) or not space.store.check_members(refs):
        raise ValueError("population.incomplete_pair")
    return dict(outputs, dataset=None, assessment=pair_assessment(refs))


def pair_assessment(refs):
    if not qualified(refs):
        raise ValueError("population.incomplete_pair")
    findings = tuple(refs[0].metadata.get("findings", ()))
    return Assessment("partial" if findings else "complete", findings,
                      expected=tuple(MEMBERS), observed=tuple(MEMBERS))
