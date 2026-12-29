"""The real CBR extension registry admits and replays its complete vocabulary.

Authored workbook rows, source receipts and sealed long tables provide concrete
values. Registry membership drives coverage checks, never fixture construction.
"""
from datetime import date
from decimal import Decimal
from io import BytesIO
import json

import pandas as pd
import pytest
from openpyxl import Workbook

from stratbox.core.formats.spreadsheets.cells import read_workbook_cells
from stratbox.domains.russia.cbr.common.contracts import CorporateMeaning, SourceContentEvidence
from stratbox.domains.russia.cbr.methods.tables.project_finance.evidence import EscrowTable
from stratbox.domains.russia.cbr.codecs import ADMITTED_TYPES, _validate
from stratbox.domains.russia.cbr.methods.tables.statistics.extraction import SourceWorkbook
from stratbox.domains.russia.cbr.methods.comparison.workbooks import compare_workbooks
from stratbox.domains.russia.cbr.methods.alignment.corporate_lending.debt.contracts import Cbr0105ADebtCorpStreamResult
from stratbox.domains.russia.cbr.methods.alignment.corporate_lending.issuance.contracts import IssuanceStreamResult
from stratbox.domains.russia.cbr.methods.publications.corporate_lending.contracts import (
    Cbr0105ADebtCorpSourceLink, IssuanceSourceLink,
)
from stratbox.domains.russia.cbr.methods.tables.corporate_lending.debt.contracts import (
    Cbr0105ADebtCorpSheetSpec, Cbr0105ADebtCorpSourceFailure, ParsedCbr0105ADebtCorpFile,
)
from stratbox.domains.russia.cbr.methods.tables.corporate_lending.industry.contracts import (
    IndustryRegionSpec, IndustrySelection, IndustrySpec, IndustryValidationIssue,
)
from stratbox.domains.russia.cbr.methods.tables.corporate_lending.industry.streams import (
    STREAM_COLUMNS, optimize_industry_stream_dtypes,
)
from stratbox.domains.russia.cbr.methods.tables.corporate_lending.issuance.contracts import (
    IssuanceSheetSpec, IssuanceSourceFailure, ParsedIssuanceFile,
)
from stratbox.domains.russia.cbr.methods.tables.corporate_lending.observations import extract_observations
from stratbox.domains.russia.cbr.methods.tables.service_network.bank_offices.parser import (
    ScannedCell, ScannedSource, ScannedTable,
)
from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.identity import exact_fingerprint
from stratbox.shared.data.codecs.portable import restore_tree, validate_portable_tree
from stratbox.shared.data.codecs.registry import standard_type_registry
from stratbox.shared.data.codecs.schema import CodecError
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.physical import WorkbookEvidence
from stratbox.shared.data.tables import table_identity
from stratbox.shared.evidence import UsedInputReceipt


SERIES = 'cbr.corporate_lending.corp_debt_c'
ISSUE = 'capture.2026-11-29'
REPORT_DATE = '2026-11-01'
MEDIA_TYPE = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'


def workbook_evidence(*, revised=False):
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = 'Debt'
    sheet.append(['Corporate debt, million rubles'])
    sheet.append(['Industry', REPORT_DATE])
    sheet.append(['Total', 13.75 if revised else 12.5])
    if revised:
        sheet.append(['Manufacturing', 3.25])
    sink = BytesIO()
    workbook.save(sink)
    workbook.close()
    material = Material(sink.getvalue(), MEDIA_TYPE, SERIES, metadata={'issue_id': ISSUE})
    return WorkbookEvidence(material, read_workbook_cells(material.data))


