"""Finite publisher index fixtures. No request may resolve a linked document."""
from dataclasses import replace
from datetime import datetime, timezone
import json

import pytest

from stratbox.actions.catalog import DomainCatalog
from stratbox.actions.model.targets import FeedTarget
from stratbox.domains.russia.domrf import domain as dom
from stratbox.domains.russia.domrf.methods.publications import scan as archive
from stratbox.domains.world.jpmorgan import domain as jpm
from stratbox.domains.world.jpmorgan.methods.publications import scan as research
from stratbox.domains.russia.mineconomy import domain as med
from stratbox.domains.russia.mineconomy.methods.publications import scan as forecasts
from stratbox.sdk import StrategyBox
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.publication_indexes import assess, prepare_request, select
from stratbox.shared.data.selection import IssueQuery
from stratbox.shared.errors import StratboxValueError


def _index(domain, body):
    if isinstance(body, str):
        return Material(body.encode(), "text/html", domain.SOURCE_ID)
    return Material(json.dumps(body).encode(), "application/json", domain.SOURCE_ID)


def _scan(domain, method, body):
    return method({"index": _index(domain, body)}, domain.SETTINGS, None)["listing"]


def _latest(domain, listing):
    return select({"listing": listing}, domain.SETTINGS, None)["selection"].entries


def _compare(domain, listing, old=None):
    return assess({"evidence": listing, "baseline": old}, domain.SETTINGS, None)["assessment"]


def _page(*cards):
    return f"<h1>{med.TITLE}</h1>" + "".join(cards)


def _card(name, day):
    return f"<article><h2>{name}</h2><time>{day}</time></article>"


def test_forecast_scope_pinned_issue_and_two_cards_one_day():
    older = _card("Прогноз до 2036 года", "26 сентября 2022")
    first = _card("Сценарные условия", "12\u00a0мая 2023")
    second = _card("Изменения", "12 мая 2023")
    page = _page(older, first, second, first, "<footer><time>14 июня 2040</time></footer>")
    listing = _scan(med, forecasts, page)
    assert len(listing.entries) == 1
    assert _latest(med, listing)[0].metadata["title"] == "Изменения"
    assert listing.entries[0].metadata["item_count"] == 2
    assert listing.entries[0].metadata["topics"] == ()
    assert listing.entries == _scan(med, forecasts, _page(second, older, first)).entries
    assert listing.observation.date_axis == "publication_date" and not listing.observation.closed
    assert listing.observation.proof_identity == _index(med, page).identity.sha256
    assert _compare(med, listing, "2023-05-01").candidate == "2023-05-12"
    assert _compare(med, _scan(med, forecasts, _page(second, first)), "2023-05-12").status == "unchanged"


def test_forecasts_linked_blocks_keep_identical_titles_and_validate_time():
    cards = ''.join(f'<div><a href="{key}.html">Прогноз</a><span>{day}</span></div>'
                    for key, day in (("x", "20.01.2020"), ("y", "19.04.2021")))
    listing = _scan(med, forecasts, _page(cards))
    assert len(listing.entries) == 1
    assert listing.entries[0].metadata["item_count"] == 1
    assert _latest(med, listing)[0].issue_id == "2021-04-19"
    with pytest.raises(StratboxValueError):
        _scan(med, forecasts, _page(cards, '<div><a href="missing.html">Новая запись</a></div>'))


@pytest.mark.parametrize("body", [
    "<main id='app'/>", "<h1>Новости</h1>" + _card("Прогноз", "12 мая 2020"),
    _page(_card("Прогноз", "31 февраля 2020")),
    _page(_card("Прогноз", "12 мая 2020"), "<article><h2>Сценарии</h2></article>"),
    _page('<article><h2>Прогноз</h2><time datetime="2020-05-13">12 мая 2020</time></article>'),
    _page('<article><a href="https://other.invalid/news.html">Другое</a><time>12 мая 2020</time></article>'),
])
def test_forecasts_reject_incomplete_or_unrelated_sections(body):
    with pytest.raises(StratboxValueError):
        _scan(med, forecasts, body)


def _item(day="December 07, 2022", link="economy/jobs", **kwargs):
    return {"date": day, "hideDate": False, "type": "article", "title": "Outlook 2036",
            "link": "/insights/global-research/" + link, **kwargs}


def _grid(*rows):
    return {"items": rows, "meta": {"page": 1, "page-size": len(rows), "total-items": len(rows),
            "max-pages": 1, "partition-size": "6"}}


def test_research_scope_deduplicates_by_day_and_path_only():
    grid = _grid(_item(), _item(), _item("December 06, 2022"), _item(hideDate=True),
                 _item(None, "sustainability", type="default"))
    grid["featured"] = _item("December 09, 2022")
    listing = _scan(jpm, research, grid)
    assert len(listing.entries) == 1
    assert listing.entries[0].metadata["item_count"] == 1
    assert _latest(jpm, listing)[0].issue_id == "2022-12-07"
    assert set(listing.assessment.findings) == {"jpmorgan.hidden_date", "jpmorgan.undated_navigation"}


