"""Resolve a single physical publication through the admitted source actions."""

from contextlib import suppress
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlsplit

from stratbox.shared.data.space.source_profiles import source_profile
from stratbox.actions.model.targets import FeedTarget
from stratbox.shared.data.materials.acquisition import FetchEvidence
from stratbox.shared.data.materials.attribution import resolve_material_semantics
from stratbox.shared.data.materials.carriers import Material, ImmutableMaterialRef
from stratbox.shared.data.physical import JsonEvidence
from stratbox.shared.data.selection import IssueQuery
from stratbox.shared.data.space.layout import relative_path
from stratbox.shared.data.space.refs import FileRef


@dataclass(frozen=True)
class Source:
    material: Material | ImmutableMaterialRef
    issue: str
    filename: str
    format: str
    evidence: dict
    parent: object = None
    physical: JsonEvidence | None = None


def invoke(box, action, inputs, target=None, *, after_submit=None, **parameters):
    """Use buffered, portable action outputs within the caller's operating profile."""
    run = getattr(box, '_managed_run', None)
    if run is not None:
        if after_submit is None:
            return run.record_action(box, action, inputs, target, parameters)
        return run.record_action(box, action, inputs, target, parameters, after_submit=after_submit)
    if after_submit is not None:
        handle = box.submit(action, target=target, inputs=inputs, parameters=parameters)
        try:
            after_submit()
        except BaseException:
            with suppress(Exception):
                handle.cancel()
            with suppress(Exception):
                handle.result().close()
            raise
        with handle.result() as result:
            result.require()
            return {key: result.output(key) for key in result.outputs}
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
    for candidate in catalog.routes.entries:
        if candidate.prefix.rsplit('/', 1)[0] != route.prefix.rsplit('/', 1)[0]:
            continue
        if candidate.target not in series or candidate.partition != "rolling":
            continue
        _, record = series[candidate.target]
        locator = getattr(record.publication, "locator", None)
        if (locator and publication_descriptor(record).delivery_mode == "fixed_url"
                and publisher_filename(locator).casefold() == filename.casefold()):
            matches.add((candidate.prefix, candidate.slot))
    if (route.prefix, route.slot) in matches and len(matches) > 1:
        raise ValueError(f"intake.ambiguous_publication: {filename}")
    return matches == {(route.prefix, route.slot)}


def original(space, target, ref, asset_id):
    info = ref.metadata
    issue = ref_issue(ref)
    name = info.get("filename") or ref.member
    fmt = info.get("format") or ref.member.rsplit(".", 1)[-1].lower()
    metadata = {"issue_id": issue, "asset_id": asset_id, "filename": name}
    material = Material(space.read(ref), info.get("media_type", "application/octet-stream"),
                        target, charset=info.get("charset"), metadata=metadata)
    return Source(material, issue, name, fmt, dict(info), ref)


def publisher_issue(route, issue):
    """Resolve the current-asset selector before forming a publisher query."""
    return None if route.partition == "rolling" and issue == "rolling" else issue


def _download(box, target, issue, route, fmt, *, listing=None, pool=None, transfer=None):
    """Collect exactly one selected asset. A fixed endpoint already returned its body."""
    spec = box.sources.descriptor(target)
    is_feed = spec.target_kind == "feed"
    key = FeedTarget(target) if is_feed else target
    # Acquire the publisher archive through its feed. The dependent series
    # identifies the selected workbook after the archive has been opened.
    if route.partition in {"year", "month"} and route.publication_id != target:
        key = FeedTarget(route.publication_id)
    issue = publisher_issue(route, issue)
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
    if transfer is not None and spec.delivery_mode == "fixed_url":
        binding = transfer.binding(target, '', 'main', fmt)
        checked = invoke(box, 'operation.source.check', dict(query=query, **binding), key,
                         placement=transfer.placement())
    elif listing is None and pool is not None and spec.delivery_mode != "fixed_url":
        checked = pool.check_action(box, key, query, invoke)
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
    observation = checked.get('acquisition_evidence')
    if material is None:
        inputs, options = {'selection': selection}, {}
        if transfer is not None:
            from stratbox.actions.operations._transfer import transfer_key
            binding = transfer.binding(entry.source_id, entry.issue_id, entry.asset_id, entry.format)
            inputs['transfers'] = {transfer_key(entry): binding}
            options['placement'] = transfer.placement()
        acquired = invoke(box, "operation.series.acquire", inputs, key, **options)
        if transfer is not None:
            observation, = acquired['observations']
        material, = acquired["materials"]
    selected_issue = entry.issue_id
    if issue and issue != selected_issue:
        raise ValueError("The acquired issue differs from the requested issue.")
    if material.identity.size == 0:
        raise ValueError("Empty acquisition.")
    discovery = {field: entry.metadata[field] for field in
                 ("document_id", "modified_on", "published_on", "index_identity") if entry.metadata.get(field)}
    # A POST endpoint has no per-issue filename. Preserve each JSON response.
    filename = selected_issue + ".json" if source_profile(route).family == "sme" else asset_filename(entry)
    discovery['listing_check'] = ('not_applicable' if spec.delivery_mode == 'fixed_url'
                                  else 'provided' if listing is not None else 'observed')
    return material, selected_issue, filename, discovery, observation