def domain_fixtures():
    before, after = workbook_evidence(), workbook_evidence(revised=True)
    identity = before.material.identity
    receipt = UsedInputReceipt('original', identity, MEDIA_TYPE, 'inline', SERIES)
    workbook = SourceWorkbook(SERIES, ISSUE, identity, before.workbook.sheets, lineage=(receipt,))
    corporate = extract_observations(workbook,
        CorporateMeaning('fixture', 'history', 'activity', 'stock', 'CORP'))
    comparison = compare_workbooks(before, after)
    selection = IndustrySelection(('total',))
    industry = IndustrySpec('total', 'Total', None, 0, 0)
    region = IndustryRegionSpec('RU', 'Russian Federation', 'Russian Federation', 'country', None, 0)
    finding = IndustryValidationIssue('fixture.selected_region', 'warning',
        'This authored publication contains one selected region.', details={'selected_regions': 1})
    debt_sheet = Cbr0105ADebtCorpSheetSpec('debt_total', 'debt', 'Debt', 'total',
        'All currencies', 'Debt', 0)
    issuance_sheet = IssuanceSheetSpec('issuance_total', 'total', 'All currencies', 'Issuance', 0,
        measure_name_ru='New loans')
    debt_source = 'cbr.corporate_lending.debt_0105a'
    issuance_source = 'cbr.corporate_lending.issuance_0104a'
    debt_url = 'https://example.invalid/01_05_A_Debt_corp_20261101.xlsx'
    issuance_url = 'https://example.invalid/01_04_A_New_loans_corp_20261101.xlsx'
    debt_row = {
        'series_code': '01_05_A_Debt_corp', 'report_date': REPORT_DATE,
        'sheet_code': debt_sheet.code, 'sheet_order': 0, 'measure': 'debt',
        'measure_name_ru': 'Debt', 'currency_scope': 'total', 'currency_scope_name_ru': 'All currencies',
        'unit': 'million_rubles', 'unit_name_ru': 'Million rubles',
        'region_code': 'RU', 'region_name': region.canonical_name,
        'region_source_name': region.source_name, 'region_kind': 'country',
        'federal_district_name': None, 'region_order': 0, 'industry_code': 'total',
        'industry_name_ru': 'Total', 'industry_source_name': 'Total', 'industry_parent_code': None,
        'industry_hierarchy_level': 0, 'industry_order': 0, 'value': Decimal('12.50'),
        'source_id': debt_source, 'source_url': debt_url, 'source_name': '01_05_A_Debt_corp_20261101.xlsx',
        'source_sha256': identity.sha256, 'source_sheet_name': 'Debt',
        'source_sheet_title': 'Corporate debt, million rubles', 'source_row': 3, 'source_column': 'B',
    }
    debt_stream = optimize_industry_stream_dtypes(pd.DataFrame([debt_row], columns=STREAM_COLUMNS))
    debt_receipt = UsedInputReceipt('original', identity, MEDIA_TYPE, 'inline', debt_source)
    debt = ParsedCbr0105ADebtCorpFile(debt_source, debt_row['source_name'], debt_url, identity.sha256,
        REPORT_DATE, (debt_sheet,), (industry,), (region,), (finding,), debt_stream, 1,
        SourceContentEvidence(table_identity((('stream', debt_stream),)), (debt_receipt,)),
        selection=selection, source_validation_scope='selected')
    issuance_row = {**debt_row, 'series_code': '01_04_A_New_loans_corp',
        'sheet_code': issuance_sheet.code, 'measure': 'new_loans', 'measure_name_ru': 'New loans',
        'value': Decimal('3.25'), 'source_id': issuance_source, 'source_url': issuance_url,
        'source_name': '01_04_A_New_loans_corp_20261101.xlsx', 'source_sheet_name': 'Issuance',
        'source_sheet_title': 'New corporate loans, million rubles', 'reference_period': '2026-10'}
    issuance_stream = optimize_industry_stream_dtypes(
        pd.DataFrame([issuance_row], columns=(*STREAM_COLUMNS, 'reference_period')))
    issuance_receipt = UsedInputReceipt('original', identity, MEDIA_TYPE, 'inline', issuance_source)
    issuance = ParsedIssuanceFile(issuance_source, issuance_row['source_name'], issuance_url,
        identity.sha256, REPORT_DATE, '2026-10', (issuance_sheet,), (industry,), (region,), (finding,),
        issuance_stream, 1, SourceContentEvidence(table_identity((('stream', issuance_stream),)),
        (issuance_receipt,)), selection=selection, source_validation_scope='selected')
    debt_link = Cbr0105ADebtCorpSourceLink(debt_source, debt_url, debt_row['source_name'], REPORT_DATE)
    issuance_link = IssuanceSourceLink(issuance_source, issuance_url, issuance_row['source_name'], REPORT_DATE, '2026-10')
    debt_history = Cbr0105ADebtCorpStreamResult((debt_link,), (), (debt,), (finding,),
        debt_stream, (REPORT_DATE,), REPORT_DATE, REPORT_DATE, REPORT_DATE, True,
        (region,), (industry,), len(debt_stream), evidence=debt.evidence,
        selection=selection, source_validation_scope='selected')
    issuance_history = IssuanceStreamResult((issuance_link,), (), (issuance,), (finding,),
        issuance_stream, (REPORT_DATE,), ('2026-10',), REPORT_DATE, REPORT_DATE, REPORT_DATE, True,
        (region,), (industry,), len(issuance_stream), evidence=issuance.evidence,
        selection=selection, source_validation_scope='selected')
    header = ScannedCell('th', (('scope', 'col'),), ('Region',), 1, 1)
    cell = ScannedCell('td', (('class', 'region'),), ('Russian ', 'Federation'), 1, 1)
    table = ScannedTable(((header,), (cell,)), frozenset({1}))
    scanned = ScannedSource((table,), ('Bank offices by territory, 29 November 2026',))
    values = (
        corporate.coverage, corporate.evidence, workbook,
        EscrowTable('Escrow balances', 0, ('Region', 'Balance', 'Date'),
                    (('RU', Decimal('12.50'), date(2026, 11, 1)),)),
        corporate, debt, debt_sheet,
        Cbr0105ADebtCorpSourceFailure('download', debt_source, debt_url, debt_row['source_name'],
            REPORT_DATE, 'http.unavailable', status_code=503, attempts_used=2, used_url=debt_url),
        issuance, issuance_sheet,
        IssuanceSourceFailure('parse', issuance_source, issuance_row['source_name'], 'fixture.invalid_header'),
        selection, industry, region, finding,
        debt_link, issuance_link, debt_history, issuance_history,
        comparison.changes[0], comparison.layout_changes[0].before, comparison.layout_changes[0], comparison,
        cell, table, scanned,
    )
    return {type(value).__semantic_type_id__: value for value in values}