@pytest.mark.parametrize("grid", [
    _grid(), _grid(_item(None)), _grid(_item(None, type="default"), _item()),
    _grid(_item("February 30, 2022")), _grid(_item("March 02, 2022"), _item()),
    _grid(_item(hideDate=True)), _grid({**_item(), "link": "https://other.invalid/fake"}),
    _grid(_item(), _item(title="Conflicting title")),
    {**_grid(_item()), "meta": dict(_grid(_item())["meta"], **{"max-pages": 2})},
    {**_grid(_item()), "meta": dict(_grid(_item())["meta"], **{"total-items": 2})},
])
def test_research_rejects_empty_conflicting_or_unverified_grid(grid):
    with pytest.raises(StratboxValueError):
        _scan(jpm, research, grid)


def _group(topic, key, day, end=None):
    file = {"name": "Ставки на 4 декабря", "date": day, "src": "/download/ignored"}
    return {"name": topic, "date-min": "01.01.2020", "date-max": end or day,
            "items": {"2021": [{"id": str(key), "props": {"file": file}}]}}


def _archive(*groups):
    return {"success": True, "data": groups, "total": len(groups)}


def test_archive_uses_all_years_and_cross_checks_ranges_but_never_selects_the_range():
    body = _archive(_group("Ставки", 101, "25.12.2022", "28.12.2022"),
                    _group("Банки", 102, "28.12.2022"), _group("Дайджест", 103, "28.12.2022"))
    body["data"][0]["items"]["2022"] = _group("Ставки", 104, "20.12.2022")["items"]["2021"]
    body["total"] += 1
    listing = _scan(dom, archive, body)
    assert len(listing.entries) == 1
    assert _latest(dom, listing)[0].metadata["topics"] == ("Банки", "Дайджест")
    assert listing.entries[0].metadata["item_count"] == 2
    assert all(row.locator == dom.LANDING_URL for row in listing.entries)
    assert "domrf.topic_range_incomplete" in listing.assessment.findings
    assert _compare(dom, listing, "2022-12-25").candidate == "2022-12-28"


@pytest.mark.parametrize("body", [
    "<main id='app'></main>", _archive(), _archive(_group("Ставки", 1, "25.12.2022", "28.12.2022")),
    _archive(_group("Банки", 1, "25.12.2022"), _group("Дайджест", 1, "26.12.2022")),
    _archive(_group("Банки", 1, "31.11.2022")),
    _archive({**_group("Банки", 1, "25.12.2022"), "items": {"2022": []}}),
    {**_archive(_group("Банки", 2, "25.12.2022")), "total": 2},
])
def test_archive_refuses_unaccounted_gaps(body):
    with pytest.raises(StratboxValueError):
        _scan(dom, archive, body)


@pytest.mark.parametrize("old,status", [(None, "first_seen"), ("", "first_seen"),
    ("2021-12-31", "changed"), ("2022-01-01", "unchanged"), ("2022-01-02", "unknown")])
def test_assess_calendar_transitions(old, status):
    listing = _scan(jpm, research, _grid(_item("January 01, 2022")))
    decision = _compare(jpm, listing, old)
    assert decision.status == status
    if status == "unknown":
        assert "publication.date_regressed" in decision.findings
    early = datetime(2022, 1, 1, 4, 59, tzinfo=timezone.utc)
    listing = replace(listing, observation=replace(listing.observation, observed_at=early))
    decision = _compare(jpm, listing, old)
    assert decision.status == "unknown" and "publication.future_date" in decision.findings


def test_scopes_and_invalid_baselines():
    listing = _scan(jpm, research, _grid(_item()))
    with pytest.raises(StratboxValueError):
        _compare(dom, listing)
    with pytest.raises(StratboxValueError):
        _compare(jpm, listing, "20220301")
    with pytest.raises(StratboxValueError):
        archive({"index": _index(jpm, _grid(_item()))}, dom.SETTINGS, None)
    with pytest.raises(StratboxValueError):
        research({"index": Material(b'{"items": [], "items": []}')}, jpm.SETTINGS, None)
    with pytest.raises(StratboxValueError):
        prepare_request({"locator": {"url": "https://other.invalid"}}, jpm.SETTINGS, None)
    with pytest.raises(StratboxValueError):
        prepare_request({"selection": _latest(jpm, listing)}, jpm.SETTINGS, None)


