"""Read and staging capabilities end together with the command that owns them."""
from dataclasses import replace
from threading import Event

import pytest

from stratbox.actions.catalog import ActionCatalog, DomainCatalog
from stratbox.actions.model import AccessRequirement, CommandDefinition, MethodRef, PortContract
from stratbox.core.runtime.access import scoped_provider
from stratbox.core.runtime.canonical_access import bind_canonical_reads
from stratbox.core.runtime.invocation import InvocationResources
from stratbox.core.storage.filestore import LocalFileStore
from stratbox.sdk import StrategyBox
from stratbox.shared.data.state_evidence import AcceptedUseRef
from stratbox.shared.errors.failures import ExecutionFailure


class _CanonicalRecords:
    def accepted_record(self, reference):
        return reference

    def value(self, reference):
        return reference.value_identity


def test_two_occurrences_get_distinct_declared_reads_for_the_same_provider():
    provider = _CanonicalRecords()
    reference = AcceptedUseRef('stream', 'selected', 'same-value')
    alternate = replace(reference, accepted_value_id='another-occurrence')
    for operation in ('accepted_record', 'value'):
        resources = InvocationResources()
        declarations = (AccessRequirement('products', operation, input_name='reference'),)
        reads = bind_canonical_reads('products', declarations, {'reference': reference},
            lambda _: None, lambda _: None)
        scoped = scoped_provider('products', provider, active_claims=frozenset,
            checkpoint=resources.check, resources=resources, canonical_reads=reads)
        selected = getattr(scoped, operation)
        assert selected(reference) == getattr(provider, operation)(reference)
        other = 'value' if operation == 'accepted_record' else 'accepted_record'
        assert not hasattr(scoped, other)
        with pytest.raises(ExecutionFailure, match='provider.undeclared'):
            selected(alternate)
        resources.close()
        with pytest.raises(ExecutionFailure, match='provider.undeclared'):
            selected(reference)


_started, _continue = Event(), Event()
_opened = []


def read_and_stage(inputs, settings, context):
    opener = context.provider('filestore').open_read
    file = opener(inputs['path'])
    stage = context.stage()
    stage.write(file.read())
    reference = stage.seal()
    manager = context.open_staged(reference)
    staged = manager.__enter__()
    _opened.append((opener, file, stage, manager, staged, context.budget.usage))
    _started.set()
    if inputs['ending'] == 'failed':
        raise ValueError('Fixture failure')
    if inputs['ending'] == 'cancelled':
        _continue.wait(5)
        context.checkpoint()
    return {'size': reference.identity.size}


@pytest.mark.parametrize('ending', ('succeeded', 'failed', 'cancelled'))
def test_invocation_closes_read_handles_on_all_outcomes(tmp_path, ending):
    raw = LocalFileStore(tmp_path)
    raw.write_bytes('selected', b'exact')
    command = CommandDefinition('command.fixture.read_lifetime',
        inputs={'path': PortContract('path', str), 'ending': PortContract('ending', str)},
        outputs={'size': PortContract('size', int)}, method=MethodRef(__name__ + ':read_and_stage'),
        required_providers=frozenset({'filestore'}),
        access_requirements=(AccessRequirement('filestore', 'read', input_name='path'),))
    _started.clear()
    _continue.clear()
    _opened.clear()
    try:
        with StrategyBox(catalog=ActionCatalog({command.id: command}), domains=DomainCatalog({}),
                         providers={'filestore': raw}) as box:
            run = box.submit(command.id, inputs={'path': 'selected', 'ending': ending})
            assert _started.wait(5)
            if ending == 'cancelled':
                run.cancel()
                _continue.set()
            with run.result(timeout=5) as result:
                assert result.outcome == ending
            opener, file, stage, _, staged, meter = _opened[0]
            assert file.closed and staged.closed
            with pytest.raises(ExecutionFailure, match='provider.undeclared'):
                opener('selected')
            with pytest.raises(ExecutionFailure, match='provider.undeclared'):
                stage.tell()
            with pytest.raises(ExecutionFailure, match='provider.undeclared'):
                meter()
    finally:
        _continue.set()
        _opened.clear()
