"""Workbook discovery and physical qualification without managed retention."""
from stratbox.domains.cbr.common.workbooks import BOOKS


def catalog():
    """Enumerate registered roles independently of observed publisher editions."""
    return tuple(dict(series=spec.series, stem=spec.stem, layout=spec.layout, tables=spec.roles,
                      rolling=spec.rolling, requires_heading=spec.layout in ('F', 'X'))
                 for spec in BOOKS.values())


def inspect_workbook(target, data, *, checkpoint=None):
    """Return original names, escaped names, anchors, physical origin and candidate roles."""
    from hashlib import sha256
    from collections import Counter
    from stratbox.core.formats.spreadsheets.cells import probe_workbook
    from stratbox.domains.cbr.domain import DOMAIN
    from stratbox.domains.cbr.methods.tables.statistics.matching import role
    from stratbox.shared.errors import StratboxValueError
    book = BOOKS.get(target)
    if book is None and target != 'cbr.banking_sector_structure.obs_table_20s':
        raise ValueError('cbr.sheet.unknown_series')
    settings = DOMAIN.series[target].commands['command.table.interpret'].settings
    sheets = []
    for item in probe_workbook(data, checkpoint=checkpoint):
        title = dict(item['anchors']).get('A1', '')
        key = None
        try:
            if book is None:
                state = 'inventory_only'
            elif book.layout == 'X':
                from stratbox.domains.cbr.methods.tables.statistics.matching import industry_heading
                key = industry_heading(book, title)
            else:
                key = role(settings, item['name'], title)
            if book is not None:
                state = 'candidate' if key else 'unknown'
        except (ValueError, StratboxValueError):
            state = 'conflict'
        if item['visibility'] != 'visible':
            state = 'hidden'
        sheets.append(dict(item, escaped=ascii(item['name']), table=key, state=state))
    counts = Counter(item['table'] for item in sheets if item['table'])
    for item in sheets:
        if counts[item['table']] > 1:
            item['state'] = 'ambiguous'
    return dict(series=target, sha256=sha256(data).hexdigest(), size=len(data),
                sheets=tuple(sheets), missing=tuple(t for t in book.roles if not counts[t]) if book else ())
