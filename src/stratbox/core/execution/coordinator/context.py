"""Bind occurrence capabilities without exposing the execution authority graph."""
from __future__ import annotations
from collections.abc import Mapping
from time import monotonic
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.codecs.isolation import isolate
from stratbox.shared.data.codecs.immutable import immutable
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.actions.model.access import CANONICAL_ACCESS_ROLES
from stratbox.core.execution.context import CommandContext, CommandPorts, ProducerMeter, ProviderSelection
from stratbox.core.execution.admission.binding import AdmissionContext
from stratbox.core.execution.admission.reliance import scientific_input_obligations
from stratbox.core.execution.work.reuse import qualification_neutral
from stratbox.core.effects.contracts import EffectReceipt, EffectScope
from stratbox.shared.data.state_evidence import AuthorityQuery
from stratbox.shared.data.state_evidence import AcceptedUseRef
from stratbox.shared.data.materials.acquisition import RetainedRepresentation
from stratbox.shared.data.journal import JournalPage
from stratbox.core.runtime.access import BoundHTTPProvider, scoped_provider
from stratbox.core.runtime.canonical_access import bind_canonical_reads
from stratbox.core.runtime.invocation import InvocationResources
from stratbox.core.execution.coordinator.subjects import InvocationSubjects
from stratbox.shared.data.configuration import parameter


