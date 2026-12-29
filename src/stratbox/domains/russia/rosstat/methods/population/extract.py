"""Extract only the requested statistical roles with their source controls."""
from collections.abc import Mapping

from stratbox.core.materials.access import bounded_material_bytes, physical_material
from stratbox.shared.data.materials.carriers import Material
from stratbox.domains.russia.rosstat.common.population.editions import (
    ASSETS, CHANNELS, COLLECTION, LAYOUTS, candidate, carrier_name,
)
from stratbox.domains.russia.rosstat.common.population.records import MEMBERS, RecordWriter, canonical, rows, selection
from stratbox.domains.russia.rosstat.methods.population.books import bind, headers, methodology, require
from stratbox.domains.russia.rosstat.methods.population.values import Hierarchy, municipal_rows, regional_rows
from stratbox.shared.data.assessment import Assessment


def encode(inputs, settings, context):
    target = getattr(settings, "source_id", None)
    require(target in CHANNELS, "rosstat.population_series_mismatch")
    carrier = physical_material(inputs["material"])
    if not isinstance(carrier, Material):
        data = bounded_material_bytes(inputs["material"], context, max_bytes=256 * 1024**2)
        carrier = Material(data, source_id=carrier.source_id, metadata=carrier.metadata)
    incoming = inputs.get("issue") or {}
    if not isinstance(incoming, Mapping):
        incoming = {"issue_id": incoming}
    filename = incoming.get("source_name") or carrier.metadata.get("filename", "")
    match = candidate(filename) if filename else None
    years = {str(v) for v in (incoming.get("issue_id"), context.parameters.get("issue_id"),
             carrier.metadata.get("issue_id"), match and match[1]) if v}
    require(len(years) == 1, "rosstat.population_issue_date_mismatch")
    issue, = years
    require(carrier.source_id in (None, target, settings.publication_id)
            and (not match or match[0] == target)
            and carrier.metadata.get("asset_id", ASSETS[target]) == ASSETS[target],
            "rosstat.population_series_mismatch")
    edition = LAYOUTS.get((target, issue))
    require(edition, "rosstat.population_layout_unsupported")
    fmt = context.parameters.get("format") or carrier.metadata.get("format") or (
        "rar" if carrier.data.startswith(b"Rar!") else "zip" if edition.members else "xlsx")
    roles = selection(target, issue, incoming.get("roles"))
    require(type(incoming.get("mapping_evidence", False)) is bool, "rosstat.population_selection_incomplete")
    independent = incoming.get("independent") is True and len(roles) > 1
    need_regions = bool(set(roles) & {"regions", "averages"})
    need_details = bool(set(roles) & {"municipalities", "localities"}) or not edition.regional
    sheets, origins = bind(carrier, fmt, edition, context, regions=need_regions,
                           municipal=need_details, independent=independent)

    def evaluate(selected, books):
        return _evaluate(books, origins, carrier, target, settings, incoming, issue,
                         fmt, edition, selected, context)

    try:
        return evaluate(roles, sheets)
    except ValueError as error:
        # Retry only table-local semantic checks over the same decoded cells.
        # Missing containers, cancellation and carrier violations stay fatal.
        if not independent or not _local(error):
            raise
        context.checkpoint()
        accepted, failed, findings, meta = {}, {}, [], {}
        for role in roles:
            detail = role in ("municipalities", "localities") or not edition.regional
            isolated = {key: value for key, value in sheets.items()
                        if key != edition.sheet or detail}
            if detail and edition.regional:
                isolated = {key: value for key, value in isolated.items()
                            if key not in (*edition.balance_sheets, edition.regional)}
            try:
                require((edition.sheet if detail else edition.regional) in isolated,
                        "rosstat.population_table_missing")
                value = evaluate((role,), isolated)
            except ValueError as problem:
                if not _local(problem):
                    raise
                failed[role] = str(getattr(problem, "code", None) or problem).split(":")[0]
                continue
            accepted.update(value["tables"])
            previous = meta.get("tables", {})
            meta.update(value["metadata"])
            meta["tables"] = {**previous, **meta["tables"]}
            findings.extend(value["metadata"]["findings"])
        if not accepted or not failed:
            raise
        meta.update(role_failures=failed, findings=findings, coverage="partial")
        return dict(tables=accepted, metadata=meta, assessment=Assessment(
            "partial", tuple(findings + list(failed.values())),
            expected=tuple(roles), observed=tuple(accepted)))


def _local(error):
    code = str(getattr(error, "code", None) or error)
    return code.startswith(("population.", "rosstat.population_"))


def _evaluate(sheets, origins, carrier, target, settings, incoming, issue, fmt, edition, roles, context):
    writers = {name: RecordWriter(name, edition) for name in roles}
    regional = {key: writer for key, writer in writers.items() if key in {"regions", "averages"}}
    details = {key: writer for key, writer in writers.items() if key in {"municipalities", "localities"}}
    need_municipal = bool(details) or not edition.regional
    headers(sheets, edition, issue)
    method = methodology(sheets, edition)
    metadata = dict(publication_channel=CHANNELS[target], source_sha256=carrier.identity.sha256,
                    layout_id=f"{CHANNELS[target]}-{issue}", **method)
    common = dict(publication_id=settings.publication_id, asset_id=ASSETS[target], issue_id=issue,
                  source_path=COLLECTION + "/" + carrier_name(target, issue, fmt),
                  as_of_date=issue + "-01-01", **metadata)
    common["notes"] = canonical([n["sheet"] + "!" + n["cell"] for n in method["notes"]])

    def origin(sheet, table):
        original = origins.get(sheet)
        return dict(common, source_sheet=sheet, source_table=table,
                    member_path=original.metadata["member"] if original else "",
                    member_sha256=original.identity.sha256 if original else "")

    subjects = {}
    metadata["regional_differences"] = []
    metadata["source_members"] = {name: [book.metadata["member"], book.identity.sha256]
                                  for name, book in origins.items()}
    if edition.regional and regional:
        subjects, metadata["controls"], metadata["national_deltas"] = regional_rows(
            sheets, origin(edition.regional, "regions"), edition, regional)
    if need_municipal:
        hierarchy = Hierarchy(details, issue, mapping_evidence=incoming.get("mapping_evidence", False)) if details else None
        metadata["regional_differences"] = municipal_rows(sheets[edition.sheet],
            origin(edition.sheet, "municipalities"), edition, hierarchy,
            writers.get("regions"), subjects, context.checkpoint)
        if hierarchy:
            metadata["hierarchy"] = hierarchy.finish()
    metadata["tables"] = {}
    findings, outputs = [], {}
    for role, writer in writers.items():
        data, description = writer.finish()
        if not writer.count and incoming.get("roles") is None and role in details:
            continue
        require(writer.count > 0 and writer.statuses["reported"] > 0
                and not writer.findings["invalid_person_count"]
                and (role in details or not writer.statuses["unparsed"]), "rosstat.population_count_invalid")
        for index, _ in enumerate(rows(data, role, target, issue, source_hash=carrier.identity.sha256,
                                       metadata=description)):
            if index % 256 == 0:
                context.checkpoint()
        outputs[role] = data
        metadata["tables"][MEMBERS[role]] = description
        findings.extend(role + "." + code for code in sorted(writer.findings))
    if metadata["regional_differences"]:
        findings.append("published_subject_disagreement")
    metadata.update(findings=findings, coverage="complete")
    return dict(tables=outputs, metadata=metadata, assessment=Assessment(
        "partial" if findings else "complete", tuple(findings),
        expected=tuple(outputs), observed=tuple(outputs)))
