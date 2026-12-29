"""A deliberately narrow Markdown grammar with structural readback.

Each block is (tag, lines). Each line contains (kind, visible text, target)
runs. Whitespace within a paragraph collapses, as in normal browser text.
Unsupported structure fails the whole document before bytes are returned.
"""
from html import escape, unescape
import re
from urllib.parse import urljoin, urlsplit

from stratbox.domains.russia.moex.methods.publications.markup import Refused

_INLINE = {'b': 'strong', 'strong': 'strong', 'em': 'em', 'i': 'em', 'a': 'a'}
_PREFIXES = {'h2': '## ', 'h3': '### ', 'h4': '#### ', 'h5': '##### ', 'h6': '###### ', 'p': ''}
_SPECIAL = re.compile(r'([\\*_~\[\]#|])')
_MARK = re.compile(r'\\.|[*]+|\[|\]|\n')
_UNSAFE_URL = re.compile(r'[\s\\<>"()\[\]\x00-\x1f\x7f]')


def _target(origin, raw):
    if (not raw or len(raw) > 2048 or raw.startswith(('#', '//')) or _UNSAFE_URL.search(raw)
            or re.search(r'%(?:0a|0d|00)', raw, re.I)):
        raise Refused('unsafe_link')
    try:
        url = urljoin(origin, raw)
        parts = urlsplit(url)
        if (parts.scheme != 'https' or not parts.hostname or parts.username is not None
                or parts.port not in (None, 443) or not re.fullmatch(r'[A-Za-z0-9.-]+', parts.hostname)):
            raise Refused('unsafe_link')
    except ValueError:
        raise Refused('unsafe_link') from None
    return url


def _check(node):
    if not node.closed:
        raise Refused('truncated_body')
    if node.tag in {'table', 'img', 'svg', 'iframe', 'object', 'script', 'style', 'sup', 'sub', 'math'}:
        raise Refused('unsupported_' + node.tag)
    if (any(name.startswith('on') for name in node.attrs) or 'hidden' in node.attrs
            or node.attrs.get('aria-hidden') == 'true'
            or re.search(r'(display\s*:\s*none|visibility\s*:\s*hidden)', node.attrs.get('style', ''), re.I)):
        raise Refused('ambiguous_content')


def _inline(parts, origin, style='text', href=''):
    for node in parts:
        if isinstance(node, str):
            yield style, node, href
            continue
        _check(node)
        if node.tag in {'span', 'u5:p'}:
            yield from _inline(node.parts, origin, style, href)
        elif node.tag == 'br' and style == 'text':
            yield 'break', '', ''
        elif node.tag in _INLINE and style == 'text':
            link = _target(origin, node.attrs.get('href', '')) if node.tag == 'a' else ''
            if not node.text():
                raise Refused('empty_inline')
            yield from _inline(node.parts, origin, _INLINE[node.tag], link)
        elif node.tag == 'p' and len(parts) == 1 and style == 'text':
            yield from _inline(node.parts, origin)
        else:
            raise Refused('unsupported_inline')


def _line(parts, origin):
    # Put collapsed boundary spaces outside emphasis and link delimiters.
    runs = []
    space = False
    for kind, raw, target in _inline(parts, origin):
        if kind == 'break':
            if runs and runs[-1][0] != 'break':
                runs.append((kind, '', ''))
            space = False
            continue
        text = ' '.join(raw.split())
        if text:
            gap = bool(runs and runs[-1][0] != 'break' and (space or raw[0].isspace()))
            if runs and kind == runs[-1][0] and target == runs[-1][2] and kind != 'a':
                text = runs.pop()[1] + (' ' if gap else '') + text
            elif gap:
                if runs[-1][0] == 'text':
                    runs[-1] = ('text', runs[-1][1] + ' ', '')
                elif kind == 'text':
                    text = ' ' + text
                else:
                    runs.append(('text', ' ', ''))
            runs.append((kind, text, target))
            space = raw[-1].isspace()
        elif raw:
            space = True
        if len(runs) > 1024 or runs and len(runs[-1][1]) > 32768:
            raise Refused('inline_limit')
    if runs and runs[-1][0] == 'break':
        runs.pop()
    return tuple(runs)


def _contacts(node):
    if node.tag != 'div' or 'row' not in node.classes:
        return False
    labels = ('Контактная информация для СМИ', 'Контактная информация для клиентов')
    parts = [child for child in node.children() if child.text()]
    return (len(parts) == 2 and not any(isinstance(p, str) and p.strip() for p in node.parts)
            and all(part.tag == 'div' and part.parts and isinstance(part.parts[0], str)
                    and part.parts[0].strip() == label and len(part.text()) <= 160
                    and all(not isinstance(p, str) or re.fullmatch(r'[\s+0-9()-]*', p)
                            for p in part.parts[1:])
                    and all(item.tag in {'a', 'br', 'span'} for item in part.descendants())
                    for part, label in zip(parts, labels)))


