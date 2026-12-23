"""Exact arithmetic over admitted observations with explicit scientific semantics."""
from __future__ import annotations
from collections import defaultdict
from datetime import date
from decimal import Context, Decimal, DivisionByZero, InvalidOperation, Overflow, localcontext
import ast
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.shared.data.calculations import FORMULA_ARITHMETIC_PROFILE
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.qualifications import (
    RatioSignature, assess_ratio, assess_applicability, assess_comparability, operand_semantics,
)
from stratbox.shared.data.configuration import field_value, parameter
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.derivation import OBSERVATION_GRAIN, derivation_assessment as _derivation_assessment, derived as _derived, grain_key as _grain_key, rows as _rows


def _applicability(method, rows, datasets, settings):
    """Check actual facts even when a caller chooses a coarser join key."""
    profile = field_value(settings, 'semantic_profile', 'unqualified')
    if profile not in {'unqualified', 'scientific', 'numeric_only'}:
        raise ExecutionFailure('calculation.semantic_profile_invalid')
    operands = tuple(operand_semantics(row, dataset.semantics) for row, dataset in zip(rows, datasets))
    relation = field_value(settings, 'relation_signature')
    if relation is not None:
        if method != 'ratio' or not isinstance(relation, RatioSignature) or profile == 'numeric_only':
            raise ExecutionFailure('calculation.semantic_profile_invalid')
        assessment = assess_ratio(relation, operands,
            permitted_assumptions=tuple(field_value(settings, 'permitted_assumptions', ())))
    else:
        assessment = assess_applicability(method, operands,
            numeric_only=profile == 'numeric_only',
            permitted_assumptions=tuple(field_value(settings, 'permitted_assumptions', ())),
            same_window=field_value(settings, 'same_window', field_value(settings, 'same_accumulation_window', False)))
    if assessment.outcome in {'fail', 'conflicted'}:
        raise ExecutionFailure('calculation.semantic_mismatch', context={'reason': next(item.code for item in assessment.findings if item.outcome in {'fail', 'conflicted'})})
    if profile == 'scientific' and assessment.outcome not in {'pass', 'conditional'}:
        raise ExecutionFailure('calculation.applicability_unproven')
    return assessment


def _record_applicability(target, method, rows, datasets, settings):
    maximum = field_value(settings, 'max_applicability_assessments', 100000)
    if type(maximum) is not int or not 1 <= maximum <= 1000000 or len(target) >= maximum:
        raise ExecutionFailure('calculation.applicability_limit')
    target.append(_applicability(method, rows, datasets, settings))

def _derivation_row(row, operands, datasets):
    """Retain the exact source meanings before authoring the output meaning."""
    basis = []
    for operand, dataset in zip(operands, datasets):
        semantics = operand_semantics(operand, dataset.semantics)
        basis.append({'operand_identity': semantics.identity,
            'metric': semantics.metric, 'definition_identity': semantics.definition_identity,
            'methodology_identity': semantics.methodology_identity,
            'reference_identity': semantics.reference_identity})
    return {**row, 'derivation_basis': {'operands': tuple(basis)}}


