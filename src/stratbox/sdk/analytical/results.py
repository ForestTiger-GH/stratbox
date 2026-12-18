"""Verified deliveries of one analytical task."""
from __future__ import annotations
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from stratbox.sdk.analytical.execution.run_state import output_path
from stratbox.sdk._artifacts import _path_matches


@dataclass(frozen=True)
class AnalyticalResult:
    output_dir: Path
    manifest: Mapping[str, object]
    selection: tuple = ()

    @property
    def manifest_path(self):
        return self.output_dir / 'manifest.json'

    @property
    def outcome(self):
        return self.manifest['outcome']['execution']

    def _verified_files(self, role):
        for item in self.manifest['artifacts']:
            if item['delivery'] != 'confirmed' or role is not None and item['role'] != role:
                continue
            try:
                path = output_path(self.output_dir, item['name'])
            except ValueError:
                continue
            if _path_matches(path, item):
                yield item['role'], path

    def files(self, *, role='result'):
        """Return verified, currently available deliveries with the selected role."""
        return tuple(path for _, path in self._verified_files(role))

    def downloads(self):
        """Return the primary package or books available to the caller."""
        return self.files() or self.files(role='workbook')

    def presentation(self) -> tuple[tuple[Path, ...], tuple[Path, ...]]:
        """Return all available files and the primary downloads after one verification pass."""
        verified = tuple(self._verified_files(None))
        primary = tuple(path for role, path in verified if role == 'result')
        return (tuple(path for _, path in verified),
                primary or tuple(path for role, path in verified if role == 'workbook'))
