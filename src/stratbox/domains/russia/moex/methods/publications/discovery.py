"""One publisher page at a time. Retain the scan boundary even with zero matches."""
from collections.abc import Mapping
from datetime import date, datetime, timedelta, timezone
import re
from urllib.parse import urljoin

from stratbox.domains.russia.moex.common.publications import (
    FEED, INDEX_URL, ORIGIN, PAGE_PATTERN, match_key, news_id, reporting_period,
)
from stratbox.domains.russia.moex.methods.publications.markup import Refused, page_tree, timestamp
from stratbox.domains.russia.moex.methods.publications.requests import index_anchor, index_url
from stratbox.shared.data.assessment import Assessment, UpdateAssessment
from stratbox.shared.data.publications import PublicationAsset, PublicationListing, PublicationObservation
from stratbox.shared.data.selection import IssueQuery, select_publication_assets
from stratbox.shared.errors import StratboxValueError


def _next_page(nodes, page):
    seen = set()
    for node in nodes:
        if node.tag != 'a':
            continue
        href = node.attrs.get('href', '')
        rel = node.attrs.get('rel', '').lower().split()
        try:
            url = urljoin(INDEX_URL, href)
        except ValueError:
            raise StratboxValueError('moex.index.pagination') from None
        label = node.text().casefold()
        is_next = 'next' in rel or label in {'далее', 'следующая', 'следующая страница'}
        if url.startswith(INDEX_URL) and re.fullmatch(PAGE_PATTERN, url[len(INDEX_URL):]):
            value = int(url.split('=')[-1])
            if (is_next and value != page + 1) or (label.isdecimal() and label != str(value)):
                raise StratboxValueError('moex.index.pagination')
            seen.add(value)
        elif is_next or label == str(page + 1) and ('?' in href or 'page' in href):
            raise StratboxValueError('moex.index.pagination')
    if page + 1 in seen:
        return page + 1
    if any(n > page for n in seen):
        raise StratboxValueError('moex.index.pagination')
    return None


def _card_clock(anchor):
    """Use the date of the same row. Headlines may themselves contain unrelated dates."""
    branch, parent = anchor, anchor.parent
    while parent and parent.tag not in {'root', 'body', 'html', 'main'}:
        parts = []
        for child in parent.parts:
            if isinstance(child, str):
                parts.append(child)
            elif child is not branch and child.tag not in {'style', 'script'}:
                parts.append(child.text())
        raw = ' '.join(' '.join(parts).split())
        if re.fullmatch(r'\d{2}\.\d{2}\.\d{4}(?: \d{2}:\d{2})?', raw):
            if not parent.closed or not anchor.closed:
                raise Refused('truncated_row')
            return timestamp(raw)
        if parent.tag in {'tr', 'li', 'article'} or set(parent.classes) & {'row', 'news_item', 'news-item'}:
            # One additional wrapper for a linked headline is common on narrow screens.
            fields = [node.text() for node in parent.descendants()
                      if node.tag == 'time' or set(node.classes) & {'date', 'news_date', 'news-date'}]
            if fields and parent.closed and anchor.closed:
                return timestamp(' '.join(fields))
            break
        branch, parent = parent, parent.parent
    raise Refused('missing_row_date')


def _nodes(root):
    nodes = tuple(root.descendants())
    containers = [n for n in nodes if set(n.classes) & {'news_list', 'news-list', 'newsList'}
                  or n.attrs.get('id') in {'news_list', 'news-list'}]
    headings = [n for n in nodes if n.tag in {'h1', 'h2'} and match_key(n.text()) == 'все новости']
    if len(containers) == 1:
        return tuple(containers[0].descendants()), nodes
    if len(headings) != 1:
        raise Refused('missing_section')
    return nodes[nodes.index(headings[0]) + 1:], nodes


def _review_kind(title):
    """Keep only the first unconfirmed headline in each of five categories."""
    if not re.search(r'20[0-9]{2}', title):
        return None
    if 'объемы торгов на московской бирже' in title:
        return 'volumes'
    if 'итоги торгов' not in title:
        return None
    if 'выходн' in title:
        return 'weekend'
    if re.search(r'\b(?:в|за) 20[0-9]{2} год', title):
        return 'annual'
    if 'рынке' in title:
        return 'market'
    return 'other'