def _qualified_derived(dataset, rows, qualifications, *, operation, sources=(), settings=None):
    """Retain diagnostic applicability separately from accepted qualification."""
    qualifications = tuple(qualifications)
    maximum = field_value(settings, 'max_applicability_assessments', 100000)
    if type(maximum) is not int or not 1 <= maximum <= 1000000 or len(qualifications) > maximum:
        raise ExecutionFailure('calculation.applicability_limit')
    outcomes = {value.outcome for value in qualifications}
    outcome = ('conflicted' if 'conflicted' in outcomes else 'fail' if 'fail' in outcomes
               else 'unknown' if 'unknown' in outcomes else 'conditional' if 'conditional' in outcomes
               else 'pass' if outcomes else 'unknown')
    assumptions = tuple(sorted({value for item in qualifications for value in item.assumptions}))
    rows = tuple(dict(row) for row in rows)
    settings_identity = fingerprint(settings)
    for row in rows:
        if 'measure_kind' in row or 'quantity_kind' in row:
            # The calculation authors its output measure. A copied secondary
            # alias must describe that result, including an explicit unknown.
            row['measure_kind'] = row['quantity_kind'] = row.get('measure_kind', row.get('quantity_kind'))
        operands = row['derivation_basis']['operands']
        row['derivation_basis'] = {'operation': operation, 'settings_identity': settings_identity,
            'operands': operands}
        for field, role in (('definition_identity', 'derived_definition'),
                            ('methodology_identity', 'derived_methodology')):
            meanings = tuple(dict.fromkeys(operand[field] for operand in operands))
            # Unknown source meaning stays unknown in a subsequent consumer.
            row[field] = (fingerprint((role, operation, settings_identity, meanings,
                row.get('metric'), row.get('measure_kind'), row.get('unit'), row.get('scale')))
                if meanings and None not in meanings else None)
    semantics = {**dataset.semantics, 'applicability': qualifications,
        'applicability_outcome': outcome, 'applicability_profile': field_value(settings, 'semantic_profile', 'unqualified'),
        'assumptions': assumptions, 'derivation_operation': operation,
        'derivation_settings_identity': settings_identity}
    source_kind = dataset.semantics.get('measure_kind', dataset.semantics.get('quantity_kind'))
    for name in ('measure_kind', 'quantity_kind', 'unit', 'scale', 'period_kind', 'period',
                 'period_start', 'period_end', 'basis', 'value_basis',
                 'definition_identity', 'methodology_identity'):
        fallback = source_kind if name in {'measure_kind', 'quantity_kind'} else dataset.semantics.get(name)
        facts = tuple(row.get(name, fallback) for row in rows)
        if facts and facts[0] is not None and all(value == facts[0] for value in facts[1:]):
            semantics[name] = facts[0]
        else:
            semantics.pop(name, None)
    result = _derived(dataset, rows, sources=sources, semantics=semantics)
    if outcome in {'unknown', 'conditional'}:
        from dataclasses import replace
        result = replace(result, assessment=replace(result.assessment, status=outcome))
    return result

def observations_compare(inputs, settings, parameters):
    before, after = inputs["before"], inputs["after"]
    grain = field_value(settings, "grain", ('period', *OBSERVATION_GRAIN))
    sides = []
    for dataset in (before, after):
        values = {}
        for row in _rows(dataset):
            key = _grain_key(row,grain)
            if key in values:
                raise ExecutionFailure("comparison.duplicate_grain")
            values[key] = row
        sides.append(values)
    left, right = sides
    changes, comparative_outcomes = [], []
    def semantic(row):
        return None if row is None else (row.get("value"), row.get("value_status"), row.get("raw_token"),
            _grain_key(row, (*OBSERVATION_GRAIN, 'definition_identity', 'methodology_identity', 'reference_identity')))

    for key in dict.fromkeys((*left, *right)):
        a, b = left.get(key), right.get(key)
        if semantic(a) == semantic(b): continue
        delta, comparability = None, None
        if a is not None and b is not None:
            comparability = assess_comparability((operand_semantics(a, before.semantics),
                operand_semantics(b, after.semantics)), same_period=True,
                numeric_only=field_value(settings, 'semantic_profile') == 'numeric_only',
                permitted_assumptions=tuple(field_value(settings, 'permitted_assumptions', ())))
            comparative_outcomes.append(comparability.outcome)
            if (comparability.outcome not in {'fail', 'conflicted'}
                    and a.get("value") is not None and b.get("value") is not None):
                delta = _number(b) - _number(a)
        changes.append({"key": key, "before": a, "after": b, "delta": delta,
                        "comparability": comparability,
                        "delta_qualification": 'unqualified' if comparability is None or comparability.outcome == 'unknown'
                            else 'comparable' if comparability.outcome == 'pass' else comparability.outcome,
                        "kind": "added" if a is None else "removed" if b is None else "changed"})
    assessment = _derivation_assessment(before, after)
    if set(comparative_outcomes) - {'pass'}:
        from dataclasses import replace
        status = ('conflicted' if 'conflicted' in comparative_outcomes else 'partial' if 'fail' in comparative_outcomes
                  else 'unknown' if 'unknown' in comparative_outcomes else 'conditional')
        assessment = replace(assessment, status=status)
    return {"changes": tuple(changes), "assessment": assessment}


