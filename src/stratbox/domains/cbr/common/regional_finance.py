"""Published measurement evidence for the rolling territorial CBR tables."""
from functools import lru_cache
import re

ISSUANCE = frozenset({
    'cbr.corporate_lending.corp_new_loans_subj',
    'cbr.corporate_lending.sme_new_loans_subj_f',
    'cbr.corporate_lending.sme_new_loans_subj_i',
    'cbr.household_lending.new_loans_ind',
})
FUNDING = frozenset('cbr.funding.' + code for code in (
    'funds_clients', 'funds_org', 'dep_corp', 'dep_ind', 'dep_entrepreneur',
    'dep_ind_no_escrow', 'escrow_accounts',
))
YEAR_START = re.compile(r'\bс\s+начала\s+(?:(?:текущего|отчетного|календарного)\s+)?года\b|\bytd\b', re.I)


def territory_note(value):
    return isinstance(value, str) and value.strip().casefold().startswith(('начиная с ', '*', 'примечани'))


# These five layouts include starred district aggregates. The changes to their
# composition predate the first eligible stock in the standard comparison.
_STARRED = FUNDING - {'cbr.funding.dep_ind_no_escrow', 'cbr.funding.escrow_accounts'}
_DISTRICTS = {
    'ЮЖНЫЙ ФЕДЕРАЛЬНЫЙ ОКРУГ*': '01.08.2016',
    'СИБИРСКИЙ ФЕДЕРАЛЬНЫЙ ОКРУГ*': '01.12.2018',
    'ДАЛЬНЕВОСТОЧНЫЙ ФЕДЕРАЛЬНЫЙ ОКРУГ*': '01.12.2018',
    'КРЫМСКИЙ ФЕДЕРАЛЬНЫЙ ОКРУГ*': '01.08.2016',
}


@lru_cache(maxsize=256)
def territory(target, label, notes):
    """Restrict short forms to the documented source columns and survey history."""
    if target in FUNDING and label == 'ЗА ПРЕДЕЛАМИ РФ':
        return 'За рубежом', 'legacy', ''
    if target not in _STARRED or label not in _DISTRICTS:
        return None
    changed = _DISTRICTS[label]
    if notes and (not any(changed in note for note in notes)
                  or any(not note.casefold().startswith(('начиная с 01.04.2014', 'начиная с 01.08.2016',
                                                        'начиная с 01.12.2018', 'начиная с 01.05.2019'))
                         for note in notes)):
        return None
    return label[:-1], 'legacy' if label.startswith('КРЫМСКИЙ') else 'federal_district', changed


def territory_roles(labels):
    """Disambiguate the two oblasts only if this table shows their explicit breakdown."""
    import re
    from stratbox.domains.cbr.methods.tables.corporate_lending.observations import normalize_text
    roles = {}
    forms = {label: normalize_text(label).casefold().rstrip(' *:') for label in labels}
    for province, districts in (('архангельская область', (r'ненецк|\bнао\b',)),
                                 ('тюменская область', ('ханты|хмао', 'ямало|янао'))):
        exclusive = [label for label, text in forms.items()
                     if text.startswith(province) and 'без' in text
                     and all(re.search(part, text) for part in districts)]
        for label in exclusive:
            roles[label] = 'exclusive'
        children = [label for label, text in forms.items() if not text.startswith(province)
                    and any(re.search(part, text) for part in districts)]
        if exclusive or all(any(re.search(part, forms[k]) and 'в том числе' in forms[k]
                                for k in children) for part in districts):
            for label, text in forms.items():
                if text == province:
                    roles[label] = 'inclusive'
            for label in children:
                if forms[label].startswith('в том числе'):
                    roles[label] = 'included_autonomous_area'
    if forms and next(iter(forms.values())) == 'итого':
        roles[next(iter(forms))] = 'rf_total'
    return roles
