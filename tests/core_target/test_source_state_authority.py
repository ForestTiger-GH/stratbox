"""Recorded producer authority survives renamed actions and durable replay."""
from dataclasses import replace

import pytest

from stratbox.actions.catalog import ActionCatalog, DomainCatalog, standard_action_catalog
from stratbox.actions.model import Call, GraphBody, InputRef, MethodRef, OperationDefinition, OutputRef
from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.core.observability.projections.source_state import SourceStateIndex
from stratbox.core.storage.filestore import LocalFileStore
from stratbox.core.storage.source_state import MemorySourceState, SQLiteSourceState
from stratbox.sdk import StrategyBox
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.history import make_validation_certificate
from stratbox.shared.data.materials.acquisition import RequestSpec
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.state_evidence import AcceptedUseRef, AuthorityQuery


def certify(inputs, settings, context):
    dataset = inputs['dataset']
    certificate = make_validation_certificate(dataset, rule_id='fixture.review',
        method_identity='fixture.validator', build_identity='authority-test')
    return {'dataset': replace(dataset, validation_certificates=(certificate,)),
            'assessment': dataset.assessment}


class StaticHTTP:
    def fetch(self, request):
        return Material(b'fixed acquisition', source_id=request.source_id)


def unavailable_catalog(*args, **kwargs):
    raise AssertionError('Historical projection must use the recorded producer contract')


@pytest.mark.parametrize('original,authority', (
    ('command.material.fetch', 'acquisition'),
    ('command.material.read', 'delivered_acquisition'),
    ('command.observations.validate', 'validation'),
))
def test_renamed_action_and_forwarded_output_replay_from_durable_journal(tmp_path, monkeypatch, original, authority):
    command = replace(standard_action_catalog().get(original), id='command.fixture.renamed')
    if authority == 'validation':
        command = replace(command, method=MethodRef(__name__ + ':certify'))
        inputs = {'dataset': SourceDataset('fixture', ({'period': '2026-01', 'value': 7},),
            {'unit': 'RUB'}, issue_id='release', assessment=Assessment('complete'))}
        providers, output = {}, 'dataset'
    elif authority == 'delivered_acquisition':
        store = LocalFileStore(str(tmp_path / 'materials'))
        store.write_bytes('fixture.bin', b'fixed acquisition')
        inputs, providers, output = {'location': 'fixture.bin'}, {'filestore': store}, 'evidence'
    else:
        inputs = {'request': RequestSpec('https://fixture.example/data', source_id='fixture', max_bytes=100)}
        providers, output = {'http': StaticHTTP()}, 'evidence'
    operation = OperationDefinition('operation.fixture.forward', inputs=command.inputs,
        outputs={'forwarded': command.outputs[output]}, body=GraphBody((
            Call('produce', command.id, {name: InputRef(name) for name in inputs}),),
            {'forwarded': OutputRef('produce', output)}),
        data_stages={'forwarded': 'observations'} if authority == 'validation' else {})
    catalog = ActionCatalog({command.id: command, operation.id: operation})
    with StateEvidenceStore.open(tmp_path / 'journal') as journal:
        with StrategyBox(catalog=catalog, domains=DomainCatalog({}), providers=providers,
                store=journal, build_identity='authority-test') as box:
            with box.invoke(operation.id, inputs=inputs) as result:
                assert result.outcome == 'succeeded', result.diagnostic_codes
                value = result.output('forwarded')
                identity = (fingerprint(value.validation_certificates[0])
                    if authority == 'validation' else fingerprint(value))
            forwarded = [record for fact in journal.journal.read() if fact.kind == 'acceptance.committed'
                for record in journal.evidence.acceptance_records(fact) if record.get('forwarded')]
            assert len(forwarded) == 1
            assert forwarded[0]['output_name'] == 'forwarded'
            assert forwarded[0]['output_authority_epoch'] == 2
            producer_ref = forwarded[0]['accepted_use_ref']
            producer = journal.evidence.accepted_record(producer_ref)
            assert producer['producer_authority'] == authority
            assert producer['producer_action_id'] == command.id
        tail = journal.journal.checkpoint().tail
    # Reopen both owners with no current catalog available. State & Evidence decoding
    # and source-state replay must recover the same accepted producer meaning.
    monkeypatch.setattr('stratbox.actions.catalog.standard_action_catalog', unavailable_catalog)
    with StateEvidenceStore.open(tmp_path / 'journal') as journal, SQLiteSourceState(tmp_path / 'projection.sqlite') as state:
        SourceStateIndex(state).advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity, page_limit=3)
        assert state.checkpoint(journal.journal.stream_id).applied_through == tail
        assert journal.journal.checkpoint().consumers['source-state'] == tail
        if authority == 'validation':
            assert journal.evidence.authority(AuthorityQuery('validation_certificate', identity, producer_ref)).authorized
            assert any(output.certificate_count for output in
                state.read(('fixture',), stream_id=journal.journal.stream_id).results)
        else:
            assert journal.evidence.authority(AuthorityQuery('acquisition', identity, producer_ref)).authorized


