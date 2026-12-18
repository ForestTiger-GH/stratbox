"""Resolve identity and perimeter independently, without guessing from row order."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from stratbox.shared.reference.geography._regional_data import (
    ALIASES, AMBIGUOUS, BY_GEO, BY_ID, CBR_CODES, CODE_EXAMPLES, CODE_GUARDS,
    EDITION, FNS_PERIMETERS, RESTRICTED, TOKENS, registry_digest,
)
from stratbox.shared.reference.geography.names import normalize_region_label


@dataclass(frozen=True, slots=True)
class RegionalMatch:
    """A name can identify a territory without qualifying any statistical row."""

    raw_name: object
    normalized_name: str
    source: str
    code: str
    as_of: date | None
    role: str
    status: str
    geo_id: str | None = None
    row_id: str | None = None
    perimeter_id: str | None = None
    rule_id: str | None = None
    candidates: tuple[str, ...] = ()
    edition: str = EDITION
    registry_sha256: str = registry_digest()


_CBR = 'cbr.corporate_lending.debt_0105a'
_INDUSTRY = {_CBR, 'cbr.corporate_lending.issuance_0104a'}
_ROLES = {
    'country': 'country', 'country_total': 'country', 'rf_total': 'country', 'national': 'country',
    'federal_district': 'federal_district', 'federal_district_total': 'federal_district',
    'district': 'federal_district', 'subject': 'subject', 'region': 'subject',
    'inclusive': 'subject', 'exclusive': 'subject', 'included_autonomous_area': 'subject',
    'exclusive_parent_area': 'subject', 'other': 'other', 'statistical_aggregate': 'statistical_aggregate',
}
_PERIMETERS = {'inclusive': 'with-', 'exclusive': 'without-', 'exclusive_parent_area': 'without-'}


def _matches_code(source, code, gid, rid, as_of):
    if not code:
        return True
    if code in BY_ID:
        return rid == code
    if code in TOKENS:
        return TOKENS[code] == gid
    if source in _INDUSTRY:
        return CBR_CODES.get(code) == rid
    if source in ('fns.sme', 'fns.1yur'):
        # Outside the evidenced release only check for contradictions. A
        # matching code alone cannot silently assign a historical row.
        example = CODE_EXAMPLES.get((source, as_of, code))
        if example:
            return example.geo_id == gid
        return gid in CODE_GUARDS.get((source, code), ())
    return False


def _missing(label):
    if label is None:
        return True
    if isinstance(label, str):
        return False
    if type(label).__module__.partition('.')[0] in {'pandas', 'numpy'}:
        import pandas as pd
        return bool(pd.isna(label))
    return isinstance(label, float) and label != label


def resolve_region(label, *, source: str = '', code: str = '', as_of: date | None = None,
                   role: str = '') -> RegionalMatch:
    """Inspect one name, ISO identity, project key or explicitly dated source code.

    The caller supplies a verified structural role, never inferred from neighbouring
    text here. A blank row ID is deliberately ineligible for a numeric cell.
    """
    if as_of is not None and type(as_of) is not date:
        raise ValueError('as_of must be a calendar date')
    if not all(isinstance(x, str) for x in (source, code, role)):
        raise TypeError('Source, code and role must be text. Keep leading zeros.')
    key = '' if _missing(label) else normalize_region_label(label, fold_yo=True) or ''
    args = label, key, source, code, as_of, role
    if not key:
        return RegionalMatch(*args, 'missing')
    if key in AMBIGUOUS:
        return RegionalMatch(*args, 'ambiguous', candidates=AMBIGUOUS[key])

    family = _CBR if source in _INDUSTRY else source
    if (source == 'frank_rg' or source.startswith('frank_rg.')) and role in ('geography', 'region', 'other'):
        family = 'frank_rg.region-column'
    if source.startswith('cbr.') and role == 'legacy':
        family = 'cbr.legacy-region-column'

    token = label.strip()
    rid = token if token in BY_ID else CBR_CODES.get(token) if source in _INDUSTRY else None
    gid = BY_ID[rid].geo_id if rid else TOKENS.get(token)
    rule = None
    if gid is None:
        rule = ALIASES.get((family, key)) or ALIASES.get(('', key))
        if not rule and key.endswith(' фо'):
            # Only expand a district suffix into an admitted full district name.
            full = key[:-3] + ' федеральный округ'
            rule = ALIASES.get((family, full)) or ALIASES.get(('', full))
        if not rule and source.startswith('cbr.'):
            if role == 'rf_total':
                rule = ALIASES.get(('cbr.project_finance.escrow', key))
            elif role in ('exclusive', 'exclusive_parent_area', 'included_autonomous_area'):
                rule = ALIASES.get((_CBR, key)) or ALIASES.get(('cbr.service_network.territorial_offices', key))
        if not rule and source in ('fns.sme', 'fns.1yur'):
            rule = CODE_EXAMPLES.get((source, as_of, token))
        if not rule:
            return RegionalMatch(*args, 'out_of_scope' if key in RESTRICTED else 'unmatched')
        if (rule.guard == 'rf_total' and role != 'rf_total'
                or rule.effective_from and (as_of is None or not
                    rule.effective_from <= as_of.isoformat() <= rule.effective_to)):
            return RegionalMatch(*args, 'out_of_scope', rule_id=rule.rule_id)
        gid = rule.geo_id
        rid = rule.row_id or None
        if rule.guard == 'nested' and role not in _PERIMETERS:
            rid = None

    variants = BY_GEO.get(gid, ())
    kind = variants[0].kind if variants else rule.kind
    rule_id = rule.rule_id if rule else None
    expected_kind = _ROLES.get(role)
    if expected_kind and expected_kind != kind and not (
            role == 'region' and (family == 'frank_rg.region-column' and kind == 'other' or not variants)):
        return RegionalMatch(*args, 'out_of_scope', rule_id=rule_id, candidates=(gid,))

    if source in ('fns.sme', 'fns.1yur') and code in ('29', '72') and len(variants) > 1:
        if not _matches_code(source, code, gid, rid, as_of):
            return RegionalMatch(*args, 'code_conflict', rule_id=rule_id, candidates=(gid,))
        confirmed = FNS_PERIMETERS.get((source, as_of, code))
        if not confirmed:
            return RegionalMatch(*args, 'perimeter_required', gid, rule_id=rule_id,
                                 candidates=tuple(r.row_id for r in variants))
        selected, rule_id = confirmed
        if rid and rid != selected:
            return RegionalMatch(*args, 'code_conflict', rule_id=rule_id, candidates=(gid,))
        rid = selected

    if not rid and len(variants) == 1:
        rid = variants[0].row_id
    if role in _PERIMETERS:
        required = _PERIMETERS[role]
        selected = next((r.row_id for r in variants if r.perimeter_id.startswith(required)), None)
        if not selected or rid and rid != selected:
            return RegionalMatch(*args, 'out_of_scope', rule_id=rule_id, candidates=(gid,))
        rid = selected
    if not _matches_code(source, code, gid, rid, as_of):
        return RegionalMatch(*args, 'code_conflict', rule_id=rule_id, candidates=(gid,))
    if not rid:
        return RegionalMatch(*args, 'perimeter_required' if variants else 'source_only',
                             gid, rule_id=rule_id, candidates=tuple(r.row_id for r in variants))
    row = BY_ID[rid]
    status = 'identity' if not rule else 'exact' if key == normalize_region_label(row.display_ru) else 'alias'
    return RegionalMatch(*args, status, gid, rid, row.perimeter_id, rule_id)


def resolve_row(label: str, *, source: str = '', code: str = '', as_of: date | None = None,
                role: str = '') -> str | None:
    """Return a qualified row key, or None if the fact cannot be placed."""
    return resolve_region(label, source=source, code=code, as_of=as_of, role=role).row_id
