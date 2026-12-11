"""The shared physical feed reaches reviewed form rules through the public SDK."""
from collections import Counter
from dataclasses import replace
from datetime import datetime, timezone
from hashlib import sha256
from io import BytesIO
from struct import pack
from urllib.parse import urlsplit
from zipfile import ZipFile

import pytest

from stratbox.actions.model.targets import FeedTarget, SeriesTarget
from stratbox.core.formats.archives.members import zip_bytes
from stratbox.core.network.contracts import HttpResponse, HttpStreamResponse
from stratbox.core.storage.filestore import LocalFileStore
from stratbox.core.storage.source_state import SQLiteSourceState
from stratbox.sdk import LocalProfile, StrategyBox
from stratbox.shared.data.archives import ArchiveMemberSelection
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.selection import IssueQuery
from stratbox.shared.data.source_context import SourceCoordinate, SourceUse
from stratbox.shared.identity import ByteIdentity
from stratbox.shared.data.publications import PublicationAsset
from stratbox.shared.data.materials.acquisition import RequestSpec
from stratbox.shared.data.codecs.identity import fingerprint
from tests.integration.notebook_tasks.http_fixture import ResourceHTTP
from tests.unit.macrobanks.cbr_forms.support import character_dbf


FEED = 'cbr.reporting_forms.publications'
SERIES = 'cbr.reporting_forms.f101'
ISSUE = '2026-04-01'
FORMS_URL = 'https://www.cbr.ru/vfs/credit/forms/'
URL = FORMS_URL + '101-20260401.zip'
FORM_802 = 'cbr.reporting_forms.f802'
FORM_802_ISSUES = ('2026-05-01', '2026-04-01')
FORM_802_URLS = tuple(FORMS_URL + f'802-{issue.replace("-", "")}.zip'
    for issue in FORM_802_ISSUES)


def form_archive():
    names = ('REGN','NUM_SC','IITG','PLAN','A_P')
    fields = b''.join(pack('<11sc4xBB14x',name.encode(),b'C',8,0) for name in names)
    row = b' ' + b''.join(value.encode().ljust(8) for value in ('1000','30102','10','A','1'))
    data = pack('<BBBBIHH20x',3,126,4,1,1,33+len(fields),len(row))+fields+b'\r'+row+b'\x1a'
    output = BytesIO()
    with ZipFile(output,'w') as archive:
        archive.writestr('data.dbf',data)
        archive.writestr('readme.txt',b'Other publication attachment')
    return output.getvalue()


class HTTP:
    def __init__(self,body):
        self.body = body
        self.requests = []
    def exchange_into(self,request,sink,*,cancelled):
        self.requests.append(request)
        sink.write(self.body)
        response = HttpResponse(200,b'',{'Content-Type':'application/zip'},datetime.now(timezone.utc),
            'https://' + urlsplit(request.url).hostname + '/',
            target_sha256=sha256(request.url.encode()).hexdigest(),wire_size=len(self.body))
        return HttpStreamResponse(response,ByteIdentity.of(self.body))


def test_selected_feed_form_retains_parent_authority_through_unpack_and_decode(tmp_path):
    http = HTTP(form_archive())
    asset = PublicationAsset(FEED,ISSUE,'form-0409101',URL,'zip')
    with StrategyBox(providers={'http':http,'filestore':LocalFileStore(str(tmp_path))}) as box:
        with box.invoke('operation.material.receive',target=FeedTarget(FEED),
                inputs={'locator':asset,'destination':'originals'}) as received:
            assert received.outcome == 'succeeded',received.diagnostics
            original = received.output('material')
            assert original.claim.source_id == FEED and original.claim.attribution == 'verified'
            with box.invoke('command.archive.unpack',inputs={'material':original,
                    'selection':ArchiveMemberSelection(names=('data.dbf',))},
                    parameters={'placement':'staged'}) as unpacked:
                assert unpacked.outcome == 'succeeded',unpacked.diagnostics
                assert len(unpacked.output('members')) == 1
                member = unpacked.output('members')[0]
                assert member.source_id == FEED
                assert member.metadata['container_asset_id'] == 'form-0409101'
                with box.invoke('command.dbf.decode',inputs={'material':member}) as decoded:
                    assert decoded.outcome == 'succeeded',decoded.diagnostics
                    with box.invoke('command.table.extract',target=SeriesTarget(SERIES),
                            inputs={'physical':decoded.output('physical')},parameters={'issue_id':ISSUE}) as extracted:
                        assert extracted.outcome == 'succeeded',extracted.diagnostics
                        tables = extracted.output('tables')
                        assert tables.source_id == SERIES
                        assert tables.material.source_id == FEED
                        assert {use.coordinate.source_id for use in tables.metadata['source_uses']} == {FEED,SERIES}
        assert len(http.requests) == 1
        assert box.session.staging.status()['objects'] == 0