def append_output(journal, *, action='command.fixture.producer', identity='evidence', output='proof', **metadata):
    return journal.acceptance.commit_acceptance(commit_id=identity, run_id='fixture', command_id=action,
        records=({'action_id': action, 'accepted_value_id': identity + '-use', 'value_identity': identity,
            'output_name': output, 'acquisition_evidence_id': identity, 'certificate_ids': (identity,), **metadata},))


def authorized(journal, kind, identity):
    return journal.evidence.authority(AuthorityQuery(kind, identity,
        AcceptedUseRef(journal.journal.stream_id, identity + '-use', identity))).authorized


def contract(authority='acquisition', **changes):
    return {'output_authority_epoch': 2, 'producer_authority': authority,
            'producer_action_id': 'command.fixture.producer', **changes}


@pytest.mark.parametrize('authority', ('acquisition', 'delivered_acquisition'))
def test_recorded_acquisition_policy_survives_a_renamed_evidence_port(authority):
    journal, state = StateEvidenceStore.memory(), MemorySourceState()
    append_output(journal, **contract(authority))
    SourceStateIndex(state).advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity)
    assert authorized(journal, 'acquisition', 'evidence')
    assert not authorized(journal, 'validation_certificate', 'evidence')


@pytest.mark.parametrize('action,output', (
    ('command.material.fetch', 'evidence'),
    ('command.observations.validate', 'dataset'),
))
def test_explicit_none_never_inherits_legacy_action_name_authority(action, output):
    journal, state = StateEvidenceStore.memory(), MemorySourceState()
    append_output(journal, action=action, output=output, **contract('none'))
    SourceStateIndex(state).advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity)
    assert not authorized(journal, 'acquisition', 'evidence')
    assert not authorized(journal, 'validation_certificate', 'evidence')


def test_loose_legacy_accepted_event_is_refused_before_projection(monkeypatch):
    from datetime import datetime, timezone
    from stratbox.core.observability.projections.source_state import project_page
    from stratbox.shared.data.journal import JournalFact, JournalPage
    monkeypatch.setattr('stratbox.actions.catalog.standard_action_catalog', unavailable_catalog)
    journal, state = StateEvidenceStore.memory(), MemorySourceState()
    data = {'accepted_value_id': 'legacy', 'value_identity': 'value', 'action_id': 'command.material.fetch'}
    with pytest.raises(ValueError, match='evidence.reserved_event'):
        journal.journal.append(kind='output.accepted', run_id='legacy', data=data)
    assert journal.journal.checkpoint().tail == 0
    fact = JournalFact(1, 'output.accepted', 'legacy', '', None, None, None, None, data,
        datetime(2026, 1, 1, tzinfo=timezone.utc), journal.journal.stream_id)
    with pytest.raises(ValueError, match='source_state.acceptance_event_required'):
        project_page(JournalPage(journal.journal.stream_id, 0, 1, (fact,), 1), journal.evidence)
    assert state.checkpoint(journal.journal.stream_id) is None


@pytest.mark.parametrize('metadata', (
    contract(output_authority_epoch=None),
    contract(output_authority_epoch=True),
    contract(output_authority_epoch=1),
    contract(output_authority_epoch='1'),
    contract(producer_authority=None),
    contract(producer_authority='unknown'),
    contract(producer_action_id=None),
    contract(producer_action_id=''),
    {'output_authority_epoch': 1},
    {'producer_authority': 'validation', 'producer_action_id': 'command.fixture.producer'},
))
def test_invalid_recorded_authority_keeps_durable_cursor_and_ack_unchanged(tmp_path, metadata, monkeypatch):
    journal = StateEvidenceStore.memory()
    append_output(journal, identity='valid-before-error', **contract('validation'))
    append_output(journal, **contract())
    resolver = journal._backend.acceptance_records
    def invalid_records(fact):
        for record in resolver(fact):
            if record.get('accepted_value_id') == 'evidence-use':
                record = {key: value for key, value in record.items() if key not in contract()}
                record.update(metadata)
            yield record
    monkeypatch.setattr(journal._backend, 'acceptance_records', invalid_records)
    with SQLiteSourceState(tmp_path / 'projection.sqlite') as state:
        with pytest.raises(ValueError, match='source_state.output_authority_invalid'):
            SourceStateIndex(state).advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity)
        assert state.checkpoint(journal.journal.stream_id) is None
        assert journal.journal.checkpoint().consumers['source-state'] == 0
        assert state.storage_usage()['hot_records'] == 0


def test_sdk_projection_surfaces_registered_authority_error_without_command_translation():
    from stratbox.shared.errors import StratboxValueError, standard_error_catalog
    journal, state = StateEvidenceStore.memory(), MemorySourceState()
    append_output(journal, **contract(producer_authority=None))
    with StrategyBox(providers={'source_state': state}, store=journal) as box:
        with pytest.raises(StratboxValueError) as failure:
            box.advance_source_state()
        assert failure.value.code == 'source_state.output_authority_invalid'
        assert failure.value.code in standard_error_catalog()
        assert state.checkpoint(journal.journal.stream_id) is None
        assert journal.journal.checkpoint().consumers['source-state'] == 0

