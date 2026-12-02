"""Published industry components form explicit same-period LPK and APK formulas."""
from stratbox.shared.errors import StratboxValueError
from collections import defaultdict
from collections.abc import Mapping
from datetime import date, timedelta
import calendar
from stratbox.shared.data.codecs.identity import fingerprint
from decimal import Decimal, localcontext
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.datasets.models import DerivedDataset, SourceDataset

AGRICULTURE = "agriculture_hunting_services"
FORESTRY_AGRICULTURE = "agriculture_hunting_forestry"
FOOD = "manufacturing_food_beverages_tobacco"
MACHINERY = "manufacturing_machinery_agriculture_forestry"
WOOD = "manufacturing_wood_products"
REQUIRED = frozenset({AGRICULTURE, FORESTRY_AGRICULTURE, FOOD, MACHINERY, WOOD})


_NATIVE_SOURCES = {
    'industry_debt': ('cbr.corporate_lending.debt_0105a', 'cbr.corporate_lending.debt_apk', 'stock'),
    'industry_issuance': ('cbr.corporate_lending.issuance_0104a', 'cbr.corporate_lending.issuance_apk', 'flow'),
}
_FORMULAS = (
    ('lpk', ((WOOD, 1), (FORESTRY_AGRICULTURE, 1), (AGRICULTURE, -1))),
    ('apk', ((FOOD, 1), (MACHINERY, 1), (WOOD, 1), (FORESTRY_AGRICULTURE, 1))),
)


def _native_scope(dataset, settings, grouped):
    """Check the reviewed publisher-category formula without guessing science.

    Arithmetic can preserve explicitly limited caller data. A native scientific
    claim additionally requires the exact published source, geometry-derived
    category/measure/currency coordinates and matching measurement basis.
    """
    declared = _NATIVE_SOURCES.get(settings.kind)
    if declared is None or dataset.source_id != declared[0]:
        return ('source_contract',)
    _, _, quantity = declared
    problems = set()
    if dataset.semantics.get('source') != settings.kind:
        problems.add('source_interpretation')
    try:
        reporting_date = date.fromisoformat(dataset.issue_id)
    except (TypeError, ValueError):
        problems.add('reporting_date')
        reporting_date = None
    for operands in grouped.values():
        for row in operands.values():
            if row.get('unit') != 'RUB' or row.get('scale') != Decimal(1000000):
                problems.add('unit_and_scale')
            if row.get('perimeter') != 'CORPORATE_TOTAL' or row.get('measure_kind') != quantity:
                problems.add('quantity_and_perimeter')
            namespace = row.get('source_subject_namespace', row.get('subject_namespace'))
            if namespace != 'cbr.published_region' or not row.get('subject'):
                problems.add('published_geography')
            if row.get('source_subject_namespace') is not None and not row.get('subject_reference'):
                problems.add('mapped_geography_reference')
            try:
                dimensions = dict(row.get('dimensions', ()))
            except (TypeError, ValueError):
                dimensions = {}
            currencies = {'rubles', 'foreign_currency_and_precious_metals', 'total'}
            measures = {'debt', 'overdue_debt'} if quantity == 'stock' else {'new_loans'}
            if dimensions.get('currency_scope') not in currencies or dimensions.get('measure') not in measures:
                problems.add('published_measure_coordinates')
            if not row.get('evidence_ref') or row.get('reporting_date') != dataset.issue_id:
                problems.add('source_evidence')
            if row.get('value') is not None and row.get('value_status') != 'reported':
                problems.add('published_numeric_status')
            try:
                if quantity == 'stock':
                    if row.get('period_kind') != 'as_of' or date.fromisoformat(row.get('period')) != reporting_date:
                        problems.add('stock_date')
                else:
                    start, end = (date.fromisoformat(value) for value in row['period'])
                    if (row.get('period_kind') != 'interval' or start.day != 1
                            or (start.year, start.month) != (end.year, end.month)
                            or end.day != calendar.monthrange(end.year, end.month)[1]
                            or reporting_date != end + timedelta(days=1)):
                        problems.add('issuance_interval')
            except (TypeError, ValueError, KeyError):
                problems.add('measurement_period')
    return tuple(sorted(problems))


