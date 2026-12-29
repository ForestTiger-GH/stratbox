"""Finite, read-only index observations and publisher-calendar comparisons."""
from __future__ import annotations

from collections.abc import Mapping
from datetime import date, datetime, timedelta, timezone
from hashlib import sha256
import json
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from stratbox.shared.data.assessment import Assessment, UpdateAssessment
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.materials.acquisition import FetchEvidence, RequestSpec
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.publications import PublicationAsset, PublicationListing, PublicationObservation
from stratbox.shared.data.selection import IssueQuery, select_publication_assets
from stratbox.shared.errors import StratboxValueError


MAX_BYTES = 4 * 1024 * 1024
DATE_BASIS = "latest_observed_publication_date"


def prepare_request(inputs, settings, context):
    """Only the authored list is readable, even when a caller supplies a locator."""
    url = settings["index_url"]
    query = inputs.get("query")
    for supplied in (getattr(context, "parameters", None), None if isinstance(query, IssueQuery) else query, inputs.get("locator")):
        if supplied is not None and (not isinstance(supplied, Mapping)
                or supplied.get("role", "index") != "index" or supplied.get("url", url) != url
                or any(k in supplied for k in ("asset_id", "issue_id", "locator", "headers", "body", "form"))):
            raise StratboxValueError("publication.observation_scope_invalid")
    if inputs.get("selection") is not None:
        raise StratboxValueError("publication.observation_scope_invalid")
    source_id = settings["source_id"]
    return {"request": RequestSpec(url, headers=settings["headers"], source_id=source_id,
        max_bytes=MAX_BYTES, timeout=20, metadata={"publisher_id": source_id.partition(".")[0], "role": "index"})}


def index_text(material, source_id, index_url, *, json_index=False):
    if (not isinstance(material, Material) or not 0 < len(material.data) <= MAX_BYTES
            or material.source_id not in (None, source_id, source_id + ".index")):
        raise StratboxValueError("publication.observation_scope_invalid")
    media = material.media_type.partition(";")[0].strip().lower()
    expected = {"application/json", "text/json", "text/plain"} if json_index else {"text/html", "application/xhtml+xml"}
    if (media not in expected | {"application/octet-stream"}
            or material.metadata.get("url", index_url) != index_url
            or material.charset and material.charset.lower() not in {"utf8", "utf-8", "utf-8-sig"}):
        raise StratboxValueError("publication.observation_scope_invalid")
    target = sha256(index_url.encode()).hexdigest()
    for evidence in material.lineage:
        if isinstance(evidence, FetchEvidence) and (
                evidence.status_code != 200 or evidence.material_identity != material.identity
                or evidence.effective_locator not in (None, index_url)
                or evidence.actual_target_identity not in (None, target)
                or evidence.logical_target_identity not in (None, target)):
            raise StratboxValueError("publication.observation_scope_invalid")
    try:
        text = material.data.decode("utf-8-sig")
    except UnicodeError:
        raise StratboxValueError("publication.listing_invalid") from None
    if "\0" in text or "\ufffd" in text:
        raise StratboxValueError("publication.listing_invalid")
    return text


def _unique_pairs(pairs):
    record = dict(pairs)
    if len(record) != len(pairs):
        raise ValueError
    return record


def index_json(material, source_id, index_url):
    text = index_text(material, source_id, index_url, json_index=True)
    try:
        data = json.loads(text, object_pairs_hook=_unique_pairs)
    except (ValueError, RecursionError):
        raise StratboxValueError("publication.listing_invalid") from None
    if not isinstance(data, dict):
        raise StratboxValueError("publication.listing_invalid")
    return data


def label(text):
    if not isinstance(text, str) or not 0 < len(text) <= 2048 or not text.strip():
        raise StratboxValueError("publication.listing_invalid")
    if any(ord(c) < 32 and not c.isspace() or 0xD800 <= ord(c) <= 0xDFFF
           or 0x202A <= ord(c) <= 0x202E or 0x2066 <= ord(c) <= 0x2069 for c in text):
        raise StratboxValueError("publication.listing_invalid")
    return " ".join(text.split())


