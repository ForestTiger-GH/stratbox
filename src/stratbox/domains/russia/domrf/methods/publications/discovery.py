"""Unfiltered archive metadata. A reporting year need not be the publication year."""
from datetime import date
from html import unescape
import re

from stratbox.domains.russia.domrf.common.publications import INDEX_URL, LANDING_URL, SOURCE_ID
from stratbox.shared.data.publication_indexes import LatestDay, index_json, label, listing_result
from stratbox.shared.errors import StratboxValueError


def _day(text):
    if not re.fullmatch(r"[0-9]{2}\.[0-9]{2}\.[0-9]{4}", text):
        raise ValueError
    day, month, year = text.split(".")
    return date(int(year), int(month), int(day))


def _cards(data):
    groups = data["data"]
    if (data["success"] is not True or not isinstance(groups, list) or not groups
            or type(data["total"]) is not int or not 1 <= data["total"] <= 10000):
        raise ValueError
    head = LatestDay()
    identities, topics, findings = set(), set(), set()
    upper = date.min
    for group in groups:
        topic = label(group["name"])
        if topic in topics:
            raise ValueError
        topics.add(topic)
        years = group["items"]
        if not isinstance(years, dict) or not years:
            raise ValueError
        earliest, latest = date.max, date.min
        for year, rows in years.items():
            if not re.fullmatch(r"[0-9]{4}", year) or not isinstance(rows, list) or not rows:
                raise ValueError
            for row in rows:
                file = row["props"]["file"]
                day = _day(file["date"])
                identity = row["id"]
                if not isinstance(identity, str) or not identity.isdecimal():
                    raise ValueError
                title = unescape(label(file["name"]))
                if identity in identities:
                    raise ValueError
                identities.add(identity)
                earliest, latest = min(earliest, day), max(latest, day)
                head.observe(day, title, key=identity, topic=topic)
        first, last = _day(group["date-min"]), _day(group["date-max"])
        if first > last:
            raise ValueError
        if first != earliest:
            findings.add("domrf.topic_start_mismatch")
        if last < latest:
            raise ValueError
        upper = max(upper, last)
        if last > latest:
            findings.add("domrf.topic_range_incomplete")
    if len(identities) != data["total"] or head.day is None or upper > head.day:
        raise ValueError
    return head, findings


def scan(inputs, settings, context):
    material = inputs["index"]
    data = index_json(material, SOURCE_ID, INDEX_URL)
    try:
        head, findings = _cards(data)
    except (ValueError, KeyError, TypeError):
        raise StratboxValueError("domrf.index.invalid") from None
    return listing_result(SOURCE_ID, material, head, LANDING_URL, "json", findings=findings)
