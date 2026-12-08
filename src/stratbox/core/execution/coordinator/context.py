"""Bind occurrence capabilities without exposing the execution authority graph."""
from __future__ import annotations
from time import monotonic
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.codecs.isolation import isolate
from stratbox.shared.data.codecs.immutable import immutable
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.core.execution.context import CommandContext, CommandPorts, ProducerMeter, ProviderSelection
from stratbox.core.execution.admission.binding import AdmissionContext
from stratbox.core.effects.contracts import EffectScope
from stratbox.core.runtime.capabilities import ProviderBinding
from stratbox.shared.data.state_evidence import AuthorityQuery
from stratbox.core.runtime.access import scoped_provider


def make_context(coordinator, run, task, inputs):
    command = task.spec.command
    declared = command.required_providers | command.optional_providers
    condition, values = coordinator._condition, coordinator._values
    remaining = lambda: coordinator.work.remaining_seconds(task)
    budget = ProducerMeter(run.meter, condition, remaining)
    scope_id = run.run_id + ':' + task.spec.task_id + ':' + task.physical_id
    provider_views = {}
    with condition:
        accepted_snapshot = coordinator.acceptance.snapshot_for(run, task)
    qualification_neutral = coordinator.work.qualification_neutral(task, inputs)

    def binding():
        with condition:
            return task.binding or run.binding

    def checkpoint():
        with condition:
            if coordinator.state == 'failed':
                raise ExecutionFailure(coordinator.failure or 'execution.coordinator_failed')
            if run.journal_failed:
                primary = next((item for item in run.diagnostics if item.code == 'journal.publication_failed' and item.cause_refs), None)
                raise ExecutionFailure(primary or 'journal.publication_failed')
            needed = coordinator.work.producer_needed(task)
            if run.deadline is not None and monotonic() >= run.deadline and not needed:
                raise ExecutionFailure('execution.deadline', outcome='cancelled')
            if (run.cancel_requested or task.cancelled) and not needed:
                raise ExecutionFailure('execution.cancelled', outcome='cancelled')
            budget.checkpoint()

    def provider(role):
        if role not in declared: raise ExecutionFailure('provider.undeclared', context={'subject': role})
        raw = coordinator.admission.resolve_bound(run, role, task)
        previous = provider_views.get(role)
        if previous is None or previous[0] is not raw:
            with condition:
                selected = coordinator.providers.get(role)
                selection = ProviderSelection(role, selected.provider_id, selected.scope_id) if isinstance(selected, ProviderBinding) else None
            view = scoped_provider(role, raw,
                active_claims=lambda: coordinator.effects.active_claims(scope_id),
                reconciling_claims=lambda: coordinator.effects.reconciling_claims(scope_id),
                register_finalizer=lambda grant, callback: coordinator.effects.register_finalizer(
                    scope_id, grant, callback), declared_effects=command.effects, selection=selection)
            provider_views[role] = (raw, view)
        return provider_views[role][1]

    def provider_binding(role):
        provider(role)
        with condition:
            binding = coordinator.providers.get(role)
            return ProviderSelection(role, binding.provider_id, binding.scope_id) if isinstance(binding, ProviderBinding) else None

    def accepted_input(name):
        if qualification_neutral or name not in inputs: return None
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
        if qualification_neutral:
            return False
        from stratbox.core.execution.acceptance.reliance import scientific_input_obligations
        with condition:
            # Isolated handler views are not registered value-store objects.
            # Use the exact owned inputs whose occurrences the snapshot binds.
            qualified, _ = scientific_input_obligations(task.owned_inputs, accepted_snapshot, values,
                permitted_assumptions=permitted_assumptions)
        return qualified

    def verify_record(value, field, kind, *, role=None, accepted_use_ref=None, value_identity=None):
        if qualification_neutral:
            return False
        def persistent(subject, ref):
            query = AuthorityQuery(kind, fingerprint(subject),
                accepted_use=ref, source_coordinate=getattr(subject, 'coordinate', None),
                value_identity=value_identity or ref.value_identity)
            with condition:
                task.runtime.persistent_authority_read = True
                generation = coordinator.work.generations.get(task.generation_id)
                if generation is not None:
                    generation.persistent_authority_read = True
                    generation.joinable = False
                    if coordinator.work.inflight.get(task.work_key) is generation:
                        coordinator.work.inflight.pop(task.work_key, None)
            authorized = coordinator.evidence.authority(query).authorized
            if authorized:
                key = fingerprint(query)
                with condition:
                    if key not in task.authority_queries and len(task.authority_queries) >= 1000:
                        raise ExecutionFailure('value.acceptance_metadata_capacity_exhausted')
                    task.runtime.authority_queries[key] = query
                    if generation is not None:
                        generation.authority_queries[key] = query
            return authorized
        return accepted_snapshot.verify(value, field=field, authorities=role,
            persistent=persistent if kind is not None else None, accepted_use_ref=accepted_use_ref,
            value_identity=value_identity)

    def journal_members(fact):
        from stratbox.core.notifications.consumption import member_views
        checkpoint()
        return member_views(coordinator.evidence, fact)

    def verify_journal_source(source):
        from stratbox.core.notifications.consumption import verify_journal_source as verify
        checkpoint()
        return verify(coordinator.journal, source)

    def verify_inspection(inspection, material):
        from stratbox.core.materials.access import physical_material
        if getattr(inspection, 'status', 'recognized') != 'recognized': return False
        if getattr(inspection, 'material_identity', None) != getattr(physical_material(material), 'identity', None): return False
        return verify_record(inspection, None, None, role={'inspection'})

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
    def product_requirements(requirements):
        from stratbox.actions.catalog.product_contracts import resolve_product_requirements
        return resolve_product_requirements(run.catalog_snapshot, requirements)

    ports = CommandPorts(binding=binding, checkpoint=checkpoint, remaining=remaining,
        provider=provider, provider_binding=provider_binding, accepted_input=accepted_input,
        verify_source_use=lambda use, **options: verify_record(use, 'trusted_source_use_ids', 'source_use', **options),
        verify_acquisition=lambda evidence, **options: verify_record(evidence, None, 'acquisition',
            role={'acquisition', 'delivered_acquisition'}, **options),
        verify_inspection=verify_inspection,
        verify_certificate=lambda certificate, **options: verify_record(certificate, 'validation_certificates',
            'validation_certificate', role={'validation'}, **options),
        diagnostic=diagnostic,
        stage=lambda **properties: coordinator.staging.builder('producer:' + task.physical_id, budget=budget, checkpoint=checkpoint, **properties),
        open_staged=coordinator.staging.open,
        execute_effect=lambda kind, effect_id, action, **options: effects.execute(scope, kind, effect_id, action, **options),
        lookup_effect=effects.lookup,
        reconcile_effect=lambda effect_id, lookup: effects.reconcile(effect_id, lookup, scope=scope),
        update_intent=lambda effect_id, intent: effects.update_intent(scope, effect_id, intent),
        journal_members=journal_members, verify_journal_source=verify_journal_source,
        product_requirements=product_requirements,
        scientific_inputs_qualified=scientific_inputs_qualified)
    return CommandContext(run_id=run.run_id, task_id=task.spec.task_id, action_id=command.id,
        parameters=isolate(task.bound_parameters, max_bytes=coordinator.settings.max_retained_bytes),
        target=isolate(command.target if command.target is not None else run.plan.target, max_bytes=coordinator.settings.max_retained_bytes),
        inputs=inputs, budget=budget, ports=ports,
        method_identity=fingerprint(getattr(command.method, 'locator', str(command.method))), build_identity=run.plan.build_identity)
