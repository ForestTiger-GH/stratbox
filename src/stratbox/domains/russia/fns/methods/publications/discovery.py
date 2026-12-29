"""fns / methods / publications / discovery."""
from stratbox.shared.errors import StratboxTypeError, StratboxValueError
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit
import re
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.publications import PublicationAsset, PublicationListing
from stratbox.shared.data.materials.carriers import Material
from stratbox.domains.russia.fns.common.access import ACCESS
from stratbox.domains.russia.fns.common.publications import LEGAL_CARDS
from stratbox.shared.data.materials.acquisition import RequestSpec
from stratbox.shared.data.selection import issue_query
from stratbox.domains.russia.fns.common.dates import parse_day


class _Dates(HTMLParser):
    def __init__(self):
        super().__init__()
        self.days = set()
        self.register = False

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "select":
            self.register = "statDate" in (attributes.get("id"), attributes.get("name"))
        if self.register and tag == "option" and "disabled" not in attributes:
            value = attributes.get("value") or ""
            if re.fullmatch(r"\d{2}\.\d{2}\.20\d{2}", value):
                self.days.add(parse_day(value))

    def handle_endtag(self, tag):
        if tag == "select":
            self.register = False


class _LegalLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.depth = 0
        self.anchors = []
        self.anchor = None
        self.labels, self.links, self.items = [], [], []

    def handle_starttag(self, tag, attrs):
        if tag == "li":
            if not self.depth:
                self.labels, self.links = [], []
            self.depth += 1
        if tag == "a":
            href = dict(attrs).get("href") or ""
            self.anchor = href, []
            if self.depth:
                self.links.append(href)

    def handle_data(self, data):
        if self.anchor is not None:
            self.anchor[1].append(data)
        if self.depth:
            self.labels.append(data)

    def handle_endtag(self, tag):
        if tag == "a" and self.anchor is not None:
            href, tokens = self.anchor
            self.anchors.append((" ".join(tokens), href))
            self.anchor = None
        if tag == "li" and self.depth:
            self.depth -= 1
            if not self.depth:
                self.items.append((" ".join(self.labels), tuple(self.links)))


def scan_sme(inputs, settings, context):
    material = inputs["index"]
    if not isinstance(material, Material):
        raise StratboxTypeError("fns.index.material_required")
    if (material.source_id not in {None, settings.source_id + ".index"}
            or len(material.data) > ACCESS.max_index_bytes):
        raise StratboxValueError("fns.index.source_mismatch")
    parser = _Dates()
    parser.feed(material.data.decode(material.charset or "utf-8-sig"))
    parser.close()
    entries = tuple(PublicationAsset(settings.source_id, day.isoformat(), "statistics",
        settings.data_url, "json", {"as_of": day.isoformat(), "reporting_date": day.isoformat(),
            "measurement_date": day.isoformat()}) for day in sorted(parser.days)
        if settings.accepts(day))
    if not entries:
        raise StratboxValueError("fns.sme.publication_dates_unavailable")
    assessment = Assessment("complete", observed=tuple(item.issue_id for item in entries),
        qualifications=frozenset({"source.observed_index_dates_only"}))
    return {"listing": PublicationListing("fns", entries, assessment, (material.identity,)),
            "coverage": assessment}


def _years(query):
    days = tuple(parse_day(token) for token in (*query.issues, *query.expected_issues))
    years = {day.year for day in days}
    years.update(day.year - 1 for day in days if day.month == 1)
    if query.date_from and query.date_to:
        years.update(range(query.date_from.year - int(query.date_from.month == 1),
                           query.date_to.year + 1))
    return years, days


def _official(url):
    parts = urlsplit(url)
    return (parts.scheme == "https" and parts.hostname in ACCESS.hosts
            and not parts.username and not parts.password and not parts.fragment
            and parts.port in {None, 443})


def _card_links(parser, page_url, years):
    # The year and form title may be outside the anchor in the same list item.
    from itertools import chain
    siblings = ((label, links[0]) for label, links in parser.items if len(links) == 1)
    for label, href in chain(parser.anchors, siblings):
        label = " ".join(label.casefold().split())
        if not re.search(r"\b1\s*[-–‑]?\s*юр\b|регистрации юридических лиц", label):
            continue
        match = re.search(r"\b(20\d{2})\b", label)
        url = urljoin(page_url, href)
        if (href and match and _official(url)
                and re.fullmatch(r"/rn\d{2}/related_activities/statistics_and_analytics/forms/\d+/?",
                                 urlsplit(url).path)):
            year = int(match[1])
            if not years or year in years:
                yield year, url


def _is_forms_index(parser):
    return any(re.search(r"\b1\s*[-–‑]?\s*юр\b", title.casefold()) for title, _ in parser.anchors)


