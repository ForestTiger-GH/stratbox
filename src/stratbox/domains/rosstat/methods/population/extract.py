"""Interpret one physical publication, qualify both roles, then release the CSV pair."""
from collections.abc import Mapping

from stratbox.core.materials.access import bounded_material_bytes, physical_material
from stratbox.shared.data.materials.carriers import Material
from stratbox.domains.rosstat.common.population.editions import (
    ASSETS, CHANNELS, COLLECTION, LAYOUTS, candidate, carrier_name,
)
from stratbox.domains.rosstat.common.population.records import MEMBERS, ROLES, RecordWriter, canonical, rows
from stratbox.domains.rosstat.methods.population.books import bind, headers, methodology, require
from stratbox.domains.rosstat.methods.population.values import municipal_rows, regional_rows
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
    sheets, origins = bind(carrier, fmt, edition, context)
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

    writers = {name: RecordWriter(name, edition) for name in ROLES}
    subjects = {}
    if edition.regional:
        subjects, metadata["controls"], metadata["national_deltas"] = regional_rows(
            sheets[edition.regional], origin(edition.regional, "regions"), edition, writers["regions"])
    metadata["regional_differences"] = municipal_rows(sheets[edition.sheet],
        origin(edition.sheet, "municipalities"), edition, writers["municipalities"],
        writers["regions"], subjects, context.checkpoint)
    metadata["tables"] = {}
    findings, outputs = [], {}
    for role, writer in writers.items():
        data, description = writer.finish()
        require(writer.count > 0 and writer.statuses["reported"] > 0
                and not writer.findings["invalid_person_count"], "rosstat.population_count_invalid")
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
    return dict(outputs, metadata=metadata, assessment=Assessment(
        "partial" if findings else "complete", tuple(findings), expected=ROLES, observed=ROLES))
