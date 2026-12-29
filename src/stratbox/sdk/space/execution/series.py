"""One-source managed execution. Pins each role before downstream interpretation."""

from __future__ import annotations

from dataclasses import dataclass, replace
from contextlib import nullcontext
from datetime import date

from stratbox.domains.russia.rosstat.common.population.editions import CHANNELS as POPULATION_CHANNELS
from stratbox.sdk.space.acquisition.failures import session_failed
from stratbox.sdk.space.acquisition.sources import (
    OFFICES, Source, accepted_original, as_text, invoke, open_original, original, retain_source, source,
)
from stratbox.sdk.space.acquisition.tables import dbf_technical, office_dataset, office_rows, records
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.dbf import DBFPreservationPolicy
from stratbox.shared.data.space.refs import FileRef
from stratbox.shared.data.space.source_profiles import source_profile
from stratbox.shared.errors import StratboxError


def _admit(space, resolution):
    """Recheck the chosen locators before any downstream consumption."""
    route = resolution.requirement.route
    latest = None
    for candidate in resolution.candidates:
        latest, = space.capture(route.target, candidate.issue, candidate.read(),
            asset_id=route.asset_id, filename=candidate.incoming.path.name,
            metadata={'channel': 'incoming'})
    return latest


def _obtain(space, box, route, issue, *, material=None, filename=None, format=None,
            observed_at=None, captured_on=None, official_as_of=None, policy=None, force=False,
            retain_original=False, listing=None, resolution=None, _observations=None, _alongside=None):
    """Reuse a confirmed input or receive exactly one body and publish its declared outputs."""
    target, role = route.target, route.entry_role
    if role == "technical" and "dbf-to-csv" not in dict(route.purposes):
        raise ValueError(f"No conversion to technical declared for {target}.")
    if target != OFFICES and (captured_on is not None or official_as_of is not None):
        raise ValueError("An office capture date requires a bank offices target.")
    if policy is not None and (role != "technical" or not isinstance(policy, DBFPreservationPolicy)):
        raise ValueError("A DBF preservation policy requires a DBF conversion.")
    network = material is None and space.network_allowed(target)
    cached = None
    retain = (resolution.requirement.writes_original if resolution is not None
              else role == 'originals' or retain_original)
    pin = resolution.validation if resolution is not None else None
    report = dict(target=target, issue=as_text(issue), asset_id=route.asset_id,
                  listing_check='not_checked', body_check='not_checked')
    if pin:
        report.update(candidate=pin[0].key, candidate_sha256=pin[0].sha256, observation_pin=pin[1])
    if _observations is not None:
        _observations.append(report)
    if resolution is not None:
        if resolution.action in {'policy_blocked', 'historical_input_required', 'unsupported'}:
            raise FileNotFoundError(resolution.action + ': ' + resolution.reason)
        if resolution.action == 'missing':
            raise FileNotFoundError(f"{target} {as_text(issue)}: supply a file in {space.incoming(target, create=False)}")
        if resolution.action == 'conflict':
            from stratbox.sdk.space.acquisition.failures import InputConflict
            raise InputConflict(resolution.reason)
        for ref in resolution.restore:
            space.store.restore(ref)
        cached = resolution.original
        if resolution.candidates:
            candidate = resolution.candidates[-1]
            issue = candidate.issue
            if role == 'originals' and not retain:
                # A publisher check, if required, remains separate from the
                # candidate. Neither path publishes a managed original.
                if not resolution.follow_up:
                    filename, material = candidate.incoming.path.name, candidate.read()
            elif (role == 'originals' and _alongside is not None and not resolution.follow_up
                    and len(resolution.candidates) == 1):
                # The candidate rechecks its stamp and digest. Share that one read.
                filename, material = candidate.incoming.path.name, candidate.read()
            elif role == 'originals':
                admitted = _admit(space, resolution)
                if resolution.follow_up is None:
                    cached = admitted
            else:
                filename, material = candidate.incoming.path.name, candidate.read()
        if resolution.derived:
            for ref in resolution.derived:
                space.store.verify(ref)
            key = 'technical_refs' if role == 'technical' else 'records_refs'
            return {'original_refs': (cached,) if cached else (), key: resolution.derived}, None
    if cached is not None:
        item = original(space, target, cached, route.asset_id)
        if format and item.format != format:
            raise ValueError("Retained and requested formats differ.")
    else:
        if material is None and not network:
            raise FileNotFoundError(f"{target} {as_text(issue)}: supply a file in {space.incoming(target, create=False)}")
        from stratbox.sdk.space.acquisition.retention import Transfer, owner
        # A requested revalidation needs the journal-backed acquisition owner.
        # Ordinary parse + retention uses one buffered download and two consumers.
        durable = material is None and (
            pin is not None or retain and (_alongside is None or space.reuse == 'validate'))
        with owner(space) if durable else nullcontext(box) as selected:
            transfer = Transfer(space, selected, retain, pin) if durable else None
            decode = role != 'originals' or bool(resolution and resolution.requirement.interpret)
            item = source(selected, target, route, as_text(issue), material, filename, format, observed_at,
                          listing=listing, pool=space._index_pool if space._execution_depth else None,
                          transfer=transfer, decode=decode)
            report['issue'] = item.issue
            if material is None:
                status = item.evidence['http_status']
                check = ('validated' if status == 304 else 'unchanged' if pin and
                         pin[0].sha256 == item.material.identity.sha256 else 'changed' if pin else 'read')
                report.update(listing_check=item.evidence['listing_check'], body_check=check, http_status=status,
                              observed_at=item.evidence['observed_at'], sha256=item.material.identity.sha256)
            if retain:
                if resolution and resolution.candidates and not resolution.follow_up:
                    item = replace(item, evidence={**item.evidence, 'channel': 'incoming'})

                def commit():
                    ref = retain_source(space, route, item, payload=transfer.path if transfer else None)
                    if transfer:
                        space.store.verify(ref)
                    return ref

                cached = _alongside(item, commit) if _alongside is not None else commit()
                if cached:
                    item = replace(item, parent=cached)
            if transfer and (digest := transfer.publish(cached or (pin[0] if pin else None))):
                report['observation'] = digest
    outputs = {"original_refs": (cached,) if cached else ()}
    if role == "technical":
        from stratbox.sdk.space.execution.staged import stage_conversions
        with stage_conversions(space):
            outputs["technical_refs"] = dbf_technical(box, space, route, item, policy)
    elif role == "records" and target == OFFICES:
        raw, receipt = office_rows(box, item, captured_on, official_as_of)
        outputs["_capture_bytes"] = raw
        outputs["records_refs"] = space.capture(target, item.issue, None, role="records",
            members={"offices/part-0001.csv": raw}, asset_id=route.asset_id, parent=cached,
            metadata=receipt, basis=fingerprint(("office-records", receipt)))
    return outputs, item


