"""Permanent slots for rolling attachments with independent discovery keys."""
from stratbox.shared.data.space.source_profiles import SourceProfile
from stratbox.shared.data.space.routes import AssetBinding, SourceCollection
from stratbox.domains.minfin.common.publications import (
    FEDERAL_ASSETS, CONSOLIDATED_ASSETS, REGIONAL_ASSETS, FUND_ASSETS,
)

_SLOTS = {
    'annex3_monthly': 'annex3-monthly',
    'annex3_quarterly': 'annex3-quarterly',
    'annex3_annual': 'annex3-annual',
    'annex8_monthly': 'annex8-monthly',
    'annex8_quarterly': 'annex8-quarterly',
    'annex8_annual': 'annex8-annual',
    'annex6_monthly': 'annex6-monthly',
    'annex6_quarterly': 'annex6-quarterly',
    'annex6_annual': 'annex6-annual',
    'movement_workbook': 'movement-workbook',
    'volume_report': 'volume-report',
    'preferred_shares': 'preferred-shares',
    'veb_deposits': 'veb-deposits',
}


def _collection(name, attachments):
    return SourceCollection('russia/authorities/minfin/' + name, tuple(
        AssetBinding(asset.source_id, asset.asset_id, _SLOTS[asset.asset_id], 'rolling',
                     profile=SourceProfile(name, requires=('fields', 'required_text'))
                     if asset.format in {'doc', 'docx'} else None)
        for asset in attachments), profile=SourceProfile(name))


COLLECTIONS = (
    _collection('fedbud', FEDERAL_ASSETS),
    _collection('conbud', CONSOLIDATED_ASSETS),
    _collection('subbud', REGIONAL_ASSETS),
    _collection('nwf', FUND_ASSETS),
)
