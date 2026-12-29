"""Qualified register contributions. Sheet order, names and period ends belong to the consumer."""
from collections import defaultdict
from datetime import date

from stratbox.domains.russia.fns.common.indicators import LEGAL, SME
from stratbox.domains.russia.fns.methods.products.requirements import (
    LEGAL_METRICS, REGISTER_METRICS, REGISTER_ROLES, boundary,
)
from stratbox.domains.russia.fns.methods.validation.sme import eligible_subtotal, require_consistent
from stratbox.shared.reference.geography import resolve_region


_MEMBERS = {role: f'M{index:02}' for index, role in enumerate(REGISTER_ROLES, 1)}
_PUBLISHED = frozenset(tuple(_MEMBERS.values())[:9])


def _published(table, index):
    row = table.rows[index]
    code = row['member']
    facts = {name: column[index] for name, column in table.additions.items()}
    if table.series == LEGAL:
        if code not in ('Y1', 'Y2', 'Y3') or (facts.get('dimensions') or {}).get('legal_kind') != 'all':
            return None
        metric = LEGAL_METRICS[int(code[-1]) - 1]
    elif table.series == SME and code in _PUBLISHED:
        metric = REGISTER_METRICS[int(code[1:]) - 1]
    else:
        return None
    status = row['value_status']
    # Liquidations have an unspecified accumulation interval. This source-only field
    # may be displayed as printed, never admitted to a stock or additive comparison.
    method = 'direct'
    value = facts['quantity']
    if code == 'Y3':
        value, method = row['value'], 'published_unspecified_accumulation'
    elif status == 'reported' and not facts['comparable']:
        # A partial publisher row can be printed with a warning. Its H8 flag stays false.
        if (table.series != SME or not table.coverage.pending_controls or value is None
                or any(check.get('status') == 'conflict' for check in table.semantics.get('controls', ()))):
            return None
        method = 'published_unverified_control'
    return metric, dict(row, value=value, value_status=status, method=method)


def _totals(group, semantics):
    values = {key: row['value'] for key, row in group.items() if row['value_status'] == 'reported'}
    # Present blanks and suppressed operands retain their source status. Only a
    # declared omission can yield a distinct calculated contribution.
    protected = {key for key, row in group.items() if row['value_status'] != 'reported'}
    protected.update(set(semantics.get('protected', ())) - values.keys())
    reported = {_MEMBERS[key]: row for key, row in group.items()}
    checks = require_consistent(values, protected=protected)
    for item in checks:
        if (item.target in protected
                or not eligible_subtotal(item, _MEMBERS[item.target], reported, semantics['profile'])):
            continue
        members = tuple(name for name, _, _ in item.operands)
        evidence = ' + '.join(group[name]['evidence_ref'] for name in members)
        method = 'sum:' + '+'.join(members)
        group[item.target] = dict(value=item.candidate, value_status='derived', unit='count',
                                  evidence_ref=evidence, calculation=method, method=method)
    return {item.identity: item.status for item in checks}


def contributions(table, *, qualify, unresolved):
    """Stream reviewed facts and separate unresolved source observations from the panel."""
    day = date.fromisoformat(table.issue)
    position = boundary(table.series, day)
    facts = table.additions
    expected = {'aligned_date', 'quantity', 'territory', 'dimensions', 'indicator', 'comparable'}
    if table.kind != 'aligned' or not expected <= facts.keys():
        raise ValueError('A qualified regional projection is required.')
    groups = defaultdict(dict)
    for index, row in enumerate(table.rows):
        if row['period'] != table.issue or facts['aligned_date'][index] != position.isoformat():
            raise ValueError('Register period and calendar qualification disagree.')
        code, label = row['region_code'], row['region_name']
        territory = facts['territory'][index]
        group = groups[territory, code, label, row['level']]
        item = _published(table, index) if territory else (row['metric'], row)
        if item is None:
            continue
        metric, obs = item
        key = metric.removeprefix(SME + '.')
        if key in group:
            raise ValueError('Duplicate register observation.')
        group[key] = obs
    for (territory, code, label, level), group in groups.items():
        if not territory:
            role = {0: 'region', 1: 'federal_district', 2: 'country'}[level]
            match = resolve_region(label, source=table.series, code=code, as_of=day, role=role)
            unresolved(label, code, role, day.isoformat(), match.status)
            if match.status == 'perimeter_required':
                qualify(kind='fns_perimeter_pending', label=label, code=code, as_of=day.isoformat(),
                        reason=match.status, candidates=match.candidates,
                        observations={key: dict(value=str(obs['value']) if obs['value_status'] == 'reported' else None,
                                                status=obs['value_status'], coordinate=obs['evidence_ref'])
                                      for key, obs in group.items()})
            continue
        if table.series == SME:
            checks = _totals(group, table.semantics)
            if 'unverified' in checks.values():
                qualify(kind='sme_consistency', label=label, code=code, checks=checks)
        for key, obs in group.items():
            metric = SME + '.' + key if table.series == SME else key
            yield metric, territory, position, obs


def country_count(dataset):
    """Select the published national total for the prepared-input pilot."""
    from stratbox.domains.russia.fns.methods.records import native
    table = native(dataset, 'R5')
    boundary(SME, table.issue)
    for row in table.rows:
        if row['level'] == 2 and row['member'] == 'M01':
            yield row['value'], row['raw_token'], row['value_status'], row['evidence_ref']
