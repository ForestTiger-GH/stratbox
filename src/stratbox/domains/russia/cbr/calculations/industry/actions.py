"""Published industry components form explicit same-period LPK and APK formulas."""
from stratbox.shared.errors import StratboxValueError
from collections import defaultdict
from datetime import date, timedelta
import calendar
from stratbox.shared.data.codecs.identity import fingerprint
from decimal import Decimal
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.datasets.models import DerivedDataset, SourceDataset

from stratbox.domains.russia.cbr.common.industry_formulas import (
    AGRICULTURE, FORESTRY_AGRICULTURE, FOOD, MACHINERY, WOOD, FORMULAS as _FORMULAS, amount, terms,
)


_NATIVE_SOURCES = {
    'industry_debt': ('cbr.corporate_lending.debt_0105a', 'cbr.corporate_lending.debt_apk', 'stock'),
    'industry_issuance': ('cbr.corporate_lending.issuance_0104a', 'cbr.corporate_lending.issuance_apk', 'flow'),
}
REQUIRED = frozenset(name for _, formula in _FORMULAS for name, _ in formula)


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


def _qualify(dataset, settings, context, formulas, identity, count, complete):
    accepted = getattr(context, 'accepted_input', None)
    if getattr(context, 'qualify', None) and accepted and accepted('dataset') is not None:
        from stratbox.shared.data.qualifications import QualificationAssessment, QualificationFinding, ScopeRef
        declared = _NATIVE_SOURCES[settings.kind]
        problems = []
        if not complete:
            problems.append('numeric_operand_values')
        if not getattr(context, 'scientific_inputs_qualified', lambda: False)():
            problems.append('input_scientific_authority')
        evaluation = QualificationAssessment(__name__ + ':calculate',
            ScopeRef('source', declared[1]), (fingerprint(dataset),), 'unknown' if problems else 'pass',
            tuple(QualificationFinding(item, 'unknown', 'cbr.apk.' + item) for item in problems))
        context.qualify('dataset', evaluation, proof={
            'formula_identity': identity, 'formulas': formulas,
            'source_id': dataset.source_id, 'source_issue': dataset.issue_id,
            'required_publisher_categories': tuple(sorted({key for _, roles in formulas for key, _ in roles})),
            'matched_groups': count, 'source_operand_rows': len(dataset.rows),
            'unit': 'RUB', 'scale': Decimal(1000000), 'perimeter': 'CORPORATE_TOTAL',
            'measure_kind': declared[2], 'scope_problems': tuple(problems),
        })


def _typed(dataset, settings, context, requested, use):
    from .records import derive
    if requested is not None and len(requested) != 1:
        raise StratboxValueError('cbr.apk_metric_selection_invalid')
    member = 'apk' if requested is None else next(iter(requested))
    terms(member, use)
    context.checkpoint()
    try:
        result = derive(dataset, member, use=use)
    except (ValueError, KeyError, TypeError) as error:
        raise StratboxValueError('cbr.apk_dataset_source_mismatch') from error
    _qualify(dataset, settings, context, ((member, result.semantics['terms']),),
             result.definition, len(result.rows), result.coverage.complete)
    return {'dataset': result}