class LatestDay:
    """Reduce an unordered index to one representative and bounded tie metadata.

    A digest table for the leading day distinguishes duplicate links from distinct
    same-day announcements. Rows from older days never enter publication values.
    """
    def __init__(self):
        self.day: date | None = None
        self._seen = {}
        self._topics = ()
        self._representative = None

    def observe(self, day, title, *, key, topic=""):
        name = label(title)
        if self.day is not None and day < self.day:
            return
        if self.day is None or day > self.day:
            self.day = day
            self._seen.clear()
            self._topics = ()
            self._representative = None
        identity = fingerprint((key, topic))
        digest = sha256(name.encode()).digest()
        if self._seen.setdefault(identity, digest) != digest:
            raise StratboxValueError("publication.listing_invalid")
        if len(self._seen) > 10000:
            raise StratboxValueError("selection.candidate_limit")
        if topic and topic not in self._topics:
            self._topics = tuple(sorted((*self._topics, topic))[:4])
        candidate = topic, name, identity
        if self._representative is None or candidate < self._representative:
            self._representative = candidate

    def asset(self, source_id, landing_url, media_format):
        if self.day is None or self._representative is None:
            raise StratboxValueError("publication.listing_invalid")
        topic, title, identity = self._representative
        issue = self.day.isoformat()
        metadata = {"publication_date": issue, "title": title,
                    "item_count": len(self._seen), "topics": self._topics}
        if topic:
            metadata["topic"] = topic
        return PublicationAsset(source_id, issue, identity, landing_url, media_format, metadata)


def listing_result(source_id, material, head, landing_url, media_format, *, findings=()):
    """Expose exactly one current row, with the input digest and open coverage."""
    asset = head.asset(source_id, landing_url, media_format)
    observed_at = next((e.observed_at for e in material.lineage if isinstance(e, FetchEvidence)),
                       datetime.now(timezone.utc))
    observation = PublicationObservation(source_id, (source_id,), observed_at,
        material.identity.sha256, closed=False, date_axis="publication_date")
    coverage = Assessment("partial", tuple(sorted(set(findings))), observed=(source_id,),
        qualifications=frozenset({"source.latest_observed_day_only"}))
    listing = PublicationListing(source_id.partition(".")[0], (asset,), coverage,
        (material.identity,), observation)
    return {"listing": listing, "coverage": coverage}


def _scope(listing, source_id):
    if (not isinstance(listing, PublicationListing) or listing.domain_id != source_id.partition(".")[0]
            or len(listing.entries) > 1 or any(item.source_id != source_id for item in listing.entries)):
        raise StratboxValueError("publication.observation_scope_invalid")


def select(inputs, settings, context):
    source_id = settings["source_id"]
    listing = inputs["listing"]
    _scope(listing, source_id)
    query = inputs.get("query") or IssueQuery(mode="latest", latest=1, date_axis="publication_date")
    selection, report = select_publication_assets(listing, query, source_ids=(source_id,))
    return {"selection": selection, "report": report}


def _day(value):
    if type(value) is str:
        try:
            day = date.fromisoformat(value)
            if day.isoformat() == value:
                return day
        except ValueError:
            pass
    raise StratboxValueError("selection.invalid_date")


def assess(inputs, settings, context):
    """Compare the full observed head. A caller's historical selection cannot move it."""
    source_id = settings["source_id"]
    listing = inputs["evidence"]
    _scope(listing, source_id)
    observation = listing.observation
    old = inputs.get("baseline")
    predecessor = None if old is None or old == "" else _day(old).isoformat()
    findings = list(listing.assessment.findings)
    status, candidate = "unknown", None
    if (not listing.entries or listing.next_pages or observation is None
            or observation.source_ids != (source_id,) or observation.access_state != "observed"
            or observation.date_axis != "publication_date" or listing.assessment.status not in {"partial", "complete"}
            or any(item.issue_id != item.metadata.get("publication_date") for item in listing.entries)):
        findings.append("publication.unverified_index")
    else:
        latest = _day(listing.entries[0].issue_id)
        candidate = latest.isoformat()
        try:
            zone = ZoneInfo(settings["timezone"])
        except ZoneInfoNotFoundError:
            # Publishers declare a conservative offset for runtimes without IANA data.
            zone = timezone(timedelta(hours=settings["fallback_offset_hours"]))
            findings.append("publication.calendar_fixed_offset")
        today = observation.observed_at.astimezone(zone).date()
        if latest > today:
            findings.append("publication.future_date")
        elif predecessor is None:
            status = "first_seen"
        elif candidate < predecessor:
            findings.append("publication.date_regressed")
        else:
            status = "changed" if candidate > predecessor else "unchanged"
    return {"assessment": UpdateAssessment(status, DATE_BASIS, tuple(findings), predecessor, candidate)}
