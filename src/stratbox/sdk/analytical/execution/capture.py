"""Publish typed analytical outputs through the enclosing data space."""
from __future__ import annotations

import csv
from pathlib import Path
from tempfile import TemporaryDirectory

from stratbox.core.materials.access import physical_material
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef, Material

from stratbox.sdk.analytical._retained import _unavailable_reason


from stratbox.sdk._contracts import CaptureSpace


class AnalyticalCapture:
    """Collect just this run's admitted members, independent of delivery choices."""

    def __init__(self, context, space: CaptureSpace):
        self.context = context
        self.space = space
        self._selection = {}
        self._record_heads = {}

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

    def _records_hit(self, target, issue, asset_id, digest, identity, parent, metadata):
        """Keep exact, verified source observations without serializing every row again."""
        from stratbox.sdk._requests import logical
        if self.space.mode in {'rebuild', 'refresh'}:
            return
        route = self.space.routes.resolve(target, asset_id)
        if route.prefix not in self._record_heads:
            refs = self.space.store.list('records', route.prefix)
            rank = self.space.store.delivery_order(refs)
            heads = {}
            for ref in sorted(refs, key=lambda r: (rank.get(r.key, 0), r.revision, r.build)):
                heads[ref.metadata['slot'], ref.metadata['issue']] = ref
            self._record_heads[route.prefix] = heads
        prior = self._record_heads[route.prefix].get((route.slot, issue))
        if prior is None or prior.parent_path != getattr(parent, 'key', None):
            return
        meta = prior.metadata
        if (meta.get('schema') != 'source-observations.v1' or meta['target'] != target
                or meta.get('identity') != identity or meta.get('source_sha256') != digest
                or any(logical(meta.get(k)) != logical(v) for k, v in (metadata or {}).items())):
            return
        if not self.space.store.check_members((prior,)) or not self.space.store.is_current(prior):
            return
        state = self.space.store.probe(prior)
        if state == 'conflict':
            raise ValueError(f'Data-space member changed: {prior.relative_path}')
        if state == 'missing':
            return
        if state == 'restorable':
            self.space.store.restore(prior)
        self._selection[prior.key] = prior
        return prior

    def verified_records(self, target, issue, accepted, parent):
        """Reopen the exact admitted grid before reading any projected cells."""
        return self._records_hit(target, issue, None, parent.sha256, accepted.value_identity, parent, None)

    def records(self, target, issue, dataset, accepted, *, source_sha256, parent=None,
                asset_id=None, metadata=None, empty_columns=()):
        """Serialize one source's rows, prior to history, alignment and calculation."""
        from stratbox.sdk.space.acquisition.tables import _field, record_rows, record_schema, record_table

        if dataset.source_id != target or dataset.issue_id != issue:
            raise ValueError('Source records must identify the selected series and issue.')
        previous = self._records_hit(target, issue, asset_id, source_sha256, accepted.value_identity, parent, metadata)
        if previous is not None:
            return (previous,)
        rows = record_rows(dataset)
        if not rows and not empty_columns:
            return ()
        table = record_table(target)
        columns = sorted({key for row in rows for key in row} if rows else empty_columns)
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
