"""Publication families, carrier formats and safe publisher names."""
from datetime import date
from pathlib import Path
from stratbox.shared.data.materials.carriers import Material
from stratbox.sdk.space.acquisition.sources import asset_filename


SOURCE = 'cbr.project_finance.escrow'
SOURCES = {'debt': 'cbr.corporate_lending.debt_0105a',
    'issuance': 'cbr.corporate_lending.issuance_0104a'}
_PREFIXES = {'debt': '01_05_A_Debt_corp', 'issuance': '01_04_A_New_loans_corp'}


def history_name(ref):
    name = ref.metadata.get('filename')
    if not name or name in {ref.member, ref.metadata['slot'] + '.xlsx'}:
        day = date.fromisoformat(ref.metadata['issue'])
        for family, target in SOURCES.items():
            if target == ref.metadata['target']:
                return f"{_PREFIXES[family]}_{day:%Y%m%d}.xlsx"
        return day.strftime('%d%m%Y') + Path(ref.member).suffix
    if Path(name).name != name or '\\' in name:
        raise ValueError('Unsafe publisher filename.')
    return name


def _history_asset_name(asset):
    if asset.source_id == SOURCE and asset.format == 'html' and asset.metadata.get('discovery') != 'caller_local':
        return asset.issue_id + '.html'
    return asset_filename(asset)


def _history_format(target, name, material=None):
    if target == SOURCE:
        media = (getattr(material, 'media_type', '') or '').partition(';')[0].casefold()
        if media == 'text/html' or (name and str(name).lower().endswith(('.htm', '.html'))):
            return 'html'
        if isinstance(material, Material) and material.data[:256].lstrip().lower().startswith((b'<!doctype html', b'<html')):
            return 'html'
    return 'xlsx'