def _publication(dataset, settings, context, formulas, use):
    """Project the same typed sheets into the existing accepted history carrier."""
    from stratbox.domains.russia.cbr.methods.records.workbooks import native_tables
    from .records import SHEETS, derive
    if isinstance(dataset, DerivedDataset):
        raise StratboxValueError('cbr.apk_already_calculated')
    try:
        native = native_tables(dataset)
        if {table.table for table in native} != set(SHEETS[dataset.source_id]):
            raise ValueError('incomplete_sheet_set')
        results = []
        for table in native:
            context.checkpoint()
            results.extend(derive(table, member, use=use) for member, _ in formulas)
    except (ValueError, KeyError, TypeError, IndexError) as error:
        raise StratboxValueError('cbr.apk_dataset_source_mismatch') from error
    rows, findings, sheets = [], set(), []
    for table in results:
        sheets.append((table.table, table.identity, table.parents[0], table.definition, table.method))
        for row in table.rows:
            if row['value'] is None:
                findings.add('cbr.apk_missing_operand_values')
            rows.append(dict(row, metric_label='АПК' if row['metric'] == 'apk' else 'ЛПК',
                             raw_token=None, operands=tuple(term[4] for term in row['operands'])))
    assessment = Assessment('partial' if findings or not dataset.assessment.complete else 'complete',
        tuple(dict.fromkeys((*dataset.assessment.findings, *sorted(findings)))),
        qualifications=dataset.assessment.qualifications | frozenset({'derived_coordinates'}))
    result = DerivedDataset(dataset.source_id, tuple(rows), {'calculation': 'industry_components',
        'release_schema': 'cbr.industry.calculated.v1', 'layout': tuple(sheets), 'use': use}, dataset.issue_id, (*dataset.lineage, dataset.identity),
        assessment, source_uses=dataset.source_uses)
    _qualify(dataset, settings, context, formulas, fingerprint((formulas, tuple(sheets))),
             len(rows) // len(formulas), result.assessment.complete)
    return {'dataset': result}


def calculate(inputs, settings, context):
    from stratbox.shared.data.datasets.statistical import StatisticalTable
    dataset = inputs["dataset"]
    if not isinstance(dataset, (SourceDataset, StatisticalTable)) or dataset.source_id != settings.series_id:
        raise StratboxValueError("cbr.apk_dataset_source_mismatch")
    options = getattr(context, 'parameters', {})
    requested, member = options.get('metrics'), options.get('member')
    if member is not None:
        if requested is not None and tuple(requested) != (member,):
            raise StratboxValueError('cbr.apk_metric_selection_invalid')
        requested = (member,)
    if isinstance(dataset, StatisticalTable):
        return _typed(dataset, settings, context, requested, options.get('use', 'regional'))
    formulas = tuple((name, terms(name, options.get('use', 'arithmetic'))) for name, _ in _FORMULAS
                     if requested is None or name in requested)
    if not formulas or requested is not None and len(formulas) != len(requested):
        raise StratboxValueError('cbr.apk_metric_selection_invalid')
    if dataset.semantics.get('source_validation_scope') == 'full' and dataset.lineage:
        use = options.get('use', 'regional' if requested is None or member is not None else 'arithmetic')
        return _publication(dataset, settings, context, tuple((name, terms(name, use))
                                                             for name, _ in formulas), use)
    required = frozenset(name for _, formula in formulas for name, _ in formula)
    grouped = defaultdict(dict)
    for row in dataset.rows:
        context.checkpoint()
        metric = row.get("metric")
        if metric in {"apk", "lpk"}:
            raise StratboxValueError("cbr.apk_already_calculated")
        if metric not in required:
            continue
        key = (row.get("subject_namespace"), row.get("subject"), str(row.get("period")),
            row.get("period_kind"), row.get("measure_kind"), row.get("frequency"), row.get("perimeter"),
            row.get("unit"), row.get("scale"), row.get("dimensions", ()), row.get('reporting_date'),
            row.get('reference_period'))
        if metric in grouped[key]:
            raise StratboxValueError("cbr.apk_duplicate_operand")
        grouped[key][metric] = row
    if not grouped:
        raise StratboxValueError("cbr.apk_required_industries_missing")
    output, findings = [], set()
    for operands in grouped.values():
        if set(operands) != required:
            raise StratboxValueError("cbr.apk_required_industries_missing")
        for metric, formula in formulas:
            source_rows = tuple(operands[name] for name, _ in formula)
            quantities = {role: operands[role].get('value') for role, _ in formula}
            if None in quantities.values():
                value = None
                findings.add("cbr.apk_missing_operand_values")
            else:
                value = amount(formula, quantities)
                if (AGRICULTURE in quantities and
                        Decimal(str(quantities[AGRICULTURE])) > Decimal(str(quantities[FORESTRY_AGRICULTURE]))):
                    value = None
                    findings.add("industry_subcomponent_exceeds_parent")
            evidence = tuple(str(row['evidence_ref']) for row in source_rows)
            row = dict(source_rows[0])
            row.update(metric=metric, value=value, value_status="derived" if value is not None else "missing",
                metric_label="АПК" if metric == "apk" else "ЛПК", metric_order=27 if metric == "apk" else 28,
                raw_token=None, evidence_ref=fingerprint((metric, formula, evidence, value,
                    tuple(source['value'] for source in source_rows))),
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
                'formula_identity': fingerprint(formulas), 'formulas': formulas,
                'source_id': dataset.source_id, 'source_issue': dataset.issue_id,
                'required_publisher_categories': tuple(sorted(required)),
                'matched_groups': len(grouped), 'source_operand_rows': sum(map(len, grouped.values())),
                'unit': 'RUB', 'scale': Decimal(1000000), 'perimeter': 'CORPORATE_TOTAL',
                'measure_kind': declared[2], 'scope_problems': tuple(dict.fromkeys(problems)),
            })
    return {"dataset": result}
