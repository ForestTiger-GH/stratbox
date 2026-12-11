"""Bind occurrence capabilities without exposing the execution authority graph."""
from __future__ import annotations
from threading import Event
from time import monotonic
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.codecs.isolation import isolate
from stratbox.shared.data.codecs.immutable import immutable
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.core.execution.context import CommandContext, CommandPorts, ProducerMeter, ProviderSelection
from stratbox.core.execution.admission.binding import AdmissionContext
from stratbox.core.execution.admission.reliance import scientific_input_obligations
from stratbox.core.execution.work.reuse import qualification_neutral
from stratbox.core.effects.contracts import EffectScope
from stratbox.shared.data.state_evidence import AuthorityQuery
from stratbox.shared.data.state_evidence import AcceptedUseRef
from stratbox.shared.data.materials.acquisition import RetainedRepresentation
from stratbox.shared.data.journal import JournalPage
from stratbox.core.runtime.access import BoundHTTPProvider, scoped_provider
from stratbox.shared.data.configuration import parameter


def _read_checks(command, requirements, inputs, parameters, checkpoint):
    from stratbox.core.materials.references import material_location
    from stratbox.core.storage.filestore.paths import child_path

    def bind(item):
        admitted = inputs.get(item.input_name)
        if item.role == 'filestore':
            if isinstance(admitted, RetainedRepresentation):
                admitted = admitted.reference
            admitted = str(material_location(admitted))
        elif item.role == 'dataset_writer' and item.operation == 'storage_scope':
            admitted = str(admitted or parameter(parameters, command.settings, item.input_name,
                inputs['dataset'].source_id))
        basis = fingerprint(admitted) if item.role != 'filestore' else None

        def verify(subject):
            checkpoint()
            if item.role == 'filestore':
                subject = str(subject).replace('\\', '/')
                observed = subject if item.operation != 'stat' else subject.rsplit('/', 1)[-1]
                if item.operation == 'stat':
                    try:
                        if child_path(admitted, observed) == subject:
                            return
                    except ValueError:
                        pass
                elif admitted.replace('\\', '/') == subject:
                    return
            elif fingerprint(subject) == basis:
                return
            raise ExecutionFailure('provider.undeclared', context={'subject': f'{item.role}.{item.operation}'})
        return verify

    return {item.operation: bind(item) for item in requirements if item.input_name is not None}


