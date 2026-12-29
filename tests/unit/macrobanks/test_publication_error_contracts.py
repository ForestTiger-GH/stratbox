"""Publication rejection conditions keep typed meaning and exact source coordinates."""
from dataclasses import replace
from datetime import date
from decimal import Decimal
from io import BytesIO
from types import SimpleNamespace
import json

import pandas as pd
import pytest
from openpyxl import Workbook

from stratbox.actions.model.targets import SeriesTarget
from stratbox.actions.catalog import catalog_snapshot
from stratbox.core.observability.diagnostics import normalize_exception
from stratbox.core.formats.spreadsheets.cells import read_workbook_cells
from stratbox.domains.russia.cbr.domain import DOMAIN
from stratbox.domains.russia.cbr.common.escrow import required_indicators
from stratbox.domains.russia.cbr.methods.tables.project_finance.extraction import extract as escrow_extract
from stratbox.domains.russia.cbr.methods.tables.corporate_lending.extraction import extract as industries_extract
from stratbox.domains.russia.cbr.methods.tables.project_finance import columns as ec, rows as er, parser as ep
from stratbox.domains.russia.cbr.methods.tables.corporate_lending.industry import parsing as ip, schema as isc, geography as ig
from stratbox.domains.russia.cbr.methods.tables.corporate_lending.industry.selection import resolve_industry_codes
from stratbox.domains.russia.cbr.methods.tables.corporate_lending.industry.contracts import IndustrySelection
from stratbox.domains.russia.cbr.methods.tables.corporate_lending.debt import parser as dp, schema as ds
from stratbox.domains.russia.cbr.methods.tables.corporate_lending.issuance import parser as np
from stratbox.domains.russia.cbr.methods.publications.corporate_lending import debt as pub, debt_rules as dr, issuance as ni, issuance_rules as nr
from stratbox.domains.russia.cbr.methods.alignment.corporate_lending.industry.geography import _validate_layout_compatible
from stratbox.domains.russia.cbr.products.corporate_lending.industry import rendering as ir
from stratbox.domains.russia.cbr.products.corporate_lending.debt import rendering as dw
from stratbox.domains.russia.cbr.products.corporate_lending.sors.contracts import SorsPivotRequest, SorsWorkbookRequest
from stratbox.domains.russia.cbr.products.corporate_lending.sors.views import _resolve_region
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.physical import WorkbookEvidence
from stratbox.shared.errors import StratboxValueError, diagnostic_view
from stratbox.sdk import StrategyBox


def check(call, code, condition, **expected):
    with pytest.raises(StratboxValueError) as failure:
        call()
    error = failure.value
    assert error.code == code and error.context['condition'] == condition
    catalog = catalog_snapshot().errors
    admitted = catalog.get(code).validate_context(error.context)
    primary = normalize_exception(error, catalog=catalog)[-1]
    assert primary.code == code and dict(primary.context) == dict(admitted)
    assert primary.omitted_context_fields == 0
    for key, value in expected.items():
        assert admitted[key] == value
    return error


@pytest.mark.parametrize('call,condition,expected', (
    (lambda: ec.resolve_indicator_spec_by_header('unreviewed column'), 'indicator_unknown', {}),
    (lambda: ec.probe_indicator_columns(['x']), 'columns_short', {'actual_count': 1, 'minimum_count': 3}),
    (lambda: ec.probe_indicator_columns(['a','b','unknown'], allow_unknown=False), 'headers_unknown', {'column':3, 'unknown_count':1}),
    (lambda: ec.resolve_indicator_columns(['a','b',None]), 'indicators_insufficient', {'actual_count':0, 'minimum_count':5}),
    (lambda: er.parse_escrow_rows(pd.DataFrame([[1,'Region']])), 'region_before_district', {'row':1}),
    (lambda: er.parse_escrow_rows(pd.DataFrame([['Central ФО',None],['unexpected','row']])), 'unexpected_row', {'row':2}),
    (lambda: er.parse_escrow_rows(pd.DataFrame([[None,None]])), 'rows_missing', {'actual_count':1}),
    (lambda: er.parse_escrow_rows(pd.DataFrame([['Central ФО',None]])), 'total_missing', {'actual_count':1}),
    (lambda: ep.parse_escrow_excel_bytes(b'',source_name='unknown'), 'date_required', {}),
    (lambda: ep.parse_escrow_excel_bytes(b'',source_name='31022026.xlsx'), 'date_invalid', {}),
))
def test_escrow_source_conditions(call, condition, expected):
    check(call,'cbr.escrow_source_invalid',condition,**expected)


