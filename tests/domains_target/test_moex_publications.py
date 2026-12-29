"""Offline publication witnesses. Article bodies are small synthetic examples."""
from datetime import datetime, timezone
from hashlib import sha256
from types import SimpleNamespace
import pytest

from stratbox.actions.catalog import DomainCatalog
from stratbox.actions.model.targets import FeedTarget
from stratbox.domains.russia.moex.common.publications import FEED, INDEX_URL, ORIGIN
from stratbox.domains.russia.moex.domain import DOMAIN
from stratbox.domains.russia.moex.methods.publications import (
    assess, prepare_request, render_readable, scan, select,
)
from stratbox.domains.russia.moex.methods.publications import rendering
from stratbox.sdk import StrategyBox
from stratbox.shared.data.materials.acquisition import FetchEvidence
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.publications import AssetSelection
from stratbox.shared.data.selection import IssueQuery
from stratbox.shared.errors import StratboxValueError


EXAMPLES = (
    ('n106556', '01.12.2026', 'ноябре 2026', '2026-11'),
    ('n98047', '02.03.2026', 'феврале 2026', '2026-02'),
    ('n96760', '12.01.2026', 'декабре 2025', '2025-12'),
)
ISSUE, DAY, MONTH, _ = EXAMPLES[0]
TITLE = 'Московская биржа подвела итоги торгов в {} года'
TOP = '<h1>Все новости</h1>'
FIGURES = {
    # Total, equities and derivatives, in trillions. Surrounding text is synthetic.
    'n106556': ('197,6', '2,7', '16,4'),
    'n98047': ('163,9', '2,4', '12,2'),
    'n96760': ('194,4', '2,8', '17,2'),
}
BODY = ('<p>Общий объем торгов на рынках Московской биржи в {} года составил 197,6 трлн рублей.</p>'
        '<p><strong>Рынок акций и паев</strong></p><p>Объем торгов акциями — 2,7 трлн рублей.</p>'
        '<h2>Срочный рынок</h2><p>Объем торгов составил 16,4 трлн рублей.</p>')


def material(text, **metadata):
    return Material(text.encode(), 'text/html', FEED, metadata=metadata)


def row(issue=ISSUE, day=DAY, title=TITLE.format(MONTH), suffix=''):
    return (f'<article><time>{day} 17:30</time>'
            f'<a href="/{issue}{suffix}">{title}</a></article>')


def listing(rows, **metadata):
    return scan({'index': material(TOP + rows, **metadata)}, {}, None)['listing']


def selected(sample=EXAMPLES[0]):
    issue, day, month, _ = sample
    return AssetSelection(listing(row(issue, day, TITLE.format(month))).entries)


def article(sample=EXAMPLES[0], *, body=None, extra=''):
    issue, day, month, _ = sample
    if body is None:
        body = BODY.format(month)
        if issue != ISSUE:
            body = body.replace('Рынок акций и паев', 'Рынок акций')
        for original, figure in zip(FIGURES[ISSUE], FIGURES[issue]):
            body = body.replace(original, figure)
        if issue == 'n98047':
            body = body.replace('<h2>Срочный рынок</h2><p>', '<p><b>Срочный рынок</b><br>')
    return (f'<html lang="ru"><head><link rel="canonical" href="/{issue}"></head><body>'
            f'<div class="news_date"><b>{day}</b> 17:30</div><h1 class="news_title">{TITLE.format(month)}</h1>'
            f'<div class="news_text">{body}{extra}</div>'
            '</body></html>')


def render(text, sample=EXAMPLES[0]):
    return render_readable({'material': material(text), 'selection': selected(sample)}, {}, None)['document']