def _blocks(parts, origin):
    pending = []
    for node in parts:
        if isinstance(node, str) or node.tag in {*_INLINE, 'span', 'br'}:
            pending.append(node)
            continue
        if pending:
            line = _line(pending, origin)
            if line:
                yield 'p', (line,)
            pending = []
        _check(node)
        if node.tag in _PREFIXES:
            line = _line(node.parts, origin)
            if line:
                if node.tag != 'p' and any(r[0] == 'break' for r in line):
                    raise Refused('unsupported_heading')
                yield node.tag, (line,)
        elif node.tag in {'ul', 'ol'}:
            if {'start', 'reversed', 'type'} & node.attrs.keys():
                raise Refused('unsupported_list')
            items = []
            for item in node.parts:
                if isinstance(item, str):
                    if item.strip():
                        raise Refused('unsupported_list')
                    continue
                _check(item)
                if item.tag != 'li' or 'value' in item.attrs:
                    raise Refused('unsupported_list')
                line = _line(item.parts, origin)
                if not line or any(r[0] == 'break' for r in line):
                    raise Refused('unsupported_list')
                items.append(line)
            if not items:
                raise Refused('empty_list')
            yield node.tag, tuple(items)
        elif node.tag in {'div', 'section'}:
            yield from _blocks(node.parts, origin)
        else:
            raise Refused('unsupported_block')
    if pending:
        line = _line(pending, origin)
        if line:
            yield 'p', (line,)


def article_blocks(body, origin):
    _check(body)
    parts = list(body.parts)
    while parts and isinstance(parts[-1], str) and not parts[-1].strip():
        parts.pop()
    if parts and not isinstance(parts[-1], str) and _contacts(parts[-1]):
        parts.pop()
    blocks = tuple(_blocks(parts, origin))
    if not blocks:
        raise Refused('empty_body')
    if any(tag in {'ol', 'ul'} and tag == following[0]
           for (tag, _), following in zip(blocks, blocks[1:])):
        # Two adjacent lists can collapse to one in a Markdown reader.
        raise Refused('ambiguous_lists')
    return blocks


def _literal(text):
    text = escape(text, quote=False).replace(chr(96), '&#96;')
    return _SPECIAL.sub(r'\\\1', text)


def _write_line(runs):
    pieces = []
    for kind, text, target in runs:
        label = _literal(text)
        if kind == 'a':
            pieces.append('[' + label + '](' + escape(target, quote=False) + ')')
        elif kind == 'break':
            pieces.append('  \n')
        elif kind in {'strong', 'em'}:
            mark = '**' if kind == 'strong' else '*'
            pieces.append(mark + label + mark)
        else:
            pieces.append(label)
    # A textual paragraph must never turn into a list, heading or thematic break.
    line = ''.join(pieces)
    line = re.sub(r'(?m)^([+-])', r'\\\1', line)
    return re.sub(r'(?m)^([0-9]{1,9})([.)])(?= )', r'\1\\\2', line)


def write_body(blocks):
    paragraphs = []
    for tag, lines in blocks:
        if tag in {'ul', 'ol'}:
            paragraphs.append('\n'.join(('- ' if tag == 'ul' else f'{i}. ') + _write_line(line)
                                        for i, line in enumerate(lines, 1)))
        else:
            paragraphs.append(_PREFIXES[tag] + _write_line(lines[0]))
    return '\n\n'.join(paragraphs)


def _literal_back(text):
    return unescape(re.sub(r'\\(.)', r'\1', text))


def _read_line(line):
    """Parse only the unambiguous inline grammar emitted for trading summaries."""
    pos, plain, runs = 0, [], []
    while pos < len(line):
        match = _MARK.search(line, pos)
        if not match:
            plain.append(line[pos:])
            break
        symbol = match[0]
        if symbol.startswith('\\'):
            plain.append(line[pos:match.end()])
            pos = match.end()
            continue
        plain.append(line[pos:match.start()])
        fragment = ''.join(plain)
        if symbol == '\n':
            if not fragment.endswith('  '):
                raise Refused('markdown_break')
            fragment = fragment[:-2]
        if fragment:
            runs.append(('text', _literal_back(fragment), ''))
        plain = []
        pos = match.end()
        if symbol == '\n':
            runs.append(('break', '', ''))
            continue
        if symbol not in ('[', '**', '*'):
            raise Refused('markdown_marker')
        end = _MARK.search(line, pos)
        while end and end[0].startswith('\\'):
            end = _MARK.search(line, end.end())
        if not end or end[0] != (']' if symbol == '[' else symbol):
            raise Refused('markdown_marker')
        text = _literal_back(line[pos:end.start()])
        pos = end.end()
        target = ''
        if symbol == '[':
            close = line.find(')', pos)
            if close < 0 or line[pos:pos + 1] != '(':
                raise Refused('markdown_link')
            target = unescape(line[pos + 1:close])
            pos = close + 1
        runs.append(({'[': 'a', '**': 'strong', '*': 'em'}[symbol], text, target))
    if plain:
        runs.append(('text', _literal_back(''.join(plain)), ''))
    return tuple(runs)


def read_body(markdown):
    """Independently recover ordered sections, list items, styled text and links."""
    result = []
    for paragraph in markdown.split('\n\n'):
        if paragraph.startswith(('- ', '1. ')):
            numbered = paragraph.startswith('1. ')
            lines = []
            for i, item in enumerate(paragraph.split('\n'), 1):
                prefix = f'{i}. ' if numbered else '- '
                if not item.startswith(prefix):
                    raise Refused('markdown_list')
                lines.append(_read_line(item[len(prefix):]))
            result.append(('ol' if numbered else 'ul', tuple(lines)))
        else:
            header = re.match(r'^(#{2,6}) ', paragraph)
            tag = 'h' + str(len(header[1])) if header else 'p'
            line = paragraph[header.end():] if header else paragraph
            result.append((tag, (_read_line(line),)))
    return tuple(result)