@pytest.mark.parametrize('value,condition', ((True,'boolean'),(float('inf'),'non_finite'),
    (Decimal('NaN'),'non_finite'),('unparsed token','non_numeric')))
def test_industry_numeric_conditions_preserve_exact_physical_coordinate(value, condition):
    error = check(lambda: ip._coerce_numeric_value(value,coordinate='AA99',sheet_name='source'),
        'cbr.industry_cell_invalid',condition,cell='AA99',sheet_ref='source')
    assert error.context['cell'] == 'AA99'


@pytest.mark.parametrize('call,condition,expected', (
    (lambda: ip._non_empty_industry_headers([],sheet_name='source'), 'sheet_short', {'actual_count':0,'expected_count':3}),
    (lambda: ip._region_names([(),(),()],sheet_name='source'), 'regions_missing', {'actual_count':0}),
    (lambda: ip._match_sheet_regions(ig.CBR_0105A_DEBT_CORP_REGION_LAYOUT[:1],[]), 'regions_mismatch', {'expected_count':1,'actual_count':0}),
    (lambda: ip._check_published_unit('тыс руб.'), 'unit_conflict', {}),
    (lambda: isc.resolve_cbr_0105a_debt_corp_industries(['unknown']), 'headers_incomplete_or_ambiguous', {'expected_count':26,'actual_count':1,'unknown_count':1}),
))
def test_complete_industry_layout_rejections(call,condition,expected):
    check(call,'cbr.industry_layout_invalid',condition,**expected)


def test_geography_count_label_and_cross_release_identity_are_distinct_conditions():
    check(lambda: ig.build_cbr_0105a_debt_corp_region_specs([]),'cbr.industry_geography_invalid','row_count',expected_count=96,actual_count=0)
    names=[row.canonical_name for row in ig.CBR_0105A_DEBT_CORP_REGION_LAYOUT]
    names[3]='unreviewed territory'
    check(lambda: ig.build_cbr_0105a_debt_corp_region_specs(names),'cbr.industry_geography_invalid','label_unreviewed',row=4)
    check(lambda: _validate_layout_compatible((),current_date='2026-06-01'),'cbr.industry_geography_invalid','alignment_count',actual_count=0)
    changed=(replace(ig.CBR_0105A_DEBT_CORP_REGION_LAYOUT[0],code='different'),*ig.CBR_0105A_DEBT_CORP_REGION_LAYOUT[1:])
    check(lambda: _validate_layout_compatible(changed,current_date='2026-06-01'),'cbr.industry_geography_invalid','alignment_structure',row=1,actual_ref='different')


@pytest.mark.parametrize('selection,condition', ((None,'typed_selection_required'),
    (IndustrySelection([]),'codes_tuple'),(IndustrySelection(()),'codes_empty'),
    (IndustrySelection((1,)),'code_type'),(IndustrySelection(('total','total')),'code_duplicate'),
    (IndustrySelection(('unknown',)),'code_unknown')))
def test_selection_conditions_match_the_rejected_operator_requirement(selection,condition):
    check(lambda: resolve_industry_codes(selection,published_codes=('total',),apk_ingredients=()),
        'cbr.industry_selection_invalid',condition)