@pytest.mark.parametrize('sample', EXAMPLES)
def test_monthly_release_identity_and_civil_period(sample):
    doc = render(article(sample), sample)
    assert doc['status'] == 'verified', doc
    issue, day, month, period = sample
    assert doc['publication_date'] == datetime.strptime(day, '%d.%m.%Y').date().isoformat()
    assert doc['period'] == period and doc['issue_id'] == issue
    assert doc['format'] == 'md' and doc['publication_time'] == '17:30'
    assert doc['source_url'] == ORIGIN + '/' + issue
    assert doc['content_sha256'] == sha256(doc['content']).hexdigest()
    assert doc['source_sha256'] == sha256(article(sample).encode()).hexdigest()
    text = doc['content'].decode()
    assert text.startswith('# ' + TITLE.format(month) + '\n\n')
    assert text.endswith('\n') and not text.endswith('\n\n') and '\r' not in text
    total, equities, derivatives = FIGURES[issue]
    assert text.index(total + ' трлн') < text.index('Рынок акций') < text.index(equities + ' трлн')
    assert text.index('Срочный рынок') < text.index(derivatives + ' трлн')
    assert '<div' not in text and ('## Срочный рынок' in text or '**Срочный рынок**  \n' in text)


def test_publisher_request_roles_are_narrow_and_canonical():
    context = SimpleNamespace(parameters={'role': 'index'})
    first = prepare_request({}, {}, context)['request']
    second = prepare_request({'query': {'page': 2}}, {}, context)['request']
    assert first.url == INDEX_URL and second.url == INDEX_URL + '?page=2'
    assert second.metadata['page'] == 2 and second.metadata['role'] == 'index'
    for value in (True, '2', 0, -1, 1000000):
        with pytest.raises(StratboxValueError):
            prepare_request({'query': {'page': value}}, {}, context)
    for args in ({'selection': selected()}, {'locator': 'https://other.invalid'},
                 {'query': {'url': 'https://other.invalid'}}, {'query': {'method': 'POST'}}):
        with pytest.raises(StratboxValueError):
            prepare_request(args, {}, context)
    context.parameters = {'role': 'asset'}
    request = prepare_request({'selection': selected()}, {}, context)['request']
    assert request.method == 'GET' and request.metadata['role'] == 'asset'
    assert request.url == ORIGIN + '/' + ISSUE and request.metadata['issue_id'] == ISSUE
    for args in ({}, {'selection': AssetSelection(())},
                 {'selection': AssetSelection(selected().entries * 2)}):
        with pytest.raises(StratboxValueError):
            prepare_request(args, {}, context)


def test_paged_boundaries_remain_visible_without_monthly_results():
    titles = ('Финансовые результаты группы за декабрь 2026 года',
              'Итоги торгов в выходные', 'Объемы торгов на Московской бирже в феврале 2016 года',
              'Вторичный рынок облигаций', 'Итоги торгов в декабре 2026 года на рынке акций',
              'Московская биржа подвела итоги торгов в 2025 году',
              'Московская биржа подвела итоги торгов в ноябре 2026 года за выходные дни')
    rows = ''.join(row('n' + str(100 + i), title=title) for i, title in enumerate(titles))
    first = listing(rows + '<a href="?page=2">2</a>')
    assert not first.entries
    boundary, = first.lineage
    assert (boundary['page'], boundary['next_page']) == (1, 2)
    assert boundary['rows'] == (('n100', '2026-12-01'), ('n106', '2026-12-01'))
    assert any(issue == 'n105' for issue, title in boundary['review'])
    assert assess({'evidence': first}, {}, None)['assessment'].status == 'unknown'
    second = listing(row() + '<a rel="next" href="?page=3">3</a>', page=2)
    assert second.lineage[0]['page'] == 2 and second.lineage[0]['next_page'] == 3
    assert second.entries[0].issue_id == ISSUE


