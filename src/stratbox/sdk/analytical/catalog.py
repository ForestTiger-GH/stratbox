"""Lazy, finite analytical job routes shared by planning and execution."""
from importlib import import_module
from types import MappingProxyType

_TASKS = MappingProxyType({
    'frank_rg': 'stratbox.sdk.analytical.frank_directory',
    'cbr_originals': 'stratbox.sdk.analytical.originals',
    'escrow_history': 'stratbox.sdk.analytical.history.escrow',
    'industry_apk': 'stratbox.sdk.analytical.history.industry',
    'kep2': 'stratbox.sdk.analytical.kep2',
    'dbf_csv': 'stratbox.sdk.analytical.forms.exports',
    'banking_forms': 'stratbox.sdk.analytical.forms.banking',
    'regional_mart': 'stratbox.sdk.analytical.regional.pilot',
})


def resolve_task(task):
    return import_module(_TASKS[task]).run
