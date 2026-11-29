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


def test_unsolicited_304_retries_once_then_reports_missing_retained_body():
    response=HttpResponse(304,b'',{},datetime.now(timezone.utc),'https://publisher.example')
    provider=FailedTransport(response)
    with StrategyBox(providers={'http':provider}) as box:
        with box.invoke('command.material.fetch',inputs={'request':RequestSpec('https://publisher.example/report')}) as result:
            assert result.outcome=='failed'
            assert 'http.retained_body_required' in result.diagnostic_codes
    assert provider.calls==2
