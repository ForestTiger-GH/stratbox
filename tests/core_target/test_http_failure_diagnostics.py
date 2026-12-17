"""Transport failures have the same typed meaning for both material carriers."""
from datetime import datetime, timezone

import pytest

from stratbox.core.network.contracts import HttpFailure, HttpResponse, HttpStreamResponse
from stratbox.shared.identity import ByteIdentity
from stratbox.shared.data.materials.acquisition import RequestSpec, request_identity
from stratbox.shared.errors.context import safe_reference
from stratbox.sdk import StrategyBox


class FailedTransport:
    def __init__(self,value): self.value,self.calls=value,0
    def exchange(self,request):
        self.calls+=1
        return self.value
    def exchange_into(self,request,sink,**kwargs):
        self.calls+=1
        if isinstance(self.value,HttpResponse):
            return HttpStreamResponse(self.value,ByteIdentity.of(b''))
        return self.value


@pytest.mark.parametrize('placement',['buffered','staged'])
@pytest.mark.parametrize('reason,code',[
    ('timeout','http.timeout'),('connection_error','http.connection_failed'),
    ('destination_forbidden','http.destination_forbidden'),('response_too_large','http.response_limit'),
    ('invalid_http','http.invalid_response'),('truncated','http.truncated')])
def test_http_failure_cannot_become_a_successful_http_response(placement,reason,code):
    provider=FailedTransport(HttpFailure(reason,'body'))
    with StrategyBox(providers={'http':provider}) as box:
        with box.invoke('command.material.fetch',inputs={'request':RequestSpec('https://publisher.example/report')},
                parameters={'placement':placement}) as result:
            assert result.outcome=='failed' and not result.outputs
            occurrence=next(item for item in result.diagnostics if item.code==code)
            assert dict(occurrence.context)=={'reason':reason,'stage':'body',
                'request_ref':safe_reference(request_identity(RequestSpec('https://publisher.example/report')))}
            assert 'http.response_failed' not in result.diagnostic_codes
    assert provider.calls==1


@pytest.mark.parametrize('placement',['buffered','staged'])
@pytest.mark.parametrize('status,code',[(401,'http.unauthorized'),(403,'http.forbidden'),(404,'http.not_found'),
    (429,'http.rate_limited'),(503,'http.server_error')])
def test_status_failure_retains_exact_status_without_dynamic_code(placement,status,code):
    response=HttpResponse(status,b'',{'retry-after':'15'},datetime.now(timezone.utc),'https://publisher.example')
    provider=FailedTransport(response)
    with StrategyBox(providers={'http':provider}) as box:
        with box.invoke('command.material.fetch',inputs={'request':RequestSpec('https://publisher.example/report')},
                parameters={'placement':placement}) as result:
            occurrence=next(item for item in result.diagnostics if item.code==code)
            assert occurrence.context['status_code']==status
            assert ':' not in occurrence.code
    assert provider.calls==1


@pytest.mark.parametrize('action,placement', [
    ('command.material.fetch', 'buffered'),
    ('command.material.fetch', 'staged'),
    ('command.material.receive', 'staged'),
])
def test_local_origin_suspension_preserves_request_without_fabricating_a_reply(tmp_path, action, placement):
    from stratbox.core.effects.state import FileEffectState
    from stratbox.core.storage.evidence.store import StateEvidenceStore
    from stratbox.core.storage.filestore import LocalFileStore

    provider = FailedTransport(HttpFailure('origin_suspended', 'admission'))
    request = RequestSpec('https://publisher.example/report', source_id='fixture.table',
                          metadata={'issue_id': '2026-06-01'})
    inputs = {'request': request}
    if action == 'command.material.receive':
        inputs['destination'] = 'originals'
    providers = {'http': provider, 'filestore': LocalFileStore(tmp_path / 'materials'),
                 'effect_state': FileEffectState(tmp_path / 'effects')}
    with StateEvidenceStore.open(tmp_path / 'journal') as journal:
        with StrategyBox(store=journal, providers=providers) as box:
            with box.invoke(action, inputs=inputs, parameters={'placement': placement}) as result:
                assert result.outcome == 'failed' and not result.outputs
                assert 'http.forbidden' not in result.diagnostic_codes
                assert 'diagnostic.contract_violation' not in result.diagnostic_codes
                occurrence = next(d for d in result.diagnostics if d.code == 'http.origin_suspended')
                assert dict(occurrence.context) == {
                    'stage': 'admission', 'reason': 'origin_suspended',
                    'request_ref': safe_reference(request_identity(request)),
                    'source_ref': safe_reference(request.source_id),
                    'issue_ref': safe_reference(request.metadata['issue_id']),
                }
            assert box.session.staging.status()['objects'] == 0
    assert provider.calls == 1


def test_origin_suspension_admits_only_local_admission_evidence():
    from stratbox.shared.errors import standard_error_catalog

    definition = standard_error_catalog()['http.origin_suspended']
    assert definition.default_retry.value == 'after_access_check'
    context = {'reason': 'origin_suspended', 'stage': 'admission'}
    assert dict(definition.validate_context(context)) == context
    for invalid in ({'status_code': 403}, {'stage': 'response'}, {'reason': 'destination_forbidden'}):
        with pytest.raises(ValueError):
            definition.validate_context({**context, **invalid})


def test_unsolicited_304_retries_once_then_reports_missing_retained_body():
    response=HttpResponse(304,b'',{},datetime.now(timezone.utc),'https://publisher.example')
    provider=FailedTransport(response)
    with StrategyBox(providers={'http':provider}) as box:
        with box.invoke('command.material.fetch',inputs={'request':RequestSpec('https://publisher.example/report')}) as result:
            assert result.outcome=='failed'
            assert 'http.retained_body_required' in result.diagnostic_codes
    assert provider.calls==2