@pytest.mark.parametrize('anchor, expected', [
    ('n710040', ('n710000', 'n710040', 'n710079')),
    ('n710000', ('n710000', 'n710079')),
    ('n710079', ('n710000', 'n710079')),
    ('n990000', ('n710000', 'n710079')),
])
def test_index_metadata_retains_only_actual_overlap_and_boundaries(anchor, expected):
    query = {'page': 3, 'anchor': anchor}
    request = prepare_request({'query': query}, {}, None)['request']
    assert request.url == INDEX_URL + '?page=3' and request.metadata['anchor'] == anchor
    issues = [f'n{710000 + i}' for i in range(80)]
    result = listing(''.join(row(issue, title='Other exchange news') for issue in issues),
                     **request.metadata)
    boundary, = result.lineage
    assert boundary['rows'] == tuple((issue, '2026-12-01') for issue in expected)
    assert not result.entries and not boundary['review']
    assert all(issue not in repr(result.lineage) for issue in set(issues + [anchor]) - set(expected))
    assert assess({'evidence': result, 'query': query}, {}, None)['assessment'].status == 'unknown'


@pytest.mark.parametrize('anchor', [True, None, '', 'n0', 'n123?nt=1', '/n123', 'n1234567890123'])
def test_invalid_overlap_identifiers_are_refused(anchor):
    with pytest.raises(StratboxValueError):
        prepare_request({'query': {'anchor': anchor}}, {}, None)
    with pytest.raises(StratboxValueError):
        listing(row(), anchor=anchor)


def test_index_keeps_one_unconfirmed_headline_of_each_type():
    titles = ('Объемы торгов на Московской бирже в феврале 2016 года',
              'Итоги торгов в выходные в ноябре 2026 года',
              'Московская биржа подвела итоги торгов в 2025 году',
              'Итоги торгов на денежном рынке в январе 2026 года',
              'Итоги торгов за осень 2026 года')
    records = ''.join(row(f'n{900 + i}', title=title) for i, title in enumerate(titles * 20))
    boundary, = listing(records).lineage
    assert boundary['review'] == tuple((f'n{900 + i}', title) for i, title in enumerate(titles))
    assert boundary['rows'] == (('n900', '2026-12-01'), ('n999', '2026-12-01'))


def test_nested_row_binds_the_datetime_outside_the_headline_cell():
    element = ('<div class="row"><div><b>01.12.2026</b> 17:30</div>'
               f'<div><a href="/n106556">{TITLE.format(MONTH)}</a></div></div>')
    candidate, = listing(element).entries
    assert candidate.metadata['publication_date'] == '2026-12-01'
    assert candidate.metadata['publication_time'] == '17:30'


@pytest.mark.parametrize('rows', (
    '', row(day='31.02.2026'), row(day='02.01.2099'),
    row() + row(day='30.11.2026'), row() + row(title='Other'),
    row(day='29.11.2026') + row('n48'),
    row() + '<a href="?page=3">3</a>', row() + '<a rel="next" href="?page=1">1</a>',
    row() + '<a rel="next" href="https://other.invalid/ru/news/?page=2">2</a>',
    row().replace('/n106556', 'https://other.invalid/n106556'),
    row(suffix='?redirect=another-host'), row().replace(f'<time>{DAY} 17:30</time>', ''),
))
def test_invalid_or_inconsistent_listing_refuses_partial_success(rows):
    with pytest.raises(StratboxValueError):
        listing(rows)


def test_exact_id_and_latest_by_date_are_separate():
    first = listing(row(suffix='?nt=106') + row(suffix='?nt=120') + row('n21') +
                    row('n98047', '02.03.2026', TITLE.format('феврале 2026')))
    assert len(first.entries) == 3
    latest = select({'listing': first, 'query': IssueQuery(mode='latest', date_axis='publication_date')},
                    {}, None)['selection']
    assert {a.issue_id for a in latest.entries} == {ISSUE, 'n21'}
    exact = select({'listing': first, 'query': IssueQuery(mode='exact', issues=(ISSUE,))}, {}, None)
    assert exact['selection'].entries == selected().entries
    assert assess({'evidence': first, 'baseline': ''}, {}, None)['assessment'].status == 'first_seen'
    assert assess({'evidence': first, 'baseline': '2026-12-01'}, {}, None)['assessment'].status == 'unchanged'


