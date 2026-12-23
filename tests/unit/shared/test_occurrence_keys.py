from datetime import datetime, timezone
from types import SimpleNamespace

import pytest

from stratbox.shared.data.space.occurrences import after_cutoff, partition, selector
from stratbox.sdk.space.acquisition.sources import publisher_issue


def test_native_periods_are_not_timestamps():
    route = lambda kind: SimpleNamespace(partition=kind, target="example")
    cut = datetime(2024, 7, 1, tzinfo=timezone.utc)
    for kind, token in (("year", "2024"), ("month", "2024-07"), ("quarter", "2024-Q3"),
                        ("native", "2024-M07-W2"), ("capture", "2024-07-01T02:00:00+03:00")):
        assert partition(route(kind), selector(token))
        assert not after_cutoff(route(kind), token, cut)
    assert after_cutoff(route("capture"), "2024-07-01T03:01:00+03:00", cut)
    assert after_cutoff(route("year"), "2025", cut)
    assert publisher_issue(route("rolling"), "rolling") is None
    assert publisher_issue(route("rolling"), "id_57:80042") == "id_57:80042"
    for kind, token in (("year", "2024-01-01"), ("day", "2024"), ("month", "2024-13"),
                        ("quarter", "2024-Q5"), ("capture", "2024-07-01T01:02:03")):
        with pytest.raises(ValueError):
            partition(route(kind), token)