def _cards(nodes, today, anchor):
    seen, entries, review = {}, [], {}
    previous = None
    for node in nodes:
        if node.tag != 'a':
            continue
        title = node.text()
        href = node.attrs.get('href', '')
        issue = news_id(href)
        period = reporting_period(title)
        if not issue:
            if period or re.match(r'(?:https?://[^/]+)?/n[0-9]', href):
                raise Refused('invalid_news_url')
            continue
        if not title or len(title) > 1024 or len(seen) >= 500:
            raise Refused('invalid_card')
        day, clock = _card_clock(node)
        if day > today:
            raise Refused('future_date')
        row = (day, clock, match_key(title))
        if issue in seen:
            if seen[issue] != row:
                raise StratboxValueError('moex.index.conflict')
            continue
        if previous is not None and (day > previous[0] or
                day == previous[0] and clock and previous[1] and clock > previous[1]):
            raise StratboxValueError('moex.index.conflict')
        previous = seen[issue] = row
        if period:
            entries.append(PublicationAsset(FEED, issue, 'main', ORIGIN + '/' + issue, 'html',
                {'title': title, 'period': period, 'publication_date': day, 'publication_time': clock}))
        else:
            category = _review_kind(row[2])
            if category:
                review.setdefault(category, (issue, title))
    if not seen:
        raise Refused('empty_index')
    # Validate all rows, retain only the boundaries and the actual overlap witness.
    first, last = next(iter(seen)), next(reversed(seen))
    rows = tuple((issue, row[0]) for issue, row in seen.items() if issue in (first, last, anchor))
    return tuple(entries), rows, tuple(review.values())


def scan(inputs, settings, context):
    material = inputs['index']
    query = inputs.get('query')
    options = query if isinstance(query, Mapping) else {}
    metadata = getattr(material, 'metadata', {})
    page = options.get('page', metadata.get('page', 1))
    if type(page) is not int or not 1 <= page <= 999999 or metadata.get('page', page) != page:
        raise StratboxValueError('moex.index.pagination')
    anchor = index_anchor(options) or index_anchor(metadata)
    if metadata.get('anchor', anchor) != anchor:
        raise StratboxValueError('moex.index.pagination')
    try:
        root = page_tree(material, index_url(page), index=True)
        nodes, page_nodes = _nodes(root)
        now = datetime.now(timezone.utc)
        today = now.astimezone(timezone(timedelta(hours=3))).date().isoformat()
        entries, rows, review = _cards(nodes, today, anchor)
        following = _next_page(page_nodes, page)
    except Refused:
        raise StratboxValueError('moex.index.invalid') from None
    # The outer collector owns the finite page budget, overlap and crash recovery.
    boundary = {'page': page, 'rows': rows, 'next_page': following, 'review': review}
    observation = PublicationObservation(f'{FEED}.page.{page}', (FEED,), now, material.identity.sha256,
        closed=False, date_from=date.fromisoformat(rows[-1][1]), date_to=date.fromisoformat(rows[0][1]),
        date_axis='publication_date')
    coverage = Assessment('partial', observed=(FEED,))
    return {'listing': PublicationListing('moex', entries, coverage,
            lineage=(boundary,), observation=observation), 'coverage': coverage}


def select(inputs, settings, context):
    listing = inputs['listing']
    if (not isinstance(listing, PublicationListing) or listing.domain_id != 'moex'
            or any(asset.source_id != FEED for asset in listing.entries)):
        raise StratboxValueError('moex.index.invalid')
    query = inputs.get('query')
    if isinstance(query, Mapping):
        query = {key: value for key, value in query.items() if key not in ('page', 'anchor')}
    if not query:
        query = IssueQuery(mode='observed', date_axis='publication_date')
    selected, report = select_publication_assets(listing, query, source_ids=(FEED,))
    return {'selection': selected, 'report': report}


def assess(inputs, settings, context):
    """A window with no monthly candidates never proves that nothing changed."""
    chosen = select({'listing': inputs['evidence'], 'query': inputs.get('query')}, settings, context)
    current = max((a.metadata['publication_date'] for a in chosen['selection'].entries), default=None)
    previous = inputs.get('baseline')
    if previous == '':
        previous = None
    if previous is not None:
        try:
            if date.fromisoformat(previous).isoformat() != previous:
                raise ValueError
        except (ValueError, TypeError):
            raise StratboxValueError('moex.index.invalid') from None
    status = ('unknown' if current is None else 'first_seen' if previous is None
              else 'changed' if current > previous else 'unchanged' if current == previous else 'unknown')
    return {'assessment': UpdateAssessment(status, 'latest_observed_publication_date',
            predecessor=previous, candidate=current)}
