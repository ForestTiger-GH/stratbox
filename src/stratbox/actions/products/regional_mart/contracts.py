"""Regional product identities shared by the action pilot and managed period editions."""

PRODUCT_ID = 'regional_mart'
PROFILE_ID = 'regional-mart-pilot-1'
ROLES = ('monthly', 'quarterly', 'annual')
XLSX = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
PREPARED_SCHEMA = 'regional-observations-v1'
INDEX_NAME = 'regional-mart-index.json'
BOOK_NAMES = {
    'monthly': 'Региональные_данные_по_месяцам.xlsx',
    'quarterly': 'Региональные_данные_по_кварталам.xlsx',
    'annual': 'Региональные_данные_по_годам.xlsx',
}
TOC = 'Оглавление'


PERIOD_PROFILES = ('ru-core', 'ru-core-escrow', 'ru-macro')
DEFAULT_PROFILE = 'ru-macro'


def regional_route(profile):
    """Select an implementation explicitly before inspecting or requesting materials."""
    if profile == PROFILE_ID:
        return 'pilot'
    if profile in PERIOD_PROFILES:
        return 'periods'
    raise ValueError('Unknown regional profile. Choose regional-mart-pilot-1, ru-core, ru-core-escrow or ru-macro.')
