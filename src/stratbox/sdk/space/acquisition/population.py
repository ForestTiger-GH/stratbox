"""Retain a declared set of statistical roles from one logical population issue."""
from hashlib import sha256
from stratbox.domains.russia.rosstat.common.population.records import (
    MEMBERS, SCHEMAS, COLUMNS, table_metadata, rows, selection,
)
from stratbox.domains.russia.rosstat.common.population.editions import ASSETS, CHANNELS, LAYOUTS
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.sdk.space.acquisition.sources import invoke
from stratbox.sdk.space.planning.requirements import thaw
from stratbox.shared.data.assessment import Assessment


_METHOD = "rosstat.population.compact"
_READER = "rosstat.population.statistical_csv"


def _method_id(target, issue):
    layout = LAYOUTS[target, issue]
    return fingerprint((_METHOD, target, issue, vars(layout), SCHEMAS, COLUMNS))


def eligible_pair(refs):
    if not qualified(refs):
        return False
    meta = refs[0].metadata
    return (meta.get("method_identity") == _method_id(meta["target"], meta["issue"])
            and meta.get("reader_identity") == _READER)


def qualified(refs):
    if not refs or len(refs) != len({r.member for r in refs}):
        return False
    if len({(r.prefix, r.revision, r.build, r.basis, r.parent_path) for r in refs}) != 1:
        return False
    master = refs[0].metadata
    target, issue = master.get("target"), master.get("issue")
    if (target, issue) not in LAYOUTS:
        return False
    allowed = {MEMBERS[key] for key in selection(target, issue)}
    if (set(master.get("tables", ())) != {r.member for r in refs}
            or not set(master["tables"]) <= allowed
            or master.get("layout_id") != f"{CHANNELS[target]}-{issue}"
            or not master.get("source_sha256")):
        return False
    for ref in refs:
        if (ref.metadata != master or ref.space_id != refs[0].space_id
                or master["tables"][ref.member].get("sha256") != ref.sha256):
            return False
        table_metadata(ref)
    return True


def retain_tables(space, target, issue, data, *, source_hash=None, parent=None, metadata=None):
    """Validate all requested members before publishing once, with or without a parent."""
    from stratbox.sdk.space.session import current_run
    run = current_run(space)
    issue = str(issue)
    roles = selection(target, issue, tuple(data))
    hashes = {MEMBERS[key]: sha256(data[key]).hexdigest() for key in roles}
    if parent is not None:
        if (parent.role != "originals" or parent.metadata.get("target") != target
                or parent.metadata.get("issue") != issue or source_hash and parent.sha256 != source_hash
                or space.store.probe(parent) not in {"ready", "restorable"}):
            raise ValueError("population.parent_mismatch")
        source_hash = parent.sha256
    info = thaw(metadata or {})
    if source_hash and info.get("source_sha256", source_hash) != source_hash:
        raise ValueError("population.parent_mismatch")
    info.update(method_identity=_method_id(target, issue), reader_identity=_READER,
                layout_id=f"{CHANNELS[target]}-{issue}", publication_channel=CHANNELS[target],
                source_sha256=source_hash or fingerprint(("detached", target, issue, hashes)),
                member_sha256=hashes, source_kind="legacy_export" if info.get("source_kind") == "legacy_export"
                else "publication" if source_hash else "detached")
    for field in ("published_on", "publication_date"):
        if parent and parent.metadata.get(field):
            info[field] = parent.metadata[field]
    supplied = info.get("tables", {})
    info["tables"] = {}
    findings = set(info.get("findings", ()))
    for role in roles:
        raw, name = data[role], MEMBERS[role]
        description = supplied.get(name)
        if description and (description["size"] != len(raw) or description["schema"] != SCHEMAS[role]
                or tuple(description["columns"]) != COLUMNS[role] or description["coverage"] != "complete"):
            raise ValueError("population.record_metadata_invalid")
        nonempty = 0
        for n, row in enumerate(rows(raw, role, target, issue, metadata=description), 1):
            nonempty += bool(row["total"])
            findings.update(role + "." + code for code in row["quality_flags"])
            if run is not None and n % 512 == 0:
                run.check_cancelled()
        info["tables"][name] = description or dict(schema=SCHEMAS[role], columns=list(COLUMNS[role]),
            row_count=n, observation_count=3 * n, nonempty_totals=nonempty,
            coverage="complete", sha256=hashes[name], size=len(raw))
    info["findings"] = sorted(findings)
    if run is not None:
        run.check_cancelled()
    return space.capture(target, issue, role="records", members={MEMBERS[key]: data[key] for key in roles},
        asset_id=ASSETS[target], parent=parent, metadata=info,
        basis=(_METHOD, info["method_identity"], info["source_sha256"], roles, _READER,
               info.get("inputs"), hashes))


def publish(space, box, route, item, outputs, *, roles=None):
    if item is not None:
        if route.asset_id != ASSETS[route.target]:
            raise ValueError("population.parent_mismatch")
        result = invoke(box, "operation.records.extract_group",
            {"material": item.material, "issue": {"issue_id": item.issue,
              "source_name": item.filename, "roles": roles}}, route.target, format=item.format)
        outputs["records_refs"] = retain_tables(space, route.target, item.issue, result["tables"],
            source_hash=item.material.identity.sha256, parent=item.parent, metadata=result["metadata"])
    refs = outputs["records_refs"]
    if not eligible_pair(refs) or not space.store.check_members(refs):
        raise ValueError("population.incomplete_release")
    return dict(outputs, dataset=None, assessment=pair_assessment(refs))


def pair_assessment(refs):
    if not qualified(refs):
        raise ValueError("population.incomplete_release")
    findings = tuple(refs[0].metadata.get("findings", ()))
    roles = tuple(r.member.partition("/")[0] for r in refs)
    return Assessment("partial" if findings else "complete", findings, expected=roles, observed=roles)