def source(box, target, route, issue, supplied, filename, fmt, observed_at, *, listing=None, pool=None,
           transfer=None, decode=True):
    """Separate exact publisher identity from storage coordinates and transport metadata."""
    remote = supplied is None
    if remote:
        supplied, issue, filename, discovery, observation = _download(
            box, target, issue, route, fmt, listing=listing, pool=pool, transfer=transfer)
    if isinstance(supplied, bytes):
        supplied = Material(supplied)
    semantic = resolve_material_semantics(supplied)
    carrier = semantic.carrier
    if not isinstance(carrier, Material) and not (remote and transfer and isinstance(carrier, ImmutableMaterialRef)):
        raise TypeError("Only bounded source bytes or a buffered material are admitted.")
    if semantic.source_id not in {None, target, route.publication_id}:
        raise ValueError("Supplied material belongs to another source.")
    if semantic.source_id not in {None, target} and semantic.metadata.get("asset_id") != route.asset_id:
        raise ValueError("Supplied feed material belongs to another asset.")
    claimed = as_text(semantic.metadata.get("issue_id"))
    if route.partition == "capture" and claimed:
        claimed = utc_instant(claimed).isoformat()
        issue = utc_instant(issue).isoformat() if issue else issue
    if issue and claimed and claimed != issue:
        raise ValueError("Supplied issue contradicts the material.")
    issue = issue or claimed
    inspected = invoke(box, "command.material.inspect", {"material": carrier})["inspection"]
    from stratbox.sdk.space.intake.recognition import historical_rar
    suffix = PurePosixPath(str(filename or semantic.metadata.get('filename') or '')).suffix[1:].lower()
    exceptional_rar = (isinstance(carrier, Material) and inspected.format == 'rar'
                       and historical_rar(target, issue, suffix, carrier.data))
    if inspected.status != "recognized" or (fmt and fmt.lower() != inspected.format
            and not (exceptional_rar and fmt.lower() == 'zip')):
        raise ValueError(f"Unverified source carrier for {target}: {inspected.status}/{inspected.format}.")
    fmt = inspected.format
    if fmt not in route.formats and not (source_profile(route).family == "capture" and fmt == "csv"):
        raise ValueError(f"Inadmissible source format for {target}: {fmt}.")
    fallback = f"{route.slot}.{fmt}"
    name = relative_path(str(filename or semantic.metadata.get("filename") or fallback))
    if "/" in name:
        raise ValueError("Expected a single filename.")
    suffix = PurePosixPath(name).suffix[1:].lower()
    if suffix != fmt and not exceptional_rar and not (fmt == "html" and suffix == "htm"):
        if not remote and suffix:
            raise ValueError("The filename conflicts with the inspected carrier.")
        name = fallback
    if route.asset_id in ("population_workbook", "population_operational"):
        from stratbox.domains.russia.rosstat.common.population.editions import candidate
        if native := candidate(name):
            if native[0] != target or issue and native[1] != issue:
                raise ValueError("intake.issue_conflict")
            issue = native[1]
    if target.startswith("frg."):
        from stratbox.domains.russia.frank_rg.methods.publications.recognition import recognize
        rule, native, carrier_format, reason = recognize(name)
        if reason or rule.source_id != target or carrier_format != fmt or issue and native.text != issue:
            raise ValueError("intake.issue_conflict")
        issue = native.text
    if route.slot.startswith("form-0409"):
        from stratbox.sdk.space.intake.recognition import FORM_FILE
        match = FORM_FILE.fullmatch(name)
        if match:
            dated = "-".join(match.groups()[1:4])
            if "form-0409" + match[1] != route.slot or issue and dated != issue:
                raise ValueError("The form filename contradicts its source coordinate.")
            issue = dated
    receipt = {"source_sha256": carrier.identity.sha256, "source_size": carrier.identity.size,
               "format": fmt, "media_type": carrier.media_type, "charset": carrier.charset,
               "origin": "network" if remote else "supplied"}
    if exceptional_rar:
        receipt.update(declared_format='zip', carrier_exception='2016-09-01')
    if remote:
        evidence = observation or next((fact for fact in reversed(carrier.lineage)
                                        if isinstance(fact, FetchEvidence)), None)
        if evidence is None or evidence.material_identity != carrier.identity:
            raise ValueError("The acquisition receipt does not identify this body.")
        if transfer is not None:
            transfer.verify(carrier, evidence)
        receipt.update(discovery, request_identity=evidence.request_identity, http_status=evidence.status_code,
                       observed_at=utc_instant(evidence.observed_at).isoformat())
    elif observed_at is not None:
        receipt.update(observed_at=utc_instant(observed_at).isoformat())
    if isinstance(carrier, ImmutableMaterialRef) and (decode or source_profile(route).family == 'sme'):
        carrier = invoke(box, 'command.material.read', {'location': carrier},
                         placement='buffered', max_bytes=128 * 1024**2)['material']
    physical = None
    if source_profile(route).family == "sme":
        from stratbox.sdk.space.intake.recognition import sme_date
        if decode:
            physical = invoke(box, 'command.json.decode', {'material': carrier})['physical']
        day = sme_date(physical if physical is not None else carrier.data)
        if issue and issue != day:
            raise ValueError("intake.issue_conflict")
        issue = day
    if route.partition == "capture":
        if not remote and issue and observed_at and utc_instant(issue) != utc_instant(observed_at):
            raise ValueError("The office issue and observation time disagree.")
        instant = receipt.get("observed_at") or issue
        if not instant:
            raise ValueError("A manual bank office capture requires observed_at or a UTC timestamp.")
        issue = utc_instant(instant).isoformat()
        receipt.update(observed_at=issue)
    if not issue and route.partition != "rolling":
        raise ValueError(f"A qualified publication issue is required for {target}.")
    if not remote:
        _check_claim(semantic, route, issue)
    metadata = {"issue_id": issue, "asset_id": route.asset_id, "filename": str(name)}
    value = (Material(carrier.data, carrier.media_type, target, charset=carrier.charset, metadata=metadata)
             if isinstance(carrier, Material) else carrier)
    if physical is not None:
        if physical.material.identity != value.identity:
            raise ValueError('intake.issue_conflict')
        physical = replace(physical, material=value)
    return Source(value, issue, str(name), fmt, receipt, physical=physical)


