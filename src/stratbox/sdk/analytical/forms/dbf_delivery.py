"""Publish DBF conversions once, with an indivisible CSV / evidence inventory.

An archive result owns its decoded members until all conversions finish. Each
conversion result is consumed before advancing its iterator. Only durable user
deliveries enter the data space, never intermediate member or CSV receipts.
"""
from contextlib import ExitStack
from pathlib import Path, PurePosixPath
import shutil
from tempfile import TemporaryDirectory

from stratbox.core.materials.access import physical_material
from stratbox.shared.data.archives import ArchiveMemberSelection
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.dbf import DBFPreservationPolicy
from stratbox.shared.errors import StratboxError

from stratbox.sdk.space.acquisition.sources import asset_filename
from stratbox.sdk.analytical.forms.managed_dbf import issue_policy
from stratbox.sdk.analytical.execution.measurements import phase
from stratbox.sdk.analytical.forms.reporting_forms_originals import FEED


_DBF_MEMBERS = ArchiveMemberSelection(suffixes=('.dbf',), allow_empty=False)
_MEMBERS = 'dbf_members'
_ERRORS = (RuntimeError, ValueError, OSError, StratboxError)


def _member_key(form, name):
    return f'{form.asset.issue_id}/{form.asset.asset_id}/{name}'


def _member_name(form, material):
    metadata = getattr(material, 'metadata', {})
    return str(metadata.get('member') or metadata.get('filename') or asset_filename(form.asset))


def _csv_name(name):
    path = PurePosixPath(name.replace('\\', '/'))
    if path.is_absolute() or '..' in path.parts or path.suffix.casefold() != '.dbf':
        raise ValueError(f'Invalid DBF archive member path {name!r}.')
    return PurePosixPath(*(part.lower() for part in path.parts)).with_suffix('.csv').as_posix()


def conversion_jobs(context, form, dbfs, policy, *, managed=False):
    """Validate all output paths before submitting the first member."""
    outputs = {}
    try:
        for dbf in dbfs:
            name = _member_name(form, dbf)
            csv_name = _csv_name(name)
            if managed:
                csv_name = 'tables/' + csv_name.removeprefix('tables/')
            if csv_name.casefold() in outputs:
                raise ValueError(f'Output path collision after path normalization for {name!r}.')
            outputs[csv_name.casefold()] = dbf, name, csv_name
    except ValueError as error:
        form.failure(error)
        for dbf in dbfs:
            context.record(_member_key(form, _member_name(form, dbf)), group=_MEMBERS, status='failed',
                diagnostic='dbf.export_member_path_invalid', detail=str(error))
        return
    for dbf, name, csv_name in outputs.values():
        member_policy = DBFPreservationPolicy(encoding=policy.encoding, encoding_basis=policy.encoding_basis,
            include_deleted=policy.include_deleted,
            overrides=tuple(item for item in policy.overrides if (item.asset_id, item.issue_id, item.member)
                            == (form.asset.asset_id, form.asset.issue_id, name)))
        yield dbf, name, csv_name, member_policy


class _Delivery:
    """Bound temporary disk use to one publication. The store verifies every seal."""
    def __init__(self, context, form, cleanup):
        self.context, self.form, self.cleanup = context, form, cleanup
        self.members, self.digests = {}, {}
        self.directory = None
        self.remaining = 2 * 1024**2

    def add(self, name, value):
        if name in self.members:
            raise ValueError(f'Conflicting DBF delivery name: {name}')
        # Small sidecars and tables fit in one bounded publication buffer.
        # Large members are spooled independently without buffering an archive.
        with self.context.box.session.staging.open(physical_material(value)) as stream:
            if value.identity.size <= self.remaining:
                self.members[name] = stream.read(value.identity.size + 1)
                self.remaining -= value.identity.size
            else:
                if self.directory is None:
                    folder = TemporaryDirectory(dir=self.context.workspace)
                    self.directory = Path(self.cleanup.enter_context(folder))
                path = self.directory / str(len(self.members))
                with path.open('xb') as output:
                    shutil.copyfileobj(stream, output, length=1024**2)
                self.members[name] = path
        self.digests[name] = value.identity.sha256

    def publish(self, role, metadata, basis=None):
        asset = self.form.asset
        self.context.capture._capture(FEED.id, asset.issue_id, None, role=role, members=self.members,
            asset_id=asset.asset_id, basis=basis, metadata={**metadata, 'format': asset.format,
            'filename': asset_filename(asset), 'source_sha256': self.form.reference.identity.sha256,
            'member_sha256': self.digests})

    def originals(self, dbfs, save_originals, save_dbf):
        asset = self.form.asset
        filenames = {}
        if save_originals or save_dbf and asset.format == 'dbf':
            key = f'source.{asset.format}'
            self.members[key] = self.context.capture._checked(self.form.reference)
            self.digests[key] = self.form.reference.identity.sha256
        if save_dbf and asset.format != 'dbf':
            for material in dbfs:
                name = _member_name(self.form, material)
                key = 'members/' + PurePosixPath(_csv_name(name)).with_suffix('.dbf').as_posix()
                self.add(key, material)
                filenames[key] = PurePosixPath(name.replace('\\', '/')).name
        if self.members:
            self.publish('originals', {'member_filenames': filenames})

    def pair(self, result, name, csv_name, source):
        result.require()
        csv, evidence = result.output('csv'), result.output('evidence')
        if (not result.output('assessment').complete or evidence.metadata.get('csv_identity') != csv.identity
                or any(item.metadata.get('source_dbf') != source.identity for item in (csv, evidence))):
            raise ValueError('Unverified DBF conversion or preservation evidence.')
        sidecar = csv_name + '.preservation.json'
        self.add(csv_name, csv)
        self.add(sidecar, evidence)
        return {'source_dbf': name, 'csv_file': csv_name, 'preservation_evidence': sidecar,
                'csv_sha256': csv.identity.sha256, 'csv_bytes': csv.identity.size,
                'evidence_sha256': evidence.identity.sha256, **dict(result.output('summary'))}

    def convert(self, dbfs, policy, window):
        context, form = self.context, self.form
        pending, jobs, files = {}, [], []
        for dbf, name, csv_name, selected in conversion_jobs(context, form, dbfs, policy, managed=True):
            key = _member_key(form, name)
            pending[key] = name, csv_name, dbf
            jobs.append((key, 'command.dbf.export_csv', {'inputs': {'material': dbf, 'policy': selected},
                                                         'parameters': {'placement': 'staged'}}))
        with phase(context, 'rendering'), context.completed(jobs, window=window, max_jobs=len(dbfs)) as results:
            for key, result in results:
                try:
                    files.append(self.pair(result, *pending[key]))
                    context.record(key, group=_MEMBERS)
                except _ERRORS as error:
                    form.failure(error, result=result, member=pending[key][0])
                    context.record(key, group=_MEMBERS, status='failed',
                                   diagnostic=form.manifest['failures'][-1]['code'])
        if form.manifest['failures'] or not files:
            return
        effective = issue_policy(policy, form.asset.asset_id, form.asset.issue_id)
        inventory = fingerprint(self.digests)
        self.publish('readables', {'encoding': policy.encoding, 'include_deleted': policy.include_deleted,
            'dbf_inventory': inventory, 'schema': 'dbf-csv.v1', 'policy': fingerprint(effective)},
            basis=fingerprint(('dbf-csv.v1', form.reference.identity.sha256, effective)))
        form.manifest.update(files=files, dbf_inventory=inventory)


