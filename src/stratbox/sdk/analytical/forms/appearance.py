"""Identity of the effective workbook preset, independent of other style offers."""
from dataclasses import asdict
from importlib.metadata import PackageNotFoundError, version

from stratbox.sdk._requests import request_digest


def appearance(provider):
    registry = provider.registry()
    name = registry.default_preset_name
    versions = {}
    for package in ('openpyxl', 'XlsxWriter'):
        try:
            versions[package] = version(package)
        except PackageNotFoundError:
            versions[package] = None
    return request_digest(['forms.xlsx', name, asdict(registry.presets[name]), versions])