def _extract(box, route, item, parameters, *, after_submit=None):
    """Interpret one accepted source. A source build precedes alignment or combination."""
    issue = {"issue_id": item.issue, "source_name": item.filename}
    if route.partition == "day":
        issue["as_of"] = date.fromisoformat(item.issue).isoformat()
    params = {**parameters, "format": item.format}
    if route.target == "cbr.service_network.territorial_offices":
        params["as_of"] = issue["as_of"]
    payload = ({"physical": item.physical} if getattr(item, "physical", None) is not None
               else {"material": item.material})
    return invoke(box, "operation.series.extract_any", {**payload, "issue": issue},
                  route.target, after_submit=after_submit, **params)["dataset"]


@dataclass(frozen=True)
class OriginalResult:
    """Independent, in-memory outcomes for one authenticated source body."""
    source: Source
    dataset: SourceDataset | None
    original_ref: FileRef | None
    parse_error: Exception | None
    retention_error: Exception | None


def _process(box, route, item, parameters, commit=None):
    """Run the parser in Core while the owning thread handles the optional write."""
    reference, dataset = item.parent, None
    parse_error = retention_error = None
    attempted = False

    def publish():
        nonlocal reference, attempted, retention_error
        attempted = True
        try:
            reference = commit()
        except (OSError, KeyError, ValueError, StratboxError) as error:
            if session_failed(error) or getattr(error, 'outcome', None) in {'cancelled', 'unknown'}:
                raise
            retention_error = error

    try:
        dataset = _extract(box, route, item, parameters, after_submit=publish if commit else None)
    except (OSError, KeyError, ValueError, StratboxError) as error:
        if session_failed(error) or getattr(error, 'outcome', None) in {'cancelled', 'unknown'}:
            raise
        parse_error = error
        if commit is not None and not attempted:
            # Even a failed parser preparation cannot invalidate an admitted original.
            publish()
    return OriginalResult(replace(item, parent=reference), dataset, reference, parse_error, retention_error)


