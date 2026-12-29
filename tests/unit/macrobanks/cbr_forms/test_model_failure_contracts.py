"""Existing model refusals retain typed, bounded evidence at normalization."""
import pandas as pd
import pytest

from stratbox.core.observability.diagnostics import normalize_exception
from stratbox.domains.russia.cbr.errors.reporting_forms import DEFINITIONS
from stratbox.domains.russia.cbr.calculations.reporting_forms.model import MODEL_COLUMNS, validate_model
from stratbox.domains.russia.cbr.calculations.reporting_forms.formula import _terms
from stratbox.domains.russia.cbr.products.reporting_forms.output import build_form_sheets
from stratbox.domains.russia.cbr.products.reporting_forms.wide import build_wide_table
from stratbox.domains.russia.cbr.products.reporting_forms.excel_settings import (
    _hierarchy_levels, _matrix, build_hierarchical_data, build_hierarchical_statement_sheets,
)
from stratbox.shared.errors import StratboxError, standard_error_catalog


CATALOG = standard_error_catalog().with_definitions(DEFINITIONS)


def row(**changes):
    return dict(form='999', order='1', id='indicator', kind='formula', dataset='main',
        source_code='', parent_code='', measure='total', name='Indicator', expression='1+2',
        section='DERIVED', unit='thousand_rub', params='', **changes)


@pytest.mark.parametrize('changes,code,context', [
    ({'id': ''}, 'cbr.form_model_required_field_missing', {'field': 'id'}),
    ({'name': ''}, 'cbr.form_model_required_field_missing', {'field': 'name'}),
    ({'order': '1.5'}, 'cbr.form_model_order_invalid', {'form': '999'}),
    ({'kind': 'unreviewed'}, 'cbr.form_model_kind_unknown', {'unknown_count': 1}),
    ({'unit': 'unreviewed'}, 'cbr.form_model_unit_unknown', {'unknown_count': 1}),
    ({'kind': 'direct', 'source_code': '1'}, 'cbr.form_model_row_contract_invalid',
        {'kind': 'direct', 'field': 'expression', 'rule': 'must_be_empty'}),
    ({'kind': 'passthrough', 'source_code': '1', 'expression': ''},
        'cbr.form_model_row_contract_invalid', {'kind': 'passthrough', 'rule': 'wildcard_required'}),
    ({'parent_code': 'missing'}, 'cbr.form_model_parent_missing', {'parent_ref': 'missing'}),
])
def test_model_failure_retains_its_semantic_identity_and_admitted_context(changes, code, context):
    values = row()
    values.update(changes)
    with pytest.raises(StratboxError) as failure:
        validate_model(pd.DataFrame([values], columns=MODEL_COLUMNS), expected_form='999')
    occurrence = normalize_exception(failure.value, catalog=CATALOG)[-1]
    assert occurrence.code == code
    assert occurrence.omitted_context_fields == 0
    assert all(occurrence.context[key] == value for key, value in context.items())
    assert CATALOG[code].validate_context(failure.value.context) == occurrence.context


def test_malformed_expression_reports_a_reference_without_copying_secret_text():
    expression = 'https://private.invalid/?token=secret'
    with pytest.raises(StratboxError) as failure:
        _terms(expression, str)
    occurrence = normalize_exception(failure.value, catalog=CATALOG)[-1]
    assert occurrence.code == 'cbr.form_model_expression_invalid'
    assert occurrence.context['expression_ref'].startswith('sha256:')
    assert 'secret' not in str(occurrence.context)
    assert occurrence.omitted_context_fields == 0


def test_schema_failure_preserves_required_order_without_dumping_unknown_columns():
    with pytest.raises(StratboxError) as failure:
        validate_model(pd.DataFrame({'https://private.invalid/?token=secret': [1]}))
    occurrence = normalize_exception(failure.value, catalog=CATALOG)[-1]
    assert occurrence.code == 'cbr.form_model_schema_mismatch'
    assert occurrence.context == {'expected_columns': MODEL_COLUMNS, 'observed_count': 1}
    assert occurrence.omitted_context_fields == 0


@pytest.mark.parametrize('condition,code', (
    ('profile', 'cbr.form_product_profile_invalid'),
    ('empty', 'cbr.form_product_rows_empty'),
    ('columns', 'cbr.form_product_columns_missing'),
    ('duplicate', 'cbr.form_product_keys_duplicate'),
))
def test_form_product_refusals_preserve_code_without_disclosing_observations(condition, code):
    values = {'Дата': '01.06.2026', 'Банк': 'Private source entity',
              'IndicatorId': 'metric', 'Показатель': 'A source caption', 'Значение': 1}
    with pytest.raises(StratboxError) as failure:
        if condition == 'profile':
            build_form_sheets(profile='https://private.invalid/?token=secret',
                              df_long=None, df_banks=None, model_df=None, indicator_order=None)
        else:
            frame = (pd.DataFrame() if condition == 'empty' else
                     pd.DataFrame({'unrelated': [1]}) if condition == 'columns' else
                     pd.DataFrame([values, values]))
            build_wide_table(frame, pd.DataFrame())
    occurrence = normalize_exception(failure.value, catalog=CATALOG)[-1]
    assert occurrence.code == code
    assert occurrence.omitted_context_fields == 0
    assert 'Private source entity' not in str(occurrence.context)
    assert 'secret' not in str(occurrence.context)
    if condition == 'duplicate':
        assert occurrence.context == {'duplicate_count': 2}
    elif condition == 'columns':
        assert occurrence.context['missing_count'] == 5
        assert len(occurrence.context['missing_columns']) == 5


@pytest.mark.parametrize('condition,code,count_field,expected_count', (
    ('cycle', 'cbr.form_model_hierarchy_cycle', 'cycle_length', 2),
    ('duplicate', 'cbr.form_product_keys_duplicate', 'duplicate_count', 2),
    ('unknown', 'cbr.form_product_indicator_unknown', 'unknown_count', 1),
    ('columns', 'cbr.form_product_columns_missing', 'missing_count', 4),
))
def test_hierarchical_product_guards_retain_finite_evidence(condition, code, count_field, expected_count):
    model = pd.DataFrame([{'id': 'known', 'order': '1', 'dataset': 'main',
                           'source_code': 'A', 'parent_code': ''}])
    with pytest.raises(StratboxError) as failure:
        if condition == 'cycle':
            _hierarchy_levels(pd.DataFrame([
                {'dataset': 'main', 'source_code': 'A', 'parent_code': 'B'},
                {'dataset': 'main', 'source_code': 'B', 'parent_code': 'A'}]))
        elif condition == 'duplicate':
            entry = {'IndicatorId': 'known', 'Банк': 'Private source entity', 'Дата': '01.06.2026'}
            _matrix(pd.DataFrame([entry, entry]), indicator_ids=[], bank_names=[], date_cols=[], bank_first=False)
        elif condition == 'unknown':
            build_hierarchical_data(df_long=pd.DataFrame({'IndicatorId': ['https://private.invalid/?token=secret']}),
                                    df_banks=pd.DataFrame(), model_df=model)
        else:
            build_hierarchical_statement_sheets(df_long=pd.DataFrame({'unrelated': [1]}),
                                               df_banks=pd.DataFrame(), model_df=model)
    occurrence = normalize_exception(failure.value, catalog=CATALOG)[-1]
    assert occurrence.code == code
    assert occurrence.omitted_context_fields == 0
    assert occurrence.context[count_field] == expected_count
    assert 'Private source entity' not in str(occurrence.context)
    assert 'secret' not in str(occurrence.context)
