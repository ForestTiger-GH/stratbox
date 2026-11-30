"""The byte convenience boundary preserves explicit receipt semantics."""
import pytest

from stratbox.core.observability.diagnostics import normalize_exception
from stratbox.core.storage.bytes import StorageWriteFailure, write_bytes
from stratbox.core.storage.filestore import MutationRejected


class Store:
    store_id = 'fixture-store'

    def __init__(self, error):
        self.error = error

    def write_bytes(self, path, data):
        raise self.error


@pytest.mark.parametrize('error,code,outcome', (
    (OSError('private path and provider details'), 'effect.outcome_unknown', 'unknown'),
    (MutationRejected('private destination details', code='storage.rejected'), 'storage.rejected', 'failed'),
))
def test_byte_write_preserves_typed_receipt_and_effect_uncertainty(error, code, outcome):
    with pytest.raises(StorageWriteFailure) as captured:
        write_bytes('private-destination', b'exact bytes', Store(error))
    failure = captured.value
    assert isinstance(failure, OSError)
    assert failure.code == failure.receipt.diagnostic_code == code
    assert failure.outcome == outcome
    occurrence = normalize_exception(failure)[-1]
    assert occurrence.code == code
    assert 'private' not in repr(occurrence)
    if outcome == 'unknown':
        assert occurrence.retry_advice.value == 'reconcile_first'
