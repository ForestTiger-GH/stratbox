"""Read the unfiltered Latest research grid without following article links."""
from datetime import date
import re
from urllib.parse import urljoin, urlsplit

from stratbox.domains.world.jpmorgan.common.publications import INDEX_URL, LANDING_URL, SOURCE_ID
from stratbox.shared.data.publication_indexes import LatestDay, index_json, listing_result
from stratbox.shared.errors import StratboxValueError


_MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August",
           "September", "October", "November", "December")


def _day(text):
    match = re.fullmatch(r"([A-Za-z]+) ([0-9]{1,2}), ([0-9]{4})", text)
    if not match:
        raise ValueError
    month, day, year = match.groups()
    return date(int(year), _MONTHS.index(month) + 1, int(day))


def _article_path(link):
    url = urlsplit(urljoin(LANDING_URL, link))
    if (url.scheme != "https" or url.netloc != "www.jpmorgan.com"
            or not url.path.startswith("/insights/global-research/") or "\\" in url.path):
        raise ValueError
    return url.path


def _cards(data):
    items, meta = data["items"], data["meta"]
    if (not isinstance(items, list) or not 1 <= len(items) <= 10000
            or any(type(meta[k]) is not int for k in ("page", "max-pages", "page-size", "total-items"))
            or meta["page"] != 1 or meta["max-pages"] != 1 or meta["page-size"] != len(items)
            or meta["total-items"] != len(items)
            or not re.fullmatch(r"[1-9][0-9]*", str(meta["partition-size"]))):
        raise ValueError
    head, findings = LatestDay(), set()
    previous = None
    for pos, item in enumerate(items):
        path = _article_path(item["link"])
        if item["hideDate"] is True:
            findings.add("jpmorgan.hidden_date")
            continue
        if item["hideDate"] is not False:
            raise ValueError
        if (not item.get("date") and item["type"] == "default" and pos == len(items) - 1
                and path == "/insights/global-research/sustainability"):
            findings.add("jpmorgan.undated_navigation")
            continue
        day = _day(item["date"])
        if previous is not None and day > previous:
            raise ValueError
        previous = day
        head.observe(day, item["title"], key=path)
    if head.day is None:
        raise ValueError
    return head, findings


def scan(inputs, settings, context):
    material = inputs["index"]
    data = index_json(material, SOURCE_ID, INDEX_URL)
    try:
        head, findings = _cards(data)
    except (ValueError, KeyError, TypeError, AttributeError):
        raise StratboxValueError("jpmorgan.index.invalid") from None
    return listing_result(SOURCE_ID, material, head, LANDING_URL, "json", findings=findings)