def _unpacked(form, result):
    result.require()
    inventory = result.output('inventory')
    members = tuple(result.output('members'))
    expected = {item.name: item.identity for item in inventory.members if item.disposition == 'verified'}
    if (inventory.format != form.asset.format or inventory.parent_identity != form.material.identity
            or not result.output('assessment').complete or not members or len(members) != len(expected)
            or expected != {_member_name(form, value): value.identity for value in members}):
        raise ValueError('The decoded DBF inventory differs from the selected archive.')
    form.manifest['excluded_archive_members'] = [item.name for item in inventory.members
                                                 if item.disposition == 'excluded']
    return members


def deliver_selected(context, forms, policy, window, max_bytes, max_members, *, save_originals, save_dbf):
    count = size = 0
    closed = all(form.material is not None for form in forms)
    jobs = []

    def expect(keys=(), complete=False):
        context.expect(_MEMBERS, keys, source='verified_dbf_member_inventory',
                       closed=complete, required=False, phase='rendering')

    def deliver(form, dbfs):
        nonlocal count, size
        count += len(dbfs)
        size += sum(dbf.identity.size for dbf in dbfs)
        if count > max_members:
            raise ValueError('The selected DBF member count exceeds max_dbf_members.')
        if size > max_bytes:
            raise ValueError('The selected unpacked DBF bytes exceed max_archive_bytes.')
        expect(_member_key(form, _member_name(form, dbf)) for dbf in dbfs)
        try:
            if save_originals or save_dbf:
                with ExitStack() as cleanup:
                    _Delivery(context, form, cleanup).originals(dbfs, save_originals, save_dbf)
            if dbfs:
                with ExitStack() as cleanup:
                    _Delivery(context, form, cleanup).convert(dbfs, policy, window)
        except _ERRORS as error:
            form.failure(error)

    expect()
    for form in forms:
        if form.material is None:
            continue
        if form.asset.format == 'dbf':
            deliver(form, (form.material,))
        else:
            jobs.append((form, 'command.archive.unpack', {
                'inputs': {'material': form.material, 'selection': _DBF_MEMBERS},
                'parameters': {'placement': 'staged', 'max_packed_bytes': min(max_bytes, form.material.identity.size),
                               'max_unpacked_bytes': max_bytes}}))
    session = context.box.session
    one_slot = session.settings.max_open_runs - session.statistics()['open_runs'] == 1
    with context.completed(jobs, window=window, reserve=int(not one_slot)) as results:
        while True:
            # Measure only time spent waiting for and validating archive work.
            # Conversion and publication have their own wall-time intervals.
            with phase(context, 'extraction'):
                finished = next(results, None)
                if finished is None:
                    break
                form, result = finished
                try:
                    dbfs = _unpacked(form, result)
                except _ERRORS as error:
                    closed = False
                    form.failure(error, result=result)
                    dbfs = ()
            if one_slot and dbfs:
                # Close the archive run before submitting its children. The session
                # keeps only this archive's exact members alive across the handoff.
                owner = object()
                session.staging.pin(dbfs, owner)
                try:
                    result.close()
                    deliver(form, dbfs)
                finally:
                    session.staging.release(owner)
            else:
                deliver(form, dbfs)
    expect(complete=closed)
    return count