def _number(row):
    value = row.get("value")
    if value is None or type(value) is bool or row.get("value_status") in {"missing", "dash", "suppressed", "withheld"}:
        raise ExecutionFailure("calculation.numeric_value_required")
    number = Decimal(value)
    if not number.is_finite():
        raise ExecutionFailure("calculation.nonfinite")
    return number


def _calendar_pairs(rows, lag):
    """Match by calendar distance even when the input contains several years."""
    def month(row):
        value = row['period']
        end = value[-1] if isinstance(value, tuple) else value
        try:
            day = date.fromisoformat(str(end))
        except ValueError:
            raise ExecutionFailure('calculation.change_selection_invalid') from None
        return day.year * 12 + day.month

    months = {month(row): row for row in rows}
    if type(lag) is not int or lag < 1 or len(months) != len(rows):
        raise ExecutionFailure('calculation.change_selection_invalid')
    first = min(months)
    for position, row in months.items():
        previous = position - lag
        if previous in months:
            yield months[previous], row
        elif previous >= first:
            raise ExecutionFailure('calculation.selected_period_missing')


def calculate_change(inputs, settings, parameters):
    dataset = inputs["observations"]
    required_kind = field_value(settings, "required_measure_kind")
    if required_kind and any(row.get("measure_kind") != required_kind for row in dataset.rows):
        raise ExecutionFailure("calculation.measure_kind_mismatch")
    grain = field_value(settings, "group_by", OBSERVATION_GRAIN)
    groups, result, applicability = defaultdict(list), [], []
    for row in _rows(dataset):
        groups[_grain_key(row,grain)].append(row)
    before, after, mode = parameter(parameters, settings, "before"), parameter(parameters, settings, "after"), field_value(settings, "mode", "absolute")
    if (before is None) != (after is None) or before is not None and str(before) >= str(after):
        raise ExecutionFailure("calculation.change_selection_invalid")
    for rows in groups.values():
        rows.sort(key=lambda row: str(row["period"]))
        periods = [row["period"] for row in rows]
        if len(periods) != len(set(periods)):
            raise ExecutionFailure("calculation.duplicate_period")
        lag = field_value(settings, 'calendar_lag_months')
        if before is not None:
            by_period = {row['period']: row for row in rows}
            if before not in by_period or after not in by_period:
                raise ExecutionFailure('calculation.selected_period_missing')
            pairs = [(by_period[before], by_period[after])]
            if lag and list(_calendar_pairs(pairs[0], lag)) != pairs:
                raise ExecutionFailure('calculation.selected_period_missing')
        elif lag:
            pairs = list(_calendar_pairs(rows, lag))
            if len(rows) >= 2 and not pairs:
                raise ExecutionFailure('calculation.accumulation_window_mismatch')
        else:
            pairs = list(zip(rows, rows[1:]))
        for first, last in pairs:
            if field_value(settings, "same_window", field_value(settings, "same_accumulation_window", False)):
                def window(row):
                    period = row["period"]
                    if isinstance(period, tuple): return tuple(str(part)[4:] for part in period)
                    return str(period)[4:]
                if window(first) != window(last):
                    raise ExecutionFailure("calculation.accumulation_window_mismatch")
            _record_applicability(applicability, 'change', (first, last), (dataset, dataset), settings)
            a, b = _number(first), _number(last)
            if mode not in {"absolute", "percent"}: raise ExecutionFailure("calculation.invalid_change_mode")
            status = "prior_zero" if a == 0 else "sign_change" if a < 0 < b or b < 0 < a else "comparable"
            value = b - a if mode == "absolute" else None if status != "comparable" else (b / a - 1) * 100
            row = {**dict(last), "value": value, "value_status": "derived" if value is not None else "undefined",
                           "comparison_period": first["period"], "calculation": mode, "comparison_status": status,
                           "baseline_evidence_ref": first.get("evidence_ref"), "baseline_value": first.get("value"),
                           "baseline_annotations": first.get("annotations", ()),
                           "metric": field_value(settings, "output_metric", str(last.get("metric")) + (".change" if mode == "absolute" else ".growth"))}
            if mode == "percent":
                row.update(measure_kind="rate", unit="percent", scale=1)
            elif last.get("measure_kind") == "stock":
                row.update(measure_kind="net_change", period_kind="interval", period=(first["period"], last["period"]),
                    period_start=first["period"], period_end=last["period"], source_measure_kind="stock")
            else:
                row["measure_kind"] = "difference"
            result.append(_derivation_row(row, (first, last), (dataset, dataset)))
    if not result: raise ExecutionFailure("calculation.no_comparable_pair")
    return {"dataset": _qualified_derived(dataset, result, applicability, operation='change', settings=settings)}