def _check_claim(semantic, route, issue):
    """Reject contradictions before normalising the carrier for a consumer."""
    info = semantic.metadata
    carrier = semantic.carrier
    allowed = {None, route.target, route.publication_id}
    if (carrier.source_id not in allowed or info.get('source_id') not in allowed
            or info.get('target') not in allowed
            or semantic.attribution and carrier.source_id not in {None, semantic.source_id}):
        raise ValueError('source.context_conflict')
    if info.get('source_sha256', semantic.physical_identity.sha256) != semantic.physical_identity.sha256:
        raise ValueError('space.original_pin_mismatch')
    if info.get('asset_id') not in (None, '', route.asset_id, *route.aliases):
        raise ValueError('source.selected_asset_conflict')
    selected = issue or info.get('issue_id')
    if selected and info.get('issue') and as_text(info['issue']) != as_text(selected):
        raise ValueError('intake.issue_conflict')
    for use in semantic.source_uses:
        key = use.coordinate
        if (key.source_id not in allowed or key.asset_id not in (None, route.asset_id, *route.aliases)
                or selected and key.issue_id not in (None, selected)
                or key.material_identity not in (None, semantic.physical_identity)):
            raise ValueError('source.context_conflict')


def _check_pin(space, route, ref, issue, sha256):
    from stratbox.sdk.space.intake.recognition import partition
    info = ref.metadata
    day = ref_issue(ref)
    expected = '/'.join((route.prefix, partition(route, day), route.slot))
    # A feed and its registered series can own the same physical asset.
    # Require the catalog to attest that relationship before attaching a use.
    owner = space.routes.resolve(info.get('target'), route.asset_id, purpose='originals')
    if (ref.role != 'originals' or not ref.member.startswith('source.') or '/' in ref.member
            or ref.prefix != expected or info.get('slot') != route.slot
            or owner.prefix != route.prefix or owner.slot != route.slot
            or owner.publication_id != route.publication_id or owner.asset_id != route.asset_id
            or owner.partition != route.partition or info.get('publication_id') != route.publication_id
            or info.get('asset_id') != route.asset_id or info.get('issue_id', day) != day
            or issue is not None and day != as_text(issue)
            or sha256 is not None and sha256 != ref.sha256
            or info.get('source_sha256', ref.sha256) != ref.sha256):
        raise ValueError('space.original_pin_mismatch')


