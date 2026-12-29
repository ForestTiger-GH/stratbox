"""Contract coverage for portable material placement."""
from dataclasses import replace
import json

import pytest

from stratbox.actions.catalog import catalog_snapshot, DomainCatalog, load_domains
from stratbox.actions.catalog.routes import compile_routes
from stratbox.shared.data.space.routes import AssetBinding, SourceCollection


def test_standard_series_feeds_and_product_placements_are_complete():
    snapshot = catalog_snapshot()
    routes = snapshot.routes
    assert len(routes.by_prefix) == 27
    series = {s for d in snapshot.domains.domains.values() for s in d.series}
    feeds = {f for d in snapshot.domains.domains.values() for f in d.common.get('publications', {})}
    assert len(series) == 98
    assert len(feeds) == 11
    bulletin = routes.resolve('rosstat.population_municipalities')
    operational = routes.resolve('rosstat.population_operational')
    assert bulletin.prefix == operational.prefix
    assert (bulletin.slot, operational.slot) == ('population-workbook', 'population-operational')
    assert set(bulletin.formats) == {'xlsx', 'zip', 'rar'}
    assert operational.formats == ('xlsx',)
    observed = {feed for feed in feeds if snapshot.domains.get(feed).purpose == 'observation_only'}
    assert observed == {'mineconomy.socioeconomic_forecasts', 'domrf.analytics_archive', 'jpmorgan.global_research'}
    assert {route.target for route in routes.entries} == series | (feeds - observed)
    assert routes.resolve('moex.trading_results').entry_role == 'readables'
    assert {routes.resolve(target).target for target in series} == series
    assert set(routes.products) == {product.id for product in snapshot.domains.products()}
    assert len(set(routes.products.values())) == 14
    assert len(routes.products.keys() - snapshot.domains.neutral_products.keys()) == 12
    assert routes.products['regional.stationary_offices_per_100k.table'] == 'office-density'
    assert routes.products['regional_mart'] == 'regional-mart'
    assert routes.products['fns.sme.regional'] == 'fns-sme-regional'
    assert routes.products['cbr.forms.workbook'] == 'banking-forms'
    assert routes.resolve('cbr.service_network.bank_offices').entry_role == 'records'
    assert routes.resolve('cbr.service_network.bank_offices', purpose='source-file').entry_role == 'originals'
    assert routes.resolve('cbr.external_debt.debt_cur-mat_new').slot == 'debt-cur-mat-new'
    assert routes.resolve('minfin.nwf.volume').slot == 'volume-report'
    assert routes.resolve('frg.express.issuance').prefix == 'russia/surveys/frank-rg/express'
    assert routes.resolve('frg.express.issuance_weekly').partition == 'native'


def test_shared_physical_material_has_one_address_and_distinct_purposes():
    routes = catalog_snapshot().routes
    feed = 'cbr.reporting_forms.publications'
    source = routes.resolve('cbr.reporting_forms.f101', 'main')
    assert source == routes.resolve('cbr.reporting_forms.f101')
    assert source == replace(routes.resolve(feed, 'form-0409101'), target=source.target, aliases=('main',))
    assert source.publication_id == feed
    assert source.entry_role == 'originals'
    assert routes.resolve(feed, 'form-0409101', purpose='dbf_csv').entry_role == 'technical'
    assert routes.resolve(source.target, purpose='source-observations').entry_role == 'records'
    # Forms outside the reviewed numerical set remain valid physical publications.
    assert routes.resolve(feed, 'form-0409099', purpose='dbf-to-csv').slot == 'form-0409099'
    with pytest.raises(ValueError):
        routes.resolve(feed)
    with pytest.raises(ValueError):
        routes.resolve('cbr.reporting_forms.f101', 'form-0409102')
    with pytest.raises(ValueError):
        routes.resolve(feed, 'form-04090990')
    with pytest.raises(ValueError):
        routes.resolve('fns.sme', purpose='dbf_csv')


def test_adjacent_report_attachments_never_alias_the_series():
    routes = catalog_snapshot().routes
    series = routes.resolve('rosstat.short_term_indicators')
    assert series.asset_id == 'main_workbook'
    assert series.partition == 'month'
    assert routes.resolve(series.publication_id, 'main_workbook').slot == series.slot
    assert routes.resolve(series.publication_id, 'historical_workbook').slot == 'historical-workbook'
    assert routes.resolve(series.publication_id, 'annex_17').slot == 'annex-17'
    for asset in ('annex_001', 'annex_1234', 'annex_../1', 'annex_²'):
        with pytest.raises(ValueError):
            routes.resolve(series.publication_id, asset)
    with pytest.raises(ValueError):
        routes.resolve(series.target, 'tables')


def test_routes_are_snapshot_scoped_stable_and_immutable():
    snapshot = catalog_snapshot()
    routes = snapshot.routes
    with pytest.raises(TypeError):
        routes.products['regional_mart'] = 'another'
    copy = routes.manifest()
    assert json.loads(json.dumps(copy)) == copy
    copy['entries'][0].clear()
    assert routes.manifest()['entries'][0]['prefix']
    reverse = compile_routes(load_domains(tuple(reversed(snapshot.domains.domains))))
    assert routes.manifest() == reverse.manifest()
    selected = catalog_snapshot(domains=load_domains(('fns',)))
    with pytest.raises(ValueError):
        selected.routes.resolve('cbr.funding.dep_corp')
    fns = selected.domains.domains['fns']
    collections = list(fns.collections)
    collections[0] = replace(collections[0], prefix='world/authorities/institute/sample')
    changed = replace(fns, collections=collections)
    altered = catalog_snapshot(domains=replace(selected.domains, domains={'fns': changed}))
    assert selected.identity != altered.identity
    assert selected.routes.digest != altered.routes.digest
    assert altered.domains.domains['fns'].rules == fns.rules


def test_unmanaged_extensions_are_allowed_and_registered_collections_fail_closed():
    fns = load_domains(('fns',)).domains['fns']
    unmanaged = replace(fns, collections=())
    with pytest.raises(ValueError):
        compile_routes(DomainCatalog({'fns': unmanaged})).resolve('fns.1yur')
    first, second = fns.collections
    for invalid in (
        (first,),
        (first, replace(second, prefix=first.prefix)),
        (first, replace(second, assets=(replace(second.assets[0], publication_id='foreign'),))),
        (replace(first, assets=(first.assets[0], replace(second.assets[0], slot=first.assets[0].slot))),),
    ):
        with pytest.raises(ValueError):
            compile_routes(DomainCatalog({'fns': replace(fns, collections=invalid)}))
    products = dict(fns.products)
    products['fns.sme.regional'] = replace(products['fns.sme.regional'], placement='fns-1yur-regional')
    with pytest.raises(ValueError):
        compile_routes(DomainCatalog({'fns': replace(fns, products=products)}))


@pytest.mark.parametrize('bad_token', ('', '..', 'incoming', 'aux', 'con', 'UPPER', 'bad/file', 'a' * 49))
def test_nonportable_or_reserved_slots_are_rejected(bad_token):
    with pytest.raises(ValueError):
        AssetBinding('x', 'y', bad_token, 'day')
    with pytest.raises(ValueError):
        SourceCollection('russia/authorities/agency/' + bad_token, (AssetBinding('x', 'y', 'main', 'day'),))
