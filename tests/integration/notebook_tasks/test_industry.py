"""Full industry task contracts; synthetic files establish application behavior."""
from io import BytesIO
from decimal import Decimal

from openpyxl import load_workbook
import pytest

from examples.tasks.industry import IndustryIssue, export_industry_histories
from stratbox.sdk import StrategyBox
from stratbox.shared.data.history import RevisionPolicy
from stratbox.shared.data.materials.carriers import Material
from tests.unit.macrobanks.test_cbr_industries_0104a_issuance import _book
from tests.unit.macrobanks.test_cbr_industries_0105a_debt_corp import _workbook_bytes


DAYS = ('2019-02-01', '2026-06-01')


def originals():
    result = []
    for day, debt_date, month, region in (
            (DAYS[0], '01.02.2019', 'Январь 2019', 'Кемеровская область'),
            (DAYS[1], '01.06.2026', 'Май 2026', 'Кемеровская область - Кузбасс')):
        for family, content, filename in (
                ('debt', _workbook_bytes(report_date=debt_date, kemerovo_name=region),
                    '01_05_A_Debt_corp_' + day.replace('-', '') + '.xlsx'),
                ('issuance', _book(date_text=month),
                    '01_04_A_New_loans_corp_' + day.replace('-', '') + '.xlsx')):
            source = 'cbr.corporate_lending.' + ('debt_0105a' if family == 'debt' else 'issuance_0104a')
            result.append(IndustryIssue(family, day, Material(content, source_id=source,
                metadata={'issue_id': day, 'name': filename}), filename))
    return tuple(result)


def test_four_distinct_workbooks_retain_source_total_and_calculated_apk_histories():
    with StrategyBox() as box:
        result = export_industry_histories(box, originals(), expected_issues=DAYS,
            revision_policy=RevisionPolicy(expected_issues=DAYS), geography_policy='latest')
        assert {(item.family, item.metric) for item in result.workbooks} == {
            ('debt', 'total'), ('debt', 'apk'), ('issuance', 'total'), ('issuance', 'apk')}
        assert len(result.originals) == 4
        first_values = {}
        for output in result.workbooks:
            assert {row['reporting_date'] for row in output.history.rows} == set(DAYS)
            assert len(output.source_refs) == len(output.calculation_refs) == 2
            book = load_workbook(BytesIO(output.product.data), read_only=True, data_only=True)
            try:
                assert len(book.sheetnames) == (6 if output.family == 'debt' else 3)
                first_values[output.family, output.metric] = Decimal(str(book['итого']['B4'].value))
                assert book['итого']['C4'].value is not None
                if output.family == 'issuance':
                    assert book['итого']['B3'].value == '01.2019'
                    assert book['итого']['C3'].value == '05.2026'
            finally:
                book.close()
        assert first_values['issuance', 'total'] == 3000
        assert first_values['issuance', 'apk'] == 174
        assert first_values['debt', 'total'] != first_values['debt', 'apk']


def test_missing_family_or_policy_expectation_fails_before_sdk_execution():
    class NoExecution:
        def invoke(self, *args, **kwargs):
            raise AssertionError('An incomplete independent inventory must fail before SDK execution')
    with pytest.raises(ValueError, match='exactly cover'):
        export_industry_histories(NoExecution(), (), expected_issues=DAYS,
            revision_policy=RevisionPolicy(expected_issues=DAYS))
    with pytest.raises(ValueError, match='independent required'):
        export_industry_histories(NoExecution(), (), expected_issues=DAYS,
            revision_policy=RevisionPolicy())
