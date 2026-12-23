"""Reporting-form decisions must survive a ZIP transfer to an independent space."""
import json
from zipfile import ZipFile

import pytest

from stratbox.sdk import DataSpace
from tests.integration.notebook_tasks.test_dbf_exports import HTTP
from tests.integration.space.test_dbf_availability import BOTH, _Publisher
from tests.integration.space.test_dbf_reuse import FORM, QUERY, _body
from tests.integration.standard_routes.test_selective_form_exports_example import dbf_bytes


DAY, MAY = '2026-04-01', '2026-05-01'
MAY_KEY = MAY + '/form-0409101'


def _exchange(space, result, exchange):
    with space.export_zip(result) as bundle, ZipFile(bundle.path) as archive:
        archive.extractall(exchange)
        return json.loads(archive.read('dbf_collection_report.json'))


def test_manual_ambiguity_blocks_only_that_pair_and_cannot_fall_back_to_registered_bytes(tmp_path):
    http = HTTP({})
    exchange = tmp_path / 'exchange'
    with DataSpace.open(tmp_path / 'sender', providers={'http': http}) as space:
        folder = space.incoming(FORM)
        (folder / '101-20260401.zip').write_bytes(_body())
        (folder / '101-20260501.zip').write_bytes(_body())
        (folder / '101-20260501.dbf').write_bytes(dbf_bytes(b'0002.40'))
        options = dict(**BOTH, strict=False, allow_partial=True, probe_missing_selected_forms=True)
        assert space.preflight('dbf_csv', **options).counts == {'admit': 1, 'conflict': 1}
        result = space.run('dbf_csv', **options)
        assert result.outcome == 'partial'
        assert {ref.metadata['issue'] for ref in result.technical_refs} == {DAY}
        report = _exchange(space, result, exchange)
        assert report['ambiguous_publications'] == [MAY_KEY]
        assert report['processed_publications'] == report['invalid_publications'] == 1
        assert report['selected_publications'] == 2 and not http.requests
        (folder / '101-20260501.dbf').unlink()
        complete = space.run('dbf_csv', **options)
        assert complete.outcome == 'succeeded' and len(complete.technical_refs) == 8
        (folder / '101-20260501.dbf').write_bytes(dbf_bytes(b'0002.40'))
        assert space.preflight('dbf_csv', **options).counts == {'reuse': 1, 'conflict': 1}
        replay = space.run('dbf_csv', **options)
        assert replay.outcome == 'partial' and replay.selection == result.selection
        for changes, diagnostic in (({'strict': True}, 'dbf.strict_physical_export_failed'),
                                    ({'allow_partial': False}, 'dbf.incomplete_coverage')):
            blocked = space.run('dbf_csv', **{**options, **changes})
            assert blocked.outcome == 'failed' and not blocked.downloads() and blocked.reports()
            assert blocked.manifest['metrics']['publication_diagnostic'] == diagnostic
        assert not http.requests
    with DataSpace.open(tmp_path / 'receiver', mode='offline') as space:
        imported = space.import_dbf_technical(exchange)
        assert imported.outcome == 'partial' and imported.manifest['transfer']['complete']
        assert imported.manifest['source_coverage']['ambiguous_publications'] == [MAY_KEY]