def calculate(inputs, settings, context):
    dataset = inputs["dataset"]
    if not isinstance(dataset, SourceDataset) or dataset.source_id != settings.series_id:
        raise StratboxValueError("cbr.apk_dataset_source_mismatch")
    grouped = defaultdict(dict)
    templates = {}
    for row in dataset.rows:
        context.checkpoint()
        metric = row.get("metric")
        if metric in {"apk", "lpk"}:
            raise StratboxValueError("cbr.apk_already_calculated")
        if metric not in REQUIRED:
            continue
        key = (row.get("subject_namespace"), row.get("subject"), str(row.get("period")),
            row.get("period_kind"), row.get("measure_kind"), row.get("frequency"), row.get("perimeter"),
            row.get("unit"), row.get("scale"), row.get("dimensions", ()))
        if metric in grouped[key]:
            raise StratboxValueError("cbr.apk_duplicate_operand")
        grouped[key][metric] = row
        templates[key] = row
    if not grouped:
        raise StratboxValueError("cbr.apk_required_industries_missing")
    output, findings = [], set()
    for key, operands in grouped.items():
        if set(operands) != REQUIRED:
            raise StratboxValueError("cbr.apk_required_industries_missing")
        complete = all(row.get("value") is not None for row in operands.values())
        numbers = {name: Decimal(str(row["value"])) for name, row in operands.items()} if complete else {}
        if complete:
            if not all(value.is_finite() for value in numbers.values()):
                raise StratboxValueError("cbr.apk_finite_operands_required")
            span = max(value.adjusted() for value in numbers.values()) - min(value.as_tuple().exponent for value in numbers.values()) + 4
            if span > 100000:
                raise StratboxValueError("cbr.apk_precision_limit")
            with localcontext() as arithmetic:
                arithmetic.prec = max(28, span)
                lpk = numbers[WOOD] + numbers[FORESTRY_AGRICULTURE] - numbers[AGRICULTURE]
                apk = numbers[AGRICULTURE] + numbers[FOOD] + numbers[MACHINERY] + lpk
        else:
            lpk = apk = None
        if not complete:
            findings.add("cbr.apk_missing_operand_values")
        evidence = tuple(str(operands[name]["evidence_ref"]) for name in sorted(operands))
        for metric, value in (("lpk", lpk), ("apk", apk)):
            row = dict(templates[key])
            row.update(metric=metric, value=value, value_status="derived" if value is not None else "missing",
                metric_label="АПК" if metric == "apk" else "ЛПК", metric_order=27 if metric == "apk" else 28,
                raw_token=None, evidence_ref="cbr.industry_formula:" + metric,
                operands=evidence)
            output.append(row)
    assessment = Assessment('partial' if findings or not dataset.assessment.complete else 'complete',
        tuple(dict.fromkeys((*dataset.assessment.findings, *sorted(findings)))),
        qualifications=dataset.assessment.qualifications | frozenset({'derived_coordinates'}))
    result = DerivedDataset(dataset.source_id, tuple(output), {"calculation": "industry_components"},
        dataset.issue_id, (*dataset.lineage, dataset.identity), assessment, source_uses=dataset.source_uses)
    qualify = getattr(context, 'qualify', None)
    accepted = getattr(context, 'accepted_input', None)
    if qualify is not None and accepted is not None and accepted('dataset') is not None:
        from stratbox.shared.data.qualifications import QualificationAssessment, QualificationFinding, ScopeRef
        declared = _NATIVE_SOURCES.get(settings.kind)
        problems = _native_scope(dataset, settings, grouped)
        if declared is not None:
            scientific_authority = getattr(context, 'scientific_inputs_qualified', None)
            if scientific_authority is None or not scientific_authority():
                problems = (*problems, 'input_scientific_authority')
            if findings:
                problems = (*problems, 'numeric_operand_values')
            if not dataset.assessment.complete:
                problems = (*problems, 'source_assessment')
            outcome = 'unknown' if problems else 'pass'
            evaluation = QualificationAssessment(__name__ + ':calculate',
                ScopeRef('source', declared[1]), (fingerprint(dataset),), outcome,
                tuple(QualificationFinding(problem, 'unknown', 'cbr.apk.' + problem)
                    for problem in dict.fromkeys(problems)))
            qualify('dataset', evaluation, proof={
                'formula_identity': fingerprint(_FORMULAS), 'formulas': _FORMULAS,
                'source_id': dataset.source_id, 'source_issue': dataset.issue_id,
                'required_publisher_categories': tuple(sorted(REQUIRED)),
                'matched_groups': len(grouped), 'source_operand_rows': sum(map(len, grouped.values())),
                'unit': 'RUB', 'scale': Decimal(1000000), 'perimeter': 'CORPORATE_TOTAL',
                'measure_kind': declared[2], 'scope_problems': tuple(dict.fromkeys(problems)),
            })
    return {"dataset": result}
