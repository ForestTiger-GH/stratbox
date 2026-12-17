"""Verified, date-qualified display rows, distinct from administrative history."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from hashlib import sha256
import json

from stratbox.shared.reference.assets import ReferenceError, load_reference
from stratbox.shared.reference.geography.models import GEOGRAPHY_KINDS
from stratbox.shared.reference.geography.names import normalize_region_label


@dataclass(frozen=True, slots=True)
class RegionalRow:
    """One published perimeter in a stable presentation order."""

    row_id: str
    geo_id: str
    display_order: int
    perimeter_id: str
    kind: str
    display_ru: str
    short_ru: str
    display_parent_id: str
    map_0105a: bool
    source_0105a_code: str
    source_0105a_label: str
    existing_reference_id: str


@dataclass(frozen=True, slots=True)
class _Rule:
    rule_id: str
    alias: str
    source_family: str
    kind: str
    geo_id: str
    row_id: str
    evidence: str
    basis: str
    guard: str
    effective_from: str = ''
    effective_to: str = ''


def _require(valid, condition='rule_identity'):
    if not valid:
        raise ReferenceError('reference.geography_invalid', context={'condition': condition})


def _decode(raw: bytes):
    doc = json.loads(raw)
    _require(doc['schema'] == 'stratbox.geography.regional.v1')
    edition = date.fromisoformat(doc['edition']).isoformat()
    rows = tuple(RegionalRow(**entry) for entry in doc['rows'])
    by_id, kinds, tokens, codes = {}, {}, {}, {}
    for index, row in enumerate(rows, 1):
        _require(row.display_order == index and row.geo_id.startswith('sb-ru:')
                 and row.perimeter_id and row.row_id == f'{row.geo_id}@{row.perimeter_id}'
                 and type(row.map_0105a) is bool and row.kind in GEOGRAPHY_KINDS)
        _require(row.row_id not in by_id, 'rule_duplicate')
        if row.display_parent_id:
            parent_kind = 'country' if row.kind == 'federal_district' else 'federal_district'
            _require(kinds.get(row.display_parent_id) == parent_kind)
        _require(kinds.setdefault(row.geo_id, row.kind) == row.kind)
        by_id[row.row_id] = row
        tokens[row.geo_id] = row.geo_id
        if row.existing_reference_id:
            namespace, value = row.existing_reference_id.split(':', 1)
            _require(tokens.setdefault(row.existing_reference_id, row.geo_id) == row.geo_id)
            if namespace.startswith('iso3166-'):
                _require(tokens.setdefault(value, row.geo_id) == row.geo_id)
        if row.source_0105a_code:
            _require(row.source_0105a_code not in codes and row.source_0105a_label)
            codes[row.source_0105a_code] = row.row_id
        _require(not row.map_0105a or row.source_0105a_code and row.kind == 'subject')
    for field in ('display_ru', 'short_ru'):
        labels = {normalize_region_label(getattr(row, field)) for row in rows}
        _require(None not in labels and len(labels) == len(rows), 'rule_duplicate')
    _require(rows and codes, 'empty_ruleset')
    for item in doc['source_only']:
        _require(item['geo_id'].startswith('sb-src:') and item['geo_id'] not in kinds
                 and not item['row_id'] and item['kind'] in GEOGRAPHY_KINDS)
        kinds[item['geo_id']] = item['kind']

    aliases, rule_ids = {}, set()
    for item in doc['label_rules']:
        rule = _Rule(**item)
        label = normalize_region_label(rule.alias, fold_yo=True)
        key = (rule.source_family, label)
        _require(label and rule.rule_id and rule.evidence and rule.basis
                 and kinds.get(rule.geo_id) == rule.kind
                 and rule.guard in ('', 'perimeter', 'nested', 'legacy', 'region', 'rf_total', 'source_edition'))
        _require(rule.rule_id not in rule_ids and key not in aliases, 'rule_duplicate')
        _require(not rule.row_id or rule.row_id in by_id and by_id[rule.row_id].geo_id == rule.geo_id)
        if rule.effective_from or rule.effective_to:
            _require(date.fromisoformat(rule.effective_from) <= date.fromisoformat(rule.effective_to),
                     'validity_interval')
        aliases[key] = rule
        rule_ids.add(rule.rule_id)
    _require(aliases, 'empty_ruleset')
    ambiguous = {}
    for item in doc['ambiguous_labels']:
        key = normalize_region_label(item['alias'])
        candidates = tuple(item['candidates'])
        _require(key and ('', key) not in aliases and len(set(candidates)) >= 2
                 and all(gid in kinds for gid in candidates))
        ambiguous[key] = candidates

    # A source code may be shared by detail and aggregate rows. Keep all owners.
    examples = {}
    guards = defaultdict(set)
    for item in (*doc['fns_code_examples'], *doc['source_codes']):
        family, code, gid = item['source_family'], item['source_code'], item['geo_id']
        _require(family in ('fns.1yur', 'fns.sme') and isinstance(code, str)
                 and len(code) == 2 and code.isascii() and code.isdigit() and gid in kinds)
        guards[family, code].add(gid)
        if 'as_of' in item:
            key = (family, date.fromisoformat(item['as_of']), code)
            label = normalize_region_label(item['source_label'], fold_yo=True)
            rule = aliases.get((family, label)) or aliases.get(('', label))
            _require(rule and (rule.geo_id, rule.row_id) == (gid, item['row_id']))
            _require(key not in examples, 'rule_duplicate')
            examples[key] = rule
    # A name/code match is insufficient to qualify overlapping FNS statistical areas.
    # An evidenced assignment is valid only for the specified source and publication day.
    perimeters = {}
    for item in doc.get('fns_perimeters', ()):
        family, code, day = item['source_family'], item['source_code'], date.fromisoformat(item['as_of'])
        key = family, day, code
        row = by_id.get(item['row_id'])
        _require(family in ('fns.1yur', 'fns.sme') and code in ('29', '72')
                 and day.day == (1 if family == 'fns.1yur' else 10)
                 and row and row.geo_id in guards[family, code]
                 and row.perimeter_id.startswith(('with-', 'without-'))
                 and all(isinstance(item.get(k), str) and item[k].strip() for k in ('evidence', 'basis', 'rule_id')))
        _require(key not in perimeters and item['rule_id'] not in rule_ids, 'rule_duplicate')
        perimeters[key] = row.row_id, item['rule_id']
        rule_ids.add(item['rule_id'])
    return edition, rows, by_id, tokens, codes, aliases, ambiguous, examples, dict(guards), perimeters


_PAYLOAD = load_reference(__package__).read('regional')
_DIGEST = sha256(_PAYLOAD).hexdigest()
(EDITION, ROWS, BY_ID, TOKENS, CBR_CODES, ALIASES, AMBIGUOUS,
 CODE_EXAMPLES, CODE_GUARDS, FNS_PERIMETERS) = _decode(_PAYLOAD)
BY_GEO = {r.geo_id: tuple(s for s in ROWS if s.geo_id == r.geo_id) for r in ROWS}
RESTRICTED = {key for family, key in ALIASES if family}


def registry_bytes() -> bytes:
    """Return the exact verified UTF-8 edition for publication or replay."""
    return _PAYLOAD


def registry_digest() -> str:
    """SHA-256 of registry_bytes(), including all labels and source crosswalks."""
    return _DIGEST