@pytest.mark.parametrize('call,condition,expected', (
    (lambda: dp._report_date_from_cell('missing'), 'report_date_missing', {'cell':'A2'}),
    (lambda: dp._report_date_from_cell('31.02.2026'), 'report_date_invalid', {'cell':'A2'}),
    (lambda: ds.resolve_cbr_0105a_debt_corp_sheet_spec('unreviewed'), 'title_unknown', {'series':'debt'}),
    (lambda: np._verify_reference_month('unknown','2026-02-01'), 'month_ambiguous', {'cell':'A2','month_count':0,'year_count':0}),
    (lambda: np._verify_reference_month('Февраль 2026','2026-02-01'), 'reference_period_mismatch', {'expected_period':'2026-01','actual_period':'2026-02'}),
    (lambda: dp.parse_cbr_0105a_debt_corp_excel_bytes(b'input',source_name='01_05_A_Debt_corp_20260601.xlsx',source_sha256='0'*64), 'digest_mismatch', {'expected_sha256':'0'*64}),
))
def test_corporate_table_dates_and_byte_identity_are_typed(call,condition,expected):
    check(call,'cbr.corporate_table_invalid',condition,**expected)


@pytest.mark.parametrize('call,condition', (
    (lambda: pub._parse_iso_date('bad',field_name='date_from'),'date_invalid'),
    (lambda: pub.discover_cbr_0105a_debt_corp_links_from_html('',date_from='2026-02-01',date_to='2026-01-01'),'date_range'),
    (lambda: dr.report_date_from_cbr_0105a_filename('unknown'),'filename'),
    (lambda: dr.report_date_from_cbr_0105a_filename('01_05_A_Debt_corp_20260231.xlsx'),'date_invalid'),
    (lambda: nr.report_date_from_filename('01_04_A_New_loans_corp_20260231.xlsx'),'date_invalid'),
    (lambda: nr.report_date_from_filename('01_04_A_New_loans_corp_20260202.xlsx'),'month_start_required'),
    (lambda: nr.reference_period('bad'),'date_invalid'),
    (lambda: ni.discover_links('',date_from='bad'),'date_invalid'),
))
def test_publication_date_boundaries(call,condition):
    check(call,'cbr.corporate_publication_invalid',condition)


def test_competing_source_urls_keep_distinct_safe_references():
    html='<a href="https://one.example/01_05_A_Debt_corp_20260601.xlsx?token=private">one</a><a href="https://two.example/01_05_A_Debt_corp_20260601.xlsx?token=private">two</a>'
    error=check(lambda: pub.discover_cbr_0105a_debt_corp_links_from_html(html),'cbr.corporate_publication_invalid','source_conflict',report_date='2026-06-01')
    assert error.context['first_source'] != error.context['second_source']
    assert 'private' not in json.dumps(diagnostic_view(normalize_exception(error,catalog=catalog_snapshot().errors)[-1]))


@pytest.mark.parametrize('call,condition', (
    (lambda: dw._industry_period_subtitle(()),'dates_empty'),
    (lambda: dw._table_key(SimpleNamespace(sheet_key=())),'sheet_key_fields'),
    (lambda: ir._industry_table_dates(SimpleNamespace(data_columns=0)),'dates_empty'),
    (lambda: ir._industry_table_dates(SimpleNamespace(data_columns=1,df_table=pd.DataFrame(columns=[('value','2026-01-01')]))),'value_columns'),
    (lambda: ir._format_report_date('not-a-date'),'date_invalid'),
))
def test_workbook_presentation_conditions(call,condition):
    check(call,'cbr.corporate_workbook_invalid',condition)


@pytest.mark.parametrize('call,condition', (
    (lambda: SorsPivotRequest(),'selector_cardinality'),
    (lambda: SorsPivotRequest(class_code='A',metrics=('unknown',)),'metrics_unknown'),
    (lambda: SorsWorkbookRequest(primary_grid_rows_per_sheet=-1),'sheet_row_limit'),
    (lambda: _resolve_region(pd.DataFrame({'region_code':['1'],'region_name':['one']}),SorsPivotRequest(region_code='2')),'region_unknown'),
    (lambda: _resolve_region(pd.DataFrame({'region_code':['1','2'],'region_name':['same','same']}),SorsPivotRequest(region_name='same')),'region_ambiguous'),
))
def test_sors_product_conditions(call,condition):
    check(call,'cbr.sors_product_invalid',condition)


