"""Publisher boundaries, synthetic cards and independent observation evidence."""
from dataclasses import replace
from types import SimpleNamespace

import pytest

from stratbox.domains.russia.fns.common.publications import LEGAL_PUBLICATION as LEGAL, SME_PUBLICATION as SME
from stratbox.domains.russia.fns.methods.publications.assessment import assess
from stratbox.domains.russia.fns.methods.publications.discovery import scan_legal, scan_sme
from stratbox.domains.russia.fns.methods.publications.requests import prepare_request
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.selection import IssueQuery


CTX = SimpleNamespace(parameters={}, checkpoint=lambda: None)


def html(text):
    return Material(text.encode(), 'text/html')


def test_january_cards_are_bounded_and_do_not_recurse():
    query = IssueQuery(issues=('2026-01-01',))
    links = ''.join(f'<a href="{LEGAL.index_url}{year}1/">1-ЮР {year}</a>'
                    for year in (2024, 2025, 2025, 2026))
    root = html(links)
    scan = scan_legal({'index': root, 'query': query}, LEGAL, CTX)['listing']
    assert [page.metadata['card_year'] for page in scan.next_pages] == [2026, 2025]
    assert not scan.assessment.complete
    card = html(links + '<li>1-ЮР 01.01.2026 <a href="/files/a.zip">attachment</a></li>')
    final = scan_legal({'index': root, 'prior': scan, 'pages': (html(links), card),
                        'query': query}, LEGAL, CTX)['listing']
    assert not final.next_pages and final.assessment.complete
    entry, = final.entries
    assert entry.issue_id == '2026-01-01'
    assert entry.metadata['referencing_page'] == scan.next_pages[1].url
    assert prepare_request({'locator': entry}, LEGAL, CTX)['request'].url.endswith('/files/a.zip')
    partial = scan_legal({'index': root, 'prior': scan, 'pages': (), 'query': query}, LEGAL, CTX)['listing']
    change = assess({'evidence': partial, 'baseline': final, 'query': query}, LEGAL, CTX)
    assert change['assessment'].status == 'unknown'
    limited = scan_legal({'index': root, 'query': query}, replace(LEGAL, discovery_page_limit=1), CTX)
    assert len(limited['listing'].next_pages) == 1
    assert 'fns.1yur.card_budget_exhausted' in limited['coverage'].findings


def test_competing_attachments_and_untrusted_hosts():
    body = '<li>1-ЮР 01.11.2026 <a href="/a.zip">a</a><a href="/b.zip">b</a></li>'
    with pytest.raises(ValueError, match='ambiguous'):
        scan_legal({'index': html(body)}, LEGAL, CTX)
    listing = scan_legal({'index': html(body.replace('/b.zip', 'https://other.invalid/b.zip'))},
                         LEGAL, CTX)['listing']
    assert len(listing.entries) == 1
    assert not listing.next_pages


def test_register_ignores_other_controls_and_respects_the_historical_exception():
    page = html('<select id="other"><option value="10.11.2026"></option></select>'
                '<select name="statDate"><option value="01.08.2016"></option>'
                '<option value="10.08.2016"></option><option value="10.09.2016"></option>'
                '<option value="03.12.2026"></option></select>')
    entries = scan_sme({'index': page}, SME, CTX)['listing'].entries
    assert [asset.issue_id for asset in entries] == ['2016-08-01', '2016-09-10']
    requests = [prepare_request({'locator': asset}, SME, CTX)['request'] for asset in entries]
    assert [item.form['statDate'] for item in requests] == ['01.08.2016', '10.09.2016']
    assert requests[0].url == requests[1].url
    for invalid in ('2016-08-10', '2016-09-01', '2026-11-11'):
        with pytest.raises(ValueError, match='date_invalid'):
            prepare_request({'query': {'issue_id': invalid}}, SME, CTX)


def test_same_endpoint_cannot_prove_same_asset_or_occurrence():
    query = IssueQuery(issues=('2026-12-10',))
    first = Material(b'one', source_id='fns.sme', metadata={'issue_id': '2026-12-10'})
    for body, result in ((b'one', 'unchanged'), (b'two', 'changed')):
        value = assess({'evidence': replace(first, data=body), 'baseline': first, 'query': query}, SME, CTX)
        assert value['assessment'].status == result
    with pytest.raises(ValueError, match='comparison_conflict'):
        assess({'evidence': first, 'query': IssueQuery(issues=('2026-11-10',))}, SME, CTX)


def test_publication_pages_are_portable_and_remote_graph_visits_each_card_once():
    from stratbox.core.commands.serialization import value_decode, value_encode
    from stratbox.sdk import StrategyBox

    root_url = LEGAL.index_url
    first = root_url + '202511/'
    second = root_url + '202611/'
    query = IssueQuery(issues=('2026-01-01',))
    root = html(f'<a href="{first}">1-ЮР 2025</a><a href="{first}">1-ЮР 2025</a>'
                f'<a href="{second}">1-ЮР 2026</a>')
    listing = scan_legal({'index': root, 'query': query}, LEGAL, CTX)['listing']
    portable = value_encode({'value': listing}, None, CTX)['representation']
    assert value_decode({'representation': portable}, None, CTX)['value'] == listing

    class Http:
        def __init__(self):
            self.calls = []

        def fetch(self, request):
            self.calls.append(request.url)
            page = {root_url: root,
                    first: html('<li>1-ЮР 01.01.2026 <a href="/january.xlsx">file</a></li>'),
                    second: html('<li>1-ЮР 01.12.2026 <a href="/december.xlsx">file</a></li>')}
            return replace(page[request.url], source_id=request.source_id, metadata=request.metadata)

    http = Http()
    with StrategyBox(providers={'http': http}) as box:
        with box.invoke('operation.source.check', target=LEGAL.source_id, inputs={'query': query}) as result:
            result.require()
            entry, = result.output('selection').entries
            assert entry.issue_id == '2026-01-01'
            assert sorted(http.calls) == sorted([root_url, first, second])


def test_plan_pool_keeps_root_and_pages_for_the_next_month():
    from stratbox.sdk.space.acquisition.indexes import IndexPool
    from stratbox.sdk.space.acquisition.sources import invoke
    from stratbox.sdk import StrategyBox

    root_url = LEGAL.index_url
    address = root_url + '202511/'
    root = html(f'<a href="{address}">1-ЮР 2025</a>')
    card = html('<li>1-ЮР 01.11.2025 <a href="/november.xlsx">file</a></li>'
                '<li>1-ЮР 01.12.2025 <a href="/december.xlsx">file</a></li>')

    class Http:
        def __init__(self):
            self.calls = []

        def fetch(self, request):
            self.calls.append(request.url)
            page = {root_url: root, address: card}[request.url]
            return replace(page, source_id=request.source_id, metadata=request.metadata)

    http = Http()
    pool = IndexPool()
    with StrategyBox(providers={'http': http}) as box:
        for day in ('2025-11-01', '2025-12-01'):
            result = pool.check(LEGAL.source_id, IssueQuery(issues=(day,)),
                lambda params: invoke(box, 'operation.source.check', params, LEGAL.source_id),
                locator=root_url)
            assert result['selection'].entries[0].issue_id == day
    assert http.calls == [root_url, address]
