"""FNS and Minfin multi-issue values retain exact source state across restart."""
from dataclasses import replace
from datetime import date

import pytest

from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.core.storage.source_state.projection import SourceStateIndex
from stratbox.core.storage.source_state import SQLiteSourceState
from stratbox.sdk import StrategyBox
from stratbox.shared.data.codecs.identity import fingerprint


def histories(publisher):
    if publisher == 'fns':
        from tests.domains_target.fns.fixtures import encoded, fixture
        from tests.domains_target.fns.test_static_domain import sme_value
        return tuple(sme_value(day, payload=encoded(fixture(day, count=2)))
            for day in (date(2026, 10, 10), date(2026, 11, 10)))
    from stratbox.core.commands.decoding import workbook_decode
    from stratbox.domains.russia.minfin.domain import DOMAIN
    from stratbox.domains.russia.minfin.methods.tables.budget import extract as _budget_extract
    from stratbox.domains.russia.minfin.methods.interpretation.budget import interpret as _budget_interpret
    from tests.domains_target.minfin.test_static_domain import context, workbook
    values = []
    settings = DOMAIN.series['minfin.fedbud.annex3.monthly'].commands['command.table.extract'].settings
    amounts = {'1': ('100.0000', '110'), '2': ('120', '135'), '3': ('-20', '-25')}
    for month in ('10', '11'):
        material = workbook(tuple((rule.code, rule.label, *amounts[rule.code]) for rule in settings.rows),
            headers=('2025-' + month, '2026-' + month))
        material = replace(material, metadata={'issue_id': '2026-' + month})
        physical = workbook_decode({'material': material}, None, context())['physical']
        tables = _budget_extract({'physical': physical}, settings, context())['tables']
        values.append(_budget_interpret({'tables': tables}, settings, context())['dataset'])
    return tuple(values)


@pytest.mark.parametrize('publisher', ['fns', 'minfin'])
def test_domain_multi_issue_acceptance_projection_cold_restart_and_repeat_are_exact(tmp_path, publisher):
    originals = histories(publisher)
    assert all(value.rows for value in originals)
    original_identities = tuple(value.identity for value in originals)
    source = originals[0].source_id
    issues = {use.coordinate.issue_id for value in originals for use in value.source_uses}
    assert len(issues) == 2
    with StateEvidenceStore.open(tmp_path / 'journal') as journal, SQLiteSourceState(tmp_path / 'source.sqlite') as state:
        with StrategyBox(store=journal, providers={'source_state': state}, build_identity='domain-history-state') as box:
            with box.invoke('command.observations.merge', inputs={'datasets': originals}) as merged:
                assert merged.outcome == 'succeeded', merged.diagnostics
                value, first_ref = merged.output('dataset'), merged.accepted_use('dataset')
                assert len(value.rows) == sum(len(item.rows) for item in originals)
                expected_identity, expected_rows = value.identity, value.rows
                expected_uses, expected_assessment = value.source_uses, value.assessment
                assert {use.coordinate.issue_id for use in expected_uses} == issues
                with box.invoke('command.value.encode', inputs={'value': value}) as encoded:
                    assert encoded.outcome == 'succeeded', encoded.diagnostics
                    encoded_ref = encoded.accepted_use('representation')
                    assert box.evidence.summary(encoded_ref).payload_status == 'retained'
            SourceStateIndex(state).advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity)
            first_page = state.links(first_ref)
            first_manifest = first_page.results[0].manifest_ref
            assert first_page.complete and len(first_page.results) == 1
            assert len(first_page.matching_links) == len(expected_uses)
            assert {link.key.issue_id for link in first_page.matching_links} == issues
            assert journal.evidence.accepted_record(first_ref)['source_uses'] == expected_uses
            assert state.validate_against(journal.journal, evidence=journal.evidence)

    with StateEvidenceStore.open(tmp_path / 'journal') as journal, SQLiteSourceState(tmp_path / 'source.sqlite') as state:
        with StrategyBox(store=journal, providers={'source_state': state}, build_identity='domain-history-state') as box:
            assert state.result(first_ref).manifest_ref == first_manifest
            representation = box.evidence.value(encoded_ref, max_bytes=4 * 1024**2)
            with box.invoke('command.value.decode', inputs={'representation': representation}) as decoded:
                assert decoded.outcome == 'succeeded', decoded.diagnostics
                restored = decoded.output('value')
                assert restored.identity == expected_identity and restored.rows == expected_rows
                assert restored.source_uses == expected_uses and restored.assessment == expected_assessment
            with box.invoke('command.observations.merge', inputs={'datasets': originals}) as repeated:
                assert repeated.outcome == 'succeeded', repeated.diagnostics
                second_ref = repeated.accepted_use('dataset')
                assert second_ref != first_ref and second_ref.value_identity == first_ref.value_identity
                assert repeated.output('dataset').identity == expected_identity
            SourceStateIndex(state).advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity)
            history = state.read((source,), stream_id=journal.journal.stream_id, view='history',
                accepted_ids=(first_ref.accepted_value_id, second_ref.accepted_value_id))
            assert history.complete
            assert {item.accepted_use_ref for item in history.results} == {first_ref, second_ref}
            for reference in (first_ref, second_ref):
                page = state.links(reference)
                assert page.complete and {link.key.issue_id for link in page.matching_links} == issues
                assert {link.source_use_id for link in page.matching_links} == {fingerprint(use) for use in expected_uses}
            assert state.result(first_ref).manifest_ref == first_manifest
            assert state.validate_against(journal.journal, evidence=journal.evidence)
    assert tuple(value.identity for value in originals) == original_identities