def open_original(space, target, issue=None, *, reference=None, asset_id=None, sha256=None, decode=False):
    """Open one authenticated local occurrence. A pin never falls back to another revision."""
    space._check()
    if reference is not None and not isinstance(reference, FileRef):
        raise TypeError('An original reference must be a managed FileRef.')
    if asset_id is None and reference is not None:
        asset_id = reference.metadata.get('asset_id')
    route = space.routes.resolve(target, asset_id, purpose='originals')
    if reference is None:
        reference = space.resolve(target, issue=issue, asset_id=route.asset_id)
    ref = space.store.inspect_member(reference)
    _check_pin(space, route, ref, issue, sha256)
    value = original(space, target, ref, route.asset_id)
    # Inspect the exact bytes that space.read authenticated, without repairing an alias.
    with space.box() as box:
        checked = source(box, target, route, value.issue, value.material, value.filename,
                         value.format, value.evidence.get('observed_at'), decode=decode)
    return replace(checked, parent=ref, evidence={**value.evidence, 'origin': 'stored',
                                                 'source_sha256': ref.sha256})


def accepted_original(space, box, route, issue, material, filename, fmt, sha256, *, decode=True):
    """Select a supplied body or an explicitly requested publisher read without persistence."""
    from stratbox.sdk.space.intake.recognition import issue_key, partition
    day = issue_key(issue)
    if day:
        partition(route, day)
    if material is None and (source_profile(route).local_only or not space.network_allowed(route.target)):
        raise FileNotFoundError('space.publisher_unavailable')
    item = source(box, route.target, route, day, material, filename, fmt, None,
                  pool=space._index_pool if space._execution_depth else None, decode=decode)
    partition(route, item.issue)
    if sha256 is not None and sha256 != item.material.identity.sha256:
        raise ValueError('space.original_pin_mismatch')
    return item


def retain_source(space, route, item, *, payload=None):
    """Write an accepted original once via the route's managed publication owner."""
    from stratbox.sdk.space.session import current_run
    run = current_run(space)
    if run is not None:
        run.check_cancelled()
    identity = item.material.identity
    if item.evidence.get('source_sha256') != identity.sha256:
        raise ValueError('space.original_pin_mismatch')
    ref, = space.capture(route.target, item.issue, item.material.data if payload is None else payload,
                         asset_id=route.asset_id, filename=item.filename, metadata=item.evidence,
                         role='originals')
    _check_pin(space, route, ref, item.issue, identity.sha256)
    if ref.size != identity.size:
        raise ValueError('space.original_pin_mismatch')
    return ref


def retain_original(space, target, issue=None, *, material, asset_id=None, filename=None,
                    format=None, sha256=None):
    """Retain supplied bytes only. No publisher request or statistical interpretation."""
    if material is None:
        raise ValueError('space.original_material_required')
    route = space.routes.resolve(target, asset_id, purpose='originals')
    with space.box() as box:
        item = accepted_original(space, box, route, issue, material, filename, format, sha256, decode=False)
        return retain_source(space, route, item)


OFFICES = "cbr.service_network.bank_offices"