def process_original(space, target, issue=None, *, material=None, reference=None, asset_id=None,
                     filename=None, format=None, sha256=None, retain=False, parameters=None):
    """Parse a publisher body, supplied bytes or a pinned O without any implicit table write.

    With neither material nor reference this is an explicit publisher request.
    A supplied reference always means local access, including on an online space.
    Errors before admission reject the request. After admission the two outcomes
    are returned separately, so a failed copy cannot discard the parsed dataset.
    """
    if type(retain) is not bool:
        raise TypeError('Expected a boolean retention choice.')
    if reference is not None and (material is not None or filename is not None):
        raise ValueError('space.ambiguous_material')
    if reference is not None and asset_id is None and isinstance(reference, FileRef):
        asset_id = reference.metadata.get('asset_id')
    route = space.routes.resolve(target, asset_id, purpose='originals')
    profile = source_profile(route)
    if target in POPULATION_CHANNELS or target == OFFICES or profile.reader != 'source-observations.v1':
        raise ValueError('space.no_record_method')
    options = dict(parameters or {})
    if 'after_submit' in options or 'format' in options:
        raise ValueError('space.invalid_parameters')
    if reference is not None:
        item = open_original(space, target, issue, reference=reference, asset_id=asset_id,
                             sha256=sha256, decode=True)
        if format and format != item.format:
            raise ValueError('Retained and requested formats differ.')
    with space.box() as box:
        if reference is None:
            item = accepted_original(space, box, route, issue, material, filename, format, sha256)

        def commit():
            return retain_source(space, route, item)

        return _process(box, route, item, options, commit if retain and reference is None else None)


def _interpret(space, box, route, item, outputs, parameters, *, parsed=None):
    if route.target == OFFICES:
        if "records_refs" not in outputs:
            raise ValueError("A bank office refresh requires the observation route.")
        ref, = outputs["records_refs"]
        raw = outputs.pop("_capture_bytes", None)
        return office_dataset(box, space.read(ref) if raw is None else raw, ref.metadata)
    if "technical_refs" in outputs:
        from stratbox.sdk.space.acquisition.dbf import technical_dataset
        item, dataset = technical_dataset(space, box, route, outputs["technical_refs"], parameters)
    else:
        dataset = parsed if parsed is not None else _extract(box, route, item, parameters)
    outputs["records_refs"] = records(space, route.target, route, item, dataset, parameters=parameters)
    return dataset


def acquire(space, target, issue=None, *, asset_id=None, representation=None, **options):
    """Return the requested first persistent role, without requiring any downstream product."""
    route = options["resolution"].requirement.route
    with space.box() as box:
        refs, item = _obtain(space, box, route, issue, **options)
        if route.entry_role == "records" and "records_refs" not in refs:
            if target in POPULATION_CHANNELS:
                from stratbox.sdk.space.acquisition.population import publish
                refs = publish(space, box, route, item, refs)
            else:
                _interpret(space, box, route, item, refs, {})
        key = {"originals": "original_refs", "records": "records_refs",
               "technical": "technical_refs"}[route.entry_role]
        if options.get("retain_original") and key != "original_refs":
            return (*refs["original_refs"], *refs[key])
        return refs[key]


