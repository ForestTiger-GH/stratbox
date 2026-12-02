"""Primitive role entrances use the same prepare/run path as every client.

Synthetic inputs qualify these primitive paths; complete application duties
have independent tests under integration/notebook_tasks.
"""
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
from stratbox.shared.data.source_context import SourceCoordinate, SourceUse
from stratbox.shared.identity import ByteIdentity
from tests.domains_target.rosstat.fixtures import synthetic_kep2_bytes
from tests.integration.standard_routes.test_selective_form_exports_example import dbf_bytes
from tests.unit.macrobanks.cbr_forms.support import character_dbf


def source_use(source):
    return SourceUse(SourceCoordinate(source, material_identity=ByteIdentity.of(source.encode())),
        'interpreted_source', 'domain_validated')


def inputs_for(role, box):
    if role == 'frank_rg':
        from stratbox.domains.frank_rg.common.layouts import CellRule, TableRules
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
        original = Material(synthetic_kep2_bytes(), source_id='rosstat.short_term_indicators',
            metadata={'issue_id': '2025-01'})
        with box.invoke('scenario.series.refresh', target='rosstat.short_term_indicators',
                inputs={'material': original, 'issue': '2025-01'}) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            dataset = result.output('dataset')
        return {'dataset': dataset, 'destination': 'kep2'}, {'format': 'csv'}, None
    if role == 'industry_apk':
        from stratbox.domains.cbr.calculations.industry.actions import REQUIRED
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
            assert ROLES[role].original_status == 'reviewed_goal_primitive_entrance'
