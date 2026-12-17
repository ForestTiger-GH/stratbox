"""Resolve a single physical publication through the admitted source actions."""

from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlsplit

from stratbox.actions.model.targets import FeedTarget
from stratbox.shared.data.materials.acquisition import FetchEvidence
from stratbox.shared.data.materials.attribution import resolve_material_semantics
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.selection import IssueQuery
from stratbox.shared.data.space.layout import relative_path


@dataclass(frozen=True)
class Source:
    material: Material
    issue: str
    filename: str
    format: str
    evidence: dict
    parent: object = None


def invoke(box, action, inputs, target=None, **parameters):
    """Use buffered, portable action outputs within the caller's operating profile."""
    with box.invoke(action, target=target, inputs=inputs, parameters=parameters) as result:
        result.require()
        return {key: result.output(key) for key in result.outputs}


def as_text(value):
    return value.isoformat() if hasattr(value, "isoformat") else str(value or "")


def utc_instant(value):
    stamp = datetime.fromisoformat(as_text(value).replace('Z', '+00:00'))
    if stamp.tzinfo is None:
        raise ValueError("An observation requires a timezone-aware instant.")
    return stamp.astimezone(timezone.utc)


def ref_issue(ref):
    return ref.metadata.get("issue", ref.metadata.get("issue_id", ""))


def publisher_filename(locator):
    """Decode only the URL leaf, exactly once. An endpoint may have no filename."""
    leaf = urlsplit(locator).path.rsplit("/", 1)[-1]
    if not leaf:
        return ""
    name = relative_path(unquote(leaf, errors="strict"))
    if "/" in name:
        raise ValueError("A publisher filename cannot contain a directory.")
    return name


def asset_filename(asset):
    """A local delivery already has a literal filename, including any percent signs."""
    if asset.metadata.get("discovery") == "caller_local":
        return relative_path(Path(asset.locator).name)
    return publisher_filename(asset.locator)


def matches_publisher(catalog, route, filename):
    """Recognize a fixed publication only when its native name identifies one slot."""
    from stratbox.actions.catalog.selection import publication_descriptor, source_records

    if route.partition != "rolling":
        return False
    series = source_records(catalog.domains, include_feeds=False)
    matches = set()
    for candidate in catalog.routes.by_prefix[route.prefix]:
        if candidate.target not in series or candidate.partition != "rolling":
            continue
        _, record = series[candidate.target]
        locator = getattr(record.publication, "locator", None)
        if (locator and publication_descriptor(record).delivery_mode == "fixed_url"
                and publisher_filename(locator).casefold() == filename.casefold()):
            matches.add(candidate.slot)
    if route.slot in matches and len(matches) > 1:
        raise ValueError(f"intake.ambiguous_publication: {filename}")
    return matches == {route.slot}


def original(space, target, ref, asset_id):
    info = ref.metadata
    issue = ref_issue(ref)
    name = info.get("filename") or ref.member
    fmt = info.get("format") or ref.member.rsplit(".", 1)[-1].lower()
    metadata = {"issue_id": issue, "asset_id": asset_id, "filename": name}
    material = Material(space.read(ref), info.get("media_type", "application/octet-stream"),
                        target, charset=info.get("charset"), metadata=metadata)
    return Source(material, issue, name, fmt, dict(info), ref)


def _download(box, target, issue, route, fmt, *, listing=None, pool=None):
    """Collect exactly one selected asset. A fixed endpoint already returned its body."""
    spec = box.sources.descriptor(target)
    is_feed = spec.target_kind == "feed"
    key = FeedTarget(target) if is_feed else target
    # Acquire the publisher archive through its feed. The dependent series
    # identifies the selected workbook after the archive has been opened.
    if route.partition in {"year", "month"} and route.publication_id != target:
        key = FeedTarget(route.publication_id)
    if spec.delivery_mode == "fixed_url":
        if issue:
            raise FileNotFoundError("A live endpoint cannot supply a missing historical capture.")
        query = IssueQuery(mode="rolling")
    else:
        # A rolling publisher may identify its one current attachment by a
        # document key instead of a date. Never coerce that key to a calendar.
        mode = "exact" if issue else "observed" if route.partition == "rolling" else "latest"
        # Annual and monthly listings publish an explicit order, not a calendar
        # day. Select the bound asset even for a series sharing a multi-file feed.
        period_issue = route.partition in {"year", "month"}
        assets = (route.asset_id,) if is_feed or period_issue or route.partition == "rolling" else ()
        query = IssueQuery(mode=mode, issues=(issue,) if issue else (), asset_ids=assets,
                           date_axis="issue_order" if mode == "latest" and period_issue else "issue_id",
                           formats=(fmt,) if fmt else ())
    if listing is None and pool is not None and spec.delivery_mode != "fixed_url":
        from .analytical._publication_index import index_locator, shared_index_access
        locator = index_locator(box.sources.source(getattr(key, 'id', key)))
        inputs = {"query": query}
        if locator and locator in pool:
            inputs["index"] = pool[locator]
        with shared_index_access(pool, None if "index" in inputs else locator):
            checked = invoke(box, "operation.source.check", inputs, key)
        if locator and "index" not in inputs and isinstance(checked.get("evidence"), Material):
            pool[locator] = replace(checked["evidence"], source_id=None)
    elif listing is None:
        checked = invoke(box, "operation.source.check", {"query": query}, key)
    else:
        if not issue or query.mode != "exact":
            raise ValueError("A retained publication listing requires an exact issue.")
        checked = invoke(box, "command.issue.select", {"query": query, "listing": listing}, key)
    selection = checked["selection"]
    if query.mode == "observed" and len(selection.entries) > 1:
        # A dated history on the same page can be ranked without a second HTTP call.
        if all(entry.issue_id and entry.issue_id in {
                entry.metadata.get("modified_on"), entry.metadata.get("published_on")}
               for entry in selection.entries):
            selection = invoke(box, "command.issue.select", {
                "listing": checked["listing"], "query": replace(query, mode="latest")}, key)["selection"]
    if not selection.entries:
        raise FileNotFoundError(f"No matching publication for {target} {issue}.")
    if len(selection.entries) != 1:
        raise ValueError("Ambiguous selection. Specify a single issue, asset and format.")
    entry, = selection.entries
    material = checked.get("material")
    if material is None:
        acquired = invoke(box, "operation.series.acquire", {"selection": selection}, key)
        material, = acquired["materials"]
    selected_issue = entry.issue_id
    if issue and issue != selected_issue:
        raise ValueError("The acquired issue differs from the requested issue.")
    if material.identity.size == 0:
        raise ValueError("Empty acquisition.")
    discovery = {field: entry.metadata[field] for field in
                 ("document_id", "modified_on", "published_on", "index_identity") if entry.metadata.get(field)}
    # A POST endpoint has no per-issue filename. Preserve each JSON response.
    filename = selected_issue + ".json" if target == "fns.sme" else asset_filename(entry)
    return material, selected_issue, filename, discovery