def test_physical_unknown_form_is_retained_without_inventing_a_semantic_series(tmp_path):
    http = HTTP(form_archive())
    asset = PublicationAsset(FEED,ISSUE,'form-0409999',URL.replace('101-','999-'),'zip')
    with StrategyBox(providers={'http':http,'filestore':LocalFileStore(str(tmp_path))}) as box:
        with box.invoke('operation.material.receive',target=FeedTarget(FEED),
                inputs={'locator':asset,'destination':'originals'}) as received:
            assert received.outcome == 'succeeded',received.diagnostics
            material = received.output('material')
            assert material.claim.asset_id == 'form-0409999'
            assert material.identity == ByteIdentity.of(http.body)
            assert 'cbr.reporting_forms.f999' not in box.domains.domains['cbr'].series


def test_verified_identification_does_not_launder_unrelated_caller_source_uses(tmp_path):
    http = HTTP(form_archive())
    state = SQLiteSourceState(tmp_path/'state.sqlite')
    request = RequestSpec(URL,source_id=FEED,metadata={'issue_id':ISSUE,'asset_id':'form-0409101'})
    asset = PublicationAsset(FEED,ISSUE,'form-0409101',URL,'zip')
    forged = SourceUse(SourceCoordinate('unrelated.source',issue_id=ISSUE,
        material_identity=ByteIdentity.of(b'unrelated bytes')),'publication_acquisition','verified')
    with StrategyBox(providers={'http':http,'filestore':LocalFileStore(str(tmp_path)),'source_state':state}) as box:
        with box.invoke('command.material.receive',inputs={'request':request,'destination':'originals'}) as saved:
            assert saved.outcome == 'succeeded',saved.diagnostics
            reference = replace(saved.output('reference'),source_uses=(forged,))
            with box.invoke('command.material.inspect',inputs={'material':reference}) as inspected:
                assert inspected.outcome == 'succeeded',inspected.diagnostics
                with box.invoke('command.material.identify',target=SeriesTarget(SERIES),inputs={
                        'material':reference,'asset':asset,'request':saved.output('request'),
                        'evidence':saved.output('evidence'),'inspection':inspected.output('inspection')}) as identified:
                    assert identified.outcome == 'succeeded',identified.diagnostics
                    qualified = identified.output('material')
                    accepted_use = identified.accepted_use('material')
                    assert forged in qualified.source_uses
                    actual = next(use for use in qualified.source_uses if use.coordinate.source_id == FEED
                        and use.input_role == 'publication_acquisition')
        box.advance_source_state()
        from stratbox.shared.data.state_evidence import AuthorityQuery
        assert box.session.evidence.authority(AuthorityQuery('source_use', fingerprint(actual),
            accepted_use=accepted_use, source_coordinate=actual.coordinate)).authorized
        assert not box.session.evidence.authority(AuthorityQuery('source_use', fingerprint(forged),
            accepted_use=accepted_use, source_coordinate=forged.coordinate)).authorized
    state.close()


def form_802_archive(value):
    dbf = character_dbf(('REGN_GKO', 'STR', 'VSEGO'), (('1000', '14', str(value)),))
    return zip_bytes({'PK802.dbf': dbf, 'readme.txt': b'Publisher archive companion'})


def form_802_refresh(box, published_urls, **parameters):
    # The index follows chronological order while the request reverses it.
    html = ''.join(f'<a href="{url}">Form 802 archive</a>' for url in reversed(published_urls))
    return box.prepare('scenario.series.refresh', target=FORM_802, parameters=parameters,
        inputs={'index': Material(html.encode(), 'text/html'),
                'query': IssueQuery(mode='exact', issues=FORM_802_ISSUES)})


