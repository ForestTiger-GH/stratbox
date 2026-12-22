"""Independent reference outputs and named migration constraints for the two sources."""
from datetime import date

import pytest

from stratbox.sdk import DataSpace, StrategyBox
from stratbox.sdk.analytical.regional.archive import _fns
from stratbox.sdk.space.acquisition.records import record_eligible
from stratbox.sdk.space.acquisition.sources import invoke
from stratbox.shared.data.materials.carriers import Material

from .fixtures import (
    LEGAL, LEGAL_DAY, LEGAL_INDEX, LEGAL_PAGE, SME, SME_DAY, SME_INDEX, SME_PAGE,
    WIDE_LEGAL, WIDE_SME, Counters, archive, sme_json, workbook,
)


@pytest.mark.parametrize('target,day,page,url', [
    (SME, SME_DAY, SME_PAGE, SME_INDEX),
    (LEGAL, LEGAL_DAY, LEGAL_PAGE, LEGAL_INDEX),
])
def test_supplied_index_is_a_listing_without_an_asset_read(target, day, page, url):
    material = Material(page, 'text/html', target + '.index')
    with StrategyBox() as box:
        result = invoke(box, 'command.publication.scan', {'index': material}, target)
    entry, = result['listing'].entries
    assert (entry.source_id, entry.issue_id) == (target, day)
    assert entry.locator != url


def test_archive_uses_only_part_one_and_json_preserves_the_tenth():
    legal = Material(archive(), 'application/zip', LEGAL)
    sme = Material(sme_json(), 'application/json', SME)
    with StrategyBox() as box:
        form = invoke(box, 'operation.series.extract_archive',
                      {'material': legal, 'issue': {'as_of': LEGAL_DAY}}, LEGAL,
                      format='zip', as_of=LEGAL_DAY)['dataset']
        counters = invoke(box, 'operation.series.extract_any',
                          {'material': sme, 'issue': {'as_of': SME_DAY}}, SME,
                          format='json')['dataset']
    assert form.semantics['archive_identity'] == legal.identity.sha256
    assert all('#member=release_I.xlsx' in row['evidence_ref'] for row in form.rows)
    assert any('release_II.xlsx' in finding for finding in form.assessment.findings)
    assert counters.issue_id == SME_DAY
    region = {r['metric']: r for r in counters.rows if r['subject'] == '71'}
    assert {key: row['value'] for key, row in region.items()} == {
        'cnt_total': 55964, 'cnt_ul_total': 14930, 'cnt_ip_total': 41034,
        'cnt_ul_micro': 13169, 'cnt_ul_mini': 1598, 'cnt_ul_normal': 163,
        'cnt_ip_micro': 40739, 'cnt_ip_mini': 280, 'cnt_ip_normal': 15,
    }
    assert all(r['period'] == SME_DAY and '#json:' in r['evidence_ref'] for r in region.values())


@pytest.mark.parametrize('layout,day,indicator', [
    ('C2', '2022-01-01', 'c09'), ('C3', LEGAL_DAY, 'c08'),
])
def test_raw_workbook_preserves_dated_bankruptcy_column(layout, day, indicator):
    value = Material(workbook(layout), source_id=LEGAL)
    with StrategyBox() as box:
        data = invoke(box, 'operation.series.extract_any',
                      {'material': value, 'issue': {'as_of': day}}, LEGAL, format='xlsx')['dataset']
    row, = [r for r in data.rows if r['region_code'] == '01'
            and r['source_legal_kind'] == '1000' and r['source_indicator'] == indicator]
    assert (row['period'], row['value']) == (day, 1)
    assert 'sheet=1000&cell=D18' in row['evidence_ref']


def test_unknown_column_is_not_accepted_as_a_reviewed_indicator():
    with StrategyBox() as box:
        with box.invoke('operation.series.extract_any', target=LEGAL, parameters={'format': 'xlsx'},
                        inputs={'material': Material(workbook('unknown'), source_id=LEGAL),
                                'issue': {'as_of': LEGAL_DAY}}) as result:
            assert result.outcome == 'failed', result.diagnostics


@pytest.mark.parametrize('target,day,body,table', [
    (SME, SME_DAY, WIDE_SME, 'counters'), (LEGAL, LEGAL_DAY, WIDE_LEGAL, 'legal-entities'),
])
def test_detached_regional_csv_has_insufficient_native_evidence(tmp_path, target, day, body, table):
    # The regional importer accepts a wider range of evidence than source replay.
    assert _fns(target, date.fromisoformat(day), body) == (1, ())
    with DataSpace.open(tmp_path, mode='offline') as space:
        ref, = space.capture(target, day, role='records', members={table + '/part-0001.csv': body})
        assert space.read(ref) == body
        assert not record_eligible(space, ref, target)
        assert not space.inventory(target)
        assert space.preflight('build', target=target, issue=day, output='records').counts == {'missing': 1}


def test_managed_wiki_with_records_forbidden_uses_a_transient_producer(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        bound = space.preflight('build', target=SME, issue=SME_DAY, output='wiki',
                                material=sme_json(), forbid=('records', 'originals'))
        graph, = bound.resolutions
        stages = [step.kind for step in graph.steps]
        assert 'save_product' in stages and 'extract' in stages
        assert 'save_records' not in stages and 'save_original' not in stages
        assert not space.store.list()


def test_parsed_register_to_detached_group_with_bound_validator():
    from .qualified_fixture import complete_sme

    body = Material(complete_sme(), 'application/json', SME)
    with StrategyBox() as box:
        parsed = invoke(box, 'operation.series.extract_any', {
            'material': body, 'issue': {'as_of': SME_DAY}}, SME, format='json')['dataset']
        inputs = {'dataset': parsed, 'profile': 'R3'}
        table = invoke(box, 'command.records.validate', inputs, SME)['dataset']
        assert {row['member'] for row in table.rows} == {'M02', 'M04', 'M05', 'M06'}
        sealed = invoke(box, 'operation.records.encode', inputs, SME)['group']
        assert sealed['descriptor']['source_identity'] == table.identity
        recovered = invoke(box, 'operation.records.open', {
            'material': Material(sealed['data'], 'text/csv', SME, charset='utf-8'),
            'claim': sealed['descriptor'], 'profile': 'R3', 'selection': table.coverage.scope}, SME)
        assert recovered['dataset'] == table
        assert recovered['assessment'].complete
