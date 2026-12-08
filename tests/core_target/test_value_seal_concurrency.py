"""Descriptor construction retains reused children until publication or abort."""
from concurrent.futures import ThreadPoolExecutor
from threading import Event

import pytest

from stratbox.core.execution.values.owned import OwnedValues


@pytest.mark.parametrize('abort', (False, True))
def test_reused_child_survives_previous_owner_release_during_seal(monkeypatch, abort):
    import stratbox.core.execution.values.owned as owned
    values = OwnedValues(max_bytes=1024**2)
    child = bytes(bytearray(b'shared scientific bytes'))
    values.seal(child, 'previous')
    container = {'value': child}
    inspecting, finish = Event(), Event()
    original = owned.fingerprint_and_enum_presence

    def inspect(value):
        if value is container:
            inspecting.set()
            assert finish.wait(3)
            if abort:
                raise RuntimeError('fixture descriptor inspection failed')
        return original(value)

    monkeypatch.setattr(owned, 'fingerprint_and_enum_presence', inspect)
    with ThreadPoolExecutor(1) as pool:
        pending = pool.submit(values.seal, container, 'next')
        try:
            assert inspecting.wait(3)
            values.release('previous')
            finish.set()
            if abort:
                with pytest.raises(RuntimeError, match='descriptor inspection failed'):
                    pending.result(3)
            else:
                assert pending.result(3) is container
                assert values.descriptor(child) is not None
                values.release('next')
        finally:
            finish.set()
    assert values.resident_bytes == 0
    assert not values._entries and not values._owners
