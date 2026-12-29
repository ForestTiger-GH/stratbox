"""minfin / methods / publications / discovery."""
from stratbox.shared.errors import StratboxValueError
from urllib.parse import unquote, urljoin, urlsplit
from unicodedata import normalize
import re
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.publications import PublicationAsset, PublicationListing
from stratbox.shared.data.materials.carriers import Material
from stratbox.domains.russia.minfin.common.access import ACCESS, allowed_url
from stratbox.domains.russia.minfin.methods.publications.cards import _Anchors, document_attachments
from stratbox.domains.russia.minfin.methods.publications.requests import _parameters


def _key(filename):
    return re.sub(r"[\s_\-–—]+", "_", normalize("NFC", filename).casefold())


def scan(inputs, settings, context):
    material = inputs["index"]
    if not isinstance(material, Material) or len(material.data) > ACCESS.index_bytes:
        raise StratboxValueError("minfin.index.invalid")
    if material.source_id not in {None, settings.family_id + ".index", settings.source_id + ".index"}:
        raise StratboxValueError("minfin.index.source_mismatch")
    html = material.data.decode(material.charset or "utf-8-sig")
    if "\x00" in html or "\ufffd" in html:
        raise StratboxValueError("minfin.index.charset_invalid")
    parameters = _parameters(inputs, context)
    page_url = parameters.get("url", settings.index_url)
    anchors = _Anchors(2000)
    anchors.feed(html)
    anchors.close()
    if anchors.bad_base or anchors.overflow:
        raise StratboxValueError("minfin.index.untrusted_or_oversized")
    if not anchors.links:
        raise StratboxValueError("minfin.index.no_links")
    cards = {}
    for card in document_attachments(html):
        url = urljoin(page_url, card.href)
        if url in cards and cards[url] != card:
            raise StratboxValueError("minfin.index.conflicting_document_evidence")
        cards[url] = card
    entries, findings = {}, []
    for href, label in anchors.links:
        url = urljoin(page_url, href)
        if not allowed_url(url, asset=True):
            continue
        filename = unquote(urlsplit(url).path.rsplit("/", 1)[-1])
        fmt = filename.rsplit(".", 1)[-1].casefold()
        card = cards.get(url)
        documented = [rule for rule in settings.siblings if card and card.document_id == rule.document_id]
        name = _key(filename)
        named = [rule for rule in settings.siblings if name.startswith(_key(rule.prefix))
                 and name.endswith(_key(rule.suffix))]
        if card and card.document_id and named and not documented:
            findings.append("minfin.asset.conflicting_identity:" + filename)
            continue
        if len(documented) > 1 or len(named) > 1 or documented and named and documented[0] != named[0]:
            findings.append("minfin.asset.conflicting_identity:" + filename)
            continue
        rule = documented[0] if documented else named[0] if named else None
        if rule is None:
            findings.append("minfin.asset.unclassified:" + filename)
            continue
        if fmt != rule.format:
            findings.append("minfin.asset.format_conflict:" + filename)
            continue
        marker = card.modified_on or card.published_on if card else None
        issue_id = marker.isoformat() if marker else rule.document_id
        metadata = {"filename": filename, "document_id": rule.document_id,
                    "modified_on": card.modified_on.isoformat() if card and card.modified_on else None,
                    "published_on": card.published_on.isoformat() if card and card.published_on else None,
                    "publication_date": card.published_on.isoformat() if card and card.published_on else None,
                    "label": card.document_title if card else label,
                    "index_identity": material.identity.sha256}
        entries[url] = PublicationAsset(rule.source_id, issue_id, rule.asset_id, url, fmt, metadata)
    if not entries:
        findings.append("minfin.asset.none_in_observed_scope")
    assessment = Assessment("partial" if findings else "complete", tuple(findings),
        observed=tuple(sorted(item.source_id for item in entries.values())),
        qualifications=frozenset({"source.observed_index_page_only"}))
    return {"listing": PublicationListing("minfin", tuple(sorted(entries.values(),
        key=lambda item: (item.source_id, item.issue_id, item.locator))), assessment, (material.identity,)),
        "coverage": assessment}
