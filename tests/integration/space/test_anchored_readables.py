"""An anchored rendition is separate from original material, DBF export and validated records."""
import pytest

from stratbox.sdk import DataSpace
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