def calculate_index(inputs, settings, parameters):
    dataset, rows, applicability = inputs["observations"], [], []
    for row in _rows(dataset):
        if row.get("measure_kind") != "index":
            raise ExecutionFailure("calculation.index_required")
        _record_applicability(applicability, 'index', (row,), (dataset,), settings)
        rows.append(_derivation_row({**dict(row), "metric": field_value(settings, "output_metric", str(row.get("metric")) + ".growth"),
                     "value": _number(row) - Decimal(field_value(settings, "base", 100)), "value_status": "derived", "measure_kind": "rate"}, (row,), (dataset,)))
    return {"dataset": _qualified_derived(dataset, rows, applicability, operation='index_growth', settings=settings)}


def calculate_flow(inputs, settings, parameters):
    dataset = inputs["observations"]
    if any(row.get("measure_kind") != "flow" or row.get("basis", row.get("value_basis")) not in {"ytd", "cumulative"} for row in dataset.rows):
        raise ExecutionFailure("calculation.cumulative_flow_required")
    groups, result, applicability = defaultdict(list), [], []
    grain = field_value(settings, 'group_by', OBSERVATION_GRAIN)
    for row in dataset.rows:
        groups[_grain_key(row, grain)].append(row)
    def end(row):
        from stratbox.shared.data.observations import PeriodRef
        period = row.get("period_end", row["period"])
        if isinstance(period, PeriodRef):
            if period.kind != 'interval' or period.end is None:
                raise ExecutionFailure('calculation.explicit_flow_period_required')
            period = period.end
        period = period[-1] if isinstance(period, tuple) else period
        raw = str(period)
        if "Q" in raw:
            return int(raw[:4]), int(raw[-1]) * 3
        if len(raw) < 7: raise ExecutionFailure("calculation.explicit_flow_period_required")
        return int(raw[:4]), int(raw[5:7])
    for rows in groups.values():
        rows.sort(key=lambda row: str(row["period"]))
        previous = None
        for row in rows:
            year, month = end(row)
            frequency = row.get("frequency", field_value(settings, "frequency", "monthly"))
            step = 3 if frequency == "quarterly" else 1 if frequency == "monthly" else None
            if step is None: raise ExecutionFailure("calculation.flow_frequency_unsupported")
            if not 1 <= month <= 12 or month % step:
                raise ExecutionFailure('calculation.flow_period_invalid')
            first = month == step
            same_year = previous is not None and end(previous)[0] == year
            operands = (previous, row) if same_year else (row,)
            _record_applicability(applicability, 'flow', operands, (dataset,) * len(operands), settings)
            if previous is None or end(previous)[0] != year:
                if not first:
                    raise ExecutionFailure("calculation.preceding_ytd_required")
                actual_period = operand_semantics(row, dataset.semantics).period
                if actual_period is not None and (actual_period.kind != 'interval'
                        or actual_period.start != date(year, 1, 1)):
                    # A lifetime cumulative amount does not reset merely
                    # because its current measurement ends in January.
                    raise ExecutionFailure('calculation.preceding_ytd_required')
                value = _number(row)
            else:
                if end(previous)[1] + step != month:
                    raise ExecutionFailure("calculation.ytd_period_gap")
                value = _number(row) - _number(previous)
            import calendar
            end_day = date(year, month, calendar.monthrange(year, month)[1])
            start_day = date(year, month - step + 1, 1)
            result.append(_derivation_row({**dict(row), "value": value, "value_status": "derived", "basis": "period_flow",
                "value_basis": "period_flow", "period_kind": "interval", "period": (start_day.isoformat(), end_day.isoformat()),
                "period_start": start_day.isoformat(), "period_end": end_day.isoformat(),
                "cumulative_evidence_ref": row.get("evidence_ref"),
                "preceding_cumulative_evidence_ref": previous.get("evidence_ref") if previous is not None and end(previous)[0] == year else None},
                operands, (dataset,) * len(operands)))
            previous = row
    return {"dataset": _qualified_derived(dataset, result, applicability, operation='period_flow', settings=settings)}


