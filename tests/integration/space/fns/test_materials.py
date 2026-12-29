"""Original admission, verified local reuse and independent consumption."""
from dataclasses import replace
from hashlib import sha256
import json
from threading import Event
from types import SimpleNamespace

import pytest

from stratbox.core.commands.materials import material_identify
from stratbox.sdk import DataSpace
from stratbox.shared.data.materials.attribution import IdentifiedMaterial, SourceClaim
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.errors.failures import ExecutionFailure

from .fixtures import LEGAL, SME, SME_DAY, Counters, Publisher, sme_json


def test_incoming_inventory_and_open_never_confirm_a_publisher(tmp_path, monkeypatch):
    counts = Counters()
    counts.observe(monkeypatch)
    http = Publisher(counts)
    with DataSpace.open(tmp_path, network='registered', providers={'http': http}) as space:
        missing = space.inspect_inventory(SME, issues=(SME_DAY,), roles=('originals',))
        assert not missing['inventory'] and (SME_DAY, 'originals') in missing['gaps']
        assert missing['coverage']['publisher'] == 'unobserved'
        with pytest.raises(FileNotFoundError):
            space.open_original(SME, issue=SME_DAY)
        assert not counts.calls['commit']
        (space.incoming(SME) / 'manual.json').write_bytes(sme_json())
        admitted = space.acquire(SME, issue=SME_DAY)
        ref = admitted.original_ref
        assert ref.sha256 == sha256(sme_json()).hexdigest()
        assert counts.calls['commit'] == 1
        for verify, state in ((False, 'indexed'), (True, 'ready')):
            review = space.inspect_inventory(SME, issues=(SME_DAY,), roles=('originals',), verify=verify)
            candidate, = review['inventory']
            assert (candidate.key, candidate.state, candidate.issue) == (ref.key, state, SME_DAY)
            assert review['coverage']['publisher'] == 'unobserved'
        selected = space.open_original(SME, issue=SME_DAY, sha256=ref.sha256)
        assert selected.parent == ref
        assert selected.material.data == sme_json()
        assert counts.calls['commit'] == 1
        assert not counts.calls['parse'] and not counts.calls['decode']
        assert not http.requests


def test_one_publisher_read_and_no_implicit_writes(tmp_path, monkeypatch):
    counts = Counters()
    counts.observe(monkeypatch)
    http = Publisher(counts)
    with DataSpace.open(tmp_path, network='registered', providers={'http': http}) as space:
        parsed = space.process_original(SME, issue=SME_DAY)
        assert parsed.parse_error is None and parsed.dataset.issue_id == SME_DAY
        assert parsed.original_ref is None and not counts.calls['commit']
        assert not space.inventory(SME) and not space.inventory(SME, role='records')
        assert counts.calls['index'] == counts.calls['asset'] == 1
        assert counts.calls['decode'] == counts.calls['parse'] == 1
        retained = space.retain_original(SME, issue=SME_DAY, material=parsed.source.material)
        assert retained.sha256 == parsed.source.material.identity.sha256
        assert counts.calls['commit'] == 1
        assert counts.calls['decode'] == counts.calls['parse'] == 1
        assert counts.calls['index'] == counts.calls['asset'] == 1
        assert counts.calls['receipt'] == 2

    with DataSpace.open(tmp_path, mode='offline') as space:
        replay = space.process_original(SME, reference=retained, retain=True)
        assert replay.dataset.rows == parsed.dataset.rows
        assert replay.original_ref == retained
        assert not space.inventory(SME, role='records')
    assert counts.calls['commit'] == 1
    assert counts.calls['parse'] == 2


def test_retain_never_falls_through_to_http_or_relabels_a_claim(tmp_path, monkeypatch):
    counts = Counters()
    counts.observe(monkeypatch)
    http = Publisher(counts)
    mixed = IdentifiedMaterial(Material(sme_json(), source_id=LEGAL),
                               SourceClaim(SME, SME_DAY, 'statistics'))
    with DataSpace.open(tmp_path, network='registered', providers={'http': http}) as space:
        for material in (None, mixed, Material(sme_json(), source_id=LEGAL),
                         Material(sme_json(), metadata={'asset_id': 'other'}),
                         Material(sme_json(), metadata={'issue_id': '2026-10-10'})):
            with pytest.raises(ValueError):
                space.retain_original(SME, issue=SME_DAY, material=material)
        with pytest.raises(ValueError, match='original_pin_mismatch'):
            space.retain_original(SME, issue=SME_DAY, material=sme_json(), sha256='0' * 64)
        assert not space.inventory(SME)
    assert not http.requests and not counts.calls['commit'] and not counts.calls['parse']


