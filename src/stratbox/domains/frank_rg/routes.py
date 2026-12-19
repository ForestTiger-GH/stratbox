"""Delivered-report families share a feed, not one undifferentiated file slot."""
from stratbox.shared.data.space.source_profiles import SourceProfile
from stratbox.shared.data.space.routes import AssetBinding, SourceCollection
from stratbox.domains.frank_rg.common.delivery import DELIVERED_REPORTS


def _report(series, slot, partition):
    # The inventory distinguishes physical entries by series ID. A local
    # acquisition request for that series may refer to its item as "main".
    return AssetBinding(DELIVERED_REPORTS.id, series, slot, partition, uses=(series,))


COLLECTIONS = (
    SourceCollection('russia/surveys/frank-rg/express', (
        _report('frg.express.issuance', 'issuance', 'day'),
        _report('frg.express.issuance_cards', 'issuance-cards', 'day'),
        _report('frg.express.issuance_weekly', 'issuance-weekly', 'native'),
        _report('frg.express.passives', 'passives', 'day'),
        _report('frg.express.portfolios', 'portfolios', 'day'),
    ), profile=SourceProfile('express', requires=('table_rules',), local_only=True)),
    SourceCollection('russia/surveys/frank-rg/rbm', (
        _report('frg.rbm.portfolios_q', 'portfolios-q', 'day'),
        _report('frg.rbm.volumes_cards_q', 'volumes-cards-q', 'day'),
        _report('frg.rbm.volumes_q', 'volumes-q', 'day'),
    ), profile=SourceProfile('rbm', requires=('table_rules',), local_only=True)),
    SourceCollection('russia/surveys/frank-rg/regional', (
        _report('frg.regional.issuance', 'issuance', 'day'),
        _report('frg.regional.issuance_cards', 'issuance-cards', 'day'),
        _report('frg.regional.issuance_mortgage', 'issuance-mortgage', 'day'),
        _report('frg.regional.portfolios', 'portfolios', 'day'),
        _report('frg.regional.portfolios_mortgage', 'portfolios-mortgage', 'day'),
    ), profile=SourceProfile('regional', requires=('table_rules',), local_only=True)),
    SourceCollection('russia/surveys/frank-rg/special', (
        _report('frg.special.mortgage_refinancing', 'mortgage-refinancing', 'day'),
    ), profile=SourceProfile('special', requires=('table_rules',), local_only=True)),
)
