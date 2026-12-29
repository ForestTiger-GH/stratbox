"""Verify one current monthly trading summary and return only checked Markdown."""
from datetime import date
from hashlib import sha256
import re

from stratbox.domains.russia.moex.common.publications import (
    MONTH_NAMES, MONTHS, match_key, news_id, reporting_period,
)
from stratbox.domains.russia.moex.methods.publications.markdown import article_blocks, read_body, write_body
from stratbox.domains.russia.moex.methods.publications.markup import Refused, page_tree, timestamp
from stratbox.domains.russia.moex.methods.publications.requests import selected_asset
from stratbox.shared.errors import StratboxValueError

_MARKETS = (
    r'рынок акций|торгов акциями',
    r'рынок облигаций|торгов (?:[\w, ]{0,70})облигациями',
    r'срочн(?:ый рынок|ом рынке)',
    r'денежн(?:ый рынок|ом рынке)',
    r'валютн(?:ый рынок|ом рынке)',
    r'товарн(?:ый рынок|ом рынке)',
    r'рынок (?:драгметаллов|драгоценных металлов)',
)
_AMOUNT = re.compile(r'(?<!\d)\d{1,15}(?: \d{3}){0,4}(?:[.,]\d{1,9})?\s*(?:трлн|млрд|млн)\b')


def _one(nodes, tag, role):
    parts = [n for n in nodes if n.tag == tag and role in n.classes]
    if len(parts) != 1 or not parts[0].closed:
        raise Refused('missing_or_ambiguous_' + role)
    return parts[0]


def _verify_fields(root, asset):
    nodes = tuple(root.descendants())
    canonicals = [n.attrs.get('href', '') for n in nodes if n.tag == 'link'
                  and 'canonical' in n.attrs.get('rel', '').lower().split()]
    if len(canonicals) != 1 or news_id(canonicals[0]) != asset.issue_id:
        raise Refused('canonical_conflict')
    title = _one(nodes, 'h1', 'news_title').text()
    period = reporting_period(title)
    if (not period or period != asset.metadata['period']
            or match_key(title).removesuffix('.') != match_key(asset.metadata['title']).removesuffix('.')):
        raise Refused('title_conflict')
    day, clock = timestamp(_one(nodes, 'div', 'news_date').text())
    if (not clock or day != asset.metadata['publication_date']
            or asset.metadata.get('publication_time') not in (None, '', clock)):
        raise Refused('publication_date_conflict')
    year, month = map(int, period.split('-'))
    following = date(year + (month == 12), month % 12 + 1, 1)
    if day[:7] != following.isoformat()[:7]:
        raise Refused('reporting_month_conflict')
    blocks = article_blocks(_one(nodes, 'div', 'news_text'), asset.locator)
    return title, day, clock, year, month, blocks


def _verify_subject(blocks, year, month):
    lines = [match_key(''.join(' ' if kind == 'break' else text for kind, text, _ in line))
             for _, group in blocks for line in group]
    first = lines[0]
    intro = (r'\bобщий объем торгов на рынках московской биржи в '
             + MONTHS[month - 1] + f' {year} года\\b')
    if not re.search(intro, first) or not _AMOUNT.search(first):
        raise Refused('unverified_total')
    # A market name in navigation text cannot qualify a market without a figure.
    matched = set()
    for i, line in enumerate(lines[1:], 1):
        for index, pattern in enumerate(_MARKETS):
            if re.search(pattern, line) and (_AMOUNT.search(line)
                    or i + 1 < len(lines) and _AMOUNT.search(lines[i + 1])
                    and not any(re.match(p, lines[i + 1]) for p in _MARKETS)):
                matched.add(index)
    if len(matched) < 2:
        raise Refused('insufficient_market_coverage')
    return month == 12 and bool(re.search(
        rf'(?:за (?:весь )?{year} год|по итогам {year} года|за год\b|в целом за {year})',
        ' '.join(lines)))


def convert_release(material, asset):
    """Pure conversion of one selected, attributed publication. No network or storage."""
    if (material.metadata.get('issue_id', asset.issue_id) != asset.issue_id
            or material.metadata.get('asset_id', 'main') != 'main'
            or material.metadata.get('role', 'asset') != 'asset'):
        raise Refused('asset_conflict')
    root = page_tree(material, asset.locator)
    title, day, clock, year, month, blocks = _verify_fields(root, asset)
    annual = _verify_subject(blocks, year, month)
    date_label = date.fromisoformat(day).strftime('%d.%m.%Y')
    header = (f'# {title}\n\n'
              f'**Дата публикации** — {date_label}, {clock}  \n'
              f'**Отчётный период** — {MONTH_NAMES[month - 1]} {year} года  \n'
              f'**Источник** — [Московская биржа]({asset.locator})  \n'
              f'**Идентификатор** — {asset.issue_id}\n\n---\n\n')
    content = (header + write_body(blocks) + '\n').encode('utf-8')
    restored = content.decode('utf-8')
    if (not restored.startswith(header) or not restored.endswith('\n')
            or read_body(restored[len(header):-1]) != blocks):
        raise Refused('markdown_content_mismatch')
    return {'status': 'verified', 'content': content, 'format': 'md', 'title': title,
            'publication_date': day, 'publication_time': clock, 'period': asset.metadata['period'],
            'issue_id': asset.issue_id, 'source_url': asset.locator, 'annual': annual,
            'source_sha256': material.identity.sha256, 'content_sha256': sha256(content).hexdigest()}


def render_readable(inputs, settings, context):
    try:
        asset = selected_asset(inputs['selection'])
        document = convert_release(inputs['material'], asset)
    except Refused as error:
        document = {'status': 'needs_review', 'reason': str(error)}
    except StratboxValueError as error:
        document = {'status': 'needs_review', 'reason': error.code}
    return {'document': document}
