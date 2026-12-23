"""Read-only public inventory and explicit, receipt-backed layout migration."""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, replace
from pathlib import PurePosixPath
import re
import stat

from stratbox.core.storage.space.migration import LayoutChange, resume_migration
from stratbox.shared.data.space.layout import DATA_ROLES, SpaceLayout, relative_path

from stratbox.sdk.space.intake.recognition import FORM_FILE
from stratbox.sdk.space.layout.naming import ProductAliases, readable_names, record_names


@dataclass(frozen=True)
class LayoutFinding:
    path: str
    relative_path: str | None
    state: str
    reason: str
    target: str | None
    issue: str | None
    sha256: str | None
    key: str | None


def _names(space, aliases, refs):
    ref = refs[0]
    meta = ref.metadata
    target = meta["target"]
    issue = meta.get("issue", "")
    members = [r.member for r in refs]
    if ref.role == "wiki":
        slug, scope = ref.prefix.rsplit("/", 1)
        if space.routes.products[target] != slug:
            raise ValueError("Mismatched product route.")
        from stratbox.actions.products.regional_mart.contracts import PERIOD_PROFILES
        if slug == "regional-mart" and scope.removesuffix("-partial") in PERIOD_PROFILES:
            from stratbox.actions.products.regional_mart.periods.publication import check_edition
            check_edition(space.store, refs)
        return aliases[slug].names(slug, scope, members, issue=issue)
    if ref.role == 'records' and meta.get('schema') == 'regional.office-density.annual.v1':
        from stratbox.sdk.space.execution.density import density_names
        if members != ['office-density.csv']:
            raise ValueError('space.density_records_required')
        return density_names(meta, ref.prefix, ref.basis, ref.sha256)
    route = space.routes.resolve(target, meta.get("asset_id"))
    if ref.role == 'records' and meta.get('group_identity'):
        from stratbox.sdk.space.intake.recognition import partition
        from stratbox.sdk.space.acquisition.groups import qualify
        from stratbox.shared.data.codecs.identity import fingerprint
        from stratbox.actions.preparation.selection import service
        if len(refs) != 1:
            raise ValueError('records.pin_mismatch')
        profile, _ = qualify(space, ref, meta['profile_id'], meta['selection_id'], 'source')
        desc = meta['descriptor']
        scope = fingerprint((target, route.asset_id, issue, desc['table'], profile.identity, meta['selection_id']))
        owner = (service(space._catalog, target) if getattr(space._catalog.domains.get(target),
                                                           'statistical_service', None) else None)
        if hasattr(owner, 'filename'):
            scope = fingerprint((scope, desc['edition']))
            names = {ref.member: owner.filename(target, issue, desc['table'], meta['selection_id'], desc['edition'])}
        else:
            names = record_names(space.routes, route, issue, members, 'table', profile=profile.id, selection=scope)
        if ref.prefix != '/'.join((route.prefix, partition(route, issue), route.slot, 'profiles', scope)):
            raise ValueError('records.pin_mismatch')
        return names
    if not ref.prefix.startswith(route.prefix + "/") or not ref.prefix.endswith("/" + route.slot):
        raise ValueError("Mismatched source route.")
    if ref.role == "originals":
        names = {}
        for item in refs:
            if item.member.startswith("source."):
                name = item.metadata.get("filename")
            else:
                name = item.metadata.get("member_filenames", {}).get(item.member)
            if not name or "/" in relative_path(name) or name.startswith("."):
                raise ValueError("No verified publisher filename. Review the original delivery.")
            names[item.member] = name
        return names
    if ref.role == 'records' and meta.get('writer') == 'compact_matrix':
        from stratbox.actions.preparation.selection import service
        owner = service(space._catalog, target)
        if len(refs) != 1 or ref.member != owner.table_roles(target)[0] + '/part-0001.csv':
            raise ValueError('records.pin_mismatch')
        return {ref.member: owner.filename(target, issue)}
    if ref.role in ("readables", "technical"):
        return readable_names(route, issue, members, technical=ref.role == "technical")
    from stratbox.shared.data.space.source_profiles import source_profile
    if route.partition == "capture" and meta.get("date_basis") == "archive":
        route = replace(route, partition="day")
    return record_names(space.routes, route, issue, members, source_profile(route).table)