def calculate_ratio(inputs, settings, parameters):
    """Use a declared numerical context for ratios requiring deterministic replay."""
    profile = field_value(settings, 'arithmetic_profile')
    if profile is None:
        return _ratio(inputs, settings)
    if profile != 'formula_decimal':
        raise ExecutionFailure('calculation.semantic_profile_invalid')
    spec = FORMULA_ARITHMETIC_PROFILE
    with localcontext(Context(prec=spec.precision, rounding=spec.rounding,
            Emin=spec.emin, Emax=spec.emax, capitals=1, clamp=spec.clamp, flags=[],
            traps=[InvalidOperation, DivisionByZero, Overflow])):
        return _ratio(inputs, settings)


def _ratio(inputs, settings):
    numerator, denominator = inputs["numerator"], inputs["denominator"]
    if field_value(settings, 'same_release', False):
        if (numerator.source_id != denominator.source_id or numerator.issue_id != denominator.issue_id
                or len({r.get('metric') for r in numerator.rows}) != 1
                or len({r.get('metric') for r in denominator.rows}) != 1):
            raise ExecutionFailure('ratio.incompatible_inputs')
        def materials(dataset):
            return {use.coordinate.material_identity for use in dataset.source_uses
                    if use.coordinate.material_identity is not None}
        if materials(numerator) != materials(denominator):
            raise ExecutionFailure('ratio.incompatible_inputs')
    relation = field_value(settings, 'relation_signature')
    if relation is not None and not isinstance(relation, RatioSignature):
        raise ExecutionFailure('calculation.semantic_profile_invalid')
    excluded = {'metric', 'unit', 'scale'} | ({'measure_kind'} if relation is not None else set())
    group = field_value(settings, "group_by", ('period', *(name for name in OBSERVATION_GRAIN
        if name not in excluded)))
    required_kind = field_value(settings, "required_measure_kind")
    if required_kind and any(row.get("measure_kind") != required_kind for item in (numerator, denominator) for row in item.rows):
        raise ExecutionFailure("ratio.measure_kind_mismatch")
    right = {}
    for row in _rows(denominator):
        key = _grain_key(row,group)
        if key in right:
            raise ExecutionFailure("ratio.ambiguous_denominator")
        right[key] = row
    if field_value(settings, 'require_matched_grain', False):
        left = tuple(_grain_key(row, group) for row in _rows(numerator))
        if not left or len(left) != len(set(left)) or set(left) != set(right):
            raise ExecutionFailure('ratio.incompatible_inputs')
    result, applicability = [], []
    for row in _rows(numerator):
        matching = right.get(_grain_key(row,group))
        if matching is None or relation is None and (row.get("unit") != matching.get("unit") or row.get("scale", 1) != matching.get("scale", 1)):
            raise ExecutionFailure("ratio.incompatible_inputs")
        if any(row.get(key) != matching.get(key) for key in OBSERVATION_GRAIN
               if key not in excluded):
            raise ExecutionFailure("ratio.semantic_mismatch")
        _record_applicability(applicability, 'ratio', (row, matching), (numerator, denominator), settings)
        den = _number(matching)
        multiplier = Decimal(field_value(settings, 'multiplier', relation.multiplier if relation is not None else 1))
        if relation is not None and multiplier != relation.multiplier:
            raise ExecutionFailure('ratio.incompatible_inputs')
        conversion = (relation.numerator.scale / relation.denominator.scale / relation.output_scale
            if relation is not None else Decimal(1))
        value = _number(row) / den * conversion * multiplier if den else None
        result.append(_derivation_row({**dict(row), "metric": field_value(settings, "output_metric", "ratio"),
            "unit": relation.output_unit if relation is not None else "ratio",
            "scale": relation.output_scale if relation is not None else 1,
            "value": value, "value_status": "derived" if value is not None else "undefined",
            "measure_kind": relation.output_quantity_kind if relation is not None else "ratio",
            "denominator_evidence_ref": matching.get("evidence_ref"), "denominator_metric": matching.get("metric"),
            "denominator_annotations": matching.get("annotations", ()), "denominator_value": matching.get("value")},
            (row, matching), (numerator, denominator)))
    from dataclasses import replace
    result = _qualified_derived(numerator,result,applicability,operation='ratio',sources=(denominator.identity,),settings=settings)
    assessment = _derivation_assessment(numerator, denominator)
    if result.assessment.status in {'unknown', 'conditional'}:
        assessment = replace(assessment, status=result.assessment.status)
    return {"dataset":replace(result, assessment=assessment,
        source_uses=tuple(dict.fromkeys((*numerator.source_uses,*denominator.source_uses))))}


