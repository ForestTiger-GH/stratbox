"""Evaluate exact entered values and accepted facts on a bounded rule vocabulary."""
from __future__ import annotations

from collections import defaultdict, deque
from collections.abc import Mapping
from dataclasses import dataclass
from decimal import Context, DecimalException, ROUND_HALF_EVEN, localcontext
from graphlib import CycleError, TopologicalSorter
from types import MappingProxyType

from stratbox.forecasting.models import CellKey, ForecastCell, ForecastDocument, ForecastRule
from stratbox.forecasting.rules import calculate, validate_rule
from stratbox.forecasting.validation import ForecastFinding
from stratbox.shared.errors import StratboxValueError


@dataclass(frozen=True, slots=True)
class ForecastEvaluation:
    document: ForecastDocument
    cells: Mapping[CellKey, ForecastCell]
    findings: tuple[ForecastFinding, ...]
    revision_id: str | None = None

    @property
    def can_seal(self) -> bool:
        return not any(finding.blocking for finding in self.findings)


def _states(document: ForecastDocument, previous: ForecastEvaluation | None):
    if previous is None:
        return None, {}, []
    old = previous.document
    if (old.id, old.indicators, old.scenarios, old.rules, old.facts, old.required_cells) != (
            document.id, document.indicators, document.scenarios, document.rules, document.facts, document.required_cells):
        return None, {}, []
    def token(entries, key):
        return entries[key].as_tuple() if key in entries else None

    changed = {key for key in document.entered.keys() | old.entered.keys()
               if token(document.entered, key) != token(old.entered, key)}
    dependents = defaultdict(set)
    for rule in document.rules.rules:
        for key in rule.inputs:
            dependents[key].add(rule.output)
    pending = deque(changed)
    while pending:
        new = dependents[pending.popleft()] - changed
        changed.update(new)
        pending.extend(new)
    cells = {key: cell for key, cell in previous.cells.items() if key not in changed}
    findings = [finding for finding in previous.findings if finding.cell_key not in changed]
    return changed, cells, findings


def _ordered_rules(rules: dict[CellKey, ForecastRule]):
    """Keep the calculable subgraph when there is a cycle in another branch."""
    graph = TopologicalSorter({key: tuple(value for value in rule.inputs if value in rules)
                               for key, rule in rules.items()})
    try:
        graph.prepare()
    except CycleError:
        # graphlib still exposes nodes independent of cycles after this exception.
        pass
    outstanding = set(rules)
    while graph.is_active():
        ready = graph.get_ready()
        for key in ready:
            outstanding.remove(key)
            yield key, False
        graph.done(*ready)
    for key in sorted(outstanding):
        yield key, True


def _finding(code, rule, severity, present=(), **details):
    return ForecastFinding(code, severity, rule.output, rule.id, rule.inputs, present, **details)


def _evaluate_rule(rule, cells, findings, indicators, precision):
    code = validate_rule(rule, indicators)
    present = tuple(key for key in rule.inputs if key in cells)
    current = cells.get(rule.output)
    if code:
        findings.append(_finding(code, rule, 'error', present))
        return
    if rule.authority == 'entered' and current is None:
        findings.append(_finding('forecast.primary_missing', rule, 'error', present))
        return
    if len(present) != len(rule.inputs):
        required = (rule.required and not (current and rule.authority == 'entered')) or rule.authority == 'derived'
        findings.append(_finding('forecast.missing_base', rule, 'error' if required else 'info', present))
        return
    try:
        derived = calculate(rule, tuple(cells[key].value for key in rule.inputs))
        if current is None and rule.purpose == 'validate':
            findings.append(_finding('forecast.primary_missing', rule, 'error' if rule.required else 'info', present))
            return
        if current is not None:
            difference = current.value - derived
            tolerance = max(rule.absolute_tolerance, abs(derived) * rule.relative_tolerance)
            if difference:
                resolved = rule.authority in {'derived', 'entered'}
                severity = ('info' if abs(difference) <= tolerance else
                            'error' if rule.blocking and not resolved else 'warning')
                findings.append(_finding('forecast.discrepancy', rule, severity, present,
                                         difference=difference, tolerance=tolerance, precision=precision))
        if rule.purpose == 'validate':
            return
        unit = indicators[rule.output.indicator_id].unit
        if current is None or rule.authority == 'derived':
            cells[rule.output] = ForecastCell(rule.output, derived, unit, 'derived', rule.id, rule.inputs,
                                               alternate=current.value if current is not None else None)
        else:
            cells[rule.output] = ForecastCell(rule.output, current.value, unit, current.origin,
                                               rule.id, rule.inputs, alternate=derived)
    except (DecimalException, StratboxValueError) as error:
        code = error.code if isinstance(error, StratboxValueError) else 'forecast.arithmetic_failed'
        findings.append(_finding(code, rule, 'error' if rule.blocking else 'warning', present))


def evaluate(document: ForecastDocument, *, previous: ForecastEvaluation | None = None) -> ForecastEvaluation:
    """Recalculate the dependency closure of changed inputs when a prior projection is provided."""
    changed, cells, findings = _states(document, previous)
    indicators = {item.id: item for item in document.indicators}

    def affected(key):
        return changed is None or key in changed

    for key, value in document.entered.items():
        if affected(key):
            cells[key] = ForecastCell(key, value, indicators[key.indicator_id].unit, 'entered')
    if changed is None and document.facts:
        for fact in document.facts.values:
            for scenario in document.scenarios:
                key = CellKey(fact.indicator_id, scenario.id, fact.period)
                cells[key] = ForecastCell(key, fact.value, fact.unit, 'fact', fact_reference=document.facts.reference)
    rules = {rule.output: rule for rule in document.rules.rules if rule.purpose == 'calculate'
             and rule.authority != 'entered'}
    with localcontext(Context(prec=document.rules.precision, rounding=ROUND_HALF_EVEN, Emin=-4096, Emax=4096)):
        for key, blocked in _ordered_rules(rules):
            if affected(key):
                rule = rules[key]
                if blocked:
                    findings.append(_finding('forecast.cycle', rule, 'error'))
                else:
                    _evaluate_rule(rule, cells, findings, indicators, document.rules.precision)
        for rule in document.rules.rules:
            if (rule.authority == 'entered' or rule.purpose == 'validate') and affected(rule.output):
                _evaluate_rule(rule, cells, findings, indicators, document.rules.precision)
    findings.extend(ForecastFinding('forecast.primary_missing', 'error', key)
                    for key in document.required_cells if affected(key) and key not in cells)
    findings.sort(key=lambda finding: (finding.cell_key, finding.rule_id or '', finding.code))
    return ForecastEvaluation(document, MappingProxyType(cells), tuple(findings))
