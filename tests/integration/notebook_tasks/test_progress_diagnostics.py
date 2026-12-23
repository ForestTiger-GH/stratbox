"""Operational unit evidence stays separate from verified downloads."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from datetime import datetime, timezone
from hashlib import sha256
import json
from threading import Event
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from stratbox.core.network import HttpFailure, HttpRequest, HttpResponse, HttpsEndpoint
from stratbox.sdk.space.acquisition.network import SourceNetwork
from stratbox.sdk.space.contracts import SpaceResult
from stratbox.sdk.analytical.execution.context import TaskContext
from stratbox.sdk.analytical.execution.progress import TaskProgress
from stratbox.sdk.analytical.machine import analytical_progress_view
from stratbox.sdk.formatting import format_analytical_progress


def test_stages_visible_before_completion_and_retained_in_terminal_view(tmp_path):
    progress = TaskProgress('banking_forms', 'sample')
    profile = SimpleNamespace(box=SimpleNamespace(settings=SimpleNamespace(max_workers=2)),
                              providers={'filestore': None})
    state = SimpleNamespace(directory=tmp_path, entry={'task': {'run_id': progress.run_id}})
    context = TaskContext(profile, tmp_path, tmp_path, 'offline', run_state=state, progress=progress)
    progress.attach(context)
    group = 'form_135_issues'
    issue = '2026-10-01'
    context.stage(group, issue, 'found')
    first = progress.snapshot()
    assert first.units['latest']['stage'] == 'found' and not first.coverage
    context.stage(group, issue, 'found')
    context.stage(group, issue, 'extracting')
    context.record(issue, group=group, status='failed', diagnostic='forms.read_failed')
    view = progress.snapshot()
    assert view.revision > first.revision
    assert view.units['stages'] == {'found': 1, 'extracting': 1, 'failed': 1}
    assert view.units['recent_issues'][0]['diagnostic'] == 'forms.read_failed'
    assert view.coverage[group]['failed'] == 1
    assert issue in format_analytical_progress(view)
    assert 'forms.read_failed' in format_analytical_progress(view)
    assert analytical_progress_view(view)['units'] == view.units
    journal = tmp_path / 'stages.jsonl'
    assert [json.loads(row)['stage'] for row in journal.read_text().splitlines()] == [
        'found', 'found', 'extracting', 'failed']
    assert progress.terminal_work()['units'] == view.units
    progress.finish({'execution': 'failed', 'coverage': 'none'})
    assert progress.snapshot().units == view.units


def test_companions_are_verified_once_and_reports_survive_failed_runs(tmp_path):
    from stratbox.sdk.space.results.uses import bind_outputs, result_digest

    owner = tmp_path / '.stratbox' / 'deliveries' / 'dbf_csv' / 'previous'
    owner.mkdir(parents=True)
    file = owner / 'report.json'
    file.write_bytes(b'{}')
    artifact = {'name': file.name, 'role': 'report', 'delivery': 'confirmed',
                'size': 2, 'sha256': sha256(b'{}').hexdigest()}
    manifest = {'task': {'name': 'dbf_csv', 'run_id': 'current'}, 'reused_from': 'previous',
                'artifacts': [artifact, {**artifact, 'name': '../report.json'}], 'space_roles': {},
                'outcome': {'execution': 'succeeded'}}
    refs = tuple(SimpleNamespace(role='technical', member=name, relative_path=name, key='technical/' + name,
                                 space_id='space', prefix='tables', revision=1, build=1, basis='fixture',
                                 parent_path=None, sha256=sha256(name.encode()).hexdigest(), size=len(name))
                 for name in ('x.csv', 'x.csv.preservation.json'))
    bind_outputs(manifest, refs, ())
    manifest['space_snapshot'] = 'snapshot'
    snapshots = {'snapshot': {'metadata': {'result_digest': result_digest(manifest)}}}
    store = SimpleNamespace(checked=tmp_path.joinpath, path=Mock(side_effect=lambda ref: tmp_path / ref.member),
                            snapshot_info=snapshots.__getitem__)
    result = SpaceResult(store, tmp_path / 'manifest.json', manifest, refs)
    all_files, primary = result.presentation()
    assert len(all_files) == store.path.call_count == 2
    assert primary == (tmp_path / 'x.csv',)
    assert result.files(role='metadata') == (tmp_path / 'x.csv.preservation.json',)
    assert result.reports() == result.files(role='report') == (file,)
    failed = replace(result, manifest={**manifest, 'outcome': {'execution': 'failed'}})
    assert not failed.downloads() and failed.reports() == (file,)
    file.write_bytes(b'[]')
    assert not result.reports()
    with pytest.raises(ValueError):
        replace(result, manifest={**manifest, 'reused_from': '../other'}).reports()


def test_source_network_rejects_cancelled_and_expired_waiters_before_provider():
    ready, release = Event(), Event()
    request = HttpRequest('GET', 'https://www.cbr.ru/test', (HttpsEndpoint('www.cbr.ru', '/test'),))

    def receive(request):
        ready.set()
        assert release.wait(5)
        return HttpResponse(200, b'body', {}, datetime.now(timezone.utc), 'https://www.cbr.ru', wire_size=7)

    transport = SourceNetwork(SimpleNamespace(exchange=receive), 'update', 'cbr', capacity=1)
    with ThreadPoolExecutor(max_workers=1) as pool:
        sent = pool.submit(transport.exchange, request)
        try:
            assert ready.wait(5)
            assert transport.exchange(request, cancelled=lambda: True) == HttpFailure('cancelled', 'admission')
            assert transport.exchange(replace(request, deadline_seconds=0.01)) == HttpFailure('timeout', 'admission')
        finally:
            release.set()
        assert sent.result().body == b'body'
    assert transport.traffic() == {'capacity': 1, 'calls': 1, 'peak_active': 1, 'responses': 1,
                                   'not_modified': 0, 'wire_bytes': 7, 'response_bytes': 4}
