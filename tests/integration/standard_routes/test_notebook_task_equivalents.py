"""Primitive role entrances use the same prepare/run path as every client.

Synthetic inputs qualify these primitive paths; complete application duties
have independent tests under integration/notebook_tasks.
"""
from collections import Counter
from dataclasses import replace
from decimal import Decimal
from io import BytesIO

from openpyxl import Workbook
import pytest

from examples.notebook_tasks import ROLES, task_request
from stratbox.core.storage.filestore import LocalFileStore
from stratbox.sdk import StrategyBox
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.dbf import DBFPreservationPolicy
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.expectations import ExpectationSet, MemberKey
from stratbox.shared.data.history import RevisionPolicy
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.selection import IssueQuery
from stratbox.shared.data.source_context import SourceCoordinate, SourceUse
from stratbox.shared.identity import ByteIdentity
from tests.domains_target.rosstat.fixtures import synthetic_kep2_bytes
from tests.integration.notebook_tasks.http_fixture import ResourceHTTP
from tests.integration.standard_routes.test_selective_form_exports_example import dbf_bytes
from tests.unit.macrobanks.cbr_forms.support import character_dbf


def source_use(source):
    return SourceUse(SourceCoordinate(source, material_identity=ByteIdentity.of(source.encode())),
        'interpreted_source', 'domain_validated')


def inputs_for(role, box):
    if role == 'frank_rg':
        from stratbox.domains.russia.frank_rg.common.layouts import CellRule, TableRules
        source = 'frg.express.portfolios'
        workbook = Workbook()
        workbook.active.title = 'Controlled table'
        workbook.active.append(('Subject', 'Amount'))
        workbook.active.append(('Controlled subject', '100.1234567890123456789012345'))
        output = BytesIO()
        workbook.save(output)
        workbook.close()
        original = Material(output.getvalue(), source_id=source,
            metadata={'issue_id': '2026-05-01', 'format': 'xlsx'})
        rules = TableRules(source, (CellRule('Controlled table', 2, 2,
            'controlled.stock', 'controlled-subject', 'RUB', 'stock', '2026-04-30',
            'monthly', 'controlled_population', subject_namespace='bank'),),
            original_identity=original.identity)
        return {'material': original}, {'table_rules': rules}, None
    if role == 'cbr_originals':
        expected = ExpectationSet('notebook-originals', 'independent-required-original', required=(
            MemberKey('archive_member', 'notebook-originals', (('name', 'original.bin'),)),), closed=True)
        return {'members': ({'name': 'original.bin', 'material': Material(b'exact original')},),
                'expected': expected, 'destination': 'archives'}, {}, None
    if role == 'dbf_csv':
        return {'material': Material(dbf_bytes(b'0001.20')),
            'policy': DBFPreservationPolicy(encoding='cp866', encoding_basis='caller', include_deleted=True),
            'destination': 'dbf'}, {}, None
    if role == 'kep2':
        from stratbox.actions.scenarios.kep2.render import PRODUCT, representation_key
        original = Material(synthetic_kep2_bytes(), source_id='rosstat.short_term_indicators',
            metadata={'issue_id': '2025-01'})
        with box.invoke('scenario.series.refresh', target='rosstat.short_term_indicators',
                inputs={'material': original, 'issue': '2025-01'}) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            dataset = result.accepted_use('dataset')
        expected = ExpectationSet(PRODUCT, dataset.value_identity,
            required=(representation_key('csv'),), closed=True)
        return {'dataset': box.evidence.bind(dataset), 'destination': 'kep2',
                'expectation': expected, 'csv_destination': 'kep2.csv'}, {}, None
    if role == 'industry_apk':
        from stratbox.domains.russia.cbr.calculations.industry.actions import REQUIRED
        source = 'cbr.corporate_lending.debt_0105a'
        rows = tuple({'metric': metric, 'subject_namespace': 'region', 'subject': 'controlled-region',
            'period': '2026-07-01', 'period_kind': 'as_of', 'frequency': 'monthly',
            'unit': 'RUB', 'scale': Decimal(1000000), 'measure_kind': 'stock',
            'perimeter': 'CORPORATE_TOTAL', 'value': Decimal(10), 'value_status': 'reported',
            'evidence_ref': metric, 'dimensions': (('currency_scope', 'total'),)} for metric in sorted(REQUIRED))
        return {'dataset': SourceDataset(source, rows, source_uses=(source_use(source),))}, {}, None
    if role == 'banking_forms':
        source = 'cbr.reporting_forms.f802'
        original = Material(character_dbf(('REGN_GKO', 'STR', 'VSEGO'), (('1000', '14', '10'),)),
            source_id=source, metadata={'issue_id': '2026-04-01', 'format': 'dbf'})
        return {'material': original, 'issue': '2026-04-01'}, {'format': 'dbf'}, source
    if role == 'escrow_history':
        from tests.unit.cbr_escrow.test_replay import publication
        datasets = []
        for token, issue in (('01062026', '2026-06-01'), ('01072026', '2026-07-01')):
            original = Material(publication(period=token, extra=False).payload.data,
                source_id='cbr.project_finance.escrow', metadata={'issue_id': issue})
            with box.invoke('scenario.series.refresh', target='cbr.project_finance.escrow',
                    inputs={'material': original, 'issue': issue}) as result:
                assert result.outcome == 'succeeded', result.diagnostics
                datasets.append(box.evidence.bind(result.accepted_use('dataset')))
        return {'datasets': tuple(datasets), 'policy': RevisionPolicy()}, {}, None
    raise AssertionError(role)