@pytest.mark.parametrize('bad_date', (False,True))
def test_actual_escrow_sdk_interpretation_preserves_exact_failure_and_no_output(bad_date):
    series='cbr.project_finance.escrow'
    workbook=Workbook(); sheet=workbook.active
    headers=[item.canonical_name for item in required_indicators()]
    sheet.append(['No','Субъект Российской Федерации (федеральный округ)',*headers])
    sheet.append([1,'Region',*[1]*len(headers)])
    sheet.append(['Итого',None,*[1]*len(headers)])
    buffer=BytesIO(); workbook.save(buffer); workbook.close()
    material=Material(buffer.getvalue(),source_id=series)
    context=SimpleNamespace(parameters={'issue_id':'2026-06-01'},checkpoint=lambda:None)
    specification=DOMAIN.series[series].commands['command.table.extract']
    tables=escrow_extract({'physical':WorkbookEvidence(material,read_workbook_cells(material.data))},specification.settings,context)['tables']
    with StrategyBox() as box:
        issue={'issue_id':'2026-06-01','as_of':'bad-date'} if bad_date else '2026-06-01'
        with box.invoke('command.table.interpret',inputs={'tables':tables,'issue':issue},target=SeriesTarget(series)) as result:
            assert result.outcome == 'failed' and not result.outputs
            errors=[item for item in result.diagnostics if item.code=='cbr.escrow_source_invalid']
            assert len(errors)==1
            assert errors[0].context['condition']==('date_invalid' if bad_date else 'region_before_district')
            assert errors[0].omitted_context_fields==0
            assert 'diagnostic.contract_violation' not in result.diagnostic_codes


@pytest.mark.parametrize('defect,code,condition', (
    ('cell','cbr.industry_cell_invalid','non_numeric'),
    ('date','cbr.corporate_table_invalid','report_date_invalid'),
    ('header','cbr.industry_layout_invalid','headers_incomplete_or_ambiguous'),
))
def test_actual_industry_sdk_interpretation_preserves_source_failure(defect,code,condition):
    series='cbr.corporate_lending.debt_0105a'
    workbook=Workbook(); sheet=workbook.active; sheet.title='Debt'
    sheet.append(['Задолженность по кредитам юридическим лицам и индивидуальным предпринимателям в рублях, млн руб.'])
    sheet.append(['31.02.2026' if defect=='date' else '01.06.2026'])
    headers=[item.canonical_name_ru for item in isc.CBR_0105A_DEBT_CORP_INDUSTRY_SPECS]
    if defect=='header': headers[-1]='unreviewed header'
    sheet.append(['Region',*headers])
    for region in ig.CBR_0105A_DEBT_CORP_REGION_LAYOUT:
        sheet.append([region.canonical_name,*[1]*len(headers)])
    if defect=='cell': sheet['B4']='unparsed value'
    buffer=BytesIO(); workbook.save(buffer); workbook.close()
    material=Material(buffer.getvalue(),source_id=series,metadata={'filename':'01_05_A_Debt_corp_20260601.xlsx'})
    context=SimpleNamespace(parameters={'issue_id':'2026-06-01'},checkpoint=lambda:None)
    specification=DOMAIN.series[series].commands['command.table.extract']
    tables=industries_extract({'physical':WorkbookEvidence(material,read_workbook_cells(material.data))},specification.settings,context)['tables']
    with StrategyBox() as box:
        with box.invoke('command.table.interpret',inputs={'tables':tables,'issue':'2026-06-01'},target=SeriesTarget(series)) as result:
            assert result.outcome=='failed' and not result.outputs
            errors=[item for item in result.diagnostics if item.code==code]
            assert len(errors)==1
            assert errors[0].context['condition']==condition
            assert errors[0].omitted_context_fields==0
            assert 'diagnostic.contract_violation' not in result.diagnostic_codes
            if defect=='cell':
                assert errors[0].context['cell']=='B4'
                assert errors[0].context['sheet_ref']=='Debt'
