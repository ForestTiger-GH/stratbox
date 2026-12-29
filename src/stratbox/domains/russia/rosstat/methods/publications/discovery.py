"""rosstat / methods / publications / discovery."""
from __future__ import annotations
from stratbox.shared.errors import StratboxTypeError, StratboxValueError
from pathlib import PurePosixPath
from urllib.parse import urlsplit
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.publications import PublicationAsset, PublicationListing
from stratbox.shared.data.materials.carriers import Material
from stratbox.domains.russia.rosstat.common.publication_rules import parse_issue
from stratbox.domains.russia.rosstat.common.population.editions import ASSETS, OPERATIONAL, candidate
from stratbox.domains.russia.rosstat.methods.publications.links import parse_page_links
from stratbox.domains.russia.rosstat.common.publication_settings import PublicationRules


def _official(url):
    parts = urlsplit(url)
    return (parts.scheme == "https" and parts.hostname in {"rosstat.gov.ru", "www.rosstat.gov.ru"}
        and parts.username is None and parts.password is None and parts.port in {None, 443})


def _file_url(url):
    from urllib.parse import unquote
    parts = urlsplit(url)
    return _official(url) and not parts.query and unquote(parts.path).startswith(("/storage/mediabank/", "/upload/"))


def scan(inputs, settings: PublicationRules, context):
    material = inputs["index"]
    if not isinstance(material, Material):
        raise StratboxTypeError("rosstat.index_material_required")
    if material.source_id not in {None, settings.source_id, settings.source_id + ".index"}:
        raise StratboxValueError("rosstat.index_source_conflict")
    if material.media_type not in {"text/html", "application/xhtml+xml", "application/octet-stream"}:
        raise StratboxValueError("rosstat.index_media_type_invalid")
    links = parse_page_links(material.data.decode(material.charset or "utf-8"), settings.landing_url, _official)
    entries, findings = [], []
    for link in links:
        context.checkpoint()
        name = PurePosixPath(urlsplit(link.url).path).name
        extension = name.rsplit(".", 1)[-1].casefold() if "." in name else ""
        if extension not in settings.formats:
            if "download" in link.raw_href.casefold() or "/storage/" in link.raw_href.casefold():
                findings.append("unclassified_asset:" + link.raw_href)
            continue
        if not _file_url(link.url):
            findings.append("asset_external_origin:" + link.raw_href)
            continue
        series = settings.source_id.removesuffix('.publications')
        if series in ASSETS:
            native = candidate(name)
            label = " ".join(link.label_literal.casefold().split())
            operational = (series == OPERATIONAL and extension == "xlsx" and
                label.startswith("численность постоянного населения российской федерации "
                                 "по муниципальным образованиям на 1 января "))
            if (not native and not operational) or (native and native[0] != series):
                continue
        issue, evidence, conflicts = parse_issue(settings.issue_rule, name, link.label_literal)
        asset, role, asset_evidence = settings.issue_rule.asset_id(link.label_literal, name)
        if series in ASSETS and issue is not None:
            if native and issue != native[1]:
                findings.append("issue_evidence_conflict:" + link.raw_href)
                continue
            asset, role, asset_evidence = ASSETS[series], "primary", (
                "native_population_filename" if native else "operational_population_label")
        if issue is None or asset is None:
            findings.extend(conflicts or ("asset_identity_unresolved:" + link.raw_href,))
            continue
        entries.append(PublicationAsset(settings.source_id, issue, asset, link.url, extension,
            {"label": link.label_literal, "raw_href": link.raw_href, "position": link.position,
             "issue_evidence": evidence, "asset_role": role, "asset_evidence": asset_evidence,
             "issue_order": tuple(int(part) for part in issue.split("-")),
             "index_identity": material.identity.sha256}))
    keys = {(entry.source_id, entry.issue_id, entry.asset_id, entry.locator) for entry in entries}
    if len(keys) != len(entries):
        entries = list({(e.source_id, e.issue_id, e.asset_id, e.locator): e for e in entries}.values())
    assessment = Assessment("partial" if findings else "unknown", tuple(findings),
        observed=tuple(entry.issue_id + ":" + entry.asset_id for entry in entries),
        qualifications=frozenset({"observed_index_scope", "publisher_inventory_not_certified"}))
    listing = PublicationListing("rosstat", tuple(entries), assessment, (material.identity,))
    return {"listing": listing, "coverage": assessment}
