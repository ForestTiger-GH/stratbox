"""Production bindings, no provider requests and no writes to the input corpus."""
from __future__ import annotations

from datetime import date
from io import BytesIO
from types import SimpleNamespace
from zipfile import ZipFile

import pytest

from stratbox.sdk import economic_originals as api

TODAY = date(2026, 12, 23)


def test_closed_months_support_dates_and_scope():
    plan = dict(api.calendar('2019-12', '2026-11', api.DEFAULT_FAMILIES, today=TODAY))
    assert len(api.SCOPE['bank']) == 15
    assert len(plan['cbr.corporate_lending.issuance_0104a']) == 95
    assert len(plan['cbr.corporate_lending.debt_0105a']) == 84
    assert plan[api.ESCROW][1:3] == ('2020-02-03', '2020-03-02')
    assert plan[api.POPULATION] == tuple(map(str, range(2020, 2027)))
    assert not set(api.FISCAL).intersection(plan)
    assert not any(key.startswith('fns.') for key in plan)
    with pytest.raises(ValueError):
        list(api.calendar('2019-12', '2026-12', api.DEFAULT_FAMILIES, today=TODAY))


def test_preview_has_disjoint_registered_destinations(tmp_path, monkeypatch):
    root, stage = tmp_path / 'originals', tmp_path / 'stage'
    root.mkdir()
    stage.mkdir()
    def listing(box, route, pool):
        return None, {issue: set(route.formats) for issue in ('2026', '2025-12', '2026-01-01')}
    monkeypatch.setattr(api, '_index', listing)
    monkeypatch.setattr(api, 'source', lambda *args, **kw: pytest.fail('download in preview'))
    items = api.collect_originals(root, stage, start='2025-12', stop='2025-12',
                                  families=tuple(api.SCOPE), today=TODAY)
    assert len(items) == 31
    assert all(item.status == 'planned' for item in items)
    assert len(set(item.path.casefold() for item in items)) == len(items)
    for item in items:
        assert len(item.path.split('/')) == (4 if not item.issue else 5)
    assert not list(root.iterdir()) and not list(stage.iterdir())


def test_stage_exact_bytes_once_and_skip_missing(tmp_path, monkeypatch):
    root, stage = tmp_path / 'originals', tmp_path / 'stage'
    root.mkdir()
    stage.mkdir()
    content = BytesIO()
    with ZipFile(content, 'w') as archive:
        archive.writestr('[Content_Types].xml', '<Types/>')
        archive.writestr('xl/workbook.xml', '<workbook/>')
    def fake(box, target, route, issue, *args, **kw):
        assert not kw['decode'] and target == api.KEP
        data = content.getvalue() if issue == '2026-01' else b'<html>not a workbook</html>'
        return SimpleNamespace(material=SimpleNamespace(data=data), issue=issue, format='xlsx')
    monkeypatch.setattr(api, 'source', fake)
    monkeypatch.setattr(api, '_index', lambda *a: (None, {'2026-01': {'xlsx'}, '2026-02': {'xlsx'}}))
    opts = dict(start='2026-01', stop='2026-03', families=('national',), today=TODAY, preview=False)
    first, bad, missing = api.collect_originals(root, stage, **opts)
    assert [first.status, bad.status, missing.status] == ['new', 'download_failed', 'not_listed']
    assert (stage / first.path).read_bytes() == content.getvalue()
    assert not list(root.iterdir())
    second = api.collect_originals(stage, root, **opts)
    assert second[0].status == 'retained' and second[0].sha256 == first.sha256
    assert not list(root.iterdir())


def test_invalid_existing_issue_is_never_replaced_on_refresh(tmp_path, monkeypatch):
    root, stage = tmp_path / 'originals', tmp_path / 'stage'
    path = root / 'russia/authorities/rosstat/short-term-indicators/2026-01.xlsx'
    path.parent.mkdir(parents=True)
    path.write_bytes(b'broken')
    stage.mkdir()
    monkeypatch.setattr(api, '_index', lambda *args: pytest.fail('must quarantine the damaged issue'))
    item, = api.collect_originals(root, stage, start='2026-01', stop='2026-01', refresh=True,
                                  families=('national',), today=TODAY, preview=False)
    assert item.status == 'invalid_retained' and path.read_bytes() == b'broken'
    assert not list(stage.iterdir())


def test_registered_bank_acquisition_and_clean_retry(tmp_path, monkeypatch):
    """Use the ordinary catalog, selector, downloader and material inspection against a local HTTP double."""
    from collections import Counter
    from stratbox.domains.russia.cbr.domain import DOMAIN
    from tests.integration.notebook_tasks.http_fixture import ResourceHTTP
    from tests.integration.space.test_regional_online import _rolling

    urls = {key: DOMAIN.series[key].publication.locator for key in api.SCOPE['bank']}
    assets = {url: _rolling(key) for key, url in urls.items()}
    server = ResourceHTTP(assets)
    original_open = api.DataSpace.open

    def open_space(*args, **kwargs):
        return original_open(*args, providers={'http': server}, **kwargs)

    monkeypatch.setattr(api.DataSpace, 'open', staticmethod(open_space))
    originals = tmp_path / 'corpus' / 'data' / 'originals'
    originals.mkdir(parents=True)
    stage = tmp_path / 'stage'
    retry = tmp_path / 'retry'
    stage.mkdir()
    retry.mkdir()
    options = dict(today=TODAY, families=('bank',), start='2026-11', stop='2026-11')
    planned = api.collect_originals(originals, stage, **options)
    assert len(planned) == 15 and all(item.status == 'planned' for item in planned)
    assert not server.requests and not list(stage.iterdir())
    first = api.collect_originals(originals, stage, preview=False, **options)
    assert len(first) == 15 and all(item.status == 'new' for item in first)
    assert Counter(server.requests) == Counter(urls.values())
    for item in first:
        assert (stage / item.path).read_bytes() == assets[urls[item.target]][0]
    again = api.collect_originals(stage, retry, preview=False, **options)
    assert [(i.path, i.sha256) for i in again] == [(i.path, i.sha256) for i in first]
    assert all(i.status == 'retained' for i in again)
    assert not list(retry.iterdir()) and not list(originals.iterdir())
    assert set((tmp_path / 'corpus').rglob('*')) == {originals.parent, originals}
    assert set(tmp_path.iterdir()) == {originals.parent.parent, stage, retry}