def migration(space, *, apply, inventory=None):
    if type(apply) is not bool:
        raise ValueError("Expected apply=True or apply=False.")
    if pending := resume_migration(space.store, apply=apply):
        return pending
    inventory = space.store.list() if inventory is None else inventory
    groups, products = defaultdict(list), defaultdict(list)
    for ref in inventory:
        if ref.role == "wiki":
            products[ref.prefix.rsplit("/", 1)[0]].append(ref)
        elif ref.key != ref.relative_path:
            continue
        groups[ref.role, ref.prefix, ref.revision, ref.build].append(ref)
    aliases = {slug: ProductAliases(refs) for slug, refs in products.items()}
    changes, blocked = [], []
    for refs in groups.values():
        try:
            names = _names(space, aliases, refs)
            moves = [(r, names[r.member]) for r in refs if names[r.member] != r.display_name]
            for ref, name in moves:
                replace(ref, display_name=name)
            changes.extend(moves)
        except (ValueError, KeyError, TypeError, OSError) as exc:
            blocked.extend(LayoutChange(r.key, r.relative_path, "conflict", str(exc)) for r in refs)
    bad = space.store.check_receipts(ref for ref, _ in changes)
    if bad:
        blocked.extend(LayoutChange(r.key, r.relative_path, "conflict", "Unverified receipt.")
                       for r, _ in changes if r.key in bad)
        changes = [(r, name) for r, name in changes if r.key not in bad]
    if blocked and apply:
        raise FileExistsError(f"Layout conflict at {blocked[0].key}: {blocked[0].reason}")
    return (*blocked, *space.store.migrate_layout(changes, apply=apply))


def _unknown(space, location):
    parts = PurePosixPath(location).parts
    if parts[0] == "originals":
        from stratbox.shared.data.space.publication import folder
        if "/".join(parts[1:-1]) in {folder(space.routes, r) for r in space.routes.entries}:
            return "manual", "Publisher file awaiting identification."
    if len(parts) < 6 or parts[0] != "originals" or "/".join(parts[1:5]) not in space.routes.by_prefix:
        return "review", "Unregistered file outside a manual source collection."
    directories = parts[5:-1]
    if len(directories) == 1 and not re.fullmatch(r"[reb][0-9]{6,}", directories[0]):
        try:
            SpaceLayout.incoming("/".join(parts[1:5]), issue=directories[0])
        except ValueError:
            pass
        else:
            match = FORM_FILE.fullmatch(parts[-1])
            folder = directories[0]
            if not match or folder in {match[2], "-".join(match.groups()[1:4])}:
                return "manual", "Declared manual input. Confirm issue and source before admission."
    elif not directories:
        return "manual", "Unregistered manual input."
    return "review", "Unexpected nesting, reserved directory or conflicting delivery date."


def _walk(store):
    """Report links, unsafe names and unreadable entries without following them."""
    pending = list(DATA_ROLES)
    while pending:
        location = pending.pop()
        try:
            path = store.checked(location)
            mode = path.lstat().st_mode
            if stat.S_ISDIR(mode):
                children = tuple(location + "/" + item.name for item in path.iterdir())
                parts = location.split("/")
                tail = parts[2:] if parts[0] == "wiki" else parts[5:]
                if not children and (len(tail) > (2 if parts[0] == "wiki" else 1)
                        or any(name in {"rolling", "incoming", "issues", "deliveries"}
                               or re.fullmatch(r"[reb][0-9]{6,}", name) for name in tail)):
                    yield location, "Empty technical directory in the public layer."
                pending.extend(children)
            elif stat.S_ISREG(mode):
                yield location, ""
            else:
                yield location, "Not a regular file."
        except FileNotFoundError:
            if location not in DATA_ROLES:
                yield location, "File disappeared during inspection."
        except (OSError, ValueError) as exc:
            yield location, str(exc)


def audit(space):
    store = space.store
    refs = store.list()
    plans = {p.key: p for p in migration(space, apply=False, inventory=refs)}
    bad = store.check_receipts(refs)
    findings = []
    expected = {r.relative_path: r for r in refs if not r.relative_path.startswith(".") and store.is_current(r)}
    for ref in refs:
        plan = plans.get(ref.key)
        if plan and plan.source_path and expected.get(ref.relative_path) != ref and (
                plan.state == "pending" or (plan.state == "conflict" and ref.key != ref.relative_path)):
            expected.setdefault(plan.source_path, ref)
    for location, reason in _walk(store):
        ref = expected.pop(location, None)
        digest = None
        try:
            if not reason:
                digest = store.inspect_identity(location).sha256
        except (OSError, ValueError) as exc:
            reason = str(exc)
        if ref is None:
            state, message = ("review", reason) if reason else _unknown(space, location)
            findings.append(LayoutFinding(location, None, state, message, None, None, digest, None))
            continue
        plan = plans.get(ref.key)
        state = plan.state if plan else "ready"
        if reason or ref.key in bad or ref.sha256 != digest:
            state = "conflict"
            reason = reason or ("Unverified receipt." if ref.key in bad else "File differs from receipt.")
        findings.append(LayoutFinding(location, plan.relative_path if plan else location, state,
                                      reason or (plan.reason if plan else ""), ref.metadata.get("target"),
                                      ref.metadata.get("issue"), digest, ref.key))
    for location, ref in expected.items():
        plan = plans.get(ref.key)
        if plan and plan.state in {"conflict", "pending"}:
            state, reason = plan.state, plan.reason
        else:
            state, reason = store.probe(ref), "Missing public copy."
        findings.append(LayoutFinding(location, plan.relative_path if plan else location,
                                      state, reason, ref.metadata.get("target"),
                                      ref.metadata.get("issue"), ref.sha256, ref.key))
    return tuple(sorted(findings, key=lambda finding: finding.path))