def test_markdown_preserves_specials_lists_and_links_without_contact_boilerplate():
    extra = ('<p>−3,5% и +5,2% &amp; 1 800 ₽. <em>Примечание</em><br>'
             'Строка * [ссылка] <a href="/s21?a=1&amp;b=2">к правилам</a>.</p>'
             '<ul><li>Первый</li><li>Второй</li></ul><ol><li>Последний</li></ol>'
             '<div class="row"><div>Контактная информация для СМИ</div>'
             '<div>Контактная информация для клиентов</div></div>')
    text = article(extra=extra)
    a = render(text)
    assert a['status'] == 'verified', a
    b = render(text.replace('<body>', '<body><nav>Different</nav>'))
    assert a['content'] == b['content'] and a['source_sha256'] != b['source_sha256']
    md = a['content'].decode()
    assert '−3,5% и +5,2%' in md and '1 800 ₽' in md
    assert 'Контактная информация' not in md and 'Different' not in md
    assert '- Первый\n- Второй' in md and '1. Последний' in md
    assert '[к правилам](https://www.moex.com/s21?a=1&amp;b=2)' in md
    assert render(text.replace('−3,5%', '−3,6%'))['content'] != a['content']


@pytest.mark.parametrize('extra', (
    '<table><tr><td colspan="2">1</td></tr></table>', '<a href="javascript:alert(1)">link</a>',
    '<img src="diagram.png">', '<script>bad()</script>', '<p><sup>1</sup></p>',
    '<p><a href="#_ftn1">Note</a></p>', '<p><a href="http://example.org">URL</a></p>',
    '<p onclick="go()">click</p>', '<math>42</math>', '<ol start="8"><li>eight</li></ol>',
))
def test_unsupported_content_returns_no_document_bytes(extra):
    result = render(article(extra=extra))
    assert set(result) == {'reason', 'status'} and result['status'] == 'needs_review'


@pytest.mark.parametrize('text', (
    article().replace('/n106556', '/n98047'), article().replace('17:30', '12:00'),
    article().replace('ноябре', 'октябре', 1), article().replace('ноябре', 'марте'),
    article(body=''), article(body=BODY.format(MONTH).split('<h2>')[0]),
    article().replace('ru"', 'en"'), article().replace('news_title', 'another'),
    article().replace('news_date', 'another'), article().replace('news_text', 'other'),
    article().replace('</body>', '<div class="news_text">Two bodies</div></body>'),
    article()[:-14], article().replace('Общий', 'Среднедневной'),
))
def test_unqualified_news_is_not_saved(text):
    result = render(text)
    assert result['status'] == 'needs_review' and 'content' not in result


@pytest.mark.parametrize('old, new', [('−3,5%', '3,5%'), ('трлн', 'млрд'), ('Рынок акций', 'Денежный рынок')])
def test_readback_catches_silent_corruption(monkeypatch, old, new):
    original = rendering.write_body
    monkeypatch.setattr(rendering, 'write_body', lambda blocks: original(blocks).replace(old, new))
    assert render(article(extra='<p>−3,5%</p>')) == {
        'status': 'needs_review', 'reason': 'markdown_content_mismatch'}


def test_mismatched_response_identity_blocks_rendering():
    data = article().encode()
    observed = FetchEvidence('fixture', datetime.now(timezone.utc), 200, material(article()).identity,
                             actual_target_identity='0' * 64)
    source = Material(data, 'text/html', FEED, lineage=(observed,))
    result = render_readable({'material': source, 'selection': selected()}, {}, None)['document']
    assert result == {'status': 'needs_review', 'reason': 'transport_conflict'}