def source(box, target, route, issue, supplied, filename, fmt, observed_at, *, listing=None, pool=None):
    """Separate exact publisher identity from storage coordinates and transport metadata."""
    remote = supplied is None
    if remote:
        supplied, issue, filename, discovery = _download(box, target, issue, route, fmt, listing=listing, pool=pool)
    semantic = resolve_material_semantics(supplied)
    carrier = semantic.carrier
    if not isinstance(carrier, Material):
        raise TypeError("Only bounded source bytes or a buffered material are admitted.")
    if semantic.source_id not in {None, target, route.publication_id}:
        raise ValueError("Supplied material belongs to another source.")
    if semantic.source_id not in {None, target} and semantic.metadata.get("asset_id") != route.asset_id:
        raise ValueError("Supplied feed material belongs to another asset.")
    claimed = as_text(semantic.metadata.get("issue_id"))
    if issue and claimed and claimed != issue:
        raise ValueError("Supplied issue contradicts the material.")
    issue = issue or claimed
    inspected = invoke(box, "command.material.inspect", {"material": carrier})["inspection"]
    if inspected.status != "recognized" or fmt and fmt.lower() != inspected.format:
        raise ValueError(f"Unverified source carrier for {target}: {inspected.status}/{inspected.format}.")
    fmt = inspected.format
    if fmt not in route.formats and not (target == OFFICES and fmt == "csv"):
        raise ValueError(f"Inadmissible source format for {target}: {fmt}.")
    fallback = f"{route.slot}.{fmt}"
    name = relative_path(str(filename or semantic.metadata.get("filename") or fallback))
    if "/" in name:
        raise ValueError("Expected a single filename.")
    suffix = PurePosixPath(name).suffix[1:].lower()
    if suffix != fmt and not (fmt == "html" and suffix == "htm"):
        if not remote and suffix:
            raise ValueError("The filename conflicts with the inspected carrier.")
        name = fallback
    if route.slot.startswith("form-0409"):
        from ._space_intake import FORM_FILE
        match = FORM_FILE.fullmatch(name)
        if match:
            dated = "-".join(match.groups()[1:4])
            if "form-0409" + match[1] != route.slot or issue and dated != issue:
                raise ValueError("The form filename contradicts its source coordinate.")
            issue = dated
    receipt = {"source_sha256": carrier.identity.sha256, "source_size": carrier.identity.size,
               "format": fmt, "media_type": carrier.media_type, "charset": carrier.charset,
               "origin": "network" if remote else "supplied"}
    evidence = next((fact for fact in carrier.lineage if isinstance(fact, FetchEvidence)), None)
    if remote:
        if evidence is None or evidence.material_identity != carrier.identity:
            raise ValueError("The acquisition receipt does not identify this body.")
        receipt.update(discovery, request_identity=evidence.request_identity,
                       observed_at=utc_instant(evidence.observed_at).isoformat())
    elif observed_at is not None:
        receipt.update(observed_at=utc_instant(observed_at).isoformat())
    if target == "fns.sme":
        from ._space_intake import sme_date
        day = sme_date(carrier.data)
        if issue and issue != day:
            raise ValueError("intake.issue_conflict")
        issue = day
    if route.partition == "capture":
        if not remote and issue and observed_at and utc_instant(issue) != utc_instant(observed_at):
            raise ValueError("The office issue and observation time disagree.")
        instant = receipt.get("observed_at") or issue or datetime.now(timezone.utc)
        issue = utc_instant(instant).isoformat()
        receipt.update(observed_at=issue)
    if not issue and route.partition != "rolling":
        raise ValueError(f"A qualified publication issue is required for {target}.")
    metadata = {"issue_id": issue, "asset_id": route.asset_id, "filename": str(name)}
    value = Material(carrier.data, carrier.media_type, target, charset=carrier.charset, metadata=metadata)
    return Source(value, issue, str(name), fmt, receipt)


OFFICES = "cbr.service_network.bank_offices"
