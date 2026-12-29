"""minfin / calculations / fund / liquid assets."""
from __future__ import annotations
from datetime import date
from decimal import Decimal
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.qualifications import QualificationAssessment, QualificationFinding, ScopeRef
from stratbox.shared.errors import StratboxValueError


def liquid_assets(inputs, settings, context):
    """Apply the authored same-date total-assets minus other-assets definition.

    The neutral formula engine owns arithmetic and reports its generic semantic
    uncertainty. This domain check establishes the narrower reviewed relation;
    canonical qualification still requires exact source-validation authority.
    """
    dataset = inputs['dataset']
    if not isinstance(dataset, SourceDataset) or dataset.source_id != 'minfin.nwf.flows':
        raise StratboxValueError('minfin.dataset.source_mismatch')
    if (getattr(settings, 'expression', None) != 'total - other'
            or dict(getattr(settings, 'operands', {})) != {'total': 'nwf.total', 'other': 'nwf.other_assets'}
            or getattr(settings, 'output_metric', None) != 'nwf.liquid'
            or getattr(settings, 'unit', None) != 'RUB'):
        raise StratboxValueError('minfin.calculation.liquid_contract_required')
    buckets = {}
    for row in dataset.rows:
        if row.get('metric') not in {'nwf.total', 'nwf.other_assets'}:
            continue
        context.checkpoint()
        if (row.get('measure_kind') != 'stock' or row.get('period_kind') != 'as_of'
                or row.get('value_basis') != 'stock'):
            raise StratboxValueError('minfin.dataset.period_basis_mismatch')
        try:
            date.fromisoformat(row.get('period'))
        except (TypeError, ValueError):
            raise StratboxValueError('minfin.dataset.period_basis_mismatch') from None
        if (row.get('unit') != 'RUB' or row.get('scale') != Decimal('1E+9')
                or row.get('subject') != 'RU' or row.get('subject_namespace') != 'geography'
                or row.get('perimeter') != 'russian_national_wealth_fund'
                or not row.get('evidence_ref')):
            raise StratboxValueError('minfin.dataset.reviewed_unit_mismatch')
        key = (row['period'], row['subject'], row['perimeter'])
        bucket = buckets.setdefault(key, {})
        if row['metric'] in bucket:
            raise StratboxValueError('minfin.dataset.duplicate_semantic_grain')
        bucket[row['metric']] = row
    if not buckets:
        raise StratboxValueError('minfin.dataset.fund_balance_invalid')
    for bucket in buckets.values():
        if set(bucket) != {'nwf.total', 'nwf.other_assets'}:
            raise StratboxValueError('minfin.dataset.fund_balance_invalid')
        total, other = (bucket[name].get('value') for name in ('nwf.total', 'nwf.other_assets'))
        if (any(type(value) not in {int, Decimal} or not Decimal(value).is_finite() for value in (total, other))
                or total < 0 or other < 0 or other > total):
            raise StratboxValueError('minfin.dataset.fund_balance_invalid')
    from stratbox.shared.data.datasets.calculations import calculate_formula
    result = calculate_formula(inputs, settings, context.parameters)
    qualify = getattr(context, 'qualify', None)
    accepted = getattr(context, 'accepted_input', None)
    if qualify is not None and accepted is not None and accepted('dataset') is not None:
        scientific_authority = getattr(context, 'scientific_inputs_qualified', None)
        qualified_input = scientific_authority is not None and scientific_authority()
        evaluation = QualificationAssessment(__name__ + ':liquid_assets',
            ScopeRef('source', 'minfin.nwf.liquid_assets'), (fingerprint(dataset),),
            'pass' if qualified_input else 'unknown',
            () if qualified_input else (QualificationFinding('scientific_operand_authority',
                'unknown', 'qualification.authority_required'),))
        qualify('dataset', evaluation, proof={
            'formula_identity': fingerprint(settings), 'source_scope': 'reviewed_rows',
            'matched_stock_coordinates': tuple(sorted(buckets)),
            'operand_metrics': ('nwf.total', 'nwf.other_assets'),
            'unit': 'RUB', 'scale': Decimal('1E+9'), 'perimeter': 'russian_national_wealth_fund',
        })
    return result
