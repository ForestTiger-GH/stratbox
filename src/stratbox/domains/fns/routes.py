"""Declared FNS material slots, independent of delivery channel."""
from stratbox.shared.data.space.routes import AssetBinding, SourceCollection

COLLECTIONS = (
    SourceCollection('russia/authorities/fns/sme', (
        AssetBinding('fns.sme', 'statistics', 'statistics', 'day'),
    )),
    SourceCollection('russia/authorities/fns/1yur', (
        AssetBinding('fns.1yur', 'main', 'main', 'day'),
    )),
)
