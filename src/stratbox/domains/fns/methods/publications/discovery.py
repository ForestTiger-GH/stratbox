"""fns / methods / publications / discovery."""
from stratbox.shared.errors import StratboxTypeError, StratboxValueError
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit
import re
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.publications import PublicationAsset, PublicationListing
from stratbox.shared.data.materials.carriers import Material
from stratbox.domains.fns.common.access import ACCESS
from stratbox.domains.fns.methods.publications.requests import _query
from stratbox.domains.fns.common.dates import parse_day


class _Dates(HTMLParser):
    def __init__(self):
        super().__init__()
        self.days = set()

    def handle_starttag(self, tag, attrs):
        if tag.casefold() == "option":
            value = dict(attrs).get("value", "")
            if re.fullmatch(r"\d{2}\.\d{2}\.20\d{2}", value):
                self.days.add(parse_day(value))


class _LegalLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.depth = 0
        self.labels, self.links, self.items = [], [], []

    def handle_starttag(self, tag, attrs):
        if tag == "li":
            if not self.depth:
                self.labels, self.links = [], []
            self.depth += 1
        if tag == "a" and self.depth:
            self.links.append(dict(attrs).get("href", ""))

    def handle_data(self, data):
        if self.depth:
            self.labels.append(data)

    def handle_endtag(self, tag):
        if tag == "li" and self.depth:
            self.depth -= 1
            if not self.depth:
                self.items.append((" ".join(self.labels), tuple(self.links)))


def scan_sme(inputs, settings, context):
    material = inputs["index"]
    if not isinstance(material, Material):
        raise StratboxTypeError("fns.index.material_required")
    if material.source_id not in {None, settings.source_id + ".index"}:
        raise StratboxValueError("fns.index.source_mismatch")
    parser = _Dates()
    parser.feed(material.data.decode(material.charset or "utf-8-sig"))
    entries = tuple(PublicationAsset(settings.source_id, day.isoformat(), "statistics",
        settings.data_url, "json", {"as_of": day.isoformat(), "reporting_date": day.isoformat(),
            "measurement_date": day.isoformat()}) for day in sorted(parser.days)
        if day >= settings.earliest)
    if not entries:
        raise StratboxValueError("fns.sme.publication_dates_unavailable")
    assessment = Assessment("complete", observed=tuple(item.issue_id for item in entries),
        qualifications=frozenset({"source.observed_index_dates_only"}))
    return {"listing": PublicationListing("fns", entries, assessment, (material.identity,)),
            "coverage": assessment}


def scan_legal(inputs, settings, context):
    material = inputs["index"]
    if not isinstance(material, Material) or material.source_id not in {None, settings.source_id + ".index"}:
        raise StratboxValueError("fns.index.source_mismatch")
    parser = _LegalLinks()
    parser.feed(material.data.decode(material.charset or "utf-8-sig"))
    query = _query(inputs, context)
    page_url = query.get("url", settings.index_url)
    found, missing = {}, []
    for label, links in parser.items:
        if "регистрации юридических лиц" not in label.casefold():
            continue
        tokens = re.findall(r"(?<!\d)\d{2}\.\d{2}\.20\d{2}(?!\d)", label)
        if len(tokens) != 1:
            continue
        day = parse_day(tokens[0])
        if day < settings.earliest or day.day != 1:
            continue
        candidates = set()
        for link in links:
            url = urljoin(page_url, link)
            parts = urlsplit(url)
            if parts.scheme == "https" and parts.hostname in ACCESS.hosts and parts.path.casefold().endswith((".xls", ".xlsx", ".zip", ".rar")):
                candidates.add(url)
        if not candidates:
            missing.append(day.isoformat())
            continue
        if len(candidates) != 1:
            raise StratboxValueError("fns.1yur.asset_ambiguous")
        url = next(iter(candidates))
        if day in found and found[day] != url:
            raise StratboxValueError("fns.1yur.duplicate_issue")
        found[day] = url
    entries = tuple(PublicationAsset(settings.source_id, day.isoformat(), "main", url,
        urlsplit(url).path.rsplit(".", 1)[-1].casefold(), {"as_of": day.isoformat(), "reporting_date": day.isoformat()})
        for day, url in sorted(found.items()))
    findings = tuple("fns.1yur.asset_missing:" + value for value in sorted(set(missing)))
    if not entries:
        findings += ("fns.1yur.no_assets_in_observed_scope",)
    assessment = Assessment("partial" if findings else "complete", findings,
        observed=tuple(item.issue_id for item in entries),
        qualifications=frozenset({"source.observed_index_page_only"}))
    return {"listing": PublicationListing("fns", entries, assessment, (material.identity,)),
            "coverage": assessment}
