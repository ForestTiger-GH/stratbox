"""One-source managed execution. Pins each role before downstream interpretation."""

from __future__ import annotations

from dataclasses import replace
from datetime import date

from stratbox.sdk._space_sources import OFFICES, as_text, invoke, original, source
from stratbox.sdk._space_sources_tables import dbf_readables, office_dataset, office_rows, records
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.dbf import DBFPreservationPolicy


def _find(space, target, role, issue, route, table=None):
    try:
        return space.resolve(target, role=role, issue=issue, asset_id=route.asset_id, table=table)
    except FileNotFoundError:
        return None


def _source_order(ref, deliveries):
    # Revisions identify bytes. The publisher can restore a previous revision.
    return ref.metadata["issue"], deliveries.get(ref.key, 0), ref.revision, ref.build


def _latest_readable(space, route, issue):
    refs = space.inventory(route.target, role="readables", issue=issue, asset_id=route.asset_id)
    deliveries = space.store.delivery_order(refs)
    return max(refs, key=lambda ref: _source_order(ref, deliveries), default=None)


def _prior_source(space, original, derived, retain_original):
    """Match only the same issue and revision. A direct capture can supersede an archive."""
    if not original or not derived:
        return original, derived
    if ((original.prefix, original.revision) == (derived.prefix, derived.revision)
            and original.sha256 == derived.metadata.get("source_sha256")):
        return original, derived
    deliveries = space.store.delivery_order((original, derived))
    if not retain_original and _source_order(original, deliveries) < _source_order(derived, deliveries):
        return None, derived
    return original, None


def _readable_build(space, ref, policy):
    if (ref is None or ref.metadata.get("schema") != "dbf-csv.v1"
            or ref.metadata.get("policy") != fingerprint(policy or DBFPreservationPolicy())):
        return ()
    members = tuple(entry for entry in space.store.list("readables", ref.prefix)
                    if entry.revision == ref.revision and entry.build == ref.build and entry.prefix == ref.prefix)
    from ._space_sources_dbf import verify_edition
    return verify_edition(space, members, policy)


def _obtain(space, box, route, issue, *, material=None, filename=None, format=None,
            observed_at=None, captured_on=None, official_as_of=None, policy=None, force=False,
            retain_original=False, listing=None):
    """Reuse a confirmed input or receive exactly one body and publish its declared outputs."""
    target, role = route.target, route.entry_role
    if role == "readables" and "dbf-to-csv" not in dict(route.purposes):
        raise ValueError(f"No conversion to readables declared for {target}.")
    if target != OFFICES and (captured_on is not None or official_as_of is not None):
        raise ValueError("An office capture date requires a bank offices target.")
    if policy is not None and (role != "readables" or not isinstance(policy, DBFPreservationPolicy)):
        raise ValueError("A DBF preservation policy requires a DBF conversion.")
    network = material is None and space.network_allowed(target)
    force = force or space.mode == "refresh" or (network and space.reuse == "validate")
    cached = None
    if material is None and (not network or (not force and (issue is not None or route.partition == "rolling"))):
        cached = _find(space, target, "originals", issue, route)
        if role == "records" and target == OFFICES and (not retain_original or cached):
            ref = _find(space, target, role, issue, route, table="offices")
            cached, ref = _prior_source(space, cached, ref, retain_original)
            if ref is not None:
                space.store.verify(ref)
                for key, value in (("captured_on", captured_on), ("official_as_of", official_as_of)):
                    if value is not None and ref.metadata.get(key) != as_text(value):
                        raise ValueError("Requested dates contradict the accepted capture.")
                return {"original_refs": (cached,) if cached else (), "records_refs": (ref,)}, None
        if role == "readables" and (not retain_original or cached):
            ref = _latest_readable(space, route, issue)
            cached, ref = _prior_source(space, cached, ref, retain_original)
            refs = _readable_build(space, ref, policy)
            if refs:
                return {"original_refs": (cached,) if cached else (), "readable_refs": refs}, None
    if cached is not None:
        item = original(space, target, cached, route.asset_id)
        if format and item.format != format:
            raise ValueError("Retained and requested formats differ.")
    else:
        if material is None and not network:
            raise FileNotFoundError(f"{target} {as_text(issue)}: supply a file in {space.incoming(target, create=False)}")
        item = source(box, target, route, as_text(issue), material, filename, format, observed_at, listing=listing,
                      pool=space._index_pool if space._execution_depth else None)
    if material is not None and not force and not retain_original:
        if role == "readables":
            # A manual drop may stay in place across runs. Reuse its exact conversion.
            prior = _find(space, target, "originals", item.issue, route)
            _, ref = _prior_source(space, prior, _latest_readable(space, route, item.issue), False)
            if (ref and ref.metadata.get("source_sha256") == item.material.identity.sha256
                    and (not policy or not policy.overrides or ref.metadata.get("filename") == item.filename)):
                refs = _readable_build(space, ref, policy)
                if refs:
                    return {"original_refs": (), "readable_refs": refs}, None
        elif role == "records" and target == OFFICES and captured_on is None and official_as_of is None:
            prior = _find(space, target, "originals", item.issue, route)
            ref = _find(space, target, role, item.issue, route, table="offices")
            _, ref = _prior_source(space, prior, ref, False)
            if ref and ref.metadata.get("source_sha256") == item.material.identity.sha256:
                space.store.verify(ref)
                return {"original_refs": (), "records_refs": (ref,)}, None
    if cached is None and (role == "originals" or retain_original):
        cached, = space.capture(target, item.issue, item.material.data, asset_id=route.asset_id,
                                filename=item.filename, metadata=item.evidence, role="originals")
        # Downstream use is contingent on successful, verified publication.
        space.store.verify(cached)
        item = replace(item, parent=cached)
    outputs = {"original_refs": (cached,) if cached else ()}
    if role == "readables":
        outputs["readable_refs"] = dbf_readables(box, space, route, item, policy)
    elif role == "records" and target == OFFICES:
        raw, receipt = office_rows(box, item, captured_on, official_as_of)
        outputs["records_refs"] = space.capture(target, item.issue, None, role="records",
            members={"offices/part-0001.csv": raw}, asset_id=route.asset_id, parent=cached,
            metadata=receipt, basis=fingerprint(("office-records", receipt)))
    return outputs, item


