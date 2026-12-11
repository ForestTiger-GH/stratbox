"""Paths in a versioned prepared-input root."""

from pathlib import PurePosixPath
import re


def identifier(value: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]{0,127}', value):
        raise ValueError('Invalid prepared-input identifier.')
    return value


def relative_path(value: str) -> str:
    if not isinstance(value, str) or len(value) > 1024:
        raise ValueError('Invalid prepared-input path.')
    path = PurePosixPath(value)
    if str(path) != value or not path.parts or path.is_absolute():
        raise ValueError('Invalid prepared-input path.')
    for part in path.parts:
        identifier(part)
    return value


class DataLayout:
    version = 1
    declaration = 'catalog/layout.json'
    current = 'catalog/current.json'

    @staticmethod
    def snapshot_path(snapshot_id: str) -> str:
        return f'catalog/snapshots/{identifier(snapshot_id)}.json'

    @staticmethod
    def asset_path(representation: str, value: str) -> str:
        path = relative_path(value)
        root = {'original': 'originals', 'dataset': 'datasets', 'reference': 'references'}
        if representation not in root or not path.startswith(root[representation] + '/'):
            raise ValueError('Asset path is outside its representation directory.')
        return path