def test_conflicting_manual_partition_survives_as_an_independent_gap(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        (space.incoming(FORM) / '101-20260401.zip').write_bytes(_body())
        (space.incoming(FORM, '2025') / '101-20260501.zip').write_bytes(_body())
        assert space.preflight('dbf_csv', **BOTH).counts == {'admit': 1, 'conflict': 1}
        result = space.run('dbf_csv', **BOTH, strict=False)
        assert result.outcome == 'partial'
        assert 'intake.issue_conflict' in result.manifest['metrics']['invalid_pairs'][MAY_KEY]['message']
        assert {ref.metadata['issue'] for ref in result.technical_refs} == {DAY}


@pytest.mark.parametrize('overrides', (
    {('101', DAY, 'main.DBF'): 'cp1251', ('101', DAY, 'Tables/NAMES.DBF'): 'windows-1251'},
    {('101', DAY, 'main.DBF'): 'cp866'},
    {('101', DAY, 'extra.dbf'): 'cp1251'},
))
def test_encoding_policy_is_independent_of_parameter_order_on_both_sides(tmp_path, overrides):
    exchange = tmp_path / 'exchange'
    with DataSpace.open(tmp_path / 'sender', mode='offline') as space:
        (space.incoming(FORM) / '101-20260401.zip').write_bytes(_body())
        first = space.run('dbf_csv', **QUERY, encoding_overrides=overrides)
        assert first.outcome == 'succeeded'
        report = _exchange(space, first, exchange)
        reverse = dict(reversed(list(overrides.items())))
        plan = space.prepare('dbf_csv', **QUERY, encoding_overrides=overrides)
        assert plan.digest == space.prepare('dbf_csv', **QUERY, encoding_overrides=reverse).digest
        assert space.preflight('dbf_csv', **QUERY, encoding_overrides=reverse).counts == {'reuse': 1}
        if 'cp866' in overrides.values():
            assert plan.digest == space.prepare('dbf_csv', **QUERY).digest
            assert not report['encoding_overrides']
            assert space.preflight('dbf_csv', **QUERY).counts == {'reuse': 1}
    with DataSpace.open(tmp_path / 'receiver', mode='offline') as space:
        imported = space.import_dbf_technical(exchange)
        assert imported.outcome == 'succeeded' and imported.manifest['transfer']['complete']
        for policy in (overrides, reverse):
            assert space.preflight('dbf_csv', **QUERY, encoding_overrides=policy).counts == {'reuse': 1}
            result = space.run('dbf_csv', **QUERY, encoding_overrides=policy)
            assert result.outcome == 'succeeded' and result.technical_refs == imported.technical_refs
            assert result.manifest['metrics']['reused_publications'] == 1
        assert {r.sha256 for r in result.technical_refs} == {r.sha256 for r in first.technical_refs}


def test_complete_transfer_preserves_missing_publications_without_inventing_a_transfer_error(tmp_path):
    exchange = tmp_path / 'exchange'
    with DataSpace.open(tmp_path / 'sender', mode='offline') as space:
        (space.incoming(FORM) / '101-20260401.zip').write_bytes(_body())
        result = space.run('dbf_csv', **BOTH)
        assert result.outcome == 'partial'
        report = _exchange(space, result, exchange)
    with DataSpace.open(tmp_path / 'receiver', mode='offline') as space:
        imported = space.import_dbf_technical(exchange)
        assert imported.outcome == 'partial' and not imported.manifest['findings']
        assert imported.manifest['transfer'] == {
            'expected_publications': 1, 'accepted_publications': 1, 'expected_dbf_members': 2,
            'accepted_dbf_members': 2, 'complete': True}
        coverage = imported.manifest['source_coverage']
        assert not coverage['complete'] and coverage['missing_pairs'] == [MAY_KEY]
        assert coverage['selected_publications'] == 2 and coverage['processed_publications'] == 1
        assert space.preflight('dbf_csv', **BOTH).counts == {'reuse': 1, 'missing': 1}
        report['complete'] = True
        (exchange / 'dbf_collection_report.json').write_text(json.dumps(report))
        with pytest.raises(ValueError, match='dbf.import_inventory'):
            space.import_dbf_technical(exchange)


@pytest.mark.parametrize('suspended, reason', ((False, 'http.forbidden'), (True, 'http.origin_suspended')))
def test_failed_and_unattempted_source_pairs_are_distinct_from_transfer_failures(tmp_path, suspended, reason):
    exchange = tmp_path / 'exchange'
    with DataSpace.open(tmp_path / 'sender', providers={'http': _Publisher(suspended=suspended)}) as space:
        run = space.run('dbf_csv', **BOTH)
        _exchange(space, run, exchange)
    with DataSpace.open(tmp_path / 'receiver', mode='offline') as space:
        imported = space.import_dbf_technical(exchange)
        assert imported.outcome == 'partial' and imported.manifest['transfer']['complete']
        coverage = imported.manifest['source_coverage']
        assert coverage['source_failures'] == {reason: 1}
        assert coverage['not_attempted_pairs' if suspended else 'failed_pairs'] == {MAY_KEY: [reason]}
        assert not imported.manifest['findings']
