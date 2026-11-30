"""Recorded producer authority survives renamed actions and durable replay."""
from dataclasses import replace

import pytest

from stratbox.actions.catalog import ActionCatalog, DomainCatalog, standard_action_catalog
from stratbox.actions.model import Call, GraphBody, InputRef, MethodRef, OperationDefinition, OutputRef
from stratbox.core.observability.journal.stream import FileJournal, MemoryJournal
from stratbox.core.observability.projections.source_state import SourceStateIndex
from stratbox.core.storage.filestore import LocalFileStore
from stratbox.core.storage.source_state import MemorySourceState, SQLiteSourceState
from stratbox.sdk import StrategyBox
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.history import make_validation_certificate
from stratbox.shared.data.materials.acquisition import RequestSpec
from stratbox.shared.data.materials.carriers import Material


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
            {'unit': 'RUB'}, issue_id='release')}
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
    with FileJournal(tmp_path / 'journal') as journal:
        with StrategyBox(catalog=catalog, domains=DomainCatalog({}), providers=providers,
                journal=journal, build_identity='authority-test') as box:
            with box.invoke(operation.id, inputs=inputs) as result:
                assert result.outcome == 'succeeded', result.diagnostic_codes
                value = result.output('forwarded')
                identity = (fingerprint(value.validation_certificates[0])
                    if authority == 'validation' else fingerprint(value))
            forwarded = [fact for fact in journal.read() if fact.kind == 'output.accepted'
                and fact.data.get('action_id') == operation.id]
            assert len(forwarded) == 1
            assert forwarded[0].output_name == 'forwarded'
            assert forwarded[0].data['output_authority_epoch'] == 1
            assert forwarded[0].data['producer_authority'] == authority
            assert forwarded[0].data['producer_action_id'] == command.id
        tail = journal.checkpoint().tail
    # Reopen both owners with no current catalog available. FileJournal decoding
    # and source-state replay must recover the same accepted producer meaning.
    monkeypatch.setattr('stratbox.actions.catalog.standard_action_catalog', unavailable_catalog)
    with FileJournal(tmp_path / 'journal') as journal, SQLiteSourceState(tmp_path / 'projection.sqlite') as state:
        SourceStateIndex(state).advance(journal, page_limit=3)
        assert state.checkpoint(journal.stream_id).applied_through == tail
        assert journal.checkpoint().consumers['source-state'] == tail
        if authority == 'validation':
            assert state.has_validation_certificate(identity)
            assert any(identity in output.certificate_ids for output in
                state.read(('fixture',), stream_id=journal.stream_id).outputs)
        else:
            assert state.has_acquisition_evidence(identity)


def append_output(journal, *, action='command.fixture.producer', identity='evidence', output='proof', **metadata):
    return journal.append(kind='output.accepted', run_id='fixture', command_id=action, output_name=output,
        data={'action_id': action, 'accepted_value_id': identity + '-use', 'value_identity': identity,
              'acquisition_evidence_id': identity, 'certificate_ids': (identity,), **metadata})


def contract(authority='acquisition', **changes):
    return {'output_authority_epoch': 1, 'producer_authority': authority,
            'producer_action_id': 'command.fixture.producer', **changes}


@pytest.mark.parametrize('authority', ('acquisition', 'delivered_acquisition'))
def test_recorded_acquisition_policy_survives_a_renamed_evidence_port(authority):
    journal, state = MemoryJournal(), MemorySourceState()
    append_output(journal, **contract(authority))
    SourceStateIndex(state).advance(journal)
    assert state.has_acquisition_evidence('evidence')
    assert not state.has_validation_certificate('evidence')


@pytest.mark.parametrize('action,output', (
    ('command.material.fetch', 'evidence'),
    ('command.observations.validate', 'dataset'),
))
def test_explicit_none_never_inherits_legacy_action_name_authority(action, output):
    journal, state = MemoryJournal(), MemorySourceState()
    append_output(journal, action=action, output=output, **contract('none'))
    SourceStateIndex(state).advance(journal)
    assert not state.has_acquisition_evidence('evidence')
    assert not state.has_validation_certificate('evidence')


def test_epoch_absence_keeps_frozen_historical_meaning_without_current_catalog(monkeypatch):
    monkeypatch.setattr('stratbox.actions.catalog.standard_action_catalog', unavailable_catalog)
    journal, state = MemoryJournal(), MemorySourceState()
    append_output(journal, action='command.material.fetch', identity='old-acquisition', output='evidence')
    append_output(journal, action='command.observations.validate', identity='old-validation')
    append_output(journal, action='command.fixture.renamed', identity='old-unqualified', output='evidence')
    SourceStateIndex(state).advance(journal)
    assert state.has_acquisition_evidence('old-acquisition')
    assert state.has_validation_certificate('old-validation')
    assert not state.has_acquisition_evidence('old-unqualified')
    assert not state.has_validation_certificate('old-unqualified')


@pytest.mark.parametrize('metadata', (
    contract(output_authority_epoch=None),
    contract(output_authority_epoch=True),
    contract(output_authority_epoch=2),
    contract(output_authority_epoch='1'),
    contract(producer_authority=None),
    contract(producer_authority='unknown'),
    contract(producer_action_id=None),
    contract(producer_action_id=''),
    {'output_authority_epoch': 1},
    {'producer_authority': 'validation', 'producer_action_id': 'command.fixture.producer'},
))
def test_invalid_recorded_authority_keeps_durable_cursor_and_ack_unchanged(tmp_path, metadata):
    journal = MemoryJournal()
    append_output(journal, identity='valid-before-error', **contract('validation'))
    append_output(journal, **metadata)
    with SQLiteSourceState(tmp_path / 'projection.sqlite') as state:
        with pytest.raises(ValueError, match='source_state.output_authority_invalid'):
            SourceStateIndex(state).advance(journal)
        assert state.checkpoint(journal.stream_id) is None
        assert journal.checkpoint().consumers['source-state'] == 0
        assert not state.has_validation_certificate('valid-before-error')
        assert not state.has_acquisition_evidence('evidence')


def test_sdk_projection_surfaces_registered_authority_error_without_command_translation():
    from stratbox.shared.errors import StratboxValueError, standard_error_catalog
    journal, state = MemoryJournal(), MemorySourceState()
    append_output(journal, **contract(producer_authority=None))
    with StrategyBox(providers={'source_state': state}, journal=journal) as box:
        with pytest.raises(StratboxValueError) as failure:
            box.advance_source_state()
        assert failure.value.code == 'source_state.output_authority_invalid'
        assert failure.value.code in standard_error_catalog()
        assert state.checkpoint(journal.stream_id) is None
        assert journal.checkpoint().consumers['source-state'] == 0

