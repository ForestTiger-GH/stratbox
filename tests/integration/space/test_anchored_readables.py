"""An anchored rendition is separate from original material, DBF export and validated records."""
import pytest

from stratbox.sdk import DataSpace, Goal, Request
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.transcription import MEDIA, encode, open_rendition, request
from stratbox.shared.errors import StratboxValueError
from tests.integration.standard_routes.test_selected_cbr_forms import form_archive

TARGET = 'cbr.reporting_forms.f101'
PROFILE = dict(profile='review', model='fixture', provider='offline', minimum_confidence=9500)


class LocalFixture:
    local_only = True

    def transcribe(self, data, claim):
        return {'claim': claim, 'blocks': [
            dict(start=0, stop=len(data), confidence=9400, text='Fixture transcription')]}


def test_managed_review_and_provider_free_restart(tmp_path):
    with DataSpace.open(tmp_path, mode='offline', providers={'transcription': LocalFixture()}) as space:
        result = space.transcribe(TARGET, '2026-04-01', profile=PROFILE,
                                  material=form_archive(), filename='101-20260401.zip')
        assert result['evidence']['review'] == 'pending'
        assert tuple(result['evidence']['below_threshold']) == (0,)
        assert not space.store.list()
        material = result['publication']
        review = dict(sha256=material.identity.sha256, reviewer='fixture', decision='accepted')
        with pytest.raises(ValueError, match='review_required'):
            space.retain_readable(material, claim=result['claim'], review=None)
        ref = space.retain_readable(material, claim=result['claim'], review=review)
        assert not space.inventory(TARGET)
        assert not space.inventory(TARGET, role='technical')
        assert not space.inventory(TARGET, role='records')
    with DataSpace.open(tmp_path, mode='offline') as space:
        reopened = space.open_readable(ref)
        assert reopened['evidence']['review'] == 'accepted'
        assert reopened['publication'].data == material.data


def test_reject_foreign_source_review_and_out_of_range_anchors():
    source = Material(b'abc', source_id=TARGET, metadata={'asset_id': 'a', 'issue_id': '2026-04-01'})
    claim = request(source, PROFILE)
    draft = LocalFixture().transcribe(source.data, claim)
    publication = encode(draft, claim)['publication']
    with pytest.raises(StratboxValueError):
        open_rendition(publication, dict(claim, issue_id='2026-04-02'))
    with pytest.raises(StratboxValueError):
        open_rendition(publication, claim, dict(sha256='0'*64, reviewer='fixture', decision='accepted'))
    with pytest.raises(StratboxValueError):
        open_rendition(Material(publication.data + b' ', MEDIA, TARGET), claim)
    draft['blocks'][0]['stop'] = 4
    with pytest.raises(StratboxValueError):
        encode(draft, claim)


def test_named_drafts_share_provider_and_review_retains_only_the_rendition(tmp_path):
    class Counted(LocalFixture):
        calls = 0

        def transcribe(self, data, claim):
            self.calls += 1
            return super().transcribe(data, claim)

    provider = Counted()
    issue = '2026-04-01'
    inputs = dict(material=form_archive(), filename='101-20260401.zip')
    request = Request(tuple(Goal(key, target=TARGET, result='readables', issue=issue, inputs=inputs,
                                 parameters={'transcription': PROFILE}) for key in ('one', 'two')))
    with DataSpace.open(tmp_path, mode='offline', providers={'transcription': provider}) as space:
        with space.run(request) as drafts:
            first, second = drafts.goal('one'), drafts.goal('two')
            assert first.outcome == second.outcome == 'succeeded'
            material = first.output('publication')
            assert material.data == second.output('publication').data
            assert not first.accepted('group') and provider.calls == 1
            review = dict(sha256=material.identity.sha256, reviewer='fixture', decision='accepted')
            with space.build(TARGET, issue=issue, output='readables', publication=material,
                             claim=first.output('claim'), review=review, retain=('readables',)) as approved:
                ref, = approved.goal('goal-0').output('group')
                assert ref.role == 'readables'
        assert provider.calls == 1 and not space.inventory(TARGET)
    with DataSpace.open(tmp_path, mode='offline') as space:
        with space.build(TARGET, issue=issue, output='readables', reference=ref) as replay:
            assert replay.goal('goal-0').output('evidence')['review'] == 'accepted'
        with pytest.raises(ValueError, match='invalid_readable_pin'):
            space.prepare(Request((Goal('read', target=TARGET, result='readables', issue=issue,
                                        inputs={'reference': ref}),), read_from=('originals',)))


def test_retention_rejects_reviewer_refusal_before_any_artifact_write():
    from types import SimpleNamespace
    from stratbox.core.commands.publications import open_rendition as verify

    source = Material(b'abc', source_id=TARGET, metadata={'asset_id': 'a', 'issue_id': '2026-04-01'})
    claim = request(source, PROFILE)
    material = encode(LocalFixture().transcribe(source.data, claim), claim)['publication']
    inputs = dict(publication=material, claim=claim,
                  review=dict(sha256=material.identity.sha256, decision='rejected', reviewer='fixture'))
    with pytest.raises(StratboxValueError):
        verify(inputs, None, SimpleNamespace(parameters={'use': 'retention'}))
    assert verify(inputs, None, SimpleNamespace(parameters={}))['evidence']['review'] == 'rejected'
