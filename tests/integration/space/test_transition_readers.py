"""Independent witnesses for the retained source and task contracts."""
from datetime import date
from decimal import Decimal
from hashlib import sha256
import json

import pytest

from stratbox.actions.catalog import catalog_snapshot
from stratbox.actions.catalog.selection import source_records
from stratbox.core.commands.space_readers import open_records
from stratbox.core.formats.dbf_restore import restore_pair
from stratbox.sdk import DataSpace
from stratbox.sdk.analytical.catalog import TASKS, normalize_task
from stratbox.sdk.analytical.machine import analytical_task_catalog
from stratbox.sdk.analytical.workspace import AnalyticalWorkspace
from stratbox.sdk.space.acquisition.records import read_records, records_dataset, record_eligible
from stratbox.sdk.space.acquisition.writer import _stage, write_records
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.space.observation_csv import SCHEMA, WRITER
from stratbox.shared.data.space.source_profiles import source_profile
from stratbox.shared.errors import StratboxValueError


def _inputs(tmp_path, rows):
    part = tmp_path / 'part.csv'
    descriptor = _stage(iter(rows), part, (), None)
    pins = dict(schema=SCHEMA, issue='2026-04-01', source_sha256='1' * 64)
    material = Material(part.read_bytes(), 'text/csv', 'source', metadata=pins)
    claim = dict(pins, **descriptor, sha256=material.identity.sha256, target='source',
                 writer=WRITER, max_rows=5, limit=1)
    return dict(material=material, claim=claim)


def test_typed_page_preserves_null_and_lexical_and_rejects_late_failure(tmp_path):
    values = ({'subject': '007', 'amount': Decimal('1.50'), 'dimension': None,
               'date': date(2026, 4, 1), 'raw_token': '0001.50'},
              {'subject': '008', 'amount': Decimal('0.00'), 'raw_token': '',
               'dimensions': (('section', 'business'),)})
    inputs = _inputs(tmp_path, values)
    selected = open_records(inputs, {}, None)
    assert selected['rows'] == values[:1]
    assert selected['evidence']['verified_rows'] == 2
    inputs['claim']['offset'] = 1
    row, = open_records(inputs, {}, None)['rows']
    assert row['raw_token'] == '' and 'dimension' not in row
    assert dict(row['dimensions']) == {'section': 'business'}
    inputs['claim'].update(offset=0, row_count=1)
    with pytest.raises(StratboxValueError):
        open_records(inputs, {}, None)


def test_nonrewindable_input_spool_is_bounded_and_cancelled(tmp_path):
    def events():
        yield dict(raw_token='yes')
        yield dict(second=1)

    class Stop:
        def check(self):
            raise RuntimeError('cancelled')

    with pytest.raises(ValueError, match='spool_limit'):
        _stage(events(), tmp_path / 'out.csv', (), None, spool_limit=1)
    with pytest.raises(RuntimeError, match='cancelled'):
        _stage(events(), tmp_path / 'out.csv', (), Stop())
    assert not list(tmp_path.iterdir())


def test_qualified_generic_roundtrip_binds_interpretation_and_source(tmp_path):
    target, issue = 'fns.sme', '2026-11-10'
    rows = ({'subject': '007', 'value': Decimal('1.50'), 'raw_token': '01.50',
             'dimensions': (('section', 'a'),), 'period': ('2026-11-01', '2026-11-10')},)
    dataset = SourceDataset(target, rows, issue_id=issue, assessment=Assessment('complete'))
    with DataSpace.open(tmp_path, mode='offline') as space:
        route = space.routes.resolve(target)
        ref, = write_records(space, space.capture, route, issue, dataset,
                             source_sha256=sha256(b'known').hexdigest())
        assert record_eligible(space, ref, target)
        assert not record_eligible(space, ref, target, {'other': 1})
        assert not record_eligible(space, ref, 'fns.1yur')
        assert records_dataset(space, ref).identity == dataset.identity
        assert read_records(space, ref)[0]['raw_token'] == '01.50'


