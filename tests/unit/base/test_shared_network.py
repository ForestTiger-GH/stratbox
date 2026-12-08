"""One execution service shares HTTP work while retaining each consumer's evidence."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from datetime import datetime, timezone
from io import BytesIO
from threading import Event, Lock
from time import monotonic, sleep

import pytest

from stratbox.core.network import HttpFailure,HttpRequest,HttpResponse,HttpsEndpoint,RequestsTransport,RetryPolicy,exchange,exchange_into
from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.sdk import StrategyBox
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.materials.acquisition import RequestSpec, request_identity
from stratbox.shared.identity import ByteIdentity

ENDPOINT=HttpsEndpoint("fixture.example","/",subtree=True,allow_query=True)
REQUEST=HttpRequest("GET","https://fixture.example/workbook",(ENDPOINT,))


def response(body=b"workbook",status=200):
    return HttpResponse(status,body,{},datetime.now(timezone.utc),"https://fixture.example")

def eventually(check, seconds=2):
    deadline = monotonic() + seconds
    while monotonic() < deadline:
        if check():
            return
        sleep(0.005)
    assert check()

class CountingTransport:
    def __init__(self):
        self.calls = 0
        self.closed = False

    def exchange(self, request, *, cancelled=None):
        self.calls += 1
        return response()

    def close(self):
        self.closed = True

def test_pool_close_waits_for_active_response_and_preserves_borrowed_session():
    import requests
    from requests.structures import CaseInsensitiveDict
    entered, release = Event(), Event()

    class Wire:
        status_code = 200
        headers = CaseInsensitiveDict({"content-length": "2"})
        def __init__(self):
            self.raw = self
            self.body = BytesIO(b"ok")
        def __enter__(self):
            entered.set()
            assert release.wait(2)
            return self
        def __exit__(self, *exc):
            self.body.close()
        def read1(self, size, *, decode_content):
            return self.body.read(size)

    class Session:
        def __init__(self):
            self.closed = False
        def get_adapter(self, url):
            return self
        def send(self, *args, **kwargs):
            return Wire()
        def close(self):
            self.closed = True

    session = Session()
    transport = RequestsTransport(session=session, own_session=True)
    with ThreadPoolExecutor(2) as pool:
        running = pool.submit(transport.exchange, REQUEST)
        assert entered.wait(2)
        closing = pool.submit(transport.close)
        eventually(lambda: transport._closing)
        assert not closing.done() and not session.closed
        release.set()
        assert running.result(2).body == b"ok"
        closing.result(2)
    assert session.closed
    assert transport.exchange(REQUEST).reason == "capability_missing"
    borrowed = Session()
    RequestsTransport(session=borrowed).close()
    assert not borrowed.closed

def test_requests_pool_reuses_a_live_https_connection(tmp_path, monkeypatch):
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    from shutil import which
    import socket
    import ssl
    import subprocess
    from threading import Thread

    openssl = which("openssl")
    if openssl is None:
        pytest.skip("OpenSSL is needed for a local HTTPS fixture")
    cert, key = tmp_path / "cert.pem", tmp_path / "key.pem"
    subprocess.run([openssl, "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1",
        "-subj", "/CN=fixture.example", "-addext", "subjectAltName=DNS:fixture.example",
        "-keyout", str(key), "-out", str(cert)], check=True, capture_output=True, timeout=30)
    received, connections = [], []

    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"
        def do_GET(self):
            received.append(self.path)
            self.send_response(200)
            self.send_header("Content-Length", "2")
            self.end_headers()
            self.wfile.write(b"ok")
        def log_message(self, *_):
            pass

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        tls.load_cert_chain(str(cert), str(key))
        server.socket = tls.wrap_socket(server.socket, server_side=True)
        serving = Thread(target=server.serve_forever, daemon=True)
        serving.start()
        real_socket, real_lookup = socket.socket, socket.getaddrinfo
        class FixtureSocket(real_socket):
            def connect(self, address):
                if address == ("127.0.0.1", 443):
                    connections.append(address)
                    address = server.server_address
                return super().connect(address)
        def lookup(host, port, *args, **kwargs):
            if host == "fixture.example":
                return [(socket.AF_INET, socket.SOCK_STREAM, socket.IPPROTO_TCP, "", ("127.0.0.1", 443))]
            return real_lookup(host, port, *args, **kwargs)
        monkeypatch.setattr(socket, "socket", FixtureSocket)
        monkeypatch.setattr(socket, "getaddrinfo", lookup)
        try:
            with RequestsTransport(ca_bundle=str(cert)) as transport:
                assert exchange(REQUEST, transport=transport).body == b"ok"
                assert exchange(replace(REQUEST, url="https://fixture.example/second"), transport=transport).body == b"ok"
            assert received == ["/workbook", "/second"]
            assert len(connections) == 1
        finally:
            server.shutdown()
            serving.join(3)


class Fetcher:
    def __init__(self):self.calls=0;self.lock=Lock()
    def fetch(self,request):
        with self.lock:self.calls+=1
        return Material(b"workbook")


def checked(result):
    assert result.outcome=="succeeded",result.diagnostics
    return result


def fetch(box,request):
    return box.invoke("command.material.fetch",inputs={"request":request})


def test_preparing_one_locator_twice_uses_each_runs_observation_id():
    with StrategyBox() as box:
        with box.invoke("command.request.prepare", inputs={"locator": REQUEST.url}) as first:
            assert checked(first).output("request").observation_id == first.run_id
            previous = first.run_id
        with box.invoke("command.request.prepare", inputs={"locator": REQUEST.url}) as second:
            assert checked(second).output("request").observation_id == second.run_id
            assert second.run_id != previous


def test_request_body_observation_access_scope_and_limits_are_exact_work_boundaries():
    backend=Fetcher();base=RequestSpec(REQUEST.url,observation_id="observation-a")
    with StrategyBox(providers={"http":backend}) as box:
        results=[checked(fetch(box,base)),checked(fetch(box,base))]
        assert backend.calls==2
        changed=(replace(base,observation_id="observation-b"),replace(base,headers={"accept":"text/csv"}),
            replace(base,timeout=10),replace(base,max_bytes=123),replace(base,metadata={"access_scope":"different"}),
            replace(base,method="POST",body=b"A"),replace(base,method="POST",body=b"B"))
        for item in changed:results.append(checked(fetch(box,item)))
        assert backend.calls==2+len(changed)
        assert len({request_identity(item) for item in changed})==len(changed)


def test_completed_mutable_observations_fetch_again_with_explicit_freshness():
    backend=Fetcher()
    with StrategyBox(providers={"http":backend}) as box:
        a=checked(fetch(box,RequestSpec(REQUEST.url)))
        b=checked(fetch(box,RequestSpec(REQUEST.url)))
        assert backend.calls==2
        request=RequestSpec(REQUEST.url,observation_id="same")
        c=checked(fetch(box,request));d=checked(fetch(box,request))
        assert backend.calls==4 and c.output("material").identity==d.output("material").identity
        checked(fetch(box,replace(request,freshness="fresh")))
        checked(fetch(box,replace(request,freshness="fresh")))
        assert backend.calls==6


@pytest.mark.parametrize("cancel_first",(True,False))
def test_cancelling_one_consumer_preserves_another_consumer_of_the_shared_body(cancel_first):
    entered,release=Event(),Event()
    class Blocked(Fetcher):
        def fetch(self,request):
            self.calls+=1;entered.set()
            assert release.wait(3)
            return Material(b"workbook")
    backend=Blocked();journal=StateEvidenceStore.memory()
    with StrategyBox(providers={"http":backend},store=journal) as box:
        request=RequestSpec(REQUEST.url,observation_id="same")
        first=box.submit("command.material.fetch",inputs={"request":request})
        assert entered.wait(2)
        second=box.submit("command.material.fetch",inputs={"request":request})
        eventually(lambda:any(f.kind=="work.joined" for f in journal.journal.read()))
        cancelled,remaining=(first,second) if cancel_first else (second,first)
        cancelled.cancel();release.set()
        assert cancelled.result(3).outcome=="cancelled"
        assert checked(remaining.result(3)).output("material").data==b"workbook"
        assert backend.calls==1


def test_failed_http_work_is_not_cached_and_each_retry_remains_explicit():
    class Failed(Fetcher):
        def fetch(self,request):self.calls+=1;return response(status=503)
    backend=Failed();request=RequestSpec(REQUEST.url,observation_id="same")
    with StrategyBox(providers={"http":backend}) as box:
        assert fetch(box,request).outcome=="failed"
        assert fetch(box,request).outcome=="failed"
        assert backend.calls==2


@pytest.mark.parametrize("operation", ("exchange", "request", "send"))
def test_two_sources_share_projected_fetch_with_independent_attribution(operation):
    entered, release = Event(), Event()
    calls = []

    def projected_exchange(self, request):
        assert isinstance(request, HttpRequest)
        calls.append(request)
        entered.set()
        assert release.wait(3)
        return response()

    backend = type("ProjectedAdapter", (), {operation: projected_exchange})()
    journal = StateEvidenceStore.memory()
    base = RequestSpec(REQUEST.url, observation_id="same")
    left = replace(base, source_id="series-a", metadata={"first_only": "A", "filename": "override.xlsx"})
    right = replace(base, source_id="series-b", metadata={"second_only": "B"})
    with StrategyBox(providers={"http":backend},store=journal) as box:
        first = box.submit("command.material.fetch", inputs={"request": left})
        assert entered.wait(2)
        second = box.submit("command.material.fetch", inputs={"request": right})
        try:
            eventually(lambda: any(f.kind == "work.joined" for f in journal.journal.read()))
        finally:
            release.set()
        a,b=checked(first.result(3)),checked(second.result(3))
        assert len(calls) == 1
        assert a.output("material").source_id=="series-a" and b.output("material").source_id=="series-b"
        assert a.output("material").metadata == {"url": base.url, "filename": "override.xlsx", "first_only": "A"}
        assert b.output("material").metadata == {"url": base.url, "filename": "workbook", "second_only": "B"}
        assert a.output("request").metadata == left.metadata
        assert b.output("request").metadata == right.metadata
        assert a.output("material").identity==b.output("material").identity==ByteIdentity.of(b"workbook")
        assert a.output("evidence")==b.output("evidence")
        assert sum(result.resources.get("requests",0) for result in (a,b))==1
        assert sum(result.resources.get("wire_bytes",0) for result in (a,b))==8
        facts=journal.journal.read()
        assert sum(f.kind=="work.started" for f in facts)==1
        assert sum(f.kind=="work.joined" for f in facts)==1
        assert len({f.physical_work_id for f in facts if f.physical_work_id})==1
        assert "fixture.example" not in repr(facts)


@pytest.mark.parametrize(("left_change", "right_change"), [
    ({}, {"observation_id": "different"}),
    ({"freshness": "fresh"}, {"freshness": "fresh"}),
    ({"freshness": "other"}, {"freshness": "other"}),
    ({}, {"metadata": {"access_scope": "other"}}),
    ({"method": "POST", "form": {"a": "1", "b": "2"}},
     {"method": "POST", "form": {"b": "2", "a": "1"}}),
])
def test_projected_active_fetch_separates_distinct_transport_work(left_change, right_change):
    entered, release = Event(), Event()
    calls = []

    class ProjectedAdapter:
        def exchange(self, request):
            calls.append(request)
            entered.set()
            assert release.wait(3)
            return response()

    base = RequestSpec(REQUEST.url, observation_id="same")
    with StrategyBox(providers={"http": ProjectedAdapter()}) as box:
        first = box.submit("command.material.fetch", inputs={"request": replace(base, **left_change)})
        assert entered.wait(2)
        second = box.submit("command.material.fetch", inputs={"request": replace(base, **right_change)})
        try:
            eventually(lambda: len(calls) == 2)
        finally:
            release.set()
        with first.result(3) as left, second.result(3) as right:
            checked(left)
            checked(right)


def test_legacy_fetch_reads_source_and_metadata_as_part_of_a_live_request():
    entered, release = Event(), Event()
    requests = []

    class LegacyAdapter:
        def fetch(self, request):
            requests.append(request)
            entered.set()
            assert release.wait(3)
            return Material(f"{request.source_id}:{request.metadata['variant']}".encode())

    base = RequestSpec(REQUEST.url, source_id="series-a", observation_id="same", metadata={"variant": "one"})
    with StrategyBox(providers={"http": LegacyAdapter()}) as box:
        first = box.submit("command.material.fetch", inputs={"request": base})
        assert entered.wait(2)
        changed = replace(base, source_id="series-b", metadata={"variant": "two"})
        second = box.submit("command.material.fetch", inputs={"request": changed})
        try:
            eventually(lambda: len(requests) == 2)
        finally:
            release.set()
        with first.result(3) as left, second.result(3) as right:
            assert checked(left).output("material").data == b"series-a:one"
            assert checked(right).output("material").data == b"series-b:two"


def test_shared_http_failure_keeps_each_consumers_request_labels():
    entered, release = Event(), Event()
    calls = []

    class NotFound:
        def exchange(self, request):
            calls.append(request)
            entered.set()
            assert release.wait(3)
            return response(body=b"", status=404)

    base = RequestSpec(REQUEST.url, source_id="series-a", observation_id="same", metadata={"issue_id": "issue-a"})
    journal = StateEvidenceStore.memory()
    with StrategyBox(providers={"http": NotFound()}, store=journal) as box:
        first = box.submit("command.material.fetch", inputs={"request": base})
        assert entered.wait(2)
        other = replace(base, source_id="series-b", metadata={})
        second = box.submit("command.material.fetch", inputs={"request": other})
        try:
            eventually(lambda: any(f.kind == "work.joined" for f in journal.journal.read()))
        finally:
            release.set()
        with first.result(3) as left, second.result(3) as right:
            assert len(calls) == 1
            assert left.outcome == right.outcome == "failed"
            a = next(item for item in left.diagnostics if item.code == "http.not_found")
            b = next(item for item in right.diagnostics if item.code == "http.not_found")
            assert a.context["request_ref"] == b.context["request_ref"]
            assert a.context["source_ref"] == "series-a" and a.context["issue_ref"] == "issue-a"
            assert b.context["source_ref"] == "series-b" and "issue_ref" not in b.context


def test_stream_failure_removes_partial_staging():
    from requests.structures import CaseInsensitiveDict
    class ShortWrite(BytesIO):
        def write(self,value):super().write(value[:2]);return 2
    class Wire:
        status_code=200
        headers=CaseInsensitiveDict({"content-length":"8"})
        def __init__(self):self.raw=self;self.body=BytesIO(b"workbook")
        def __enter__(self):return self
        def __exit__(self,*exc):self.body.close()
        def read1(self,size,*,decode_content):return self.body.read(size)
    class Session:
        def get_adapter(self,url):return self
        def send(self,*args,**kwargs):return Wire()
    sink=ShortWrite()
    result=exchange_into(REQUEST,sink,transport=RequestsTransport(session=Session()))
    assert result.reason=="staging_failed" and sink.getvalue()==b""