def test_form_802_refresh_publishes_control_before_opening_each_instance(tmp_path):
    publisher = ResourceHTTP({url: (form_802_archive(value), 'application/zip')
        for url, value in zip(FORM_802_URLS, (20, 10))})
    directory, artifacts = tmp_path / 'profile', tmp_path / 'artifacts'
    with LocalProfile(directory, artifact_root=artifacts, providers={'http': publisher}) as profile:
        box = profile.box
        with box.run(form_802_refresh(box, FORM_802_URLS), timeout=30) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            dataset = result.output('dataset')
            dataset_use = result.accepted_use('dataset')
            assert tuple((row['period'], row['value']) for row in dataset.rows) == tuple(
                zip(FORM_802_ISSUES, (20, 10)))
            run_id = result.run_id
            facts = profile.journal.read(run_id=run_id)
            selected = next(fact for fact in facts if fact.kind == 'acceptance.committed'
                and fact.command_id == 'command.issue.select')
            selected_ref, = (record['accepted_use_ref'] for record in
                box.session.evidence.acceptance_records(selected) if record['output_name'] == 'selection')
            selection = box.session.evidence.value(selected_ref)
            assert selection.assessment.complete
            assert tuple(asset.issue_id for asset in selection.entries) == FORM_802_ISSUES
        assert Counter(publisher.requests) == Counter(FORM_802_URLS)

    with LocalProfile(directory, artifact_root=artifacts) as reopened:
        retained = reopened.journal.read(run_id=run_id)
        assert retained == facts
        assert reopened.box.session.evidence.value(dataset_use) == dataset

    control_facts = [fact for fact in retained if fact.kind == 'graph.control_decided']
    decisions = {fact.data['task_id']: fact for fact in control_facts}
    assert len(decisions) == len(control_facts)
    acquire = decisions['root/acquire/assets']
    extract = decisions['root/extract']
    source, = acquire.data['sources']
    assert source['accepted_use_ref'] == selected_ref
    assert source['path'] == 'entries'
    assert (source['scope_id'], source['scope_port']) == ('root/check', 'selection')
    source, = extract.data['sources']
    assert (source['scope_id'], source['scope_port']) == ('root/acquire', 'materials')
    for decision in (acquire, extract):
        assert decision.data['kind'] == 'map' and decision.data['outcome'] == 'membership'
        assert decision.data['selection']['count'] == 2
        admitted = [fact for fact in retained if fact.kind == 'instance.admitted'
            and fact.data['decision_id'] == decision.data['decision_id']]
        assert [fact.data['member_index'] for fact in admitted] == [0, 1]
        assert len({fact.data['member_binding_identity'] for fact in admitted}) == 2
        assert all(decision.sequence < fact.sequence for fact in admitted)
        completed, = (fact for fact in retained if fact.kind == 'map.completed'
            and fact.data['decision_id'] == decision.data['decision_id'])
        assert completed.scope_id == decision.scope_id
        assert admitted[-1].sequence < completed.sequence

    transports = tuple(decision for task, decision in decisions.items() if task.endswith('/transport'))
    assert len(transports) == 2
    assert all(fact.data['selection']['key'] == 'http' for fact in transports)
    assert {fact.data['sources'][0]['path'] for fact in transports} == {'entries.0', 'entries.1'}
    assert all(url not in repr(fact.data) for url in FORM_802_URLS for fact in decisions.values())


@pytest.mark.parametrize(('published_urls', 'parameters', 'reason'), (
    (FORM_802_URLS[:1], {}, 'source.selection_incomplete'),
    (FORM_802_URLS, {'max_items': 1}, 'map.item_limit'),
))
def test_form_802_refresh_refuses_unusable_selection_before_transport(published_urls, parameters, reason):
    publisher = ResourceHTTP({})
    with StrategyBox(providers={'http': publisher}) as box:
        plan = form_802_refresh(box, published_urls, **parameters)
        with box.run(plan, timeout=30) as result:
            assert result.outcome == 'failed' and reason in result.diagnostic_codes, result.diagnostics
            facts = box.session.journal.read(run_id=result.run_id)
            assert not any(fact.kind == 'instance.admitted' for fact in facts)
            assert not any(fact.kind == 'graph.control_decided' and fact.data['kind'] == 'map'
                for fact in facts)
    assert not publisher.requests


def test_form_802_opaque_archive_dispatch_checks_exact_inspection_and_material():
    original = Material(form_802_archive(10), 'application/octet-stream', FORM_802,
        metadata={'issue_id': ISSUE})
    with StrategyBox() as box:
        plan = box.prepare('operation.series.extract_any', target=FORM_802,
            inputs={'material': original, 'issue': ISSUE})
        with box.run(plan, timeout=30) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            assert result.output('dataset').rows[0]['value'] == 10
            result.accepted_use('dataset')
            facts = box.session.journal.read(run_id=result.run_id)
            inspected, = (fact for fact in facts if fact.kind == 'acceptance.committed'
                and fact.scope_id == 'root/inspect')
            inspection, = box.session.evidence.acceptance_records(inspected)
            decision, = (fact for fact in facts if fact.kind == 'graph.control_decided'
                and fact.data['task_id'] == 'root/format')
            assert decision.data['kind'] == 'dispatch'
            assert decision.data['selection']['key'] == 'zip'
            sources = {source['role']: source for source in decision.data['sources']}
            assert sources['selector']['accepted_use_ref'] == inspection['accepted_use_ref']
            assert sources['forwarded']['identity'] == fingerprint(original)
            admitted, = (fact for fact in facts if fact.kind == 'instance.admitted'
                and fact.data['decision_id'] == decision.data['decision_id'])
            assert inspected.sequence < decision.sequence < admitted.sequence
            assert admitted.data['branch'] == 'zip'
