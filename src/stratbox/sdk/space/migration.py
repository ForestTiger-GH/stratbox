"""One-way, restartable admission of an existing local space into a separate root.

The source is preserved. A copied database never authorizes a new interpretation.
Only receipts with a verifiable result binding can be reused as managed results.
"""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import os
import shutil
import stat

from stratbox.core.storage.ownership_lock import held_anchor
from stratbox.sdk._requests import request_digest
from stratbox.sdk.analytical.execution.run_state import read_json, write_json


@dataclass(frozen=True)
class MigrationPlan:
    source: Path
    destination: Path
    space_id: str
    inventory: tuple
    historical: tuple
    unresolved: tuple
    identity: str

    @property
    def required_bytes(self):
        return sum(size for _, size, _ in self.inventory)


def _identity(path):
    if path.is_symlink() or not stat.S_ISREG(path.lstat().st_mode):
        raise ValueError('A migration input must be a regular file.')
    digest, size = sha256(), 0
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
            size += len(block)
    return size, digest.hexdigest()


def _inspect(source, destination):
    inventory, historical, unresolved = [], [], []
    for path in sorted(source.rglob('*')):
        if path.is_symlink() or path.resolve() != path:
            raise ValueError('Linked migration paths require separate admission.')
        if path.is_dir():
            continue
        name = path.relative_to(source).as_posix()
        if name == '.stratbox/space.lock':
            continue
        if name.endswith(('-journal', '-wal', '-shm')) and path.stat().st_size:
            raise ValueError('Recover and close active databases before migration.')
        inventory.append((name, *_identity(path)))
        if name.startswith('.stratbox/runs/') and path.name == 'manifest.json':
            record = read_json(path)
            if 'output_uses' not in record and 'output_pages' not in record:
                historical.append(name)
            if record.get('outcome', {}).get('execution') == 'unknown':
                unresolved.append(name)
    space_id = read_json(source / '.stratbox/space.json')['space_id']
    if not space_id or not (source / '.stratbox/catalog.sqlite3').is_file():
        raise ValueError('Unrecognized data space.')
    identity = request_digest([space_id, inventory, historical, unresolved, str(destination)])
    return MigrationPlan(source, destination, space_id, tuple(inventory),
                         tuple(historical), tuple(unresolved), identity)


def _anchor(root):
    path = root / '.stratbox/space.lock'
    if not path.is_file() or path.resolve() != path or path.stat().st_size == 0:
        raise ValueError('Existing writer anchor required.')
    return held_anchor(path)


def plan_migration(source, destination):
    """Fingerprint a quiescent source. No target directories are created."""
    root, target = Path(source).resolve(strict=True), Path(destination).resolve()
    if root.is_relative_to(target) or target.is_relative_to(root) or not target.parent.is_dir():
        raise ValueError('Choose disjoint roots under existing parent directories.')
    if target.exists() or target.is_symlink():
        raise FileExistsError(target)
    with _anchor(root):
        return _inspect(root, target)


def _copy_file(source, destination, identity, temp):
    # A previous interrupted copy can be reused only after checking every byte.
    if destination.exists():
        if _identity(destination) != identity:
            raise ValueError('Previously staged content differs from its source.')
        return
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.resolve() != destination or destination.is_symlink():
        raise ValueError('Unsafe staging destination.')
    try:
        # The checkpoint owns precisely this single scratch name outside the staged root.
        with temp.open('xb') as out, source.open('rb') as inp:
            shutil.copyfileobj(inp, out, length=1024 * 1024)
            out.flush()
            os.fsync(out.fileno())
        if _identity(temp) != identity:
            raise ValueError('Source changed during migration.')
        os.link(temp, destination)
    finally:
        temp.unlink(missing_ok=True)


