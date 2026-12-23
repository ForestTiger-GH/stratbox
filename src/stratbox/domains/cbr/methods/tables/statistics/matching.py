"""Compare captions within the declared series. Raw strings always stay in evidence."""
from collections import defaultdict
from functools import lru_cache
import re
import unicodedata

from stratbox.domains.cbr.common.workbooks import BOOKS
from stratbox.shared.errors import StratboxValueError


def keys(name):
    if not isinstance(name, str) or not name:
        return '', ''
    folded = unicodedata.normalize('NFC', name).casefold()
    if any(unicodedata.category(c) in ('Cf', 'Cc') and not c.isspace()
           and c not in '\u200b\ufeff' for c in folded):
        return '', ''
    folded = ' '.join(folded.split())
    return folded, folded.translate({32: None, 0x200b: None, 0xfeff: None})


@lru_cache(maxsize=256)
def compact_pattern(pattern):
    # Only reduce literal spaces and authored whitespace runs. Never
    # broaden punctuation, digits, prefixes or arbitrary regex classes.
    return re.compile(pattern.replace(r'\ ', '').replace(r'\s+', '').replace(' ', ''), re.I)


def regional_alias(book, compact):
    """Publisher abbreviations belong to one population and one balance convention."""
    if book.layout != 'R' or book.pattern == 'MR12':
        return None
    prefix = {'C03': 'мсп', 'C04': 'мсп', 'C05': 'ип', 'C06': 'ип'}.get(book.code)
    if prefix:
        compact = compact.removeprefix(prefix)
    overdue = re.match(r'^вт\.?ч\.?проср(?:оч(?:енная)?)?\.?', compact)
    if overdue:
        if book.pattern != 'D6':
            return None
        compact = compact[overdue.end():]
        if not compact and book.code == 'H01':
            compact = 'итого'
    axis = {'итого': 'total', 'врублях': 'rub', 'винвалюте': 'source_fx',
            'ввалюте': 'source_fx', 'виностраннойвалюте': 'source_fx'}.get(compact)
    if axis:
        role = ('overdue' if overdue else book.roles[0].split('.')[0]) + '.' + axis
        if role in book.roles:
            return role
    return None


def variant(settings, name):
    book = BOOKS.get(settings.series_id)
    folded, compact = keys(name)
    if book and not compact:
        return None
    found = []
    for item in settings.variants:
        pattern = item.sheet_pattern
        if re.fullmatch(pattern, name, re.I) or (book and (
                re.fullmatch(pattern, folded, re.I) or compact_pattern(pattern).fullmatch(compact))):
            found.append(item)
    if book and (alias := regional_alias(book, compact)):
        matched = settings.variants[book.roles.index(alias)]
        if matched not in found:
            found.append(matched)
    if len(found) > 1:
        raise StratboxValueError('cbr.statistics.sheet_variant_ambiguous')
    return found[0] if found else None


def district_role(heading):
    """A wildcard title never identifies a district table."""
    label = keys(heading)[0].replace('ё', 'е')
    if 'задолж' in label:
        if 'объем кредитов' in label:
            return None
        measure = 'overdue' if 'просроч' in label else 'debt'
    elif 'объем' in label and 'кредит' in label:
        measure = 'issued'
    else:
        return None
    return 'district.' + measure + '.total'


def role(settings, name, heading=''):
    book = BOOKS[settings.series_id]
    if book.layout == 'F':
        return district_role(heading)
    item = variant(settings, name)
    return book.variant_role(settings, item) if item else None


def census(settings, sheets):
    """Classify every part, including both sides of any collision."""
    candidates = defaultdict(list)
    evidence = []
    for sheet in sheets:
        title = next((str(c.value) for c in sheet.cells if c.row == 1 and c.column == 1), '')
        key = role(settings, sheet.name, title)
        if key:
            candidates[key].append(sheet.name)
        evidence.append((key, sheet.name, title))
    return tuple(dict(name=name, escaped=ascii(name), heading=title, table=key,
                      state='unknown' if key is None else 'ambiguous' if len(candidates[key]) > 1
                      else 'candidate') for key, name, title in evidence)


def industry_heading(book, title):
    if book.code == 'C07':
        from ..corporate_lending.debt.schema import resolve_cbr_0105a_debt_corp_sheet_spec
        spec = resolve_cbr_0105a_debt_corp_sheet_spec(title, allow_unrelated=True)
        measure = 'overdue' if spec and spec.measure == 'overdue_debt' else 'debt'
    else:
        from ..corporate_lending.issuance.parser import _recognize_sheet
        spec = _recognize_sheet(title)
        measure = 'issued'
    if spec:
        return measure + '.' + {'rubles': 'rub', 'foreign_currency_and_precious_metals': 'source_fx',
                                 'total': 'total'}[spec.currency_scope]
    return None