def make_context(coordinator, run, task, inputs):
    command = task.spec.command
    declared = command.required_providers | command.optional_providers
    condition, values = coordinator._condition, coordinator._values
    generation_id = task.generation_id
    remaining = lambda: coordinator.work.remaining_seconds(generation_id)
    budget = ProducerMeter(run.meter, condition, remaining)
    scope_id = run.run_id + ':' + task.spec.task_id + ':' + task.physical_id
    provider_views = {}
    closed = Event()
    with condition:
        accepted_snapshot = coordinator.acceptance.snapshot_for(run, task)
    evidence_names = {item.operation: item.inputs for item in command.evidence_requirements}
    evidence_views = {}
    admitted_journal_members = {}
    neutral = qualification_neutral(command, inputs)

    def binding():
        with condition:
            return task.binding or run.binding

    def checkpoint():
        if closed.is_set():
            raise ExecutionFailure('provider.undeclared', context={'subject': 'command.context'})
        with condition:
            if coordinator.state == 'failed':
                raise ExecutionFailure(coordinator.failure or 'execution.coordinator_failed')
            if run.journal_failed:
                primary = next((item for item in run.diagnostics if item.code == 'journal.publication_failed' and item.cause_refs), None)
                raise ExecutionFailure(primary or 'journal.publication_failed')
            needed = coordinator.work.producer_needed(generation_id)
            if run.deadline is not None and monotonic() >= run.deadline and not needed:
                raise ExecutionFailure('execution.deadline', outcome='cancelled')
            if (run.cancel_requested or task.cancelled) and not needed:
                raise ExecutionFailure('execution.cancelled', outcome='cancelled')
            budget.checkpoint()

    def selected_view(role):
        checkpoint()
        if role not in declared:
            raise ExecutionFailure('provider.undeclared', context={'subject': role})
        selected = coordinator.admission.resolve_bound(run, role, task)
        previous = provider_views.get(role)
        if previous is None or previous[0] is not selected:
            binding = selected.binding
            selection = ProviderSelection(role, binding.provider_id, binding.scope_id) if binding is not None else None
            requirements = tuple(item for item in command.access_requirements if item.role == role
                and (item.when is None or item.selected(command.settings, task.bound_parameters)))
            if selected.http_offer is not None:
                view = BoundHTTPProvider(selected.adapter, selected.http_offer, requirements, inputs,
                    checkpoint=checkpoint, remaining=remaining, budget=budget)
            else:
                view = scoped_provider(role, selected.adapter,
                    active_claims=lambda: coordinator.effects.active_claims(scope_id),
                    reconciling_claims=lambda: coordinator.effects.reconciling_claims(scope_id),
                    register_finalizer=lambda grant, callback: coordinator.effects.register_finalizer(
                        scope_id, grant, callback), declared_effects=command.effects, selection=selection,
                    declared_reads=(item.operation for item in requirements), file_offer=selected.file_offer,
                    read_checks=_read_checks(command, requirements, inputs, task.bound_parameters, checkpoint))
            previous = provider_views[role] = (selected, view, selection)
        return previous

    def provider(role):
        return selected_view(role)[1]

    def provider_binding(role):
        return selected_view(role)[2]

    def accepted_input(name):
        checkpoint()
        if neutral or name not in inputs: return None
        key = values.identity(task.owned_inputs[name])
        with condition:
            record = accepted_snapshot.single(name, key)
            if record is not None:
                if record['id'] in coordinator.acceptance.records:
                    coordinator.acceptance.records.move_to_end(record['id'])
                if task.work_key is not None:
                    record = accepted_snapshot.qualification_view(record)
                return immutable(record)
        return None

    def scientific_inputs_qualified(*, permitted_assumptions=()):
        checkpoint()
        if neutral:
            return False
        with condition:
            # Isolated handler views are not registered value-store objects.
            # Use the exact owned inputs whose occurrences the snapshot binds.
            qualified, _ = scientific_input_obligations(task.owned_inputs, accepted_snapshot, values,
                permitted_assumptions=permitted_assumptions)
        return qualified

    def verify_record(operation, value, field, *, role=None, accepted_use_ref=None, value_identity=None):
        checkpoint()
        names = evidence_names.get(operation)
        if neutral or names is None:
            return False
        if operation not in evidence_views:
            evidence_views[operation] = accepted_snapshot.restrict_to(names)
        snapshot = evidence_views[operation]

        def permits_reference(subject, ref):
            if any(record.get('accepted_use_ref') == ref for record in snapshot.records):
                return True
            for name in names:
                supplied = inputs.get(name)
                if isinstance(supplied, AcceptedUseRef) and supplied == ref:
                    return True
                if (isinstance(supplied, RetainedRepresentation) and supplied.evidence_use == ref
                        and fingerprint(supplied.evidence) == fingerprint(subject)):
                    return True
            return False

        def persistent(subject, ref):
            if operation == 'inspection' or not permits_reference(subject, ref):
                return False
            query = AuthorityQuery(operation, fingerprint(subject),
                accepted_use=ref, source_coordinate=getattr(subject, 'coordinate', None),
                value_identity=value_identity or ref.value_identity)
            with condition:
                task.runtime.persistent_authority_read = True
                coordinator.work.begin_authority_read(generation_id)
            authorized = coordinator.evidence.authority(query).authorized
            if authorized:
                key = fingerprint(query)
                with condition:
                    if key not in task.authority_queries and len(task.authority_queries) >= 1000:
                        raise ExecutionFailure('value.acceptance_metadata_capacity_exhausted')
                    coordinator.work.record_authority_query(generation_id, key, query)
                    task.runtime.authority_queries[key] = query
            return authorized
        return snapshot.verify(value, field=field, authorities=role,
            persistent=persistent, accepted_use_ref=accepted_use_ref,
            value_identity=value_identity)

    def journal_members(fact):
        from stratbox.core.notifications.consumption import member_views
        checkpoint()
        if ('journal_member' not in evidence_names
                or admitted_journal_members.get((fact.stream_id, fact.sequence)) != fingerprint(fact)):
            raise ExecutionFailure('provider.undeclared', context={'subject': 'evidence.journal_member'})
        return member_views(coordinator.evidence, fact, checkpoint=checkpoint)

    def verify_journal_source(source):
        from stratbox.core.notifications.consumption import verify_journal_source as verify
        checkpoint()
        names = evidence_names.get('journal_source', ())
        candidates = tuple(inputs[name] for name in names if name in inputs)
        if not names or (not candidates and source != ()) or (candidates
                and all(fingerprint(source) != fingerprint(candidate) for candidate in candidates)):
            raise ExecutionFailure('provider.undeclared', context={'subject': 'evidence.journal_source'})
        verify(coordinator.journal, source)
        facts = source.facts if isinstance(source, JournalPage) else source
        admitted_journal_members.update(((fact.stream_id, fact.sequence), fingerprint(fact)) for fact in facts)

    def verify_inspection(inspection, material):
        from stratbox.core.materials.access import physical_material
        if getattr(inspection, 'status', 'recognized') != 'recognized': return False
        if getattr(inspection, 'material_identity', None) != getattr(physical_material(material), 'identity', None): return False
        return verify_record('inspection', inspection, None, role={'inspection'})

    def diagnostic(error, *, stage='command'):
        with condition: return coordinator._record_failure(run, error, task, stage=stage, return_occurrence=True)

    def effect_admission(effect):
        if effect.kind not in command.effects: raise ExecutionFailure('effect.undeclared', context={'subject': effect.kind})
        if command.settlement_only or task.settlement_only:
            # The reduced canonical lease is for an existing effect's retained
            # settlement obligation. It grants no capacity for a new claim.
            previous = coordinator.effects.lookup(effect.effect_id)
            if (previous is None or previous.status not in {'unknown', 'confirmed'}
                    or previous.kind != effect.kind or previous.resource != effect.resource
                    or fingerprint(previous.intent) != effect.intent_identity):
                raise ExecutionFailure('evidence.capacity_exhausted')
        context = AdmissionContext('effect', run.plan, binding(), run.run_id, task.spec.task_id,
            effect, claims=coordinator.scheduler.claims(task.spec), obligations=(effect.effect_id,))
        coordinator.admission.admit(context, run=run)

    def verify_providers():
        with condition: coordinator.admission.verify_providers(run)

    def fact(kind, **data):
        with condition: return coordinator._fact(run, kind, task, **data)

    def failure(error, *, stage):
        with condition: return coordinator._record_failure(run, error, task, stage=stage, emergency=True, return_occurrence=True)

    def occurrence(code, *, stage, cause_refs=(), outcome='failed'):
        with condition: return coordinator._diagnostic(run, code, task, stage=stage, cause_refs=cause_refs, outcome=outcome)

    def retain(item):
        with condition: return coordinator._retain_diagnostic(run, item, task, emergency=True)

    def pin(effect_id):
        with condition:
            run.runtime.effect_ids.add(effect_id)
            task.runtime.effect_ids.add(effect_id)

    scope = EffectScope(scope_id,
        checkpoint, effect_admission, verify_providers, fact, failure, occurrence, retain, pin)
    effects = coordinator.effects

    retention_commands = {'command.artifact.commit', 'command.material.receive'}
    basis_readers = retention_commands | {'command.artifact.reconcile', 'command.product.bind',
        'command.product.qualify', 'command.product.seal', 'command.release.assemble',
        'command.release.publish', 'command.release.replace', 'command.delivery.prepare',
        'command.delivery.apply', 'command.delivery.aggregate'}

    def execute_effect(kind, effect_id, action, **options):
        if options.get('retention_basis') is not None and command.id not in retention_commands:
            raise ExecutionFailure('effect.retention_basis_invalid')
        return effects.execute(scope, kind, effect_id, action, **options)

    def read_retention_basis(effect_id, *, max_bytes):
        checkpoint()
        if command.id not in basis_readers:
            raise ExecutionFailure('effect.retention_basis_invalid')
        return effects.read_retention_basis(effect_id, max_bytes=max_bytes)

    def product_requirements(requirements):
        from stratbox.actions.catalog.product_contracts import resolve_product_requirements
        return resolve_product_requirements(run.catalog_snapshot, requirements)

    ports = CommandPorts(binding=binding, checkpoint=checkpoint, remaining=remaining,
        provider=provider, provider_binding=provider_binding, accepted_input=accepted_input,
        verify_source_use=lambda use, **options: verify_record('source_use', use, 'trusted_source_use_ids', **options),
        verify_acquisition=lambda evidence, **options: verify_record('acquisition', evidence, None,
            role={'acquisition', 'delivered_acquisition'}, **options),
        verify_inspection=verify_inspection,
        verify_certificate=lambda certificate, **options: verify_record('validation_certificate', certificate,
            'validation_certificates', role={'validation'}, **options),
        diagnostic=diagnostic,
        stage=lambda **properties: coordinator.staging.builder('producer:' + task.physical_id, budget=budget, checkpoint=checkpoint, **properties),
        open_staged=coordinator.staging.open,
        execute_effect=execute_effect,
        lookup_effect=effects.lookup,
        reconcile_effect=lambda effect_id, lookup: effects.reconcile(effect_id, lookup, scope=scope),
        update_intent=lambda effect_id, intent: effects.update_intent(scope, effect_id, intent),
        journal_members=journal_members, verify_journal_source=verify_journal_source,
        product_requirements=product_requirements,
        scientific_inputs_qualified=scientific_inputs_qualified,
        read_retention_basis=read_retention_basis,
        progress=coordinator.work.progress_reporter(generation_id, command.id), close=closed.set)
    return CommandContext(run_id=run.run_id, task_id=task.spec.task_id, action_id=command.id,
        parameters=isolate(task.bound_parameters, max_bytes=coordinator.settings.max_retained_bytes),
        target=isolate(command.target if command.target is not None else run.plan.target, max_bytes=coordinator.settings.max_retained_bytes),
        inputs=inputs, budget=budget, ports=ports,
        method_identity=fingerprint(getattr(command.method, 'locator', str(command.method))), build_identity=run.plan.build_identity)
