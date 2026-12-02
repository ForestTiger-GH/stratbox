"""Methods publications discovery."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError
from html.parser import HTMLParser
from pathlib import PurePosixPath
import re
from urllib.parse import urljoin, urlsplit
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.publications import PublicationAsset, PublicationListing
from stratbox.shared.data.materials.attribution import IdentifiedMaterial
from stratbox.shared.data.materials.carriers import Material
from stratbox.domains.cbr.methods.publications._shared import _allowed, _date, _escrow_issue, _parameters


class _Links(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links = []
        self.current = None

    def handle_starttag(self, tag, attrs):
        if tag.casefold() == "a":
            self.current = (dict(attrs).get("href"), [])

    def handle_data(self, text):
        if self.current is not None:
            self.current[1].append(text)

    def handle_endtag(self, tag):
        if tag.casefold() == "a" and self.current is not None:
            href, parts = self.current
            if href:
                self.links.append((href, " ".join(parts)))
            self.current = None


def scan(inputs, settings, context):
    supplied = inputs.get("index")
    if isinstance(supplied, IdentifiedMaterial):
        if supplied.source_id not in {settings.series_id, settings.series_id + ".index"}:
            raise StratboxValueError("cbr.index_source_mismatch")
        supplied = supplied.material
    if not isinstance(supplied, Material):
        raise StratboxValueError("cbr.supplied_index_required")
    if supplied.source_id not in {None, settings.series_id, settings.series_id + ".index"}:
        raise StratboxValueError("cbr.index_source_mismatch")
    if settings.kind in {"fixed", "page"}:
        entries = (PublicationAsset(settings.series_id, "", "main", settings.locator,
            "html" if settings.kind == "page" else PurePosixPath(urlsplit(settings.locator).path).suffix.lstrip(".")),)
    else:
        parser = _Links()
        parser.feed(supplied.data.decode(supplied.charset or "utf-8"))
        entries = []
        seen = set()
        limit = int(_parameters(context).get("max_links", 10000))
        if limit < 1:
            raise StratboxValueError("cbr.link_limit_invalid")
        if len(parser.links) > limit:
            raise StratboxValueError("cbr.index_link_limit")
        for href, label in parser.links:
            context.checkpoint()
            try:
                url = urljoin(settings.locator, href)
                _allowed(url)
            except ValueError:
                continue
            path = urlsplit(url).path
            fmt = PurePosixPath(path).suffix.lstrip(".").lower()
            issue = None
            if settings.filename_pattern:
                match = (re.fullmatch(settings.filename_pattern, PurePosixPath(path).name, re.I)
                    if settings.kind == "forms_index" else re.search(settings.filename_pattern, path, re.I))
                if match is None:
                    continue
                token = match.groupdict().get("date")
                issue = _date(token)
                # Dated statistical workbooks use DDMMYYYY in the file name.
                if issue is None and token and len(token) == 8:
                    issue = _date(token[4:] + token[2:4] + token[:2])
            elif settings.kind == "escrow_index":
                issue = _escrow_issue(path, fmt)
                if issue is None:
                    continue
                if fmt != "xlsx":
                    fmt = "html"
            if fmt not in settings.formats or settings.filename_pattern and issue is None:
                continue
            key = (issue, url)
            if key in seen:
                continue
            seen.add(key)
            metadata = {"publisher_label": label, "issue_qualification": "dated" if issue else "unresolved",
                "discovery": "observed_index", "index_identity": supplied.identity.sha256}
            if issue is not None and settings.filename_pattern:
                metadata["filename_date"] = issue
                if settings.family_id in {"cbr.reporting_forms", "cbr.corporate_lending"}:
                    metadata["reporting_date"] = issue
            asset_id = "main"
            if settings.kind == "forms_index":
                code = match.group("form")
                asset_id = "form-0409" + code
                metadata.update(form_code=code, publisher_form_code="0409" + code, role="regulatory_archive")
                known_series = dict(settings.memberships).get(asset_id)
                if known_series is not None:
                    metadata["known_series_id"] = known_series
            entries.append(PublicationAsset(settings.series_id, issue or "", asset_id, url, fmt, metadata))
        entries = tuple(entries)
    assessment = Assessment("complete" if entries else "partial",
        () if entries else ("cbr.index_no_qualified_assets",),
        qualifications=frozenset({"observed_index_only"}))
    return {"listing": PublicationListing("cbr", tuple(entries), assessment, (supplied.identity,)),
            "coverage": assessment}
