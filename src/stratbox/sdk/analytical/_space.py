"""Publish typed analytical outputs through the enclosing data space."""
from __future__ import annotations

import csv
from pathlib import Path
from tempfile import TemporaryDirectory

from stratbox.core.materials.access import physical_material
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef, Material

from ._retained import _unavailable_reason


class AnalyticalCapture:
    """Collect just this run's admitted members, independent of delivery choices."""

    def __init__(self, context, space):
        self.context = context
        self.space = space
        self._selection = {}

    @property
    def selection(self):
        return tuple(self._selection[key] for key in sorted(self._selection))

    def select(self, ref):
        """Include an existing verified member without creating a new revision."""
        self.space.store.path(ref)
        self._selection[ref.key] = ref

    def _checked(self, reference):
        carrier = physical_material(reference)
        if isinstance(carrier, Material):
            return carrier.data
        if not isinstance(carrier, ImmutableMaterialRef):
            raise ValueError('A staged or unresolved material cannot anchor a data space publication.')
        reason = _unavailable_reason(self.context.box, self.context.store, carrier)
        if reason:
            raise ValueError(f'Cannot publish retained material: {reason}')
        return self.context.store.checked_file_path(carrier.location)

    def _capture(self, target, issue, payload, *, selected=True, **options):
        with self.context.phase('delivery'):
            refs = self.space.capture(target, issue, payload, **options)
        if not refs:
            raise ValueError('No confirmed data space members were returned.')
        if selected:
            self._selection.update({ref.key: ref for ref in refs})
        return refs

    def original(self, target, issue, material, filename, *, asset_id=None, metadata=None,
                 selected=True):
        return self._capture(target, issue, self._checked(material), filename=filename, asset_id=asset_id,
            metadata={**(metadata or {}), 'source_sha256': material.identity.sha256}, selected=selected)[0]

    def group(self, target, issue, members, *, asset_id, role, source, metadata=None, basis=None):
        """Check each retained reference before submitting an indivisible group."""
        checked = {name: self._checked(value) for name, value in members.items()}
        expected = {name: value.identity.sha256 for name, value in members.items()}
        return self._capture(target, issue, None, role=role, members=checked, asset_id=asset_id, basis=basis,
            metadata={**(metadata or {}), 'source_sha256': source.identity.sha256,
                      'member_sha256': expected})

    def records(self, target, issue, dataset, accepted, *, source_sha256, parent=None,
                asset_id=None, metadata=None):
        """Serialize one source's rows, prior to history, alignment and calculation."""
        from .._space_sources_tables import _field, record_rows, record_schema, record_table

        if dataset.source_id != target or dataset.issue_id != issue:
            raise ValueError('Source records must identify the selected series and issue.')
        rows = record_rows(dataset)
        if not rows:
            return ()
        table = record_table(target)
        columns = sorted({key for row in rows for key in row})
        source_name = getattr(parent, 'metadata', {}).get('filename')
        # Both freshly accepted and hydrated datasets already carry the canonical
        # fingerprint. Re-encoding a large history here would scan every cell again.
        meta = record_schema(dataset, source_name, source_sha256, columns, identity=accepted.value_identity,
                             row_count=len(rows))
        meta.update(metadata or {})
        with TemporaryDirectory(dir=self.context.workspace, prefix='records-') as directory:
            part = Path(directory) / 'part-0001.csv'
            with part.open('w', encoding='utf-8', newline='') as stream:
                writer = csv.writer(stream, lineterminator='\n')
                writer.writerow(columns)
                for index, row in enumerate(rows):
                    if not index % 4096 and self.context._progress is not None:
                        self.context._progress.check()
                    writer.writerow(_field(row.get(key)) for key in columns)
            return self._capture(target, issue, None, role='records', asset_id=asset_id, parent=parent,
                members={f'{table}/part-0001.csv': part},
                metadata=meta, basis=fingerprint((meta['schema'], meta['identity'])))
