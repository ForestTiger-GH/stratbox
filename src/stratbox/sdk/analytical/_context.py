"""Local paths, coverage, and deliveries for finite analytical SDK routes."""
from __future__ import annotations

from pathlib import Path

from stratbox.shared.errors import Diagnostic, diagnostic_view

from ._measurements import PhaseTimings
from ._file_originals import RETAIN_BYTES
from ._parallel import completed


class TaskContext:
    def __init__(self, profile, workspace, output_dir, mode):
        self.box = profile.box
        self.store = profile.providers['filestore']
        self.workspace = workspace
        self.output_dir = output_dir
        self.mode = mode
        self.parallelism = self.box.session.settings.max_workers
        self.timings = PhaseTimings()
        self.artifacts = {}
        self.coverage = {}

    def phase(self, name):
        return self.timings.measure(name)

    @staticmethod
    def relative(path):
        """Return the SDK location of an explicitly mounted local path."""
        return Path(path).expanduser().absolute().as_posix()

    def _output_path(self, name):
        name = Path(name)
        if name.is_absolute() or not name.parts or '..' in name.parts or name == Path('manifest.json'):
            raise ValueError(f'Invalid task output path: {name}')
        return self.store.checked_file_path(self.relative(self.output_dir / name))

    def record(self, key, *, status='processed', diagnostic=None, detail=None):
        if status not in {'processed', 'missing', 'failed'}:
            raise ValueError(f'Invalid coverage status: {status}')
        diagnostics = diagnostic if isinstance(diagnostic, (tuple, list)) else (diagnostic,)
        record = {'status': status}
        if diagnostic is not None:
            record['diagnostics'] = [dict(diagnostic_view(item)) if isinstance(item, Diagnostic) else item
                                     for item in diagnostics]
        if detail is not None:
            record['detail'] = detail
        self.coverage[str(key)] = record

    def artifact(self, path, *, role='result', identity=None, effect_id=None):
        path = self.store.checked_file_path(self.relative(path))
        name = path.relative_to(self.output_dir).as_posix()
        if name == 'manifest.json':
            raise ValueError('manifest.json is reserved for the task report.')
        if identity is None:
            identity = self.store.inspect_file(str(path)).identity
        record = {'name': name, 'role': role, 'size': identity.size, 'sha256': identity.sha256,
                  'delivery': 'confirmed' if effect_id else 'local_file_verified'}
        if effect_id is not None:
            record['effect_id'] = effect_id
        self.artifacts[name] = record
        return path

    def materialize(self, material, relative_name, *, role='result'):
        destination = self._output_path(relative_name)
        with self.phase('delivery'), self.box.invoke('command.artifact.materialize', inputs={
                'material': material, 'destination': self.relative(destination)}) as result:
            receipt = result.require().output('receipt')
            if receipt.status != 'confirmed':
                raise RuntimeError(f'Delivery remains {receipt.status}: {relative_name}')
        return self.artifact(destination, role=role, identity=material.identity, effect_id=receipt.effect_id)

    def bundle(self, relative_name, members, *, compression='deflated', max_bytes=16 * 1024**3,
               max_members=None, max_unpacked_bytes=None, role='result'):
        """Package exact named values through the streaming archive Action."""
        if not members:
            raise ValueError('An archive requires at least one member.')
        limit = len(members) if max_members is None else max_members
        parameters = {'placement': 'staged', 'compression': compression, 'max_bytes': max_bytes,
                      'max_members': limit, 'max_member_bytes': max_bytes,
                      'max_unpacked_bytes': max_bytes if max_unpacked_bytes is None else max_unpacked_bytes}
        with self.phase('rendering'):
            inputs = dict(members)
            snapshot = self.box.overlay(RETAIN_BYTES)
            jobs = tuple((name, RETAIN_BYTES.id, {
                'snapshot': snapshot,
                'inputs': {'location': self.relative(material), 'destination': 'bundle-members'},
                'parameters': {'max_bytes': max_bytes},
            }) for name, material in inputs.items() if isinstance(material, (str, Path)))
            with completed(self.box, jobs, window=self.parallelism) as results:
                for name, retained in results:
                    retained.require()
                    if retained.output('receipt').status != 'confirmed':
                        raise RuntimeError(f'Archive member retention remains unconfirmed: {name}')
                    inputs[name] = retained.output('reference')
            entries = tuple({'name': str(name), 'material': material} for name, material in inputs.items())
            with self.box.invoke('operation.archive.retain', inputs={
                    'members': entries, 'destination': 'bundles'}, parameters=parameters) as packed:
                packed.require()
                if packed.output('receipt').status != 'confirmed':
                    raise RuntimeError('Archive retention remains unconfirmed.')
                reference = packed.output('reference')
        return self.materialize(reference, relative_name, role=role)
