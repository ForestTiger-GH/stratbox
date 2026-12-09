"""Owned local operation, scoped preflight and a cross-owner restored cut."""
from dataclasses import replace
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Event

import pytest

from stratbox.actions.catalog import ActionCatalog
from stratbox.actions.catalog.domains import DomainCatalog
from stratbox.actions.model import CommandDefinition, PortContract, MethodRef
from stratbox.actions.model.domains import DomainSpec, CalculationSpec, CommandSpec
from stratbox.core.effects.contracts import EffectReceipt
from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.core.recovery import validate_recovery_package, restore_recovery_package, restore_recovery_artifacts
from stratbox.core.runtime.access import ProviderAccess
from stratbox.sdk import StrategyBox, LocalProfile, PersistentLimits
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.datasets.models import SourceDataset


NUMBER = PortContract('test.number', int)


def echo(inputs, settings, context):
    return {'value': inputs['value']}


def echo_and_drain(inputs, settings, context):
    assert context.provider('test.drain').drain()
    return echo(inputs, settings, context)


def test_preflight_describes_discovery_without_enumerating_factories(monkeypatch):
    from stratbox.core.runtime import activation, discovery

    def unexpected_discovery():
        pytest.fail('Preflight attempted runtime discovery.')

    monkeypatch.setattr(activation, 'discover_provider_factory', unexpected_discovery)
    monkeypatch.setattr(discovery, 'discover_provider_factory', unexpected_discovery)
    command = definition(required_providers=frozenset({'http', 'products'}))
    for auto, expected in ((True, 'deferred'), (False, 'ready')):
        with StrategyBox(catalog=ActionCatalog({command.id: command}), domains=DomainCatalog({}),
                         provider_discovery=auto) as box:
            report = box.preflight(command.id, inputs={'value': 3})
            statuses = {check.detail: check.status for check in report.checks if check.phase == 'provider'}
            assert statuses == {'http': expected, 'products': 'ready'}
            assert report.admissible and box._session is None


def definition(**kwargs):
    return CommandDefinition('command.test.echo', inputs={'value': NUMBER}, outputs={'value': NUMBER},
                             method=MethodRef(__name__ + ':echo'), **kwargs)


def test_preflight_uses_actual_provider_binding_without_starting_a_session():
    command = definition(required_providers=frozenset({'test.provider'}))
    with StrategyBox(catalog=ActionCatalog({command.id: command}), domains=DomainCatalog({})) as box:
        report = box.preflight(command.id, inputs={'value': 3})
        assert not report.admissible and report.status == 'blocked'
        check = next(check for check in report.checks if check.code == 'provider.missing')
        occurrence = report.diagnostic(check.diagnostic_id)
        assert occurrence.context['subject'] == 'test.provider'
        assert occurrence.location.action_id == command.id
        assert occurrence.location.stage == 'preflight'
        assert box._session is None
    with StrategyBox(catalog=ActionCatalog({command.id: command}), domains=DomainCatalog({}),
                     providers={'test.provider': object()}) as box:
        report = box.preflight(command.id, inputs={'value': 3})
        assert report.admissible and report.status == 'conditional'
        assert report.plan_identity and report.build_identity
        assert any(check.phase == 'acceptance' and check.status == 'deferred' for check in report.checks)


def test_scientific_limitation_is_derived_from_selected_domain_record():
    command = definition()
    record = CalculationSpec('test.unreviewed', {command.id: CommandSpec(command.method)},
        semantics={'readiness': 'requires_publisher_financial_model', 'available': 'published_field_observations'})
    domains = DomainCatalog({'test': DomainSpec('test', {}, {}, {record.id: record})})
    with StrategyBox(catalog=ActionCatalog({command.id: command}), domains=domains) as box:
        report = box.preflight(command.id, inputs={'value': 3}, target=record.id)
        assert not report.admissible
        assert any(check.code == 'requires_publisher_financial_model' for check in report.checks)
        with box.invoke(command.id, inputs={'value': 3}, target=record.id) as result:
            assert result.outcome == 'failed'
            assert any('scientific.binding_unavailable' in str(item) for item in result.diagnostics)
        available = box.preflight(command.id, inputs={'value': 3})
        assert available.admissible