def calculate_formula(inputs, settings, parameters, *, _profile=FORMULA_ARITHMETIC_PROFILE,
                      _semantic_grain=tuple(name for name in OBSERVATION_GRAIN
                                            if name not in {'metric', 'unit', 'scale'})):
    context = Context(prec=_profile.precision, rounding=_profile.rounding, Emin=_profile.emin,
        Emax=_profile.emax, capitals=1, clamp=_profile.clamp, flags=[],
        traps=[InvalidOperation, DivisionByZero, Overflow])
    with localcontext(context) as decimal_context:
        decimal_context.prec = _calculation_precision(inputs, decimal_context.prec)
        return _evaluate_formula(inputs['dataset'], settings, _semantic_grain)


def _evaluate_formula(dataset, settings, semantic_grain):
    operands, group = field_value(settings, "operands", {}), field_value(settings, "group_by", ("period", "subject", "perimeter"))
    # Formula mappings have canonical identities independent of insertion order.
    operand_items = tuple(sorted(operands.items()))
    operand_metrics = tuple(metric for _, metric in operand_items)
    expression = ast.parse(field_value(settings, "expression", ""), mode="eval")
    def evaluate(node, numbers):
        if isinstance(node, ast.Expression): return evaluate(node.body, numbers)
        if isinstance(node, ast.Name) and node.id in numbers: return numbers[node.id]
        if isinstance(node, ast.Constant) and type(node.value) in {int, float}: return Decimal(str(node.value)), {}
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            value, unit = evaluate(node.operand, numbers)
            return (-value if isinstance(node.op, ast.USub) else value), unit
        if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub, ast.Mult, ast.Div)):
            (a, au), (b, bu) = evaluate(node.left, numbers), evaluate(node.right, numbers)
            if isinstance(node.op, (ast.Add, ast.Sub)):
                if au != bu: raise ExecutionFailure("formula.dimension_mismatch")
                return (a + b if isinstance(node.op, ast.Add) else a - b), au
            unit = dict(au)
            sign = -1 if isinstance(node.op, ast.Div) else 1
            for key, exponent in bu.items(): unit[key] = unit.get(key, 0) + sign * exponent
            unit = {key: exponent for key, exponent in unit.items() if exponent}
            if isinstance(node.op, ast.Mult): return a * b, unit
            if b == 0: raise ExecutionFailure("formula.zero_denominator")
            return a / b, unit
        raise ExecutionFailure("formula.expression_not_admitted")
    groups, result, applicability = defaultdict(dict), [], []
    for row in _rows(dataset):
        names = [name for name, metric in operand_items if row.get("metric") == metric]
        for name in names:
            bucket = groups[_grain_key(row,group)]
            if name in bucket: raise ExecutionFailure("formula.duplicate_operand")
            bucket[name] = row
    for rows in groups.values():
        if set(rows) != set(operands): raise ExecutionFailure("formula.operand_missing")
        if len({_grain_key(row, semantic_grain) for row in rows.values()}) != 1:
            raise ExecutionFailure('formula.semantic_mismatch')
        units = {(row.get("unit"), row.get("scale", 1)) for row in rows.values()}
        if len(units) != 1 or next(iter(units))[0] != field_value(settings, "unit"):
            raise ExecutionFailure("formula.incompatible_unit")
        _record_applicability(applicability, 'formula', tuple(rows.values()), (dataset,) * len(rows), settings)
        value, dimensions = evaluate(expression, {name: (_number(row), {row["unit"]: 1}) for name, row in rows.items()})
        expected = {} if field_value(settings, "unit") in {"ratio", "percent", "1"} else {field_value(settings, "unit"): 1}
        if dimensions != expected: raise ExecutionFailure("formula.output_dimension_mismatch")
        result.append(_derivation_row({**dict(next(iter(rows.values()))), "metric": field_value(settings, "output_metric"),
                       "value": value, "value_status": "derived", "formula_inputs": operand_metrics},
            tuple(rows.values()), (dataset,) * len(rows)))
    if not result: raise ExecutionFailure("formula.no_eligible_group")
    return {"dataset": _qualified_derived(dataset, result, applicability, operation='formula', settings=settings)}


def _calculation_precision(inputs, minimum=80):
    numbers = (row['value'] for dataset in inputs.values() if isinstance(dataset, SourceDataset)
               for row in dataset.rows if row.get('value') is not None)
    precision = minimum
    for value in numbers:
        try:
            item = Decimal(value).as_tuple()
            precision = max(precision, 3 * (len(item.digits) + abs(item.exponent)) + 40)
        except (TypeError, ValueError):
            pass
    if precision > 100000:
        raise ExecutionFailure('calculation.precision_limit')
    return precision


def _exact_calculation(method):
    """Size precision from the observations and preserve the caller's policy."""
    from functools import wraps
    @wraps(method)
    def execute(inputs, settings, parameters):
        precision = _calculation_precision(inputs)
        with localcontext() as decimal_context:
            decimal_context.prec = precision
            return method(inputs, settings, parameters)
    return execute


calculate_change = _exact_calculation(calculate_change)
calculate_ratio = _exact_calculation(calculate_ratio)
calculate_flow = _exact_calculation(calculate_flow)
calculate_index = _exact_calculation(calculate_index)
observations_compare = _exact_calculation(observations_compare)
