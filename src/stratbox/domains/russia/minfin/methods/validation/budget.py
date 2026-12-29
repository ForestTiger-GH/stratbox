"""minfin / methods / validation / budget."""
from stratbox.shared.errors import StratboxValueError
from dataclasses import replace
from decimal import Decimal
from functools import lru_cache
from stratbox.domains.russia.minfin.common.periods import normalize_period
from stratbox.domains.russia.minfin.methods.interpretation.budget import period_details
from stratbox.domains.russia.minfin.statistics.layouts import applicable, normalized
from stratbox.domains.russia.minfin.statistics.controls import checks


@lru_cache(maxsize=4096)
def _window(heading, frequency, basis):
    key = normalize_period(heading, frequency)
    return key, tuple(period_details(key, frequency, basis, heading).items())


def check_line(row, settings, rules):
    """Re-establish meaning from the series contract even on detached inputs."""
    rule = rules.get(row.get('source_code'))
    if (rule is None or rule.metric != row.get('metric') or rule.scale != row.get('scale')
            or rule.unit != row.get('unit') or normalized(row.get('source_label', '')) != normalized(rule.label)
            or settings.frequency != row.get('frequency') or settings.perimeter != row.get('perimeter')
            or row.get('subject') != 'RU' or row.get('subject_namespace') != 'geography'):
        raise StratboxValueError('minfin.dataset.reviewed_unit_mismatch')
    basis = settings.basis if rule.basis == 'source' else rule.basis
    heading = row.get('source_header')
    try:
        key, required = _window(heading, settings.frequency, basis)
    except (ValueError, TypeError):
        raise StratboxValueError('minfin.dataset.period_basis_mismatch') from None
    status, number = row.get('value_status'), row.get('value')
    if (basis != row.get('value_basis') or key != row.get('period_id')
            or any(row.get(name) != value for name, value in required)
            or (status == 'not_applicable') == applicable(rule, int(key[:4]))):
        raise StratboxValueError('minfin.dataset.period_basis_mismatch')
    if (status not in {'reported', 'not_applicable', 'dash', 'missing', 'blank', 'unparsed'}
            or (status == 'reported') != (number is not None)
            or number is not None and (not isinstance(number, Decimal) or not number.is_finite())):
        raise StratboxValueError('minfin.dataset.reviewed_unit_mismatch')


def validate(inputs, settings, context):
    dataset = inputs["dataset"]
    if dataset.source_id != settings.source_id:
        raise StratboxValueError("minfin.dataset.source_mismatch")
    seen, totals = set(), {}
    rules = {rule.code: rule for rule in context.parameters.get('row_rules', settings.rows)}
    for row in dataset.rows:
        check_line(row, settings, rules)
        key = (row["metric"], row["subject"], row["period"], row["perimeter"])
        if key in seen:
            raise StratboxValueError("minfin.dataset.duplicate_semantic_grain")
        seen.add(key)
        semantics = dataset.semantics.get("row_semantics", {}).get(row["metric"])
        if semantics is None or row["unit"] != semantics["unit"] or row["scale"] != semantics["scale"] or row["value_basis"] != semantics["basis"]:
            raise StratboxValueError("minfin.dataset.reviewed_unit_mismatch")
        if row["measure_kind"] == "stock" and row["period_kind"] != "as_of" or row["measure_kind"] == "flow" and row["period_kind"] != "interval":
            raise StratboxValueError("minfin.dataset.period_basis_mismatch")
        totals.setdefault(row["period"], {})[row["metric"]] = row
    for period, metrics in totals.items():
        if all(name in metrics and metrics[name]["value_status"] == "reported" for name in ("nwf.total", "nwf.other_assets")):
            total, other = (metrics[name]["value"] for name in ("nwf.total", "nwf.other_assets"))
            if total < 0 or other < 0 or other > total:
                raise StratboxValueError("minfin.dataset.fund_balance_invalid")
    violations = tuple((period, kind) for period, kind, status, _ in checks(dataset)
                       if status == "inconsistent")
    if violations:
        findings = (*dataset.assessment.findings,
                    *(f"minfin.control.{kind}:{period}" for period, kind in violations))
        dataset = replace(dataset, assessment=replace(dataset.assessment, status="partial",
                          findings=tuple(dict.fromkeys(findings))))
    from stratbox.domains.lifecycle import certify_observed_rows
    dataset = certify_observed_rows(dataset, settings, context, producer=__name__ + ':validate')
    return {"dataset": dataset, "assessment": dataset.assessment}
