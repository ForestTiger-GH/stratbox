"""Bind notebook recipes to the same registered inputs, outputs and receipt owner."""
from __future__ import annotations

from contextlib import contextmanager, ExitStack
from pathlib import Path
import json
from hashlib import sha256
from tempfile import TemporaryDirectory

from stratbox.sdk._requests import logical
from stratbox.sdk.space.results.receipts import receipt
from stratbox.sdk.analytical.workspace import AnalyticalWorkspace

from stratbox.sdk.analytical.catalog import TASKS


def _frank(space, directory, options):
    from stratbox.sdk.analytical.frank_inputs import frank
    return frank(space, directory, options)


def _history(space, tmp, task, options):
    from stratbox.sdk.analytical.history.managed import history
    return history(space, tmp, task, options)


def _inputs(space, task, tmp, options):
    from stratbox.sdk.space.intake.staging import _native_file
    spec = TASKS[task]
    if spec.recipe == 'regional':
        from stratbox.sdk.analytical.regional.pilot_inputs import prepare_mart
        return prepare_mart(space, tmp, options)
    if spec.recipe == 'main_workbook':
        target, = spec.targets
        if space.mode != 'rebuild':
            space.admit(target, issue=options.get('issue'))
        ref = space.resolve(target, issue=options.get('issue'))
        options.update(source=_native_file(space, ref, tmp), issue=ref.metadata['issue'])
        return (ref,)
    if spec.recipe == 'delivered':
        _frank(space, tmp / 'reports', options)
    if spec.recipe == 'forms':
        from stratbox.sdk.analytical.forms.staging import _forms
        _forms(space, task, options, tmp)
    if spec.recipe == 'history':
        return _history(space, tmp, task, options)
    return ()


def _publish(space, task, result, selection, scope):
    members, roles, expected = {}, {}, {}
    spec = TASKS[task]
    if result.outcome not in {'succeeded', 'partial'} or spec.product is None:
        return (), {}
    for item in result.manifest['artifacts']:
        if item['role'] not in {'result', 'workbook', 'metadata', 'marker'} or item['delivery'] != 'confirmed':
            continue
        name = item['name']
        path = result.output_dir / name
        if (name in members or path.resolve() != path or not path.is_relative_to(result.output_dir)
                or path.stat().st_size != item['size']):
            raise ValueError('Unexpected analytical member.')
        members[name] = path
        roles[name] = item['role']
        expected[name] = item['sha256']
    if spec.recipe == 'regional':
        marker = result.output_dir / 'complete.json'
        if marker.is_symlink() or marker.resolve() != marker or marker.stat().st_size > 8 * 1024**2:
            raise ValueError('Invalid regional delivery marker.')
        data = marker.read_bytes()
        confirmed = dict(json.loads(data)['value']['mapping'])
        if confirmed['delivery_id'] != result.manifest['metrics']['delivery_id'] or len(members) != 4:
            raise ValueError('Unconfirmed regional delivery.')
        members[marker.name] = data
        roles[marker.name] = 'marker'
        expected[marker.name] = sha256(data).hexdigest()
    if not members:
        return (), {}
    if result.outcome == 'partial':
        scope += '-partial'
    required = {p['name'] for p in result.manifest.get('products', ())
                if p.get('required') and p.get('role') in {'result', 'workbook', 'metadata', 'marker'}}
    if result.outcome == 'succeeded' and not required <= members.keys():
        raise ValueError('Missing required analytical output.')
    refs = space.publish_product(spec.product, scope, members, parents=selection,
                                 metadata={'member_sha256': expected, 'status': result.outcome,
                                           'member_roles': roles, 'required_members': sorted(required),
                                           'coverage_profile': spec.coverage})
    return refs, {ref.relative_path: roles[ref.member] for ref in refs}


@contextmanager
def _registers(space, references, observer):
    """Use a single local operation host for the selected register issues."""
    from stratbox.domains.russia.fns.methods.products.requirements import SERIES
    from stratbox.sdk.space.acquisition.groups import reopen
    from stratbox.sdk.space.acquisition.sources import invoke

    admitted = {ref.key: ref for ref in references if ref.metadata.get('target') in SERIES}
    with ExitStack() as stack:
        class Operations:
            box = None

            def open(self, key):
                ref = admitted[key]
                return reopen(space, ref, ref.metadata['profile_id'], ref.metadata['selection_id'],
                              'regional')['dataset']

            def align(self, table):
                if self.box is None:
                    self.box = stack.enter_context(space.box(observer=observer))
                return invoke(self.box, 'operation.observations.align', {'dataset': table},
                              table.series, use='regional')['dataset']

        yield Operations()


def run_analytical(space, task, options, observe, progress):
    request = logical(options)
    if TASKS[task].recipe == 'regional':
        from stratbox.actions.products.regional_mart.contracts import DEFAULT_PROFILE, regional_route
        if regional_route(options.get('profile', DEFAULT_PROFILE)) == 'periods':
            from stratbox.sdk.analytical.regional.run import run
            return run(space, options, observe, progress, register_host=_registers)
        options.pop('profile')
    from stratbox.sdk.space.results.reuse import product_scope, ready, remember, stamp
    reused = ready(space, task, request, progress)
    if reused is not None:
        return reused
    scope = options.pop('scope', None) or product_scope(task, options)
    providers = space._providers()
    observe = space._observer(observe)
    with space._scope.lease():
        workspace = AnalyticalWorkspace(space.store.directory('.stratbox/jobs'),
            output_root=space.store.directory('.stratbox/deliveries'), mode=space.mode,
            settings=space._settings, limits=space._limits, providers=providers,
            parallelism=(space.parallelism if space.parallelism is not None or space._settings is not None
                         else 12 if task == 'cbr_originals' else 4), space=space)
        with TemporaryDirectory(dir=space.store.directory('.stratbox/staging')) as folder:
            inputs = _inputs(space, task, Path(folder), options)
            if progress is None:
                result = workspace.run(task, observe=observe, **options)
            else:
                result = workspace.run_with_progress(progress, observe, (), options)
            selection = tuple({r.key: r for r in (*inputs, *result.selection)}.values())
            products, roles = _publish(space, task, result, selection, scope)
            spec = TASKS[task]
            manifest = stamp(space, task, request,
                             dict(result.manifest, task_contract={'output': spec.output,
                                  'coverage': spec.coverage, 'product': spec.product}))
            managed = receipt(space, task, (*selection, *products), manifest=manifest,
                              roles=roles, request=request)
            remember(space, task, request, managed)
            return managed