def test_preflight_recognizes_the_executions_default_notification_state():
    journal = StateEvidenceStore.memory()
    journal.journal.append(kind='example', run_id='default-state')
    page = journal.journal.read_page()
    with StrategyBox(store=journal) as box:
        report = box.preflight('command.notification.prepare', inputs={'facts': page})
        assert report.admissible and box._session is None
        assert any(check.phase == 'provider' and check.detail == 'notification_state' and check.status == 'ready'
                   for check in report.checks)
        with box.invoke('command.notification.prepare', inputs={'facts': page}) as result:
            assert result.outcome == 'succeeded', result.diagnostics


def test_profile_excludes_another_coordinator_and_owns_dataset_aliases(tmp_path):
    with LocalProfile(tmp_path / 'live', artifact_root=tmp_path / 'artifacts') as profile:
        with pytest.raises(OSError):
            LocalProfile(tmp_path / 'live', artifact_root=tmp_path / 'artifacts')
        assert profile.providers['dataset_reader'] is profile.providers['dataset_writer'] is profile.providers['datasets']
        dataset = SourceDataset('example', ({'key': 'a', 'value': 1},), {'grain': ('key',)})
        result = profile.box.invoke('command.dataset.ingest', inputs={'dataset': dataset, 'destination': 'observations'})
        assert result.outcome == 'succeeded', result.diagnostics
        reference = result.output('reference')
        result.close()
        result = profile.box.invoke('command.dataset.query', inputs={'reference': reference})
        assert result.outcome == 'succeeded', result.diagnostics
        assert result.output('observations').rows == dataset.rows
        result.close()


def test_cross_owner_restore_fences_prior_namespace_and_transfers_journal_writer(tmp_path):
    live, artifact_root, package = tmp_path / 'live', tmp_path / 'artifacts', tmp_path / 'package'
    with LocalProfile(live, artifact_root=artifact_root) as profile:
        original_journal = profile.box.session.store.directory
        original_stream = profile.journal.stream_id
        effects = profile.providers['effect_state']
        claim, _ = effects.begin(EffectReceipt('unresolved-before-cut', 'test.effect', 'unknown', intent={'value': 1}))
        manifest = profile.export_recovery(package)
        assert manifest['owners']['effect_state']['unknown_count'] == 1
        assert validate_recovery_package(package)['package_id'] == manifest['package_id']
        with pytest.raises(OSError):
            restore_recovery_package(package, tmp_path / 'blocked')
    restored = restore_recovery_package(package, tmp_path / 'restored')
    try:
        ledger = restored['providers']['effect_state']
        assert ledger.get('unresolved-before-cut').status == 'unknown'
        with pytest.raises(ValueError, match='recovery_namespace_closed'):
            ledger.begin(EffectReceipt('possibly-occurred-after-backup', 'test.effect', 'unknown', intent={'value': 2}))
        assert restored['store'].journal.stream_id == original_stream
        ledger.put(replace(ledger.get('unresolved-before-cut'), status='confirmed', value={'verified': True}))
        assert ledger.get('unresolved-before-cut').status == 'confirmed'
        with StateEvidenceStore.open(original_journal) as old:
            with pytest.raises(RuntimeError, match='writer_namespace_closed'):
                old.journal.append(kind='forbidden', run_id='old')
        restored['store'].journal.append(kind='recovery.verified', run_id='new')
    finally:
        restored['providers']['source_state'].close()
        restored['store'].close()


