"""A reduced archive reader affects carrier selection, never verified evidence."""
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from stratbox.core.formats.archives.members import ArchiveError, RarArchiveReader, _RarContents
from stratbox.sdk import DataSpace
from stratbox.sdk.analytical.forms.format_selection import form_formats, reader_gap
from stratbox.sdk.notebook_tasks import _task_providers
from tests.integration.notebook_tasks.test_dbf_exports import archive_bytes, INDEX
from tests.integration.notebook_tasks.http_fixture import ResourceHTTP
from tests.integration.standard_routes.test_selective_form_exports_example import dbf_bytes
from tests.integration.space.test_banking_forms_reuse import _convert, _issue, Index, OPTIONS


DAY = '2026-04-01'
BASE = 'https://www.cbr.ru/vfs/credit/forms/101-20260401.'
SELECT = dict(form_codes=('101',), dates_override=(DAY,))


def providers(reason, http):
    state = dict(TASK='dbf_csv', PROVIDERS={'http': http}, DEPENDENCY_CHECKS=[
        dict(group='rar', status='optional', reason=reason)])
    result = _task_providers(state)
    assert 'archive_reader' not in state['PROVIDERS']
    return result


@pytest.mark.parametrize('reason', ['missing_distribution', 'rar_reader_unavailable'])
def test_exact_publisher_alternative_is_shared_with_preflight(tmp_path, reason):
    listing = ''.join(f'<a href="{BASE}{fmt}">Form</a>' for fmt in ('rar', 'zip'))
    http = ResourceHTTP({INDEX: (listing.encode(), 'text/html'), BASE + 'zip': (
        archive_bytes({'form.dbf': dbf_bytes(b'0001.20')}), 'application/zip')})
    with DataSpace.open(tmp_path, providers=providers(reason, http)) as space:
        plan = space.prepare('dbf_csv', **SELECT)
        preview = space.preflight(plan, discover=True)
        assert any(row.issue == DAY and 'Carrier order: zip' in row.reason for row in preview.items)
        result = space.run(plan)
        assert result.outcome == 'succeeded' and len(result.technical_refs) == 2
        assert http.requests == [INDEX, BASE + 'zip']


def test_unreadable_listing_retains_the_coordinate_without_transport(tmp_path):
    http = ResourceHTTP({INDEX: (f'<a href="{BASE}rar">Form</a>'.encode(), 'text/html')})
    with DataSpace.open(tmp_path, providers=providers('missing_distribution', http)) as space:
        plan = space.prepare('dbf_csv', format_preference=('rar',), **SELECT)
        preview = space.preflight(plan, discover=True)
        assert any(row.issue == DAY and row.action == 'unavailable_provider' for row in preview.items)
        result = space.run(plan)
        assert result.outcome == 'failed' and not result.downloads()
        assert http.requests == [INDEX]
        assert result.manifest['metrics']['reader_failures'] == {
            DAY + '/form-0409101': 'archive.rar_provider_missing'}


def test_technical_replay_precedes_rar_only_download_preference(tmp_path):
    http = Index({})
    with DataSpace.open(tmp_path, providers=providers('missing_distribution', http)) as space:
        _convert(space)
        args = dict(OPTIONS, format_preference=('rar',))
        assert space.preflight('banking_forms', **args).counts == {'compute': 1}
        result = space.run('banking_forms', **args)
        assert result.outcome == 'succeeded' and _issue(result)['original']['kind'] == 'technical'
        assert not http.requests and not http.indexes


def test_stored_members_and_explicit_format_limits():
    archive = Mock()
    archive.getinfo.return_value = SimpleNamespace(compress_type=48)
    contents = _RarContents(archive, stored_method=48)
    contents.open('stored')
    archive.getinfo.return_value = SimpleNamespace(compress_type=51)
    with pytest.raises(ArchiveError, match='rar_extractor_unavailable'):
        contents.open('compressed')
    archive.open.assert_called_once_with('stored')
    space = SimpleNamespace(providers={'archive_reader': RarArchiveReader('unavailable')})
    formats = form_formats(space, ('rar', 'dbf', 'zip'))
    assert formats.choices() == ('dbf', 'zip')
    with pytest.raises(ArchiveError):
        formats.choices(fixed='rar')
    with pytest.raises(ValueError):
        form_formats(space, ('rar',)).choices(fixed='zip')
    assert not reader_gap(('archive.rar_provider_missing', 'archive.invalid_rar'))
    assert not reader_gap(('http.forbidden',))
