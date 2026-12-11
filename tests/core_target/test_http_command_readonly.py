"""Read acquisition must reject mutation-capable POST before invoking a provider."""
from dataclasses import replace

import pytest

from stratbox.actions.catalog import ActionCatalog, DomainCatalog
from stratbox.actions.commands.material.fetch import DEFINITION as FETCH
from stratbox.actions.model import (AccessRequirement, Call, CommandDefinition, GraphBody,
    InputRef, MethodRef, OperationDefinition, OutputRef, PortContract)
from stratbox.sdk import StrategyBox
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.materials.acquisition import RequestSpec
from stratbox.shared.errors.failures import ExecutionFailure


class Provider:
    def __init__(self):
        self.calls=0
    def fetch(self,request):
        self.calls+=1
        return Material(b"source response")


def test_concurrent_post_without_readonly_declaration_is_rejected_before_provider_call():
    provider=Provider()
    request=RequestSpec("https://example.test/report",method="POST",body=b"x=1",
        read_only=False,observation_id="same-observation")
    with StrategyBox(providers={"http":provider}) as box:
        first=box.submit("command.material.fetch",inputs={"request":request})
        second=box.submit("command.material.fetch",inputs={"request":request})
        results=(first.result(timeout=3),second.result(timeout=3))
        assert all(result.outcome=="failed" for result in results)
        assert all(not result.outputs for result in results)
    assert provider.calls==0


def test_explicit_readonly_post_remains_an_admitted_source_acquisition():
    provider=Provider()
    request=RequestSpec("https://rmsp.nalog.ru/statistics-proc.json",method="POST",
        form={"statDate":"10.11.2026"},read_only=True)
    with StrategyBox(providers={"http":provider}) as box:
        result=box.invoke("command.material.fetch",inputs={"request":request})
        assert result.outcome=="succeeded" and result.output("material").data==b"source response"
    assert provider.calls==1


def placement(inputs, settings, context):
    return {'value': 'staged'}


def test_missing_streaming_offer_blocks_static_and_dynamic_work():
    provider = Provider()
    request = RequestSpec('https://fixture.example/report')
    choose = CommandDefinition('command.fixture.placement', method=MethodRef(__name__ + ':placement'),
        outputs={'value': PortContract('placement', str)})
    operation = OperationDefinition('operation.fixture.placement', inputs=FETCH.inputs, outputs=FETCH.outputs,
        body=GraphBody((Call('placement', choose.id),
            Call('get', FETCH.id, {'request': InputRef('request')}, {'placement': OutputRef('placement')})),
            {name: OutputRef('get', name) for name in FETCH.outputs}))
    catalog = ActionCatalog({item.id: item for item in (choose, FETCH, operation)})
    with StrategyBox(catalog=catalog, domains=DomainCatalog({}), providers={'http': provider}) as box:
        with pytest.raises(ExecutionFailure, match='http.streaming_provider_required'):
            box.invoke(FETCH.id, inputs={'request': request}, parameters={'placement': 'staged'})
        readiness = box.preflight(FETCH.id, inputs={'request': request}, parameters={'placement': 'staged'})
        assert not readiness.admissible
        assert any(check.code == 'http.streaming_provider_required' for check in readiness.checks)
        with box.invoke(operation.id, inputs={'request': request}) as result:
            assert result.outcome == 'failed' and 'http.streaming_provider_required' in result.diagnostic_codes
            assert all(fact.command_id != FETCH.id for fact in box.session.journal.read(run_id=result.run_id)
                       if fact.kind == 'work.started')
    assert provider.calls == 0


_SAVED_FETCH = []


def bound_fetch(inputs, settings, context):
    http = context.provider('http')
    assert getattr(http, 'fetch_streamed', None) is None
    _SAVED_FETCH.append(http.fetch_buffered)
    request = inputs['request']
    if inputs.get('replace'):
        request = replace(request, url='https://other.example/report')
    return {'value': http.fetch_buffered(request).data}


def test_command_bound_http_rejects_other_requests_and_expires_on_return():
    provider = Provider()
    request = RequestSpec('https://fixture.example/report')
    command = CommandDefinition('command.fixture.bound_fetch', method=MethodRef(__name__ + ':bound_fetch'),
        inputs={'request': FETCH.inputs['request'], 'replace': PortContract('flag', bool, required=False)},
        outputs={'value': PortContract('value', bytes)}, required_providers={'http'},
        access_requirements=(AccessRequirement('http', 'fetch_buffered', input_name='request'),
            AccessRequirement('http', 'fetch_streamed', required=False, input_name='request')))
    with StrategyBox(catalog=ActionCatalog({command.id: command}), domains=DomainCatalog({}),
                     providers={'http': provider}) as box:
        with box.invoke(command.id, inputs={'request': request, 'replace': True}) as result:
            assert result.outcome == 'failed' and 'provider.undeclared' in result.diagnostic_codes
        with box.invoke(command.id, inputs={'request': request}) as result:
            assert result.output('value') == b'source response'
        with pytest.raises(ExecutionFailure, match='provider.undeclared'):
            _SAVED_FETCH[-1](request)
    assert provider.calls == 1