def test_lost_immutable_dependency_is_restored_as_a_new_explicit_occurrence(tmp_path):
    package = tmp_path / 'package'
    with LocalProfile(tmp_path / 'live', artifact_root=tmp_path / 'artifacts') as profile:
        result = profile.box.invoke('command.artifact.commit',
            inputs={'material': Material(b'exact retained bytes', source_id='example'), 'destination': 'objects'})
        assert result.outcome == 'succeeded', result.diagnostics
        reference = result.output('reference')
        result.close()
        providers = {'filestore': profile.providers['filestore'], 'datasets': profile.providers['datasets']}
        profile.export_recovery(package)
    physical = tmp_path / 'artifacts' / reference.location
    physical.unlink()
    with pytest.raises(FileNotFoundError):
        restore_recovery_package(package, tmp_path / 'not-ready', providers=providers)
    recovered = restore_recovery_artifacts(package, providers=providers,
        state_directory=tmp_path / 'restoration-ledger', occurrence_id='approved-recovery-1')
    assert recovered['restored'] == 1 and physical.read_bytes() == b'exact retained bytes'
    again = restore_recovery_artifacts(package, providers=providers,
        state_directory=tmp_path / 'restoration-ledger', occurrence_id='approved-recovery-1')
    assert again['already_present'] == 1
    restored = restore_recovery_package(package, tmp_path / 'restored', providers=providers)
    try:
        assert restored['providers']['effect_state'].get(reference.effect_id).status == 'confirmed'
        with StrategyBox(providers=restored['providers'], store=restored['store']) as box:
            assert box.session.lookup_effect(reference.effect_id).value.identity == reference.identity
    finally:
        restored['providers']['source_state'].close()
        restored['store'].close()


def test_package_hashes_reject_a_corrupted_owner_before_restore(tmp_path):
    package = tmp_path / 'package'
    with LocalProfile(tmp_path / 'live', artifact_root=tmp_path / 'artifacts') as profile:
        profile.export_recovery(package)
        assert profile.box._session is None
    with (package / 'source-state.sqlite').open('ab') as stream:
        stream.write(b'corruption')
    with pytest.raises(ValueError, match='file_identity_conflict'):
        restore_recovery_package(package, tmp_path / 'restore')
    assert not (tmp_path / 'restore').exists()


def test_low_watermark_rejects_new_admission_without_poisoning_service(tmp_path):
    command = definition()
    limits = PersistentLimits(projection_reserve_records=1000000)
    with LocalProfile(tmp_path / 'live', artifact_root=tmp_path / 'artifacts', limits=limits,
                      catalog=ActionCatalog({command.id: command}), domains=DomainCatalog({})) as profile:
        with pytest.raises(Exception, match='profile.projection_maintenance_required'):
            profile.box.invoke(command.id, inputs={'value': 1})
        assert profile.box.session.quiescent


def test_profile_reopens_after_projection_commits_before_journal_acknowledgement(tmp_path):
    live, artifacts = tmp_path / 'live', tmp_path / 'artifacts'
    with LocalProfile(live, artifact_root=artifacts) as profile:
        original_basis = profile.box.session.runtime_basis
        profile.journal.append(kind='example', run_id='committed')
        original_ack = profile.journal.acknowledge
        def lose_acknowledgement(consumer, page):
            profile.journal.acknowledge = original_ack
            raise OSError('lost acknowledgement')
        profile.journal.acknowledge = lose_acknowledgement
        with pytest.raises(OSError, match='lost acknowledgement'):
            profile.box.advance_source_state()
        assert profile.providers['source_state'].checkpoint(profile.journal.stream_id).applied_through == 1
        assert profile.journal.checkpoint().consumers['source-state'] == 0
    with LocalProfile(live, artifact_root=artifacts) as reopened:
        assert reopened.box.session.runtime_basis.journal_stream_id == original_basis.journal_stream_id
        assert reopened.box.session.runtime_basis.activation_id != original_basis.activation_id
        # Admission binding completes the persisted apply/ack handshake before
        # any new capacity can be reserved against this projection.
        assert reopened.journal.checkpoint().consumers['source-state'] == 1
        assert reopened.box.session.store.usage()['pending_projection_records'] == 0
        checkpoint = reopened.box.advance_source_state()
        assert checkpoint.applied_through == 1
        assert reopened.journal.checkpoint().consumers['source-state'] == 1