def test_all_index_methods_through_standard_source_check():
    bodies = {
        med.INDEX_URL: _index(med, _page(_card("Discarded", "1 декабря 2022"), _card("Прогноз", "7 декабря 2022"))),
        jpm.INDEX_URL: _index(jpm, _grid(_item(), _item("December 01, 2022", title="Discarded"))),
        dom.INDEX_URL: _index(dom, _archive(_group("Банки", 1, "07.12.2022"),
                                            _group("Discarded", 2, "01.12.2022"))),
    }
    reads = []

    class Http:
        def fetch(self, request):
            assert request.method == "GET" and request.read_only
            reads.append(request.url)
            return bodies[request.url]

    publishers = (med, jpm, dom)
    domains = DomainCatalog({module.DOMAIN.id: module.DOMAIN for module in publishers})
    with StrategyBox(providers={"http": Http()}, domains=domains) as box:
        for module in publishers:
            inputs = {"query": IssueQuery(mode="latest", date_axis="publication_date"), "baseline": "2022-12-01"}
            with box.invoke("operation.source.check", target=FeedTarget(module.SOURCE_ID), inputs=inputs) as result:
                assert result.outcome == "succeeded", result.diagnostics
                assert result.output("assessment").status == "changed"
                assert result.output("assessment").candidate == "2022-12-07"
                assert len(result.output("selection").entries) == 1
                assert len(result.output("listing").entries) == 1
                assert "Discarded" not in repr(result.output("listing"))
            preview = box.publications.preview(module.SOURCE_ID, index=bodies[module.INDEX_URL])
            assert len(preview["listing"].entries) == len(preview["selection"].entries) == 1
            assert "Discarded" not in repr(preview)
    assert reads == list(bodies)


def test_publisher_midnight_without_system_timezone_database(monkeypatch):
    from stratbox.shared.data import publication_indexes

    def missing(key):
        raise publication_indexes.ZoneInfoNotFoundError(key)

    monkeypatch.setattr(publication_indexes, "ZoneInfo", missing)
    usa = _scan(jpm, research, _grid(_item("June 01, 2022")))
    russia = _scan(med, forecasts, _page(_card("Прогноз", "1 июня 2022")))
    for domain, value, midnight in (
            (jpm, usa, datetime(2022, 6, 1, 5, tzinfo=timezone.utc)),
            (med, russia, datetime(2022, 5, 31, 21, tzinfo=timezone.utc))):
        for when, status in ((midnight.replace(hour=midnight.hour - 1), "unknown"), (midnight, "first_seen")):
            listing = replace(value, observation=replace(value.observation, observed_at=when))
            decision = _compare(domain, listing)
            assert decision.status == status
            assert "publication.calendar_fixed_offset" in decision.findings


def test_reject_filtered_or_rebound_material():
    source = _index(dom, _archive(_group("Банки", 101, "28.12.2022")))
    for modified in (replace(source, metadata={"url": dom.INDEX_URL + "?section=1"}),
                     replace(source, media_type="application/pdf"), replace(source, charset="utf-16")):
        with pytest.raises(StratboxValueError):
            archive({"index": modified}, dom.SETTINGS, None)


def test_forecast_ignore_prior_feature_and_require_closed_entries_even_on_duplicate_links():
    section = _card("До раздела", "25 мая 2023") + _page(_card("Прогноз", "12 мая 2023"))
    assert _latest(med, _scan(med, forecasts, section))[0].issue_id == "2023-05-12"
    for broken in (section[:-10], '<html lang="en">' + section + "</html>",
                   _page('<div><a href="x.html">Один</a><time>1 мая 2023</time></div>'
                         '<div><a href="x.html">Два</a></div>')):
        with pytest.raises(StratboxValueError):
            _scan(med, forecasts, broken)


def test_archive_reduces_953_records_before_allocating_a_single_publication_asset(monkeypatch):
    from stratbox.shared.data import publication_indexes
    created = []
    original = publication_indexes.PublicationAsset

    def counted(*args, **kwargs):
        created.append(args[1])
        return original(*args, **kwargs)

    monkeypatch.setattr(publication_indexes, "PublicationAsset", counted)
    group = _group("Тема", 953, "28.12.2022")
    old = [{"id": str(i), "props": {"file": {"date": "01.01.2020", "name": f"Discarded {i}"}}}
           for i in range(1, 953)]
    group["items"] = {"2020": old, **group["items"]}
    source = {"success": True, "data": [group], "total": 953}
    listing = _scan(dom, archive, source)
    assert created == ["2022-12-28"]
    assert len(listing.entries) == 1
    assert listing.entries[0].metadata["item_count"] == 1
    assert "Discarded" not in repr(listing)
    assert len(repr(listing)) < 2048


def test_representative_and_bounded_topics_are_order_independent():
    groups = [_group(f"Тема {n}", n, "28.12.2022") for n in range(7)]
    a = _scan(dom, archive, _archive(*reversed(groups)))
    b = _scan(dom, archive, _archive(*groups))
    assert a.entries == b.entries and len(a.entries) == 1
    row = a.entries[0]
    assert row.metadata["item_count"] == 7 and row.metadata["topic"] == "Тема 0"
    assert row.metadata["topics"] == tuple(f"Тема {n}" for n in range(4))
    assert "Тема 6" not in repr(a)
    assert _compare(dom, a, "2022-12-28").status == "unchanged"


def test_research_ties_preserve_one_title_only():
    first = _item(link="economy/jobs", title="Jobs")
    second = _item(link="economy/housing", title="Housing")
    listing = _scan(jpm, research, _grid(first, second, first))
    assert listing.entries == _scan(jpm, research, _grid(second, first)).entries
    assert len(listing.entries) == 1
    assert listing.entries[0].metadata["title"] == "Housing"
    assert listing.entries[0].metadata["item_count"] == 2
    assert "Jobs" not in repr(listing)
