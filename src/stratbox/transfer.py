"""Recipient contracts for verified delivery outside the data space."""

from stratbox.core.storage.filestore import MutationRejected
from stratbox.sdk.space.results.handoff import HandoffResult, SendPlan
from stratbox.sdk.space.results.transfer_events import TransferEvent, TransferObserver
from stratbox.shared.data.space.transfer import (
    HandoffEvidence, TransferDestination, TransferIntent, TransferPayload, coverage_digest,
)

__all__ = [
    'HandoffResult', 'SendPlan', 'TransferEvent', 'TransferObserver',
    'HandoffEvidence', 'MutationRejected', 'TransferDestination', 'TransferIntent',
    'TransferPayload', 'coverage_digest',
]