def test_profile_rejects_acknowledgement_ahead_of_durable_projection(tmp_path):
    live, artifacts = tmp_path / 'live', tmp_path / 'artifacts'
    with LocalProfile(live, artifact_root=artifacts) as profile:
        profile.journal.append(kind='example', run_id='unprojected')
        with pytest.raises(ValueError, match='projection_cut_invalid'):
            profile.journal.acknowledge('source-state', profile.journal.read_page())
        assert profile.journal.checkpoint().consumers['source-state'] == 0
        # An independently corrupted persisted cursor still fails on reopen.
        profile.box.session.store._backend._db.execute("UPDATE consumers SET sequence=1 WHERE name='source-state'")
    with pytest.raises(ValueError, match='acknowledgement_ahead'):
        LocalProfile(live, artifact_root=artifacts)


def test_dormant_maintenance_cut_serializes_first_attachment(tmp_path, monkeypatch):
    from stratbox.core.runtime import maintenance

    entered, release, requesting = Event(), Event(), Event()
    maintain = maintenance.maintain_profile

    def delayed_maintenance(*args, session, **options):
        assert session is None
        entered.set()
        assert release.wait(5)
        return maintain(*args, session=session, **options)

    monkeypatch.setattr(maintenance, 'maintain_profile', delayed_maintenance)
    with LocalProfile(tmp_path / 'state', artifact_root=tmp_path / 'files') as profile:
        def attach():
            requesting.set()
            return profile.box.session

        with ThreadPoolExecutor(max_workers=2) as pool:
            cut = pool.submit(profile.maintain)
            try:
                assert entered.wait(5)
                service = pool.submit(attach)
                assert requesting.wait(5)
                assert profile.box._session is None
                assert not service.done()
            finally:
                release.set()
            assert cut.result(5)['through'] == 0
            assert service.result(5) is profile.box.session


def test_profile_close_from_worker_keeps_durable_owners_until_settlement(tmp_path):
    class Drain:
        command_access = ProviderAccess(read_methods=frozenset({'drain'}))

        def drain(self):
            profile.close()
            journal.checkpoint()
            return True

    command = replace(definition(required_providers=frozenset({'test.drain'})),
                      method=MethodRef(__name__ + ':echo_and_drain'))
    live, artifacts = tmp_path / 'state', tmp_path / 'files'
    profile = LocalProfile(live, artifact_root=artifacts, providers={'test.drain': Drain()},
        catalog=ActionCatalog({command.id: command}), domains=DomainCatalog({}))
    try:
        journal = profile.journal
        service = profile.box.session
        plan = profile.box.prepare(command.id, inputs={'value': 3})
        with profile.box.submit(plan).result(5) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            assert result.output('value') == 3
        assert service.wait_closed(5)
        with pytest.raises(RuntimeError, match='sdk.closed'):
            profile.box.session
        with LocalProfile(live, artifact_root=artifacts) as reopened:
            assert reopened.journal.stream_id == journal.stream_id
            assert reopened.journal.checkpoint().tail > 0
    finally:
        profile.close(wait=False)


def test_profile_can_retry_service_attachment_after_startup_failure(tmp_path, monkeypatch):
    from stratbox.core.execution.coordinator.engine import Coordinator

    start = Coordinator.start
    with LocalProfile(tmp_path / 'state', artifact_root=tmp_path / 'files') as profile:
        def fail_first(coordinator):
            monkeypatch.setattr(Coordinator, 'start', start)
            raise RuntimeError('controlled startup failure')

        monkeypatch.setattr(Coordinator, 'start', fail_first)
        with pytest.raises(RuntimeError, match='controlled startup failure'):
            profile.box.session
        assert profile.box._session is None
        assert profile.journal.checkpoint().tail == 0
        assert profile.box.session.journal is profile.journal