def refresh(space, target, issue=None, *, asset_id=None, product=None, scope=None,
            representation=None, align=False, parameters=None, product_format=None, view_parameters=None,
            _accepted=None, _population_roles=None, **options):
    """Publish native observations and optionally align, render and publish a scoped product."""
    route = options["resolution"].requirement.route
    if product is True:
        from stratbox.actions.preparation.selection import product_for
        product = "cbr.offices.table" if target == OFFICES else product_for(space._catalog, target)
    if product and product not in space.routes.products:
        raise ValueError(f"Unknown product {product}.")
    with space.box() as box:
        if product:
            record = box.domains.get(product, kind="product")
            contract = record.product_contract
            statistical = bool((record.settings or {}).get("view_profiles"))
            if (not contract or len(contract.profiles) != 1
                    or not any(target in rule.target_ids for rule in contract.member_rules)):
                raise ValueError(f"{product} requires another input or a composite task.")
            profile, = contract.profiles
            if product_format is not None and product_format != profile.format:
                raise ValueError("Incompatible product format.")
            product_format = profile.format
        resolution = options["resolution"]
        if resolution.records:
            from stratbox.sdk.space.acquisition.records import records_dataset
            for ref in resolution.restore:
                space.store.restore(ref)
            for ref in resolution.members:
                space.store.verify(ref)
            outputs = {"original_refs": (resolution.original,) if resolution.original else ()}
            if resolution.derived:
                outputs["technical_refs"] = resolution.derived
            outputs["records_refs"] = resolution.records
            dataset = records_dataset(space, resolution.records[0], box=box)
        else:
            parsed = None

            def alongside(item, commit):
                nonlocal parsed
                parsed = _process(box, route, item, parameters or {}, commit)
                return parsed.original_ref

            regular = (route.entry_role == 'originals' and target not in POPULATION_CHANNELS
                       and target != OFFICES and source_profile(route).reader == 'source-observations.v1')
            outputs, item = _obtain(space, box, route, issue,
                                    _alongside=alongside if regular else None, **options)
            if _accepted is not None:
                _accepted.extend(ref for key, group in outputs.items() if key.endswith("_refs") for ref in group)
            if route.target in POPULATION_CHANNELS:
                from stratbox.sdk.space.acquisition.population import publish
                return publish(space, box, route, item, outputs, roles=_population_roles)
            if parsed is not None:
                # The managed refresh contract still requires its requested original.
                # Preserve accepted refs and never advertise a failed write as confirmed.
                if parsed.retention_error is not None:
                    raise parsed.retention_error
                if parsed.parse_error is not None:
                    raise parsed.parse_error
            dataset = _interpret(space, box, route, item, outputs, parameters or {},
                                 parsed=parsed.dataset if parsed else None)
        assessment, issue_id = dataset.assessment, dataset.issue_id
        if align or (product and not statistical):
            action = ("operation.observations.align" if getattr(
                box.domains.get(target, kind="series"), "statistical_service", None)
                else "command.observations.align")
            aligned = invoke(box, action, {"dataset": dataset}, target)
            dataset = aligned["dataset"]
            assessment = aligned.get("assessment", assessment)
        if product:
            if statistical:
                params = {"view_profile": "aligned" if align else "native",
                          **(view_parameters or {}), "format": product_format}
                rendered = invoke(box, "operation.product.render", {"dataset": dataset}, product,
                                  **params)["representation"]
            else:
                view = invoke(box, "command.view.prepare", {"dataset": dataset}, product, **(view_parameters or {}))["view"]
                rendered = invoke(box, "command.product.render", {"view": view}, product,
                                  format=product_format)["product"]
            if rendered.media_type.split(";")[0] != profile.media_type.split(";")[0]:
                raise ValueError("Unexpected product media type.")
            scope = scope or "issue-" + fingerprint((target, issue_id, view_parameters or {}))[:16]
            outputs["product_refs"] = space.publish_product(
                product, scope, {"table." + product_format: rendered.data}, parents=outputs["records_refs"],
                metadata={"source": target, "issue": issue_id, "scope": scope,
                          "coverage": rendered.assessment.status, "media_type": rendered.media_type,
                          "view_parameters": fingerprint(view_parameters or {})})
        return {**outputs, "dataset": dataset, "assessment": assessment}
