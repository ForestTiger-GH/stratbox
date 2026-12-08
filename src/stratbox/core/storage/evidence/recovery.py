"""Verify the exact surviving ledger before a fenced writer transfer."""
from __future__ import annotations

from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.data.codecs.identity import fingerprint

def _same_journal_prefix(left, right, through):
    cursor = max(left.checkpoint().retained_after, right.checkpoint().retained_after)
    while cursor < through:
        limit = min(256, through - cursor)
        a = left.read_page(after=cursor, limit=limit, scan_limit=limit)
        b = right.read_page(after=cursor, limit=limit, scan_limit=limit)
        if (a.scanned_through != b.scanned_through or a.scanned_through <= cursor
                or fingerprint(a.facts) != fingerprint(b.facts)):
            raise StratboxValueError('recovery.authoritative_journal_diverged')
        cursor = a.scanned_through


def recover_suffix(package, original, destination, manifest, limits, *, payload_codecs=None):
    """Merge verified canonical authority; replay the derivative owner later.

    The recovery coordinator already holds the original writer anchor. Its
    surviving SQLite snapshot includes any committed WAL pages. Package reads
    are immutable and never create sidecars inside the verified package.
    """
    config = manifest['owners']['journal']
    cutoff = config['checkpoint']['tail']
    settings = config.get('limits', {})
    with (
        StateEvidenceStore.checkpoint_view(original, immutable=False, payload_codecs=payload_codecs, **settings) as live,
        StateEvidenceStore.checkpoint_view(package / 'journal', payload_codecs=payload_codecs, **settings) as saved,
        StateEvidenceStore.open(destination, payload_codecs=payload_codecs, **settings) as pending,
    ):
        current, partial = live.journal.checkpoint(), pending.journal.checkpoint()
        if current.stream_id != saved.journal.stream_id or partial.stream_id != saved.journal.stream_id:
            raise StratboxValueError('recovery.original_owner_identity_conflict')
        if current.tail < cutoff or current.tail < partial.tail:
            raise StratboxValueError('recovery.authoritative_tail_behind_checkpoint')
        if current.retained_after > cutoff:
            raise StratboxValueError('recovery.authoritative_suffix_expired')
        live.validate_integrity()
        pending.validate_integrity()
        _same_journal_prefix(saved.journal, live.journal, cutoff)
        _same_journal_prefix(pending.journal, live.journal, partial.tail)
        for consumer, cursor in current.consumers.items():
            previous = partial.consumers.get(consumer)
            if consumer != 'source-state' and previous is not None and cursor < previous:
                raise StratboxValueError('recovery.authoritative_consumer_regressed')
        recovered = pending.import_suffix(live, after=partial.tail,
            max_bytes=limits.max_bytes, max_files=limits.max_files,
            max_file_bytes=limits.max_file_bytes)
        if recovered != current.tail or pending.journal.checkpoint().tail != current.tail:
            raise StratboxValueError('recovery.authoritative_suffix_missing')
        pending.validate_integrity()
        return current.tail