def test_dbf_companion_cannot_be_substituted(tmp_path):
    from tests.integration.standard_routes.test_selected_cbr_forms import form_archive
    target, issue = 'cbr.reporting_forms.f101', '2026-04-01'
    with DataSpace.open(tmp_path, mode='offline') as space:
        source = space.incoming(target) / '101-20260401.zip'
        source.write_bytes(form_archive())
        result = space.run('scenario.series.refresh', target=target, issue=issue)
        raw, companion = result.technical_refs
        route = space.routes.resolve(target)
        pins = dict(target=target, issue=issue, asset_id=route.asset_id, member=raw.member,
                    publication_id=route.publication_id, source_sha256=raw.metadata['source_sha256'],
                    csv_sha256=raw.sha256, companion_sha256=companion.sha256)
        body = Material(space.read(raw), 'text/csv', target)
        sidecar = Material(space.read(companion), 'application/json', target)
        assert restore_pair(body, sidecar, pins).decoded_identity
        with pytest.raises(StratboxValueError):
            restore_pair(body, Material(sidecar.data + b' ', 'application/json', target), pins)
        with pytest.raises(StratboxValueError):
            restore_pair(body, sidecar, dict(pins, issue='2026-01-01'))


def test_source_profiles_preserve_physical_placement_for_every_route():
    catalog = catalog_snapshot()
    records = source_records(catalog.domains)
    placed = {r.target for r in catalog.routes.entries}
    assert placed <= records.keys()
    assert records.keys() - placed == {'mineconomy.socioeconomic_forecasts',
                                       'jpmorgan.global_research', 'domrf.analytics_archive'}
    assert sum(kind == 'series' for kind, _ in records.values()) == 98
    assert sum(kind == 'feed' for kind, _ in records.values()) == 11
    for route in (*catalog.routes.entries, *catalog.routes.numbered):
        profile = source_profile(route)
        assert profile.family != 'unbound'
        assert (profile.reader is None) == (records[route.target][0] == 'feed')
        if route.target == 'moex.trading_results':
            for rejected in ('originals', 'records', 'technical'):
                with pytest.raises(ValueError, match='Only readable releases'):
                    route.for_purpose(rejected)
        else:
            assert source_profile(route.for_purpose('records')) == profile
        assert 'profile' not in route.descriptor()
    assert not source_profile(catalog.routes.resolve('cbr.reporting_forms.f134')).calculable
    assert not source_profile(catalog.routes.resolve('cbr.reporting_forms.f803')).calculable
    assert source_profile(catalog.routes.resolve('cbr.service_network.bank_offices')).temporal == 'live_only'
    assert source_profile(catalog.routes.resolve('frg.express.issuance')).local_only


def test_task_projection_and_policy_use_selected_profile(tmp_path):
    projected = {p['id']: p for p in analytical_task_catalog()}
    assert len(projected) == len(TASKS) == 8
    for name, spec in TASKS.items():
        assert projected[name]['managed']['parameters'].keys() == spec.defaults.keys()
        assert projected[name]['output'] == spec.output
        json.dumps(projected[name])
    options = dict(formats=['csv', 'xlsx'])
    normalize_task('kep2', options)
    assert options['formats'] == ('csv', 'xlsx')
    with pytest.raises(ValueError):
        normalize_task('kep2', dict(formats=('csv', 'csv')))
    with pytest.raises(ValueError):
        normalize_task('banking_forms', dict(form_codes=('134',)))
    with pytest.raises(ValueError):
        normalize_task('frank_rg', dict(cleanup_mode='delete'))
    with DataSpace.open(tmp_path / 'space', mode='offline') as space:
        workspace = AnalyticalWorkspace(tmp_path / 'jobs', output_root=tmp_path / 'out', space=space)
        with workspace._profile(tmp_path / 'profile', ()) as selected:
            assert selected.box.snapshot is space._catalog