def test_registered_handlers_through_feed_target():
    with StrategyBox(domains=DomainCatalog({'moex': DOMAIN})) as box:
        target = FeedTarget(FEED)
        with box.invoke('operation.source.check', target=target,
                        inputs={'index': material(TOP + row(), page=2), 'query': {'page': 2}}) as check:
            assert check.outcome == 'succeeded', check.diagnostics
            assert check.output('listing').lineage[0]['page'] == 2
            selection = check.output('selection')
            assert len(selection.entries) == 1
        with box.invoke('command.publication.render_readable', target=target,
                        inputs={'material': material(article()), 'selection': selection}) as render_result:
            assert render_result.outcome == 'succeeded', render_result.diagnostics
            assert render_result.output('document')['status'] == 'verified'


def test_collector_reaches_row_31_with_real_requests_and_a_controlled_transport():
    from stratbox.core.network import HttpResponse

    class Publisher:
        def __init__(self):
            self.calls = []

        def exchange(self, request):
            self.calls.append(request.url)
            assert request.method == 'GET' and request.max_redirects == 0
            if request.url == INDEX_URL and self.calls.count(INDEX_URL) == 2:
                # The last accepted page starts at n300. It is now inside the page.
                html = (TOP + row('n310', title='New') + row('n300', title='Other exchange news')
                        + row('n299', '30.11.2026', 'Older') + '<a href="?page=2">2</a>')
            elif request.url == INDEX_URL:
                html = TOP + ''.join(row('n' + str(300 - n), title='Other exchange news') for n in range(30))
                html += '<a href="?page=2">2</a>'
            elif request.url == INDEX_URL + '?page=2':
                html = TOP + row()
            elif request.url == ORIGIN + '/' + ISSUE:
                html = article()
            else:
                raise AssertionError(request.url)
            return HttpResponse(200, html.encode('utf-8'), {'content-type': 'text/html'},
                                datetime.now(timezone.utc), ORIGIN, target_sha256=sha256(request.url.encode()).hexdigest())

    publisher = Publisher()
    with StrategyBox(domains=DomainCatalog({'moex': DOMAIN}), providers={'http': publisher}) as box:
        target = FeedTarget(FEED)
        for expected in ('window_pending', 'window_complete'):
            with box.invoke('operation.publication.collect', target=target) as outcome:
                assert outcome.outcome == 'succeeded', outcome.diagnostics
                assert outcome.output('decision')['status'] == expected
        with box.invoke('operation.publication.render_readable', target=target, inputs={'issue': ISSUE}) as rendered:
            assert rendered.outcome == 'succeeded', rendered.diagnostics
            assert rendered.output('document')['status'] == 'verified'
        with box.invoke('operation.publication.collect', target=target) as overlap:
            assert overlap.outcome == 'succeeded', overlap.diagnostics
            assert overlap.output('decision')['status'] == 'window_complete'
    assert publisher.calls == [INDEX_URL, INDEX_URL + '?page=2', ORIGIN + '/' + ISSUE, INDEX_URL]


def test_mixed_inline_whitespace_and_december_annual_summary_survive():
    extra = ('<span>Первое</span> <span>слово</span>'
             '<p>По итогам 2025 года объем составил 200 трлн рублей.</p>')
    document = render(article(EXAMPLES[2], extra=extra), EXAMPLES[2])
    assert document['status'] == 'verified' and document['annual'] is True
    assert 'Первое слово' in document['content'].decode()
    assert document['content'].decode().count('# Московская биржа') == 1


@pytest.mark.parametrize('bad_date', ['30.11.2026', '01.09.2026', '01.03.2026'])
def test_publication_does_not_precede_the_reported_month_end(bad_date):
    sample = ISSUE, bad_date, MONTH, '2026-11'
    result = render(article(sample), sample)
    assert result == {'status': 'needs_review', 'reason': 'reporting_month_conflict'}


def test_escaped_replacement_character_fails_before_release_verification():
    assert render(article(extra='<p>&#xfffd; 121</p>')) == {
        'status': 'needs_review', 'reason': 'invalid_charset'}
