"""Bind each reviewed consumer to a specific asset of a Rosstat release."""
from stratbox.shared.data.space.source_profiles import SourceProfile
from stratbox.shared.data.space.routes import AssetBinding, SourceCollection
from stratbox.domains.russia.rosstat.common.publications import (
    RUSSIA, REGIONS, KEP2_PUBLICATION, POPULATION_PUBLICATION, OPERATIONAL_PUBLICATION,
)

_SLOTS = {
    'report': 'report',
    'tables': 'tables',
    'historical_tables': 'historical-tables',
    'historical_archive': 'historical-archive',
    'regional_archive': 'regional-archive',
    'main_workbook': 'main-workbook',
    'historical_workbook': 'historical-workbook',
    'population_workbook': 'population-workbook',
}


def _family(code, publication, consumer=None):
    rule = publication.settings.issue_rule
    partition = {'annual': 'year', 'monthly': 'month'}[rule.issue_style]
    primary = rule.primary_asset_id
    assets = {primary, *(asset for _, asset in rule.named_assets)}
    bindings = tuple(AssetBinding(publication.id, asset, _SLOTS[asset], partition,
                                  (consumer,) if consumer and asset == primary else ())
                     for asset in sorted(assets))
    numbered = AssetBinding(publication.id, 'annex_', 'annex-', partition, digits=-3)
    if publication is POPULATION_PUBLICATION:
        bindings += (AssetBinding(OPERATIONAL_PUBLICATION.id, 'population_operational',
            'population-operational', 'year', ('rosstat.population_operational',)),)
    profiles = {
        'socioeconomic-russia': SourceProfile('national_pdf', reader=None, calculable=False),
        'socioeconomic-regions': SourceProfile('regional_industry'),
        'short-term-indicators': SourceProfile('kep2', table='indicators'),
        'population-municipalities': SourceProfile('population', 'rosstat.population.regions.compact', 'regions'),
    }
    return SourceCollection('russia/authorities/rosstat/' + code, (*bindings, numbered), profiles[code])


COLLECTIONS = (
    _family('socioeconomic-russia', RUSSIA),
    _family('socioeconomic-regions', REGIONS, 'rosstat.socioeconomic_regions.industrial_production'),
    _family('short-term-indicators', KEP2_PUBLICATION, 'rosstat.short_term_indicators'),
    _family('population-municipalities', POPULATION_PUBLICATION, 'rosstat.population_municipalities'),
)
