"""Normalize exact bank and banking group selections for every chosen form."""
from __future__ import annotations
import csv
from collections.abc import Mapping
from importlib.resources import files
from stratbox.shared.data.selection import SubjectChoice


FORMS = ('101', '102', '123', '135', '802', '805')
BANK = 'cbr.bank.registration'
GROUP = 'cbr.banking_group.registration'
# Explicit legacy candidate identifiers. A matching bank number does not establish group membership.
DEFAULT_GROUP_IDS = ('1326', '1000', '2312', '3349', '1978', '2546', '3292', '2272', '328',
                     '1481', '963', '3251', '2673', '2209', '354')
NAMESPACES = {
    '101': (BANK,), '102': (BANK,), '123': (BANK,), '135': (BANK,),
    '802': (GROUP,), '805': (GROUP, BANK),
}


def _choices_for_forms(codes, banks, banking_groups, overrides):
    if overrides is not None and (not isinstance(overrides, Mapping) or set(overrides) - set(codes)):
        raise ValueError('Subject overrides must name selected forms')
    if banks is None:
        source = files('stratbox.shared.reference.banks').joinpath('_resources/selections/cbr_legacy.csv')
        with source.open('r', encoding='utf-8-sig', newline='') as stream:
            legacy = sorted(csv.DictReader(stream), key=lambda row: int(row['sort']))
    bank_pairs = banks if banks is not None else tuple((row['regn'], row['bank']) for row in legacy)
    group_pairs = banking_groups if banking_groups is not None else tuple(
        (key, f'Group {key}') for key in DEFAULT_GROUP_IDS)
    default = {BANK: tuple((BANK, *pair) for pair in bank_pairs),
        GROUP: tuple((GROUP, *pair) for pair in group_pairs)}
    choices_by_form = {}
    for code in codes:
        cand = (overrides or {}).get(code)
        if cand is None:
            if code == '805' and banks is not None:
                cand = default[GROUP] + default[BANK] if banking_groups is not None else default[BANK]
            else:
                cand = default[NAMESPACES[code][0]]
        normalized = []
        for item in cand:
            if isinstance(item, SubjectChoice):
                choice = item
            else:
                namespace, raw, label = item
                raw = str(raw).strip()
                if not raw.isascii() or not raw.isdecimal() or int(raw) == 0:
                    raise ValueError(f'Form {code} requires positive registration numbers')
                choice = SubjectChoice(namespace, str(int(raw)), str(label).strip())
            if (choice.namespace not in NAMESPACES[code] or not choice.label
                    or not choice.subject_id.isascii() or not choice.subject_id.isdecimal()
                    or str(int(choice.subject_id)) != choice.subject_id or choice.subject_id == '0'):
                raise ValueError(f'Form {code} requires valid namespaced subjects and labels')
            normalized.append(choice)
        if (not normalized or len({(v.namespace, v.subject_id) for v in normalized}) != len(normalized)
                or len({v.label for v in normalized}) != len(normalized)):
            raise ValueError(f'Form {code} requires unique subjects and presentation labels')
        choices_by_form[code] = tuple(normalized)
    return choices_by_form
