"""Session-local normalized projection with the same transactional semantics."""
from stratbox.core.storage.source_state.sqlite import SQLiteSourceState


class MemorySourceState(SQLiteSourceState):
    provider_id = 'source_state.memory'

    def __init__(self, *, max_records=100000, max_bytes=64 * 1024 * 1024,
                 max_record_bytes=4096, max_archive_records=100000,
                 max_archive_bytes=64 * 1024 * 1024):
        super().__init__(None, max_records=max_records, max_bytes=max_bytes,
            max_record_bytes=max_record_bytes, max_archive_records=max_archive_records,
            max_archive_bytes=max_archive_bytes, _memory=True)
