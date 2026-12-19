"""Local paths, coverage, and deliveries for finite analytical SDK routes."""
from __future__ import annotations

from collections import Counter
from contextlib import contextmanager
from pathlib import Path
from threading import RLock
from zipfile import BadZipFile, ZipFile

from stratbox.core.materials.access import physical_material
from stratbox.core.materials.references import named_copy_intent, provider_scope
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
from stratbox.shared.data.product_lifecycle import DeliveryIntent, DeliveryMember
from stratbox.shared.errors import Diagnostic, StratboxError, diagnostic_view

from stratbox.sdk.analytical.execution.measurements import PhaseTimings
from stratbox.actions.operations.originals.material.retain_local import RETAIN_BYTES
from stratbox.sdk.analytical.execution.obligations import Obligations, record_key, unit_key
from stratbox.sdk.analytical.execution.parallel import completed
from stratbox.sdk.analytical.execution.capture import AnalyticalCapture
from stratbox.sdk.analytical.execution.run_state import output_path, proof_matches
from stratbox.sdk._requests import request_digest
from stratbox.sdk.analytical.execution.unit_progress import UnitProgress


class TaskContext:
    def __init__(self, profile, workspace, output_dir, mode, *, run_state=None, progress=None, space=None):
        self.box = profile.box
        self.store = profile.providers['filestore']
        self.workspace = workspace
        self.output_dir = output_dir
        self.mode = mode
        self.parallelism = self.box.settings.max_workers
        self.timings = PhaseTimings()
        self.artifacts = {}
        self.coverage = {}
        self.products = {}
        self._products_lock = RLock()
        self._product_counts = Counter()
        self.obligations = Obligations()
        self.fulfillment = None
        self.allow_partial = False
        self._progress = progress
        self._run_state = run_state
        self.units = UnitProgress(run_state, getattr(progress, "started", None))
        self.run_id = run_state.entry['task']['run_id'] if run_state is not None else str(output_dir)
        self.capture = AnalyticalCapture(self, space) if space is not None else None

    @contextmanager
    def phase(self, name):
        if self._progress is not None and name not in {'reporting', 'state_update'}:
            self._progress.check()
        with self.timings.measure(name):
            yield

    def submit(self, action, *, _phase=None, **arguments):
        if self._progress is None:
            return self.box.submit(action, **arguments)
        self._progress.check()
        return self._progress.register(self.box.submit(action, **arguments), action, _phase or self.timings.active_phase())

    def invoke(self, action, **arguments):
        if self._progress is None:
            return self.box.invoke(action, **arguments)
        handle = self.submit(action, **arguments)
        result = None
        try:
            result = handle.result()
            return result
        finally:
            try:
                self._progress.settle(handle, result)
            except BaseException:
                if result is not None:
                    result.close()
                raise

    def stage(self, group, key, stage, *, diagnostic=None, detail=None):
        """Show and journal an operational milestone without changing coverage."""
        self.units.record(group, key, stage, diagnostic=diagnostic, detail=detail)

    def completed(self, jobs, **options):
        return completed(self.box, jobs, submit=self.submit,
                         admitted=self._progress.admitted if self._progress is not None else None,
                         settle=self._progress.settle if self._progress is not None else None, **options)

    def expect(self, group, keys, *, source, closed=True, required=True, phase=None, basis_identity=None):
        self.obligations.expect(group, keys, source=source, closed=closed,
                                required=required, phase=phase, basis_identity=basis_identity)
        self._checkpoint_coverage()

    def confirm_coverage(self, run_id, projection, *, bindings):
        records = {record_key(record) for record in projection['records']}
        groups = self.obligations.groups()
        links = {}
        for group, record in bindings.items():
            candidates = tuple(key for key in records if key[:4] == (run_id, *record))
            if group not in groups or len(candidates) != 1:
                raise ValueError(f'Unresolved fulfillment link for analytical inventory {group!r}.')
            links[group] = candidates[0]
        self.fulfillment = {'run_id': run_id, **projection, 'inventory_links': links}
        if self._run_state is not None:
            self._run_state.update(fulfillment=self.fulfillment)

    def _checkpoint_coverage(self):
        if self._run_state is not None:
            self._run_state.update(groups=self.obligations.groups(), allow_partial=self.allow_partial)

    @staticmethod
    def relative(path):
        """Return the SDK location of an explicitly mounted local path."""
        return Path(path).expanduser().absolute().as_posix()

    def _output_path(self, name):
        return self.store.checked_file_path(self.relative(output_path(self.output_dir, name)))

    def record(self, key, *, group='units', status='processed', diagnostic=None, detail=None):
        if status not in {'processed', 'missing', 'failed', 'not_attempted'}:
            raise ValueError(f'Invalid coverage status: {status}')
        diagnostics = diagnostic if isinstance(diagnostic, (tuple, list)) else (diagnostic,)
        record = {'status': status}
        if diagnostic is not None:
            record['diagnostics'] = [dict(diagnostic_view(item)) if isinstance(item, Diagnostic) else item
                                     for item in diagnostics]
        if detail is not None:
            record['detail'] = detail
        self.obligations.record(group, key, record)
        self.stage(group, key, status, diagnostic=diagnostic, detail=detail)
        key = unit_key(key)
        if self.coverage.get(key, {}).get('status') != 'processed' or status == 'processed':
            self.coverage[key] = record

    def require_product(self, key, name, *, role='result', members=None, required=True):
        name = self._output_path(name).relative_to(self.output_dir).as_posix()
        key = str(key)
        product = self.products.get(key, {})
        if product and product['delivery'] != 'pending':
            raise ValueError(f'Product has already started delivery: {key}')
        if any(other != key and value['name'] == name for other, value in self.products.items()):
            raise ValueError(f'Output name is already assigned to another product: {name}')
        record = {**product, 'product_key': key, 'name': name, 'role': role, 'required': required,
                  'delivery': 'pending'}
        if members is not None:
            record['expected_members'] = tuple(map(str, members))
        self._product(record)
        return key

    def _product(self, entry):
        if self._run_state is not None:
            self._run_state.product(entry)
        key = entry['product_key']
        with self._products_lock:
            previous = self.products.get(key)
            if previous is not None:
                self._product_counts[previous['delivery']] -= 1
            self.products[key] = entry
            self._product_counts[entry['delivery']] += 1

    def product_counts(self):
        with self._products_lock:
            return dict(+self._product_counts)

    def fail_product(self, key, *, status='failed', diagnostic=None):
        if status not in {'failed', 'unknown'}:
            raise ValueError(f'Invalid product failure status: {status}')
        product = self.products[str(key)]
        if product['delivery'] in {'confirmed', 'unknown'}:
            return
        self._product({**product, 'delivery': status, 'diagnostic': diagnostic})

    def unavailable_product(self, key, *, diagnostic):
        product = self.products[str(key)]
        if product['delivery'] in {'pending', 'failed'}:
            self._product({**product, 'delivery': 'unavailable', 'diagnostic': diagnostic})

    def _declared_product(self, name, role, key):
        key = name if key is None else str(key)
        if key not in self.products:
            self.require_product(key, name, role=role, required=role in {'result', 'workbook'})
        product = self.products[key]
        if product['name'] != name or product['delivery'] != 'pending':
            raise ValueError(f'Unexpected delivery for product {key}: {name}')
        return product

    def artifact(self, path, *, role='result', identity=None, effect_id=None, product_key=None):
        path = self._output_path(Path(path).relative_to(self.output_dir))
        name = path.relative_to(self.output_dir).as_posix()
        recorded = self.store.inspect_file(str(path)).identity
        if identity is not None and recorded != identity:
            raise ValueError(f'Delivery identity changed: {name}')
        if effect_id is None:
            self.artifacts[name] = {'name': name, 'role': role, 'size': recorded.size,
                                    'sha256': recorded.sha256, 'delivery': 'local_file_verified'}
            return path
        product = self.products[product_key]
        receipt = self.box.session.lookup_effect(effect_id)
        if not proof_matches(receipt, path, product, self.store):
            raise ValueError(f'Delivery receipt does not identify the product: {name}')
        if 'members' in product:
            with ZipFile(path) as archive:
                actual = archive.namelist()
            if len(actual) != len(product['members']) or set(actual) != set(product['members']):
                raise ValueError(f'Archive membership does not identify the product: {name}')
            product = {**product, 'members': actual}
        product = {**product, 'delivery': 'confirmed'}
        self._product(product)
        self.artifacts[name] = product.copy()
        return path

    def materialize(self, material, relative_name, *, role='result', product_key=None, members=None):
        destination = self._output_path(relative_name)
        name = destination.relative_to(self.output_dir).as_posix()
        product = self._declared_product(name, role, product_key)
        product_key = product['product_key']
        physical = physical_material(material)
        ancestor = physical if isinstance(physical, ImmutableMaterialRef) else None
        intent = named_copy_intent(self.store, str(destination), physical.identity, ancestor=ancestor)
        delivery_id = request_digest([self.run_id, product_key])
        effect_id = fingerprint(('named.copy', intent, delivery_id))
        started = {**product, 'delivery': 'initiated', 'effect_id': effect_id, 'delivery_id': delivery_id,
                   'size': physical.identity.size, 'sha256': physical.identity.sha256}
        if ancestor is not None:
            started['retained'] = {'location': ancestor.location, 'effect_id': ancestor.effect_id,
                                   'provider_scope': ancestor.provider_scope,
                                   'accepted_value_id': ancestor.accepted_value_id}
        if members is not None:
            started['members'] = tuple(map(str, members))
        self._checkpoint_coverage()
        self._product(started)
        try:
            with self.phase('delivery'), self.invoke('command.artifact.materialize', inputs={
                    'material': material, 'destination': str(destination)},
                    parameters={'delivery_id': delivery_id}) as result:
                receipt = result.require().output('receipt')
                if receipt.status != 'confirmed' or receipt.effect_id != effect_id:
                    self.fail_product(product_key, status='unknown', diagnostic='delivery.receipt_mismatch')
                    raise RuntimeError(f'Delivery remains unresolved: {name}')
            return self.artifact(destination, identity=physical.identity, effect_id=effect_id,
                                 product_key=product_key)
        except Exception as error:
            recorded = self.box.session.lookup_effect(effect_id)
            if recorded is not None and recorded.status == 'confirmed':
                try:
                    self.artifact(destination, identity=physical.identity, effect_id=effect_id,
                                  product_key=product_key)
                except (OSError, ValueError, StratboxError, BadZipFile):
                    pass
            uncertain = (recorded is not None and recorded.status == 'unknown'
                         or getattr(error, 'outcome', None) == 'unknown')
            self.fail_product(product_key, status='unknown' if uncertain else 'failed',
                              diagnostic=getattr(error, 'code', str(error)))
            raise

    def bundle(self, relative_name, members, *, compression='deflated', max_bytes=16 * 1024**3,
               max_members=None, max_unpacked_bytes=None, role='result', product_key=None):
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
            with self.completed(jobs, window=self.parallelism) as results:
                for name, retained in results:
                    retained.require()
                    if retained.output('receipt').status != 'confirmed':
                        raise RuntimeError(f'Archive member retention remains unconfirmed: {name}')
                    inputs[name] = retained.output('reference')
            entries = tuple({'name': str(name), 'material': material} for name, material in inputs.items())
            with self.invoke('operation.archive.retain', inputs={
                    'members': entries, 'destination': 'bundles'}, parameters=parameters) as packed:
                packed.require()
                if packed.output('receipt').status != 'confirmed':
                    raise RuntimeError('Archive retention remains unconfirmed.')
                reference = packed.output('reference')
        return self.materialize(reference, relative_name, role=role, product_key=product_key, members=members)

    def deliver_edition(self, edition, edition_ref, products, *, marker, publication=None):
        """Record exact member effects before applying one grouped delivery."""
        by_member = {member.key: member for member in edition.manifest.members}
        known = {}
        members = []
        for rule in edition.manifest.requirements.member_rules:
            name, role = products[rule.role]
            product = self._declared_product(name, role, rule.role)
            location = self._output_path(name)
            scope = provider_scope(self.store, str(location))
            member = DeliveryMember(rule.key, by_member[rule.key].artifact, str(location), scope)
            known[rule.key] = product, location, member
            members.append(member)
        marker_path = str(self._output_path(marker))
        directory = str(self.output_dir)
        intent = DeliveryIntent(request_digest([self.run_id, edition_ref.accepted_value_id]),
            edition_ref, edition.manifest.requirements.expectation, tuple(members),
            provider_scope(self.store, directory), directory, marker_destination=marker_path,
            marker_provider_scope=provider_scope(self.store, marker_path),
            purpose='current' if publication is not None else 'historical', expected=publication,
            knowledge_cut=self.box.evidence.knowledge_cut())
        self._checkpoint_coverage()
        for product, _, member in known.values():
            identity = member.artifact.byte_identity
            self._product({**product, 'delivery': 'initiated', 'delivery_id': intent.delivery_id,
                'effect_id': intent.member_effect_id(member), 'sha256': identity.sha256, 'size': identity.size})
        try:
            with self.phase('delivery'), self.invoke('operation.delivery.deliver', inputs={'intent': intent}) as result:
                receipt = result.require().output('delivery')
        finally:
            for product, location, member in known.values():
                key = product['product_key']
                effect_id = intent.member_effect_id(member)
                effect = self.box.session.lookup_effect(effect_id)
                if effect is not None and effect.status == 'confirmed':
                    self.artifact(location, identity=member.artifact.byte_identity,
                                  effect_id=effect_id, product_key=key)
                else:
                    self.fail_product(key, status='unknown' if effect is not None and effect.status == 'unknown'
                                      else 'failed', diagnostic='delivery.effect_not_confirmed')
        if receipt.outcome != 'confirmed' or receipt.marker_effect_id is None:
            from stratbox.shared.errors.failures import ExecutionFailure
            raise ExecutionFailure('product.delivery_unknown' if receipt.outcome == 'unknown'
                                   else 'product.delivery_rejected',
                                   outcome='unknown' if receipt.outcome == 'unknown' else 'failed')
        return receipt
