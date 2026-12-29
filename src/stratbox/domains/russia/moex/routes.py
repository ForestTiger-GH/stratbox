"""Only the verified, readable release enters a managed data collection."""
from stratbox.domains.russia.moex.common.publications import FEED
from stratbox.shared.data.space.routes import AssetBinding, SourceCollection
from stratbox.shared.data.space.source_profiles import SourceProfile

COLLECTIONS = (
    SourceCollection('russia/surveys/moex-exchange/trading-results',
        (AssetBinding(FEED, 'main', 'release', 'native', entry_role='readables'),),
        profile=SourceProfile('trading-results', reader=None, calculable=False)),
)