SAMPLES = domain_fixtures()
DOMAIN_ONLY_IDS = tuple(sorted(set(ADMITTED_TYPES) - set(standard_type_registry().by_id)))


def test_fixture_matrix_exactly_matches_the_real_domain_admission_registry():
    base = standard_type_registry()
    extended = base.with_types(ADMITTED_TYPES)
    assert set(SAMPLES) == set(ADMITTED_TYPES)
    assert {type(value) for value in SAMPLES.values()} == set(ADMITTED_TYPES.values())
    assert set(extended.by_id) == set(base.by_id) | set(SAMPLES)
    assert set(extended.by_id) - set(base.by_id) == set(DOMAIN_ONLY_IDS)


@pytest.mark.parametrize('type_id', tuple(sorted(SAMPLES)))
def test_every_real_domain_extension_roundtrips_with_exact_identity_and_valid_evidence(type_id):
    value = SAMPLES[type_id]
    registry = standard_type_registry().with_types(ADMITTED_TYPES)
    assert type(value) is registry.by_id[type_id].cls
    _validate(value)
    encoded = canonical_tree(value)
    validated = validate_portable_tree(encoded, admitted_types=registry)
    wire = json.dumps(validated, ensure_ascii=True, separators=(',', ':'), allow_nan=False)
    restored = restore_tree(validate_portable_tree(json.loads(wire), admitted_types=registry),
                            admitted_types=registry)
    _validate(restored)
    assert type(restored) is type(value)
    assert exact_fingerprint(restored) == exact_fingerprint(value)
    assert canonical_tree(restored) == encoded


@pytest.mark.parametrize('type_id', DOMAIN_ONLY_IDS)
def test_real_domain_types_require_explicit_extension_admission(type_id):
    encoded = canonical_tree(SAMPLES[type_id])
    for operation in (validate_portable_tree, restore_tree):
        with pytest.raises(CodecError, match='type_not_admitted'):
            operation(encoded)


@pytest.mark.parametrize('type_id', (
    'domain.cbr.methods.tables.corporate_lending.observations.corporate_source_dataset',
    'domain.cbr.methods.tables.corporate_lending.debt.contracts.parsed_cbr0105_a_debt_corp_file',
    'domain.cbr.methods.tables.corporate_lending.issuance.contracts.parsed_issuance_file',
    'domain.cbr.methods.alignment.corporate_lending.debt.contracts.cbr0105_a_debt_corp_stream_result',
    'domain.cbr.methods.alignment.corporate_lending.issuance.contracts.issuance_stream_result',
))
def test_domain_native_values_preserve_their_neutral_dataset_wrapper_and_lineage(type_id):
    native = SAMPLES[type_id]
    source_id = getattr(native, 'series_id', None) or getattr(native, 'source_id', None) or native.parsed_files[0].source_id
    data = getattr(native, 'observations', None)
    if data is None:
        data = native.df_stream
    value = SourceDataset(source_id, data, {'unit': 'million_rubles'}, REPORT_DATE,
        lineage=tuple(receipt.identity for receipt in native.evidence.inputs), native=native)
    _validate(value)
    wire = json.dumps(validate_portable_tree(canonical_tree(value), admitted_types=ADMITTED_TYPES),
                      ensure_ascii=True, allow_nan=False)
    restored = restore_tree(json.loads(wire), admitted_types=ADMITTED_TYPES)
    _validate(restored)
    assert type(restored.native) is type(native)
    assert exact_fingerprint(restored) == exact_fingerprint(value)
    assert canonical_tree(restored) == canonical_tree(value)
