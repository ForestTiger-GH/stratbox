"""Selected financial form task: multiple dates, exact subjects and refusals."""
from io import BytesIO

from openpyxl import load_workbook
import pytest

from examples.tasks.banking_forms import FormIssue, export_banking_forms, monthly_issue_dates
from stratbox.sdk import StrategyBox
from stratbox.shared.data.history import RevisionPolicy
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.selection import SubjectChoice
from tests.unit.macrobanks.cbr_forms.support import character_dbf


DAYS = ('2026-04-01', '2026-07-01')
CHOICES = (SubjectChoice('cbr.bank.registration', '2000', 'Selected bank'),)


def originals():
    return tuple(FormIssue('135', day, Material(character_dbf(('REGN', 'C1_3', 'C2_3'),
        (('1000', 'H1.0', '90'), ('2000', 'H1.0', value))),
        source_id='cbr.reporting_forms.f135', metadata={'issue_id': day, 'format': 'dbf'}))
        for day, value in zip(DAYS, ('10', '20')))


def test_caller_cadence_uses_explicit_anchor_and_inclusive_window():
    assert monthly_issue_dates('2026-02-01', '2026-11-01', cadence_months=3,
        anchor='2026-01-01') == ('2026-04-01', '2026-07-01', '2026-10-01')
    with pytest.raises(ValueError, match='first-day'):
        monthly_issue_dates('2026-02-02', '2026-11-01')


def test_selected_bank_financial_workbook_spans_two_issue_dates():
    with StrategyBox() as box:
        result = export_banking_forms(box, originals(), forms=('135', '134', '803'),
            subjects=CHOICES, expected_issues=DAYS,
            revision_policy=RevisionPolicy(expected_issues=DAYS))
        assert [(item.form, item.code) for item in result.unsupported] == [
            ('134', 'cbr.form_financial_model_requires_publisher_evidence'),
            ('803', 'cbr.form_financial_model_requires_publisher_evidence')]
        assert len(result.workbooks) == 1
        output = result.workbooks[0]
        assert len(output.model_refs) == len(output.source_refs) == 2
        assert {row['subject'] for row in output.history.rows} == {'2000'}
        assert {row['reporting_date'] for row in output.history.rows} == set(DAYS)
        actual = {row['reporting_date']: row['value'] for row in output.history.rows
            if row['metric'] == 'f135.h1.0'}
        assert actual == {DAYS[0]: 10, DAYS[1]: 20}
        book = load_workbook(BytesIO(output.product.data), read_only=True, data_only=True)
        try:
            cells = [cell.value for sheet in book for row in sheet for cell in row]
            assert 'Selected bank' in cells
            assert 90 not in cells
            assert 10 in cells and 20 in cells
        finally:
            book.close()


def test_required_form_inventory_cannot_be_inferred_from_successful_inputs():
    class NoExecution:
        def invoke(self, *args, **kwargs):
            raise AssertionError('An incomplete independent inventory must fail before SDK execution')
    with pytest.raises(ValueError, match='exactly cover'):
        export_banking_forms(NoExecution(), originals()[:1], forms=('135',), subjects=CHOICES,
            expected_issues=DAYS, revision_policy=RevisionPolicy(expected_issues=DAYS))


def test_selected_subject_absence_is_explicit_and_never_substituted():
    with StrategyBox() as box, pytest.raises((ValueError, RuntimeError), match='membership|selection|coverage'):
        export_banking_forms(box, originals()[:1], forms=('135',),
            subjects=(SubjectChoice('cbr.bank.registration', '9999'),),
            expected_issues=DAYS[:1], revision_policy=RevisionPolicy(expected_issues=DAYS[:1]))
