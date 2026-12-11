from concurrent.futures import ThreadPoolExecutor
from datetime import date
from decimal import Decimal
from threading import Barrier

import pytest

from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.sdk.forecasting import (CellEdit, CellKey, FactSelection, ForecastPatch, ForecastScenario,
    ForecastWorkspace, NoteBlock, lending_forecast, parse_number, parse_period)
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.state_evidence import AcceptedUseRef


def k(indicator, period, scenario='base'):
    return CellKey(indicator, scenario, parse_period(period))


def test_accepted_dataset_to_two_scenarios_and_reproducible_revision(tmp_path):
    with StateEvidenceStore.memory() as store:
        facts_dataset = SourceDataset('fixture.lending', (
            {'metric': 'corporate', 'period': '2026', 'unit': 'RUB', 'scale': '1000000', 'value': Decimal('100')},
            {'metric': 'retail', 'period': '2026', 'unit': 'RUB', 'scale': '1000000', 'value': Decimal('50')},
        ))
        body = store.acceptance.prepare_value(facts_dataset, lease_id='forecast.history')
        store.acceptance.commit_acceptance(commit_id='fixture.accepted.forecast', run_id='fixture.forecast', records=(
            {'accepted_value_id': 'lending.2026', 'value_identity': facts_dataset.identity,
             'producer_action_id': 'command.fixture', 'producer_authority': 'none',
             'data_stage': 'observations', 'output_name': 'facts', 'value_payload_ref': body},
        ))
        reference = AcceptedUseRef(store.journal.stream_id, 'lending.2026', facts_dataset.identity)
        selections = tuple(FactSelection(name, parse_period('2026'), 'RUB', {'metric': name})
                           for name in ('corporate', 'retail'))
        workspace = ForecastWorkspace(tmp_path / 'drafts.sqlite3')
        facts = workspace.load_facts(store.evidence, reference, cutoff=date(2026, 12, 31), selections=selections)
        assert facts.values[0].value == 100_000_000 and facts.values[0].observation_identity
        with pytest.raises(ValueError, match='forecast.facts_invalid'):
            workspace.load_facts(store.evidence, reference, cutoff=date(2026, 12, 30), selections=selections)
    document = lending_forecast('lending', 'Lending', first_year=2027, last_year=2027, facts=facts,
                                scenarios=(ForecastScenario('base', 'Base'), ForecastScenario('high', 'High')),
                                entered_growth=frozenset({'retail'}))
    workspace.create(document)
    with pytest.raises(ValueError, match='forecast.seal_blocked'):
        workspace.seal_revision('lending', expected_version=0)
    update = ForecastPatch(0, (
        CellEdit(k('corporate', '2027-12'), Decimal('110000000.0000')),
        CellEdit(k('retail_growth', '2027'), Decimal('0.075')),
        CellEdit(k('corporate', '2027', 'high'), Decimal('125000000')),
        CellEdit(k('retail_growth', '2027', 'high'), Decimal('0.15')),
    ), (NoteBlock('base-factors', 'factor', 'Corporate demand normalizes.'),))
    assert workspace.apply_patch('lending', update).version == 1
    baseline = workspace.evaluate('lending')
    assert baseline.can_seal
    assert baseline.cells[k('corporate_growth', '2027')].value == Decimal('0.10')
    assert baseline.cells[k('corporate_growth', '2027', 'high')].value == Decimal('0.25')
    assert baseline.cells[k('retail', '2027')].value == 53_750_000
    assert baseline.cells[k('retail', '2027', 'high')].value == 57_500_000
    assert baseline.cells[k('retail', '2026')].fact_reference == reference
    revision = workspace.seal_revision('lending', expected_version=1)
    reopened = ForecastWorkspace(tmp_path / 'drafts.sqlite3')
    assert reopened.evaluate_revision(revision.id).cells == baseline.cells
    assert reopened.evaluate_revision(revision.id).revision_id == revision.id
    assert reopened.load_revision(revision.id).document.note == update.note
    assert reopened.seal_revision('lending', expected_version=1) == revision
    assert reopened.list_revisions('lending') == (revision,)


def test_clipboard_heading_order_cas_and_undo(tmp_path):
    one = ForecastWorkspace(tmp_path / 'local.sqlite3')
    two = ForecastWorkspace(tmp_path / 'local.sqlite3')
    document = lending_forecast('lending', 'Lending', first_year=2027, last_year=2028,
                                scenarios=(ForecastScenario('base', 'Base'),))
    one.create(document)
    malformed = one.preview_headings('lending', 'Series\t2028\t2028\ncorporate\t90\t91', scenario_id='base', locale='ru-RU')
    assert malformed.errors[0].code == 'forecast.heading_duplicate'
    with pytest.raises(ValueError, match='forecast.heading_duplicate'):
        two.apply_patch('lending', malformed.patch)
    preview = one.preview_headings('lending', 'Series\t2028\t2027\nretail\t\t1 234,56\ncorporate\t2 500\t2 000',
                                   scenario_id='base', locale='ru-RU')
    assert preview.applicable and preview.skipped == 1
    assert [change.kind for change in preview.changes] == ['addition'] * 3
    assert one.apply_patch('lending', preview.patch).entered[k('corporate', '2028')] == 2500
    assert two.load('lending').entered[k('retail', '2027')] == Decimal('1234.56')
    with pytest.raises(ValueError, match='forecast.version_conflict'):
        two.apply_patch('lending', preview.patch)
    cleared = two.apply_patch('lending', ForecastPatch(1, (CellEdit(k('retail', '2027'), None),)))
    assert k('retail', '2027') not in cleared.entered
    assert one.undo('lending', expected_version=2).entered[k('retail', '2027')] == Decimal('1234.56')
    assert parse_number('6,25 %', locale='ru-RU') == Decimal('.0625')
    assert parse_number('1,234.50', locale='en-US') == Decimal('1234.50')


def test_concurrent_drafts_only_commit_one_expected_version(tmp_path):
    path = tmp_path / 'local.sqlite3'
    start = ForecastWorkspace(path)
    start.create(lending_forecast('loan', 'Loan', first_year=2027, last_year=2027,
                                 scenarios=(ForecastScenario('base', 'Base'),)))
    rendezvous = Barrier(2)

    def write(value):
        from stratbox.forecasting.local_repository import SqliteForecastRepository

        class ConcurrentRepository(SqliteForecastRepository):
            def save_draft(self, document, *, expected_version):
                rendezvous.wait(timeout=10)
                return super().save_draft(document, expected_version=expected_version)

        try:
            result = ForecastWorkspace(ConcurrentRepository(path)).apply_patch('loan', ForecastPatch(
                0, (CellEdit(k('retail', '2027'), Decimal(value)),), (NoteBlock('note', 'paragraph', str(value)),)))
            return result.version
        except ValueError as error:
            return str(error)

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(write, (15, 20)))
    assert 1 in results and 'forecast.version_conflict' in results
    saved = start.load('loan')
    assert saved.version == 1 and str(saved.entered[k('retail', '2027')]) == saved.note[0].text