def _scan_page(material, settings, page_url, found, missing, context):
    if (not isinstance(material, Material) or len(material.data) > ACCESS.max_index_bytes
            or material.source_id not in {None, settings.source_id + ".index"}
            or not _official(page_url)):
        raise StratboxValueError("fns.index.source_mismatch")
    parser = _LegalLinks()
    parser.feed(material.data.decode(material.charset or "utf-8-sig"))
    parser.close()
    for label, links in parser.items:
        context.checkpoint()
        label = " ".join(label.casefold().split())
        if not re.search(r"регистрации юридических лиц|\b1\s*[-–‑]?\s*юр\b", label):
            continue
        tokens = re.findall(r"(?<!\d)\d{2}\.\d{2}\.20\d{2}(?!\d)", label)
        if len(tokens) != 1:
            continue
        day = parse_day(tokens[0])
        if not settings.accepts(day):
            continue
        candidates = set()
        for link in links:
            url = urljoin(page_url, link)
            if _official(url) and urlsplit(url).path.casefold().endswith((".xls", ".xlsx", ".zip", ".rar")):
                candidates.add(url)
        if not candidates:
            missing.add(day.isoformat())
            continue
        if len(candidates) != 1:
            raise StratboxValueError("fns.1yur.asset_ambiguous")
        url = next(iter(candidates))
        issue = day.isoformat()
        if issue in found and found[issue].locator != url:
            raise StratboxValueError("fns.1yur.duplicate_issue")
        found[issue] = PublicationAsset(settings.source_id, issue, "main", url,
            urlsplit(url).path.rsplit(".", 1)[-1].casefold(),
            {"as_of": issue, "reporting_date": issue, "referencing_page": page_url})
    return parser


def scan_legal(inputs, settings, context):
    """Scan only supplied bytes. A prior scan can be completed with its card results."""
    query = issue_query(inputs.get("query"))
    years, days = _years(query)
    root = inputs["index"]
    prior = inputs.get("prior")
    found, missing, lineage = {}, set(), []
    links, visited, pending = {}, set(), ()
    findings = []
    if prior is not None:
        if (not isinstance(prior, PublicationListing) or prior.domain_id != "fns"
                or any(item.source_id != settings.source_id for item in prior.entries)
                or any(page.source_id != settings.source_id + '.index' or not _official(page.url)
                       for page in prior.next_pages)):
            raise StratboxValueError("fns.index.source_mismatch")
        found.update((asset.issue_id, asset) for asset in prior.entries)
        lineage.extend(prior.lineage)
        findings.extend(item for item in prior.assessment.findings
                        if item not in {"fns.1yur.cards_pending", "fns.1yur.no_assets_in_observed_scope"})
        pages = inputs.get("pages", ())
        if len(pages) != len(prior.next_pages):
            findings.append("fns.1yur.cards_incomplete")
        pending = prior.next_pages
    else:
        pages = root if isinstance(root, tuple) else (root,)
        pages += tuple(inputs.get('pages', ()))
    if len(pages) > settings.discovery_page_limit + int(prior is None):
        raise StratboxValueError("fns.index.source_mismatch")
    for number, material in enumerate(pages):
        context.checkpoint()
        default = pending[number].url if number < len(pending) else settings.index_url
        metadata = getattr(material, "metadata", {})
        url = metadata.get("url") or metadata.get("effective_locator") or default
        if prior is not None and not any(page.url == url for page in pending):
            raise StratboxValueError("fns.index.source_mismatch")
        if url in visited and url != settings.index_url:
            continue
        visited.add(url)
        parser = _scan_page(material, settings, url, found, missing, context)
        lineage.append(material.identity)
        if prior is None and number == 0:
            links.update((link, year) for year, link in _card_links(parser, url, years))
            # Historical bindings supplement an observed forms catalog only.
            if (links or url == settings.index_url and not found and _is_forms_index(parser)) and years:
                observed = set(links.values())
                links.update((link, year) for year, link in LEGAL_CARDS
                             if year in years and year not in observed)
    if prior is not None and {page.url for page in pending} != visited:
        findings.append("fns.1yur.cards_incomplete")
    if days and all(day.isoformat() in found for day in days):
        links.clear()
    ordered = sorted(((year, url) for url, year in links.items() if url not in visited), reverse=True)
    remaining = max(0, settings.discovery_page_limit - max(0, len(pages) - 1))
    if len(ordered) > remaining:
        findings.append("fns.1yur.card_budget_exhausted")
    candidates = tuple(RequestSpec(url, max_bytes=ACCESS.max_index_bytes,
        source_id=settings.source_id + ".index", metadata={"url": url, "card_year": year})
        for year, url in ordered[:remaining])
    if candidates:
        findings.append("fns.1yur.cards_pending")
    entries = tuple(found[key] for key in sorted(found))
    findings.extend("fns.1yur.asset_missing:" + value for value in sorted(missing - found.keys()))
    if not entries:
        findings.append("fns.1yur.no_assets_in_observed_scope")
    assessment = Assessment("partial" if findings else "complete", tuple(dict.fromkeys(findings)),
        observed=tuple(item.issue_id for item in entries),
        qualifications=frozenset({"source.observed_index_page_only"}))
    return {"listing": PublicationListing("fns", entries, assessment, tuple(lineage), next_pages=candidates),
            "coverage": assessment}