@pytest.mark.parametrize('role', tuple(ROLES))
def test_notebook_equivalent_executes_an_ordinary_prepared_goal(tmp_path, role):
    with StrategyBox(providers={'filestore': LocalFileStore(tmp_path)}) as box:
        inputs, parameters, target = inputs_for(role, box)
        request = task_request(role, inputs=inputs, parameters=parameters, target=target)
        plan = box.prepare(request)
        assert plan.action_id == request.action_id
        with box.run(plan) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            assert result.outputs
            if role == 'industry_apk':
                assert {row['metric']: row['value'] for row in result.output('dataset').rows} == {
                    'apk': Decimal(40), 'lpk': Decimal(10),
                }
            if role == 'escrow_history':
                assert {use.coordinate.issue_id for use in result.output('dataset').source_uses} == {
                    '2026-06-01', '2026-07-01',
                }
                history = result.output('dataset')
                historical_witnesses = {identity for member in history.history_membership.members
                    for identity in member.certificate_ids}
                assert historical_witnesses <= {certificate.identity
                    for certificate in history.validation_certificates}
                # The same rows with their exact witnesses removed cannot be
                # recertified by a local check of the displayed view.
                detached = replace(history, validation_certificates=())
                with box.invoke('operation.observations.validate',
                        target='cbr.project_finance.escrow', inputs={'dataset': detached}) as refused:
                    assert refused.outcome == 'failed'
                    assert any(item.code == 'validation.history_evidence_unverified'
                        for item in refused.diagnostics)
            if role == 'dbf_csv':
                assert all(receipt.status == 'confirmed' for receipt in result.output('receipts'))
            if role == 'kep2':
                assert result.output('csv_receipt').status == 'confirmed'
                assert result.fulfillment().records[0].coverage.counts.satisfied == 1
            assert ROLES[role].original_status == 'reviewed_goal_primitive_entrance'


def test_escrow_selection_controls_acquisition_and_preserves_source_claims():
    from tests.unit.cbr_escrow.test_replay import publication

    source = 'cbr.project_finance.escrow'
    issues = ('2026-07-01', '2026-06-01')
    original = tuple(publication(period=period, extra=False) for period in ('01072026', '01062026'))
    urls = tuple('https://www.cbr.ru/vfs/analytics/finansirovanie-dolevogo-stroitelstva/'
        + item.source_name for item in original)
    media_type = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    publisher = ResourceHTTP({url: (item.payload.data, media_type) for url, item in zip(urls, original)})
    html = ''.join(f'<a href="{url}">Observed escrow issue</a>' for url in reversed(urls))
    with StrategyBox(providers={'http': publisher}) as box:
        check = box.prepare('operation.source.check', target=source,
            inputs={'index': Material(html.encode(), 'text/html'),
                'query': IssueQuery(mode='exact', issues=issues)})
        with box.run(check, timeout=30) as observed:
            assert observed.outcome == 'succeeded', observed.diagnostics
            selection = observed.output('selection')
            assert selection.assessment.complete
            assert tuple(entry.issue_id for entry in selection.entries) == issues
            acquire = box.prepare('operation.series.acquire', target=source,
                inputs={'selection': selection}, parameters={'window': 1})
            with box.run(acquire, timeout=30) as received:
                assert received.outcome == 'succeeded', received.diagnostics
                materials = received.output('materials')
                assert [(item.claim.issue_id, item.claim.source_id, item.claim.attribution)
                    for item in materials] == [(issue, source, 'verified') for issue in issues]
                assert [item.identity for item in materials] == [ByteIdentity.of(item.payload.data)
                    for item in original]
                facts = box.session.journal.read(run_id=received.run_id)
                membership, = (fact for fact in facts if fact.kind == 'graph.control_decided'
                    and fact.data['kind'] == 'map')
                assert membership.data['selection']['count'] == 2
                members = [fact for fact in facts if fact.kind == 'instance.admitted'
                    and fact.data['decision_id'] == membership.data['decision_id']]
                assert [member.data['member_index'] for member in members] == [0, 1]
        assert Counter(publisher.requests) == Counter(urls)
