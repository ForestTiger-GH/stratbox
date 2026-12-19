"""Declared FNS material slots, independent of delivery channel."""
from stratbox.shared.data.space.source_profiles import SourceProfile
from stratbox.shared.data.space.routes import AssetBinding, SourceCollection

COLLECTIONS = (
    SourceCollection('russia/authorities/fns/sme', (
        AssetBinding('fns.sme', 'statistics', 'statistics', 'day'),
    ), profile=SourceProfile('sme', table='counters')),
    SourceCollection('russia/authorities/fns/1yur', (
        AssetBinding('fns.1yur', 'main', 'main', 'day'),
    ), profile=SourceProfile('legal', table='legal-entities')),
)