def _extract(box, route, item, parameters):
    """Interpret one accepted source. A source build precedes alignment or combination."""
    issue = {"issue_id": item.issue, "source_name": item.filename}
    if route.partition == "day":
        issue["as_of"] = date.fromisoformat(item.issue).isoformat()
    params = {**parameters, "format": item.format}
    if route.target == "cbr.service_network.territorial_offices":
        params["as_of"] = issue["as_of"]
    return invoke(box, "operation.series.extract_any", {"material": item.material, "issue": issue},
                  route.target, **params)["dataset"]


def _interpret(space, box, route, item, outputs, parameters):
    if route.target == OFFICES:
        if "records_refs" not in outputs:
            raise ValueError("A bank office refresh requires the observation route.")
        ref, = outputs["records_refs"]
        return office_dataset(box, space.read(ref), ref.metadata)
    if "readable_refs" in outputs:
        from ._space_sources_dbf import readable_dataset
        item, dataset = readable_dataset(space, box, route, outputs["readable_refs"], parameters)
    else:
        dataset = _extract(box, route, item, parameters)
    outputs["records_refs"] = records(space, route.target, route, item, dataset)
    return dataset


def acquire(space, target, issue=None, *, asset_id=None, representation=None, **options):
    """Return the requested first persistent role, without requiring any downstream product."""
    route = space.routes.resolve(target, asset_id, purpose=representation)
    with space.box() as box:
        refs, item = _obtain(space, box, route, issue, **options)
        if route.entry_role == "records" and "records_refs" not in refs:
            _interpret(space, box, route, item, refs, {})
        key = {"originals": "original_refs", "records": "records_refs",
               "readables": "readable_refs"}[route.entry_role]
        if options.get("retain_original") and key != "original_refs":
            return (*refs["original_refs"], *refs[key])
        return refs[key]


def refresh_route(route, representation=None):
    """Apply the authored conversion before either manual admission or online acquisition."""
    if representation is None and "dbf-to-csv" in dict(route.purposes):
        return route.for_purpose("dbf-to-csv")
    return route.for_purpose(representation)


def refresh(space, target, issue=None, *, asset_id=None, product=None, scope=None,
            representation=None, align=False, parameters=None, product_format=None, view_parameters=None, **options):
    """Publish native observations and optionally align, render and publish a scoped product."""
    route = refresh_route(space.routes.resolve(target, asset_id), representation)
    if target == OFFICES and route.entry_role == "originals":
        options["retain_original"] = True
        route = space.routes.resolve(target, asset_id)
    if product is True:
        product = "cbr.offices.table" if target == OFFICES else target + ".regional"
    if product and product not in space.routes.products:
        raise ValueError(f"Unknown product {product}.")
    with space.box() as box:
        if product:
            contract = box.domains.get(product, kind="product").product_contract
            if (not contract or len(contract.profiles) != 1
                    or not any(target in rule.target_ids for rule in contract.member_rules)):
                raise ValueError(f"{product} requires another input or a composite task.")
            profile, = contract.profiles
            if product_format is not None and product_format != profile.format:
                raise ValueError("Incompatible product format.")
            product_format = profile.format
        outputs, item = _obtain(space, box, route, issue, **options)
        dataset = _interpret(space, box, route, item, outputs, parameters or {})
        if align or product:
            dataset = invoke(box, "command.observations.align", {"dataset": dataset}, target)["dataset"]
        if product:
            view = invoke(box, "command.view.prepare", {"dataset": dataset}, product, **(view_parameters or {}))["view"]
            rendered = invoke(box, "command.product.render", {"view": view}, product,
                              format=product_format)["product"]
            if rendered.media_type.split(";")[0] != profile.media_type.split(";")[0]:
                raise ValueError("Unexpected product media type.")
            scope = scope or "issue-" + fingerprint((target, dataset.issue_id, view_parameters or {}))[:16]
            outputs["product_refs"] = space.publish_product(
                product, scope, {"table." + product_format: rendered.data}, parents=outputs["records_refs"],
                metadata={"source": target, "issue": dataset.issue_id, "scope": scope,
                          "coverage": rendered.assessment.status, "media_type": rendered.media_type,
                          "view_parameters": fingerprint(view_parameters or {})})
        return {**outputs, "dataset": dataset, "assessment": dataset.assessment}
