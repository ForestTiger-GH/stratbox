"""Optional, bounded notifications for committed handoff facts."""
from dataclasses import dataclass

from stratbox.core.observability.observers import ObserverDispatcher


@dataclass(frozen=True)
class TransferEvent:
    """Safe correlation only. Destination details remain in the private journal."""
    stream_id: str
    sequence: int
    run_id: str
    selection_digest: str
    attempt_id: str
    ordinal: int
    effect_id: str
    status: str
    actual_level: str | None


class TransferObserver(ObserverDispatcher):
    """Reuse a single asynchronous callback lane across handoffs.

    close() detaches queued notifications. Receipts in the operational
    journal remain authoritative even when optional observations are lost.
    """

    def __init__(self, callback, *, capacity=256):
        if not callable(callback) or type(capacity) is not int or not 1 <= capacity <= 10_000:
            raise ValueError('A bounded transfer observer requires a callable.')
        super().__init__(callback, capacity=capacity, byte_capacity=4 * 1024**2, diagnostic_capacity=32)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


def notify(observer, plan, intent, receipt):
    if observer is None:
        return
    fact = TransferEvent(intent.effect_id, receipt.revision, plan.run_id, plan.selection_digest,
                         plan.attempt_id, intent.ordinal, intent.effect_id, receipt.status,
                         receipt.value['status'] if receipt.status == 'confirmed' else None)
    try:
        observer.offer(fact)
    except Exception:
        # A detached or failed observer cannot undo committed evidence.
        pass
