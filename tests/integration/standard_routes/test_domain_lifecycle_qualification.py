"""Five concrete domain routes commit exact local validity and explicit limits."""
from dataclasses import replace
from datetime import date, datetime, timezone
from decimal import Decimal
from io import BytesIO

import pytest
from openpyxl import Workbook

from stratbox.sdk import StrategyBox
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.publications import PublicationAsset, PublicationListing
from stratbox.shared.data.selection import IssueQuery
from stratbox.shared.identity import ByteIdentity
from tests.domains_target.fns.fixtures import encoded, fixture
from tests.domains_target.rosstat.fixtures import synthetic_kep2_bytes
from tests.unit.macrobanks.cbr_forms.support import character_dbf


def _book(rows, *, sheet='Fiscal source'):
    book = Workbook()
    book.active.title = sheet
    for row in rows:
        book.active.append(row)
    stream = BytesIO()
    book.save(stream)
    book.close()
    return stream.getvalue()


def _case(domain):
    if domain == 'cbr':
        source = 'cbr.reporting_forms.f102'
        data = character_dbf(('REGN', 'CODE', 'SIM_ITOGO'), (('1000', '11101', '100.0000'),))
        return source, 'operation.series.extract_structured', Material(data, source_id=source), {'format':'dbf'}, '2026-04-01'
    if domain == 'fns':
        source = 'fns.sme'
        return source, 'operation.series.extract_structured', Material(encoded(fixture(count=2)), source_id=source), {'format':'json'}, '2026-11-10'
    if domain == 'rosstat':
        source = 'rosstat.short_term_indicators'
        return source, 'operation.series.extract_workbook', Material(synthetic_kep2_bytes(), source_id=source), {}, '2025-01'
    if domain == 'minfin':
        from stratbox.domains.russia.minfin.common.semantics import BUDGET_ROWS
        source = 'minfin.fedbud.annex3.monthly'
        data = _book((('Code','Indicator','2025-10','2026-10'),
            (BUDGET_ROWS[0].code,BUDGET_ROWS[0].label,'100.0000','110'),
            (BUDGET_ROWS[1].code,BUDGET_ROWS[1].label,'120','135'),
            (BUDGET_ROWS[2].code,BUDGET_ROWS[2].label,'-20','-25')))
        return source, 'operation.series.extract_workbook', Material(data, source_id=source), {}, 'fiscal-42'
    from stratbox.domains.russia.frank_rg.common.layouts import TableRules, CellRule
    source = 'frg.express.issuance'
    data = _book((('Subject','Amount'),('Fixture bank','10.1234567890123456789012345')), sheet='Supplied fixture')
    rules = TableRules(source, (CellRule('Supplied fixture',2,2,'fixture.amount','fixture-bank',
        'RUB','stock','2026-04-30','monthly','fixture_only'),), original_identity=ByteIdentity.of(data))
    return source, 'operation.series.extract_workbook', Material(data, source_id=source), {'table_rules':rules}, '2026-05-01'


def _accepted(box, run_id):
    return tuple(record for fact in box.session.journal.read(run_id=run_id)
        if fact.kind == 'acceptance.committed'
        for record in box.session.evidence.acceptance_records(fact))


@pytest.mark.parametrize('domain', ('cbr','fns','rosstat','minfin','frank_rg'))
def test_domain_route_commits_exact_validity_without_inventing_closed_source_coverage(domain):
    source, action, original, parameters, issue = _case(domain)
    original = replace(original, metadata={'issue_id':issue})
    with StrategyBox() as box:
        result = box.invoke(action, target=source, inputs={'material':original,'issue':issue},
            parameters=parameters)
        assert result.outcome == 'succeeded', result.diagnostics
        dataset = result.output('dataset')
        assert dataset.rows and dataset.validation_certificates
        records = _accepted(box, result.run_id)
        qualified = [(record, claim) for record in records for claim in record.get('qualification_claims', ())
            if claim.kind == 'valid_observations']
        assert len(qualified) == 1
        record, claim = qualified[0]
        assert claim.scope.key == source and claim.outcome == 'pass'
        assert claim.subject.accepted_use == record['accepted_use_ref']
        assert claim.subject.value_identity == dataset.identity
        assert record['basis_uses'] and claim.proof_ref.realm == record['accepted_use_ref'].stream_id
        assert not any(claim.kind == 'expected_coverage' for record in records
            for claim in record.get('qualification_claims', ()))
        if domain == 'cbr':
            assert dataset.rows[0]['period'] == ('2026-01-01','2026-03-31')
        if domain == 'fns':
            assert dataset.assessment.status == 'partial'
        if domain == 'frank_rg':
            assert dataset.rows[0]['value'] == Decimal('10.1234567890123456789012345')
            assert box.domains.get(source).lifecycle.status == 'observed_only'


def test_form102_calendar_selection_records_the_actual_rule_and_rejects_tampered_membership():
    source = 'cbr.reporting_forms.f102'
    with StrategyBox() as box:
        rule = box.domains.get(source).lifecycle.calendar
        from stratbox.shared.time.calendars import enumerate_expectations
        clock = datetime(2026,12,1,tzinfo=timezone.utc)
        expectation = enumerate_expectations(rule,date(2024,1,1),date(2024,10,1),evaluated_at=clock).membership()
        query = IssueQuery('calendar',source_ids=(source,),date_from=date(2024,1,1),date_to=date(2024,10,1),
            expectation=expectation,evaluated_at=clock,max_items=100)
        listing = PublicationListing('cbr',tuple(PublicationAsset(source,key,'main',
            'https://www.cbr.ru/vfs/credit/forms/102-' + key.replace('-','') + '.rar','rar')
            for key in ('2024-01-01','2024-04-01','2024-07-01','2024-10-01')))
        result = box.invoke('command.issue.select',target=source,inputs={'listing':listing,'query':query})
        assert result.outcome == 'succeeded', result.diagnostics
        records = _accepted(box,result.run_id)
        assert any(use.kind == 'calendar' and use.exact_identity == rule.identity
            for record in records for use in record.get('basis_uses', ()))
        damaged = replace(expectation,required=expectation.required[:-1])
        rejected = box.invoke('command.issue.select',target=source,
            inputs={'listing':listing,'query':replace(query,expectation=damaged)})
        assert rejected.outcome == 'failed' and not rejected.outputs


def test_form102_contradictory_interval_preserves_original_and_creates_no_validity_claim():
    source, action, original, parameters, issue = _case('cbr')
    with StrategyBox() as box:
        result = box.invoke(action,target=source,inputs={'material':original,'issue':issue},
            parameters={**parameters,'period':('2026-03-01','2026-03-31')})
        assert result.outcome == 'failed' and original.data
        assert not any(claim.kind == 'valid_observations' for record in _accepted(box,result.run_id)
            for claim in record.get('qualification_claims', ()))


def test_frank_unknown_layout_preserves_raw_material_and_does_not_claim_validity():
    source, action, original, _, issue = _case('frank_rg')
    with StrategyBox() as box:
        result = box.invoke(action,target=source,inputs={'material':original,'issue':issue})
        assert result.outcome == 'failed' and original.data
        assert not any(claim.kind == 'valid_observations' for record in _accepted(box,result.run_id)
            for claim in record.get('qualification_claims', ()))
