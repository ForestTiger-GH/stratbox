"""A rejecting quota identifies its exact dimension before storage changes."""
import pytest

from stratbox.core.observability.diagnostics import normalize_exception
from stratbox.core.storage.source_state.errors import SourceStateCapacityExceeded
from stratbox.core.storage.source_state.sqlite import SQLiteSourceState


def test_source_state_record_size_failure_reports_exact_limit_and_unchanged_usage(tmp_path):
    state=SQLiteSourceState(tmp_path/'state.sqlite',max_record_bytes=10)
    try:
        with pytest.raises(SourceStateCapacityExceeded) as caught:
            state._reserve(0,11,added=True)
        error=caught.value
        assert dict(error.context)=={'dimension':'record_bytes','current':0,'required':11,'projected':11,'limit':10}
        assert normalize_exception(error)[-1].context==error.context
        assert state._db.execute('SELECT count,bytes FROM usage').fetchone()==(0,0)
    finally:
        state.close()


def test_source_state_count_and_byte_limits_are_distinct(tmp_path):
    for dimension,settings,expected in [('records',{'max_records':1},1),('bytes',{'max_bytes':10},10)]:
        state=SQLiteSourceState(tmp_path/(dimension+'.sqlite'),**settings)
        try:
            state._reserve(0,6,added=True)
            with pytest.raises(SourceStateCapacityExceeded) as caught:
                state._reserve(0,6,added=True)
            assert caught.value.dimension==dimension and caught.value.limit==expected
            assert state._db.execute('SELECT count,bytes FROM usage').fetchone()==(1,6)
        finally:
            state.close()
