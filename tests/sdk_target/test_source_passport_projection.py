"""Bounded source views expose declared limits without technical handlers."""
import json

from stratbox.sdk import StrategyBox


def test_full_source_lifecycle_and_readiness_are_paged_without_opening_runtime():
    with StrategyBox() as box:
        source = box.sources.source('cbr.reporting_forms.f102')
        description = box.sources.describe(source.id)
        lifecycle = description['lifecycle']
        assert lifecycle['measurement'] == source.lifecycle.measurement
        assert lifecycle['calendar']['id'] == source.lifecycle.calendar.id
        assert lifecycle['revision']['ordering'] == source.lifecycle.revision.ordering
        assert lifecycle['applicability_mode'] == 'not_applicable'
        assert lifecycle['retained_entrances']
        first = box.sources.readiness(source.id, limit=1)
        assert len(first['rows']) == 1 and first['next_cursor']
        second = box.sources.readiness(source.id, limit=1, after=first['next_cursor'])
        assert first['rows'][0]['row_id'] != second['rows'][0]['row_id']
        assert first['rows'][0]['publisher_verification'] == 'not_run'
        assert first['rows'][0]['environment'] == 'not_checked'
        assert 'method' not in first['rows'][0]
        assert 'stratbox.domains.russia.cbr.methods' not in repr(first)
        assert box._session is None
        bounded = box.sources.describe(source.id, max_bytes=1024)
        assert len(json.dumps(bounded, ensure_ascii=True, separators=(',', ':')).encode()) <= 1024
