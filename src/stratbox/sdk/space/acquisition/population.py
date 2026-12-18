"""Publish and reopen a complete pair on a single source revision."""
from stratbox.domains.rosstat.common.population.records import MEMBERS, table_metadata
from stratbox.sdk.space.acquisition.sources import invoke
from stratbox.sdk.space.planning.requirements import thaw
from stratbox.shared.data.assessment import Assessment


def qualified(refs):
    if len(refs) != 2 or {r.member for r in refs} != set(MEMBERS.values()):
        return False
    if len({(r.prefix, r.revision, r.build, r.basis, r.parent_path) for r in refs}) != 1:
        return False
    for ref in refs:
        table_metadata(ref)
    return bool(refs[0].parent_path)


def publish(space, box, route, item, outputs):
    if item is not None:
        result = invoke(box, "operation.rosstat.population.extract",
            {"material": item.material, "issue": {"issue_id": item.issue, "source_name": item.filename}},
            route.target, format=item.format)
        metadata = thaw(result["metadata"])
        metadata["member_sha256"] = {name: info["sha256"] for name, info in metadata["tables"].items()}
        if item.parent is None or item.parent.sha256 != metadata["source_sha256"]:
            raise ValueError("population.parent_mismatch")
        from stratbox.sdk.space.session import current_run
        run = current_run(space)
        if run is not None:
            run.check_cancelled()
        outputs["records_refs"] = space.capture(route.target, item.issue, role="records",
            members={name: result[role] for role, name in MEMBERS.items()},
            asset_id=route.asset_id, parent=item.parent, metadata=metadata,
            basis=("rosstat.population.extract", metadata["layout_id"]))
    refs = outputs["records_refs"]
    return dict(outputs, dataset=None, assessment=pair_assessment(refs))


def pair_assessment(refs):
    if not qualified(refs):
        raise ValueError("population.incomplete_pair")
    findings = tuple(refs[0].metadata.get("findings", ()))
    return Assessment("partial" if findings else "complete", findings,
                      expected=tuple(MEMBERS), observed=tuple(MEMBERS))
