"""Coverage, retrospective editions and independent publisher retries."""
from contextlib import closing
from datetime import date
import json

from openpyxl import load_workbook
import pytest

from stratbox.actions.products.regional_mart.periods.assembly import _prepared
from stratbox.actions.products.regional_mart.periods.catalog import ESCROW, INDUSTRY, POPULATION
from stratbox.actions.products.regional_mart.periods.evidence import Matrix, Source, UnsupportedLayout
from stratbox.actions.products.regional_mart.contracts import BOOK_NAMES, PREPARED_SCHEMA, TOC
from stratbox.sdk import DataSpace
from stratbox.sdk.notebook import publication_review
from tests.integration.space.test_regional_archive import _write, _SME
from tests.integration.space.test_regional_recovery import _Denied
from tests.integration.standard_routes.test_regional_economy import industrial_archive


def test_retrospective_edition_uses_reviewed_archive_without_extending_axis(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        (space.incoming(INDUSTRY) / 'info-stat-06-2026.zip').write_bytes(industrial_archive())
        options = dict(prepare='local', date_to='2026-01-31', as_of='2026-12-17')
        preview = space.preflight('regional_mart', **options)
        assert any(it.target == INDUSTRY and it.action == 'admit' for it in preview.items)
        result = space.run('regional_mart', **options)
        assert INDUSTRY not in result.manifest['missing']
        assert result.manifest['dates']['monthly'][-1] == '2026-01-31'
        path = next(p for p in result.downloads() if p.name == BOOK_NAMES['monthly'])
        with closing(load_workbook(path, read_only=True)) as book:
            assert book['ИПП_кПредМес']['BX9'].value == 101
        replay = space.run('regional_mart', snapshot_id=result.snapshot_id)
        assert replay.downloads() == result.downloads()
        assert any(i.target == INDUSTRY for i in space.preflight(
            'regional_mart', snapshot_id=result.snapshot_id).items)
        for cutoff in ('2026-02-01', '2020-03-01'):
            past = space.run('regional_mart', as_of=cutoff)
            assert not past.original_refs and INDUSTRY not in past.manifest['missing']
            outside = past.manifest['metrics']['acquisition']['out_of_scope']
            assert INDUSTRY in outside
            if cutoff == '2020-03-01':
                assert POPULATION not in outside and POPULATION in past.manifest['missing']


def test_country_only_values_are_supplementary_and_are_not_coverage(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        # R4 holds only subjects. An aggregate requires the two control totals in R5.
        row = _SME.decode().replace('31,Белгородская область', ',Российская Федерация')
        row = row.replace('ip_medium', 'ip_medium,ul_total,ip_total').replace(
            ',6,1,1,1,1,1,1', ',6,1,1,1,1,1,1,3,3')
        _write(tmp_path / 'regional-archive/2025-12-10_SME-REG.csv', row.encode())
        result = space.run('regional_mart', as_of='2026-01-10')
        assert result.outcome == 'partial'
        counts = result.manifest['metrics']['books']['annual']
        assert counts['values'] == counts['supplementary'] > 0
        assert counts['satisfied'] == counts['sheets_in_scope'] == 0
        assert counts['empty_sheets'] + counts['sheets_with_data'] == 91
        coverage = json.loads(space.read(next(r for r in result.product_refs if r.member == 'coverage.json')))
        cell = coverage['coverage']['annual']['fns.sme.cnt_total']
        assert cell['latest'] == '2025-12-31' and cell['latest_in_scope'] == ''
        with closing(load_workbook(result.downloads()[-1], read_only=True)) as book:
            assert book[TOC]['B5'].value.startswith('0 / ')
            assert book[TOC]['G7'].value == 'Пропуски'
        assert any('supplementary' in line for line in publication_review(result.manifest))


def test_targeted_retry_does_not_drop_local_evidence_or_relax_policy(tmp_path):
    http = _Denied({})
    target = 'cbr.funding.funds_org'
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        _write(tmp_path / 'regional-archive/2025-12-10_SME-REG.csv', _SME)
        for invalid in ([], [target, target], [target, 'bad'], target):
            with pytest.raises(ValueError, match='network_targets'):
                space.preflight('regional_mart', network_targets=invalid)
        plan = space.prepare('regional_mart', network_targets=[target, 'fns.sme'], as_of='2026-12-17')
        preview = space.preflight(plan)
        assert {it.target for it in preview.items if it.action == 'fetch'} == {target}
        result = space.run(plan)
        assert len(http.requests) == 1 and '02_04_Funds_org' in http.requests[0]
        access = result.manifest['metrics']['acquisition']
        assert access['available_targets'] == ['fns.sme']
        assert access['policy']['fns.sme'] == 'restricted'
        assert access['policy'][ESCROW] == 'unselected'
        assert access['policy'][target] == 'enabled'
        assert space.run('regional_mart', snapshot_id=result.snapshot_id).downloads() == result.downloads()
        assert len(http.requests) == 1


def test_rejected_qualifications_and_pre_calendar_values_cannot_leak(tmp_path):
    path = tmp_path / 'prepared.csv'
    path.write_text('geo_id,metric_id,unit,perimeter_id,value,status,source_coordinate\n'
                    'iso3166-1-alpha2:RU,escrow_balance,rub_million,source-declared,99,observed,A1\n')
    source = Source(ESCROW, PREPARED_SCHEMA, 'records', path.name, '2020-11-01', path, date(2020, 11, 1))
    with closing(Matrix(tmp_path, 'ru-macro', date(2020, 12, 31), 'test', lambda: None)) as matrix:
        matrix.ingest((source,), _prepared)
        assert not matrix.db.execute('SELECT * FROM cells').fetchall()

        def reject(item, sink):
            sink.qualify(kind='rejected')
            raise UnsupportedLayout('regional_flow_header_missing')

        old = Source('cbr.funding.funds_org', 'source-observations.v1', 'records', 'old', 'rolling', path)
        matrix.ingest((old,), reject, isolate_layouts=True)
        assert matrix.rejected[0]['name'] == 'old' and matrix.qualifications == []
        with pytest.raises(UnsupportedLayout):
            matrix.ingest((source,), reject, isolate_layouts=True)
