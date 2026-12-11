"""Independent date and territory axes used by prepared regional products."""

from datetime import date

import pytest

from stratbox.shared.reference.geography.display_profile import display_rows
from stratbox.shared.reference.geography.registry import read_territories
from stratbox.shared.time.reporting_dates import reporting_axes, reporting_date


def test_source_dates_and_shared_monthly_axis():
    assert reporting_date(date(2024, 3, 1), 'next_month_start') == date(2024, 2, 29)
    assert reporting_date(date(2026, 1, 1), 'next_month_start') == date(2025, 12, 31)
    assert reporting_date(date(2026, 4, 1), 'next_month_start') == date(2026, 3, 31)
    assert reporting_date(date(2026, 3, 10), 'same_month_tenth') == date(2026, 3, 31)
    with pytest.raises(ValueError):
        reporting_date(date(2026, 3, 9), 'same_month_tenth')
    axes = reporting_axes(date(2025, 11, 1), date(2026, 4, 6))
    assert axes['quarterly'] == (date(2025, 12, 31), date(2026, 3, 31))
    assert axes['annual'] == (date(2025, 12, 31),)
    assert set(axes['annual']) <= set(axes['quarterly']) <= set(axes['monthly'])


def test_display_order_is_independent_of_dated_district_membership():
    dataset = read_territories()
    members = (('iso3166-1-alpha2', 'RU'), ('iso3166-2', 'RU-BU'), ('iso3166-2', 'RU-ZAB'))
    before = display_rows(dataset, as_of=date(2018, 11, 2), members=members)
    after = display_rows(dataset, as_of=date(2018, 11, 3), members=members)
    assert [row.order for row in before] == [row.order for row in after] == [0, 1, 2]
    assert before[1].parent_id == before[2].parent_id == 'rf-federal-district:siberian'
    assert after[1].parent_id == after[2].parent_id == 'rf-federal-district:far-eastern'