def _read_checks(command, requirements, inputs, parameters, checkpoint, lookup_effect):
    from stratbox.core.materials.references import material_location
    from stratbox.core.storage.filestore.paths import child_path

    def bind(item):
        admitted = inputs.get(item.input_name)
        if item.role == 'filestore' and isinstance(admitted, EffectReceipt):
            from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
            from stratbox.shared.data.materials.effects import NamedEffectIntent
            from stratbox.core.effects.evidence import same_effect_intent

            def verify_effect(subject):
                receipt = lookup_effect(admitted.effect_id)
                intent = receipt.intent if receipt is not None else None
                if isinstance(intent, ImmutableMaterialRef):
                    paths = (intent.location,)
                elif isinstance(intent, NamedEffectIntent):
                    paths = (intent.source, intent.destination, *(ref.location
                        for requirement in intent.prerequisites
                        if isinstance(requirement, Mapping)
                        and isinstance(ref := requirement.get('reference'), ImmutableMaterialRef)))
                else:
                    paths = ()
                if item.operation == 'observe_transition':
                    effect_id, expected = subject
                    allowed = isinstance(intent, NamedEffectIntent) and (
                        admitted.effect_id == effect_id and same_effect_intent(intent, expected))
                else:
                    allowed = str(subject).replace('\\', '/') in (
                        str(path).replace('\\', '/') for path in paths if path is not None)
                if not allowed:
                    raise ExecutionFailure('provider.undeclared', context={'subject': 'filestore.' + item.operation})
            return verify_effect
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
    authority_inputs = task.owned_inputs
    generation_id = task.generation_id
    remaining = lambda: coordinator.work.remaining_seconds(generation_id)
    budget = ProducerMeter(run.meter, condition, remaining)
    scope_id = run.run_id + ':' + task.spec.task_id + ':' + task.physical_id
    provider_views = {}
    resources = InvocationResources()
    with condition:
        accepted_snapshot = coordinator.acceptance.snapshot_for(run, task)
    evidence_names = {item.operation: item.inputs for item in command.evidence_requirements}
    evidence_views = {}
    subjects = InvocationSubjects(authority_inputs, evidence_names.get('retention_read', ()), values.descriptor)
    admitted_journal_members = {}
    neutral = qualification_neutral(command, inputs)

    def binding():
        resources.check()
        with condition:
            return task.binding or run.binding

    def checkpoint():
        resources.check()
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
                exact = False
                if run.catalog_snapshot is not None:
                    from stratbox.actions.catalog.publication_policy import exact_destination
                    from stratbox.actions.catalog.resolution import target_id
                    try:
                        exact = exact_destination(run.catalog_snapshot.domains, target_id(command.target),
                                                  authority_inputs.get('request'))
                    except ValueError:
                        raise ExecutionFailure('http.destination_forbidden') from None
                view = BoundHTTPProvider(selected.adapter, selected.http_offer, requirements, authority_inputs,
                    checkpoint=checkpoint, remaining=remaining, budget=budget,
                    routed_only=selected.route == 'routed', scope_digest=selected.scope_digest,
                    exact_destination=exact)
            else:
                canonical_reads = bind_canonical_reads(role, requirements, authority_inputs, accepted_input,
                    lambda material: subjects.admit_material(material, read_basis='retention_read' in evidence_names)
                ) if role in CANONICAL_ACCESS_ROLES else None
                view = scoped_provider(role, selected.adapter,
                    active_claims=lambda: coordinator.effects.active_claims(scope_id),
                    reconciling_claims=lambda: coordinator.effects.reconciling_claims(scope_id),
                    register_finalizer=lambda grant, callback: coordinator.effects.register_finalizer(
                        scope_id, grant, callback), declared_effects=command.effects, selection=selection,
                    declared_reads=(item.operation for item in requirements), file_offer=selected.file_offer,
                    read_checks=_read_checks(command, requirements, authority_inputs, task.bound_parameters,
                        checkpoint, lookup_effect) if role not in CANONICAL_ACCESS_ROLES else None,
                    checkpoint=checkpoint, resources=resources, canonical_reads=canonical_reads)
            previous = provider_views[role] = (selected, view, selection)
        return previous

    def provider(role):
        return selected_view(role)[1]

    def provider_binding(role):
        return selected_view(role)[2]

    def accepted_input(name):
        checkpoint()
        if neutral or name not in authority_inputs: return None
        key = values.identity(authority_inputs[name])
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
            qualified, _ = scientific_input_obligations(authority_inputs, accepted_snapshot, values,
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
                supplied = authority_inputs.get(name)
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
        candidates = tuple(authority_inputs[name] for name in names if name in authority_inputs)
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
        resources.check()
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

    held_effects = {}

    def execute_effect(kind, effect_id, action, **options):
        checkpoint()
        if kind not in command.effects:
            raise ExecutionFailure('effect.undeclared', context={'subject': kind})
        if options.get('retention_basis') is not None and 'retention_write' not in evidence_names:
            raise ExecutionFailure('effect.retention_basis_invalid')
        held_effects[effect_id] = (kind, options.get('resource'), options.get('intent'))
        return effects.execute(scope, kind, effect_id, action, **options)

    def lookup_effect(effect_id, *, expected=None):
        from stratbox.core.effects.evidence import same_effect_intent

        checkpoint()
        request = held_effects.get(effect_id)
        declared_kind = subjects.effect_kind(effect_id) if request is None else None
        retained = subjects.has_retained(effect_id) if request is None and declared_kind is None else False
        if request is None and declared_kind is None and not retained:
            if expected is None or expected[0] not in command.effects:
                raise ExecutionFailure('provider.undeclared', context={'subject': 'effect.lookup'})
            request = expected
        receipt = effects.lookup(effect_id)
        if receipt is None:
            return None
        if retained:
            return receipt if subjects.retained_receipt(effect_id, receipt) else None
        if request is not None:
            kind, resource, intent = request
            if (receipt.kind == kind and receipt.resource == resource and same_effect_intent(receipt.intent, intent)):
                return receipt
            subject = 'resource' if receipt.resource != resource else 'intent'
            raise ExecutionFailure('effect.identity_conflict', context={'subject': subject})
        if not subjects.matches_receipt(receipt):
            raise ExecutionFailure('effect.identity_conflict', context={'subject': 'receipt'})
        if receipt.kind != declared_kind:
            return None
        subjects.admit_receipt(receipt)
        return receipt

    def reconcile_effect(effect_id, lookup):
        checkpoint()
        previous = lookup_effect(effect_id)
        if previous is None or previous.kind not in command.effects or (
                effect_id not in held_effects and subjects.effect_kind(effect_id) != previous.kind):
            raise ExecutionFailure('effect.inactive_authority')
        return effects.reconcile(effect_id, lookup, scope=scope)

    def update_intent(effect_id, intent):
        checkpoint()
        if effect_id not in held_effects:
            raise ExecutionFailure('effect.inactive_authority')
        return effects.update_intent(scope, effect_id, intent)

    def read_retention_basis(effect_id, *, max_bytes):
        checkpoint()
        if 'retention_read' not in evidence_names or not (
                (effect_id in held_effects and (receipt := lookup_effect(effect_id)) is not None
                    and receipt.kind == 'storage.write')
                or subjects.has_retained(effect_id)
                and subjects.retained_receipt(effect_id, effects.lookup(effect_id), require_basis=True)):
            raise ExecutionFailure('effect.retention_basis_invalid')
        return effects.read_retention_basis(effect_id, max_bytes=max_bytes)

    def stage(**properties):
        checkpoint()
        builder = coordinator.staging.builder('producer:' + task.physical_id, budget=budget,
            checkpoint=checkpoint, **properties)
        return resources.builder(builder, subjects.admit_material)

    def open_staged(value):
        checkpoint()
        subjects.verify_carrier(value)
        return resources.reader(coordinator.staging.open(value))

    def open_material(value, context):
        from stratbox.core.materials.access import open_verified_material, physical_material
        from stratbox.shared.data.materials.carriers import ImmutableMaterialRef, StagedMaterialRef

        checkpoint()
        carrier = physical_material(value)
        subjects.verify_carrier(carrier)
        reader = open_verified_material(carrier, context)
        if isinstance(carrier, (ImmutableMaterialRef, StagedMaterialRef)):
            return reader
        return resources.reader(reader)

    def product_requirements(requirements):
        checkpoint()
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
        stage=stage, open_staged=open_staged, open_material=open_material,
        execute_effect=execute_effect, lookup_effect=lookup_effect,
        reconcile_effect=reconcile_effect, update_intent=update_intent,
        journal_members=journal_members, verify_journal_source=verify_journal_source,
        product_requirements=product_requirements,
        scientific_inputs_qualified=scientific_inputs_qualified,
        read_retention_basis=read_retention_basis,
        progress=coordinator.work.progress_reporter(generation_id, command.id, command.method.progress), close=resources.close,
        budget_view=resources.budget(budget))
    return CommandContext(run_id=run.run_id, task_id=task.spec.task_id, action_id=command.id,
        parameters=isolate(task.bound_parameters, max_bytes=coordinator.settings.max_retained_bytes),
        target=isolate(command.target if command.target is not None else run.plan.target, max_bytes=coordinator.settings.max_retained_bytes),
        inputs=inputs, budget=budget, ports=ports,
        method_identity=fingerprint(getattr(command.method, 'locator', str(command.method))), build_identity=run.plan.build_identity)