def verify_migration(root, *, expected_space_id, snapshot=None, _upgrade=False):
    """Validate all exact bytes, model commitments and usable receipt proofs."""
    from stratbox.sdk.space.api import DataSpace
    from stratbox.sdk.space.results.receipts import reopen
    counts = dict(members=0, results=0, historical=0, snapshots=0)
    with DataSpace.open(root, create=False, mode='offline', snapshot=snapshot) as space:
        if space.space_id != expected_space_id:
            raise ValueError('Foreign migration target.')
        refs = space.store.list()
        if space.store.check_receipts(refs):
            raise ValueError('Incomplete edition in migration target.')
        for ref in refs:
            if ref.parent_path:
                space.store.member(ref.parent_path)
            with space.store.open_stream(ref, fallback=True) as stream:
                digest, size = sha256(), 0
                for block in iter(lambda: stream.read(1024 * 1024), b''):
                    digest.update(block)
                    size += len(block)
                if (size, digest.hexdigest()) != (ref.size, ref.sha256):
                    raise ValueError('Member content differs from the migration inventory.')
            counts['members'] += 1
        for path in space.root.glob('.stratbox/runs/*/*/manifest.json'):
            doc = read_json(path)
            if 'output_uses' in doc or 'output_pages' in doc:
                reopen(space, path.parent.parent.name, path.parent.name, preview=True)
                counts['results'] += 1
            else:
                # Earlier requests lack an authenticated assignment to output ports.
                space.store.inspect_snapshot(doc['space_snapshot'])
                counts['historical'] += 1
        manifests = tuple(space.root.glob('universe/economy/snapshots/*/manifest.json'))
        for path in manifests:
            key = path.parent.name
            if read_json(path)['basis'].get('engine') == 'universe/economy/1':
                if _upgrade:
                    replacement = space.universe.upgrade_snapshot(key)
                    space.universe.snapshot(replacement.snapshot_id)
                else:
                    from stratbox.core.storage.universe.migration import inspect
                    inspect(space.store, key)
            else:
                space.universe.snapshot(key)
            counts['snapshots'] += 1
    return counts


def apply_migration(plan, *, snapshot=None):
    """Resume by passing the same plan. Install only a fully verified copy."""
    if not isinstance(plan, MigrationPlan) or plan.unresolved:
        raise ValueError('Settle uncertain effects before applying a migration.')
    root, target = plan.source, plan.destination
    if (root.resolve() != root or target.resolve() != target or root.is_relative_to(target)
            or target.is_relative_to(root) or not target.parent.is_dir()):
        raise ValueError('Invalid migration boundary.')
    with _anchor(root):
        if _inspect(root, target) != plan:
            raise ValueError('Migration source changed. Prepare a new plan.')
        stage = target.with_name('.stratbox-copy-' + plan.identity)
        state = target.with_name('.stratbox-state-' + plan.identity + '.json')
        if target.exists() or target.is_symlink():
            raise FileExistsError(target)
        if stage.is_symlink() or state.is_symlink():
            raise ValueError('Unsafe migration checkpoint.')
        temp = state.with_suffix('.partial')
        if temp.is_symlink() or temp.exists() and not temp.is_file():
            raise ValueError('Unsafe migration scratch.')
        if not state.exists():
            if temp.exists() or stage.exists() or shutil.disk_usage(target.parent).free < plan.required_bytes:
                raise ValueError('A clean staging root and sufficient free space are required.')
            write_json(state, {'identity': plan.identity, 'phase': 'copy'})
        record = read_json(state)
        if record.get('identity') != plan.identity or record.get('phase') not in {'copy', 'verify'}:
            raise ValueError('Unrecognized migration checkpoint.')
        stage.mkdir(mode=0o700, exist_ok=True)
        if record['phase'] == 'copy':
            temp.unlink(missing_ok=True)
            for name, size, digest in plan.inventory:
                _copy_file(root / name, stage / name, (size, digest), temp)
            expected = {name for name, _, _ in plan.inventory}
            if {p.relative_to(stage).as_posix() for p in stage.rglob('*') if p.is_file()} != expected:
                raise ValueError('Unexpected files in the migration copy.')
            write_json(state, {'identity': plan.identity, 'phase': 'verify'})
        counts = verify_migration(stage, expected_space_id=plan.space_id, snapshot=snapshot, _upgrade=True)
        if _inspect(root, target) != plan:
            raise ValueError('Migration source changed before cutover.')
        if target.exists() or target.is_symlink():
            raise FileExistsError(target)
        stage.rename(target)
        state.unlink(missing_ok=True)
        return counts
