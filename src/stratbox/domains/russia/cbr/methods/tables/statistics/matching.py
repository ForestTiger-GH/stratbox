"""Compare captions within the declared series. Raw strings always stay in evidence."""
from collections import defaultdict
from functools import lru_cache
import re
import unicodedata

from stratbox.domains.russia.cbr.common.workbooks import BOOKS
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
    from stratbox.domains.russia.cbr.common.survey_roles import ROLES, variant_key
    survey = settings.series_id in ROLES
    if survey:
        compact = variant_key(settings.series_id, compact)
    if (book or survey) and not compact:
        return None
    found = []
    for item in settings.variants:
        pattern = item.sheet_pattern
        if re.fullmatch(pattern, name, re.I) or ((book or survey) and (
                re.fullmatch(pattern, folded, re.I) or compact_pattern(pattern).fullmatch(compact))):
            found.append(item)
    alias = regional_alias(book, compact) if book else None
    if book and book.code in ('C09', 'C11') and compact in ('вт.ч.просроч.', 'вт.ч.просроч.итого'):
        alias = 'overdue.total'
    if alias:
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


def agrees(book, table, heading):
    """Reject explicit counterevidence. Generic headings cannot assign denominations."""
    text = keys(heading)[0].replace('ё', 'е')
    if not text or not table or (book.layout not in ('R', 'A') and book.code != 'F09'):
        return True
    measure, denomination = table.split('.')
    if measure.startswith('issued') and ('задолженност' in text or 'остаток' in text):
        return False
    if measure in ('debt', 'overdue') and 'объем выданных' in text and 'задолженност' not in text:
        return False
    if measure == 'debt' and text.startswith('просроченная задолженность'):
        return False
    if measure == 'overdue' and 'без просроченн' in text:
        return False
    currency = 'в иностранной валюте' in text or 'в инвалюте' in text
    rubles = 'в рублях' in text or 'в российских рублях' in text
    if rubles != currency and ((rubles and denomination == 'source_fx')
                               or (currency and denomination == 'rub')):
        return False
    if book.code == 'F06' and 'включая счета эскроу' in text:
        return False
    if book.code == 'F05' and 'без учета счетов эскроу' in text:
        return False
    return True


def role(settings, name, heading=''):
    if settings.series_id not in BOOKS:
        from stratbox.domains.russia.cbr.common.survey_roles import role as survey_role
        return survey_role(settings, variant(settings, name), name)
    book = BOOKS[settings.series_id]
    if book.layout == 'F':
        return district_role(heading)
    item = variant(settings, name)
    key = book.variant_role(settings, item) if item else None
    if not agrees(book, key, heading):
        return None
    return key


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


def check_industry_caption(name, measure, scope):
    """Only explicit semantic tab labels can contradict an independently proven heading."""
    from stratbox.shared.errors import StratboxValueError
    compact = keys(name)[1]
    direct = {'врублях': 'rubles', 'итого': 'total',
              'винвалюте': 'foreign_currency_and_precious_metals',
              'виностраннойвалюте': 'foreign_currency_and_precious_metals'}
    # A short arrears caption identifies the measure only. The heading still
    # supplies the currency scope. Do not assign scope by tab position.
    match = re.fullmatch(r'(?:вт\.?ч\.?)?проср(?:оч(?:енная)?)?\.?'
                         r'(итого|врублях|винвалюте|виностраннойвалюте)?', compact)
    axis = direct.get(match[1] if match else compact)
    if (match and measure != 'overdue_debt') or (axis and axis != scope):
        raise StratboxValueError('cbr.corporate_table_invalid',
                                 context={'condition': 'sheet_heading_conflict'})
