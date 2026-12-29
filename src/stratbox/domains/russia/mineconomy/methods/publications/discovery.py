"""Recognize dated entries within the forecasts section without resolving assets."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from html.parser import HTMLParser
import re
from urllib.parse import urljoin, urlsplit

from stratbox.domains.russia.mineconomy.common.publications import INDEX_URL, LANDING_URL, SOURCE_ID, TITLE
from stratbox.shared.data.publication_indexes import LatestDay, index_text, label, listing_result
from stratbox.shared.errors import StratboxValueError


_MONTHS = ("января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа",
           "сентября", "октября", "ноября", "декабря")
_DISPLAY = re.compile(r"([0-9]{1,2}) ([а-я]+) ([0-9]{4})(?: г\.?)?", re.I)
_VOID = frozenset("area base br col embed hr img input link meta param source track wbr".split())
_IGNORED = frozenset("script style template noscript nav footer aside".split())
_SECTION = urlsplit(LANDING_URL)


@dataclass(slots=True, eq=False)
class _Node:
    tag: str
    attrs: dict
    position: int = 0
    closed: bool = False
    children: list = field(default_factory=list)
    words: list = field(default_factory=list)

    def walk(self):
        if self.tag not in _IGNORED:
            yield self
            for child in self.children:
                yield from child.walk()

    def text(self):
        return " ".join(" ".join(self.words).split())


class _Section(HTMLParser):
    """Bound the structural walk, including adversarially deep or malformed HTML."""
    def __init__(self):
        super().__init__()
        self.root = _Node("root", {})
        self.stack = [self.root]
        self.count = 0

    def handle_starttag(self, tag, attrs):
        self.count += 1
        if self.count > 30000 or len(self.stack) > 80 or len(attrs) > 128:
            raise ValueError
        if tag in {"a", "base", "time"} and len(attrs) != len(dict(attrs)):
            raise ValueError
        if tag == "base" and dict(attrs).get("href") not in ("/", LANDING_URL):
            raise ValueError
        if tag in _VOID:
            return
        node = _Node(tag, dict(attrs), self.count)
        self.stack[-1].children.append(node)
        self.stack.append(node)

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                self.stack[i].closed = True
                del self.stack[i:]
                return

    def handle_data(self, value):
        if not any(node.tag in _IGNORED for node in self.stack):
            for node in self.stack:
                node.words.append(value)


def _published(node):
    text = node.text()
    match = _DISPLAY.fullmatch(text)
    if match:
        day, month, year = match.groups()
        result = date(int(year), _MONTHS.index(month.lower()) + 1, int(day))
    elif re.fullmatch(r"[0-9]{2}\.[0-9]{2}\.[0-9]{4}", text):
        result = datetime.strptime(text, "%d.%m.%Y").date()
    elif node.tag == "time" and node.attrs.get("datetime") and not text:
        result = datetime.fromisoformat(node.attrs["datetime"]).date()
    elif node.tag == "time":
        raise ValueError
    else:
        return None
    if node.attrs.get("datetime") and result != datetime.fromisoformat(node.attrs["datetime"]).date():
        raise ValueError
    return result


def _path(node):
    if node.tag != "a" or not node.attrs.get("href"):
        return None
    url = urlsplit(urljoin(LANDING_URL, node.attrs["href"]))
    if (url.scheme != "https" or url.netloc != _SECTION.netloc or not url.path.startswith(_SECTION.path)
            or not url.path.endswith(".html") or url.path == _SECTION.path + "materials.html"):
        return None
    return url.path


def _entry(card):
    nodes = tuple(card.walk())
    if not card.closed or any(not node.closed and node.tag in {"a", "time"} for node in nodes):
        raise ValueError
    days = {day for node in nodes if (day := _published(node)) is not None}
    anchors = {path: node for node in nodes if (path := _path(node))}
    if len(days) != 1 or len(anchors) > 1:
        raise ValueError
    day = days.pop()
    headings = [node for node in nodes if node.tag in {"h2", "h3", "h4"}]
    if anchors:
        path, anchor = next(iter(anchors.items()))
        name = headings[0].text() if len(headings) == 1 else anchor.text()
        if _DISPLAY.fullmatch(name):
            raise ValueError
    elif len(headings) == 1 and not any(node.tag == "a" for node in nodes):
        name = headings[0].text()
        path = label(name).casefold()
    else:
        raise ValueError
    return day, name, path


def _cards(node, start, covered):
    if node.tag in _IGNORED:
        return
    if node.position > start and node.tag == "article":
        yield _entry(node)
        covered.update(c for c in node.walk() if _path(c))
        return
    # Prefer the nearest block containing both a section link and its date.
    # A missing date in another linked block must not be masked by a duplicate.
    for child in node.children:
        yield from _cards(child, start, covered)
    if node.position <= start or node.tag not in {"div", "li", "tr", "a"}:
        return
    nodes = tuple(node.walk())
    links = [c for c in nodes if _path(c)]
    if not links or any(c in covered for c in links):
        return
    if len({_path(c) for c in links}) == 1 and any(_published(c) is not None for c in nodes):
        yield _entry(node)
        covered.update(links)


def scan(inputs, settings, context):
    material = inputs["index"]
    text = index_text(material, SOURCE_ID, INDEX_URL)
    parser = _Section()
    try:
        parser.feed(text)
        parser.close()
        nodes = tuple(parser.root.walk())
        headings = [n for n in nodes if n.tag in {"h1", "h2"} and n.text().casefold() == TITLE.casefold()]
        if not headings or any(n.tag == "html" and n.attrs.get("lang")
                               and n.attrs["lang"].lower().split("-")[0] != "ru" for n in nodes):
            raise ValueError
        start = headings[0].position
        covered = set()
        head = LatestDay()
        for day, title, key in _cards(parser.root, start, covered):
            head.observe(day, title, key=key)
        if head.day is None or any(n.position > start and _path(n) and n not in covered for n in nodes):
            raise ValueError
    except (ValueError, TypeError, AssertionError):
        raise StratboxValueError("mineconomy.index.invalid") from None
    return listing_result(SOURCE_ID, material, head, LANDING_URL, "html")
