"""Validate and decode independently reviewed territory name assertions."""
from __future__ import annotations
import csv
from datetime import date
from io import StringIO
from stratbox.shared.reference.assets import ReferenceError, load_reference
from stratbox.shared.errors.context import reference_context
from stratbox.shared.reference.geography.models import RegionNameRule, GEOGRAPHY_KINDS
from stratbox.shared.reference.geography.names import normalize_region_label
from stratbox.shared.data.coverage import SnapshotCoverage
from stratbox.shared.reference.geography.territories import TerritoryDataset, TerritoryTransition, TerritoryUnit
_PACKAGE = 'stratbox.shared.reference.geography'
_FIELDS = {'rule_id', 'alias', 'canonical_name', 'subject_namespace', 'subject_id', 'kind', 'perimeter_id', 'source_family', 'effective_from', 'effective_to', 'review_basis'}

def validate_region_rules(rules: tuple[RegionNameRule, ...] | list[RegionNameRule]) -> tuple[RegionNameRule, ...]:
    """One admission contract for packaged and supplied assertions.

    Duplicate aliases may deliberately identify different subjects; such
    conflicts are *ambiguities*, not arbitrary first-match assignments.
    """
    accepted, identities = ([], set())
    for number, rule in enumerate(rules, 1):
        if not isinstance(rule, RegionNameRule):
            raise ReferenceError('reference.geography_invalid', context={'condition': 'rule_type', 'row': number})
        if not all((isinstance(value, str) and value.strip() for value in (rule.rule_id, rule.alias, rule.canonical_name, rule.subject_namespace, rule.subject_id, rule.kind, rule.review_basis))):
            raise ReferenceError('reference.geography_invalid', context={'condition': 'rule_identity', 'row': number,
                **reference_context(rule_ref=rule.rule_id)})
        if rule.rule_id in identities:
            raise ReferenceError('reference.geography_invalid', context={'condition': 'rule_duplicate', 'row': number,
                **reference_context(rule_ref=rule.rule_id)})
        identities.add(rule.rule_id)
        if rule.kind not in GEOGRAPHY_KINDS or normalize_region_label(rule.alias) is None:
            raise ReferenceError('reference.geography_invalid', context={'condition': 'kind_or_alias', 'row': number,
                **reference_context(rule_ref=rule.rule_id)})
        for field, value in (('source_family', rule.source_family), ('perimeter_id', rule.perimeter_id)):
            if value is not None and (not isinstance(value, str) or not value.strip()):
                raise ReferenceError('reference.geography_invalid', context={'condition': 'context_restriction',
                    'row': number, 'field': field, **reference_context(rule_ref=rule.rule_id)})
        if rule.effective_from is not None and type(rule.effective_from) is not date or (rule.effective_to is not None and type(rule.effective_to) is not date):
            raise ReferenceError('reference.geography_invalid', context={'condition': 'validity_date', 'row': number,
                **reference_context(rule_ref=rule.rule_id)})
        if rule.effective_from and rule.effective_to and (rule.effective_from > rule.effective_to):
            raise ReferenceError('reference.geography_invalid', context={'condition': 'validity_interval', 'row': number,
                'effective_from': rule.effective_from, 'effective_to': rule.effective_to,
                **reference_context(rule_ref=rule.rule_id)})
        accepted.append(rule)
    if not accepted:
        raise ReferenceError('reference.geography_invalid', context={'condition': 'empty_ruleset'})
    return tuple(accepted)

def read_rules() -> tuple[tuple[RegionNameRule, ...], str]:
    bundle = load_reference(_PACKAGE)
    data = bundle.read('aliases').decode('utf-8-sig')
    reader = csv.DictReader(StringIO(data))
    if reader.fieldnames is None or not _FIELDS.issubset(reader.fieldnames):
        raise ReferenceError('reference.geography_invalid', context={'condition': 'aliases_columns',
            'missing_columns': tuple(sorted(_FIELDS - set(reader.fieldnames or ())))})
    seen, rules = (set(), [])
    for number, item in enumerate(reader, 2):
        ident = (item.get('rule_id') or '').strip()
        alias = (item.get('alias') or '').strip()
        canonical = (item.get('canonical_name') or '').strip()
        namespace = (item.get('subject_namespace') or '').strip()
        code = (item.get('subject_id') or '').strip()
        kind = (item.get('kind') or '').strip()
        basis = (item.get('review_basis') or '').strip()
        if not ident or ident in seen or (not all((alias, canonical, namespace, code, kind, basis))):
            raise ReferenceError('reference.geography_invalid', context={'condition': 'alias_row', 'row': number,
                **reference_context(rule_ref=ident)})
        seen.add(ident)
        try:
            start = date.fromisoformat(item['effective_from']) if item.get('effective_from') else None
            end = date.fromisoformat(item['effective_to']) if item.get('effective_to') else None
        except ValueError as error:
            raise ReferenceError('reference.geography_invalid', context={'condition': 'validity_date', 'row': number,
                **reference_context(rule_ref=ident)}) from error
        if start and end and (start > end):
            raise ReferenceError('reference.geography_invalid', context={'condition': 'validity_interval', 'row': number,
                'effective_from': start, 'effective_to': end, **reference_context(rule_ref=ident)})
        if kind not in GEOGRAPHY_KINDS:
            raise ReferenceError('reference.geography_invalid', context={'condition': 'alias_kind', 'row': number,
                **reference_context(rule_ref=ident)})
        rules.append(RegionNameRule(ident, alias, canonical, namespace, code, kind, item.get('perimeter_id') or None, item.get('source_family') or None, start, end, basis))
    return (validate_region_rules(rules), bundle.snapshot_identity.sha256)


def read_territories() -> TerritoryDataset:
    """Return the reviewed subset with dated administrative membership."""
    bundle = load_reference(_PACKAGE)
    lineage = []

    def rows(role):
        text = bundle.read(role, inputs=lineage).decode('utf-8-sig')
        return csv.DictReader(StringIO(text))

    units = tuple(TerritoryUnit(
        row['namespace'], row['code'], row['name_ru'], row['kind'],
        date.fromisoformat(row['effective_from']),
        date.fromisoformat(row['effective_to']) if row['effective_to'] else None,
        row['parent_namespace'] or None, row['parent_code'] or None,
        row['perimeter_id'], row['evidence_ref']) for row in rows('territories'))
    transitions = tuple(TerritoryTransition(
        row['predecessor_namespace'], row['predecessor_code'], row['successor_namespace'],
        row['successor_code'], row['kind'], date.fromisoformat(row['effective_on']),
        row['evidence_ref']) for row in rows('transitions'))
    dataset = TerritoryDataset('reference.geography.territories', 'pilot-1', units, transitions,
                               tuple(lineage), SnapshotCoverage('partial', 'Reviewed territory subset.'))
    boundaries = {unit.effective_from for unit in units}
    for boundary in sorted(boundaries):
        for unit in units:
            if unit.covers(boundary):
                dataset.ancestors(unit.namespace, unit.code, as_of=boundary)
    return dataset