def test_identified_material_cannot_bypass_the_occurrence_check():
    claim = SourceClaim(SME, SME_DAY, 'statistics')
    accepted = IdentifiedMaterial(Material(sme_json(), source_id=SME), claim)
    for wrong in (replace(claim, issue_id='2026-10-10'), replace(claim, asset_id='other')):
        with pytest.raises(ExecutionFailure) as failure:
            material_identify({'material': accepted, 'claim': wrong}, {}, SimpleNamespace(parameters={}))
        assert failure.value.code == 'source.context_conflict'


def test_occurrence_pin_cannot_be_substituted_or_fall_back(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        first = space.retain_original(SME, issue=SME_DAY, material=sme_json())
        later = space.retain_original(SME, issue=SME_DAY, material=sme_json() + b'\n')
        assert first.key != later.key
        assert space.open_original(SME, reference=first).material.data == sme_json()
        assert space.open_original(SME, issue=SME_DAY).parent == later
        with pytest.raises(ValueError):
            space.open_original(SME, reference=first, sha256=later.sha256)
        with pytest.raises(ValueError):
            space.open_original(SME, reference=first, issue='2026-10-10')
        with pytest.raises(ValueError):
            space.open_original(SME, reference=replace(first, metadata={**first.metadata, 'target': LEGAL}))
        with pytest.raises(ValueError):
            space.process_original(SME, reference=first, material=sme_json())


def test_independent_retention_failure_preserves_the_parse(tmp_path, monkeypatch):
    from stratbox.domains.russia.fns.methods.interpretation import sme

    started, release = Event(), Event()
    interpret = sme.interpret_counters

    def parse(*args, **kwargs):
        started.set()
        assert release.wait(10)
        return interpret(*args, **kwargs)

    def rejected(*args, **kwargs):
        try:
            assert started.wait(10), 'The parser must run before retention settles.'
            raise OSError('fixture write rejected')
        finally:
            release.set()

    monkeypatch.setattr(sme, 'interpret_counters', parse)
    with DataSpace.open(tmp_path, mode='offline') as space:
        monkeypatch.setattr(space, 'capture', rejected)
        result = space.process_original(SME, issue=SME_DAY, material=sme_json(), retain=True)
        assert result.parse_error is None and result.dataset.issue_id == SME_DAY
        assert isinstance(result.retention_error, OSError)
        assert result.original_ref is None and result.source.parent is None
        assert not space.inventory(SME) and not space.inventory(SME, role='records')


def test_failed_statistics_cannot_discard_the_original(tmp_path):
    damaged = json.loads(sme_json())
    damaged[-1]['cnt_total'] += 1
    payload = json.dumps(damaged).encode()
    with DataSpace.open(tmp_path, mode='offline') as space:
        result = space.process_original(SME, issue=SME_DAY, material=payload, retain=True)
        assert result.retention_error is None and space.read(result.original_ref) == payload
        assert result.dataset is None and result.parse_error is not None
        assert not space.inventory(SME, role='records')


def test_managed_refresh_reuses_the_one_accepted_body(tmp_path, monkeypatch):
    counts = Counters()
    counts.observe(monkeypatch)
    with DataSpace.open(tmp_path, mode='offline') as space:
        (space.incoming(SME) / 'manual.json').write_bytes(sme_json())
        result = space.run('scenario.series.refresh', target=SME, issue=SME_DAY)
        assert result.dataset.issue_id == SME_DAY
        assert result.table('counters').parent_path == result.original_ref.key
        assert counts.calls['decode'] == counts.calls['parse'] == 1
        assert counts.calls['open'] == 0
        assert not counts.calls['rules']
        assert counts.calls['cancellation'] > 0


def test_shared_feed_pin_requires_the_registered_consumer(tmp_path):
    from tests.integration.standard_routes.test_selected_cbr_forms import form_archive

    with DataSpace.open(tmp_path, mode='offline') as space:
        content = form_archive()
        ref, = space.capture('cbr.reporting_forms.publications', '2026-04-01', content,
                             filename='101-20260401.zip', asset_id='form-0409101')
        opened = space.open_original('cbr.reporting_forms.f101', reference=ref)
        assert opened.parent == ref and opened.material.data == content
        assert opened.material.source_id == 'cbr.reporting_forms.f101'
        with pytest.raises(ValueError):
            space.open_original('cbr.reporting_forms.f102', reference=ref)
