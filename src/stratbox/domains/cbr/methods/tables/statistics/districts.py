"""Validate published district coordinates independently of their physical order."""
import re
from .matching import keys


DISTRICTS = frozenset(name + ' федеральный округ' for name in (
    'центральный', 'северо-западный', 'южный', 'северо-кавказский',
    'приволжский', 'уральский', 'сибирский', 'дальневосточный',
))
SECTIONS = frozenset((*'ABCDEFGHIJKLMPR', 'other'))


def section(label):
    label = keys(label)[0]
    if label in ('прочее', 'прочие'):
        return 'other'
    match = re.fullmatch(r'([a-u])(?:[.\s]+.+)?', label)
    return match[1].upper() if match else ''


def roster_reason(book, title, rows):
    """Reject duplicate positions and report changes to the eight-by-sixteen grid."""
    text = keys(title)[0].replace('ё', 'е')
    sme = 'малого и среднего предпринимательства' in text or re.search(r'\bмсп\b', text)
    if ((book.code == 'C18') != bool(sme) or 'федеральн' not in text or 'оквэд' not in text
            or book.code == 'C17' and ('юридическ' not in text or 'индивидуальн' not in text)):
        return 'district_population'
    observed = set()
    for row in rows:
        dims = dict(row['dimensions'])
        district = keys(dims['source_geography'])[0].replace('–', '-').replace('—', '-')
        code = section(dims['source_activity'])
        if district not in DISTRICTS or code not in SECTIONS:
            return 'district_roster'
        if (district, code) in observed:
            return 'district_duplicate'
        observed.add((district, code))
    if len(observed) != len(DISTRICTS) * len(SECTIONS):
        return 'district_incomplete'
    return ''
