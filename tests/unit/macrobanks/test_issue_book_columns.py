"""Finite presentation objects retain one accepted reference per date."""

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
import pytest

from stratbox.domains.russia.cbr.methods.rendering.industries import _ORDER
from stratbox.domains.russia.cbr.methods.views.issue_books import Column, industry_view
from stratbox.shared.data.codecs.canonical import canonical_chunks, canonical_tree
from stratbox.shared.data.state_evidence import AcceptedUseRef
from stratbox.shared.errors import StratboxValueError


def _columns(family, metric, size=94, subjects=96):
    flow = family == 'issuance'
    for number in range(size):
        year, month = divmod(number + 1, 12)
        day = date(2019 + year, month + 1, 1)
        issue = day.isoformat()
        period = (day - timedelta(days=1)).isoformat()[:7] if flow else issue
        ref = AcceptedUseRef('fixture', f'{family}-{metric}-{number}', str(number))
        rows = tuple((f'r{r}', f'Region {r}', 'region', 'district', r, issue, period,
                      (('measure', measure), ('currency_scope', currency)), metric, metric,
                      Decimal(number * 1000 + r))
                     for measure, currency, _ in _ORDER if (measure == 'new_loans') == flow
                     for r in range(subjects))
        yield Column(issue, ref, (), True, (), rows)


@pytest.mark.parametrize('family', ('debt', 'issuance'))
def test_long_book_is_a_single_projection_per_publication(family):
    columns = tuple(_columns(family, 'total'))
    issues = tuple(c.issue for c in columns)
    view = industry_view(columns, issues, {'geography_policy': 'latest'})
    assert view.lineage == tuple(c.reference for c in columns)
    assert view.assessment.complete and view.value['dates'] == issues
    assert len(view.value['sheets']) == (6 if family == 'debt' else 3)
    for _, _, _, rows in view.value['sheets']:
        assert len(rows) == 96
        assert rows[-1][4:] == tuple(Decimal(n * 1000 + 95) for n in range(94))
    assert sum(map(len, canonical_chunks(canonical_tree(view), ensure_ascii=True))) < 8 * 1024**2


def test_columns_preserve_edition_and_geography_checks():
    old, latest = _columns('issuance', 'apk', size=2, subjects=1)
    latest = replace(latest, rows=tuple((row[0], 'New name', *row[2:]) for row in latest.rows))
    issues = old.issue, latest.issue
    with pytest.raises(StratboxValueError):
        industry_view((old, latest), issues, {'geography_policy': 'strict'})
    with pytest.raises(StratboxValueError):
        industry_view((old, old), issues, {'geography_policy': 'latest'})
    with pytest.raises(ValueError):
        industry_view((old, latest), (old.issue,), {'geography_policy': 'latest'})
    view = industry_view((old, latest), issues, {'geography_policy': 'as_of', 'geography_date': old.issue})
    assert view.value['sheets'][0][3][0][1] == 'Region 0'
    assert view.value['periods'] == ('2019-01', '2019-02')
    partial = industry_view((latest,), issues, {'geography_policy': 'latest'})
    assert not partial.assessment.complete
    assert partial.assessment.observed == (latest.issue,)
