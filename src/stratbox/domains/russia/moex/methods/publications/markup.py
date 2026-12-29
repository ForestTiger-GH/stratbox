"""Small bounded HTML tree for extracting visible publisher-owned blocks."""
from datetime import datetime
from hashlib import sha256
from html.parser import HTMLParser
import re

from stratbox.domains.russia.moex.common.publications import FEED, MAX_BYTES
from stratbox.shared.data.materials.acquisition import FetchEvidence
from stratbox.shared.data.materials.attribution import resolve_material_semantics
from stratbox.shared.data.materials.carriers import Material

_VOID = frozenset('area base br col embed hr img input link meta param source track wbr'.split())
_INERT = frozenset('script style template noscript'.split())
_UNSAFE = re.compile(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f\ufffd\u202a-\u202e\u2066-\u2069]')


class Refused(ValueError):
    """Report one bounded reason without leaking source bytes into an error."""


class Node:
    __slots__ = ('tag', 'attrs', 'parts', 'parent', 'closed')

    def __init__(self, tag, attrs, parent=None):
        self.tag = tag
        self.attrs = {name: value or '' for name, value in attrs}
        self.parts = []
        self.parent = parent
        self.closed = tag in _VOID

    @property
    def classes(self):
        return self.attrs.get('class', '').split()

    def children(self):
        return (part for part in self.parts if isinstance(part, Node))

    def descendants(self):
        for child in self.children():
            yield child
            if child.tag not in _INERT:
                yield from child.descendants()

    def text(self):
        return ' '.join(' '.join(part if isinstance(part, str) else part.text()
            for part in self.parts if isinstance(part, str) or part.tag not in _INERT).split())


class _Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = [Node('root', ())]
        self.count = 0

    def handle_starttag(self, tag, attrs):
        self.count += 1
        if self.count > 24000 or len(self.stack) > 80 or len(attrs) > 128:
            raise Refused('markup_limit')
        node = Node(tag, attrs, self.stack[-1])
        if len(node.attrs) != len(attrs) and tag in {'a', 'link'}:
            raise Refused('ambiguous_link')
        self.stack[-1].parts.append(node)
        if tag not in _VOID:
            self.stack.append(node)

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                self.stack[i].closed = True
                del self.stack[i:]
                return

    def handle_data(self, data):
        if self.stack[-1].tag not in _INERT:
            if _UNSAFE.search(data):
                raise Refused('invalid_charset')
            self.stack[-1].parts.append(data)


def page_tree(value, url, *, index=False):
    """Check media, acquisition evidence when present, language and bounded input."""
    semantics = resolve_material_semantics(value)
    material = semantics.carrier
    if not isinstance(material, Material) or not 0 < len(material.data) <= MAX_BYTES:
        raise Refused('invalid_material')
    allowed = {None, FEED}
    if index:
        allowed.add(FEED + '.index')
    if material.source_id not in allowed or semantics.source_id not in allowed:
        raise Refused('source_conflict')
    if material.media_type.partition(';')[0].strip().lower() not in {'text/html', 'application/xhtml+xml'}:
        raise Refused('invalid_media')
    if material.charset and material.charset.lower() not in {'utf-8', 'utf8', 'utf-8-sig'}:
        raise Refused('invalid_charset')
    target = sha256(url.encode()).hexdigest()
    for evidence in material.lineage:
        if isinstance(evidence, FetchEvidence):
            charset = re.search(r'charset\s*=\s*["\x27]?([^;\s"\x27]+)',
                                evidence.headers.get('content-type', ''), re.I)
            if charset and charset[1].lower() not in {'utf-8', 'utf8'}:
                raise Refused('invalid_charset')
            if (evidence.status_code != 200 or evidence.material_identity != material.identity
                    or evidence.effective_locator not in (None, url)
                    or evidence.logical_target_identity not in (None, target)
                    or evidence.route_id is None and evidence.actual_target_identity not in (None, target)):
                raise Refused('transport_conflict')
    try:
        text = material.data.decode('utf-8-sig')
    except UnicodeError:
        raise Refused('invalid_charset') from None
    if _UNSAFE.search(text):
        raise Refused('invalid_charset')
    reader = _Page()
    try:
        reader.feed(text)
        reader.close()
    except AssertionError:
        raise Refused('malformed_markup') from None
    root = reader.stack[0]
    for node in root.descendants():
        if node.tag == 'base':
            raise Refused('foreign_base')
        if node.tag == 'html' and (not node.closed or
                node.attrs.get('lang', 'ru').lower().split('-')[0] != 'ru'):
            raise Refused('unverified_page')
    return root


def timestamp(raw):
    """Russian publisher civil day and optional local clock."""
    if not re.fullmatch(r'\d{2}\.\d{2}\.\d{4}(?: \d{2}:\d{2})?', raw):
        raise Refused('invalid_date')
    try:
        stamp = datetime.strptime(raw, '%d.%m.%Y %H:%M' if ' ' in raw else '%d.%m.%Y')
    except ValueError:
        raise Refused('invalid_date') from None
    return stamp.date().isoformat(), raw[11:]
