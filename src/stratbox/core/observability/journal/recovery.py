"""Verify and retain this owner's exact surviving checkpoint authority."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.core.storage.checkpoints import read_json as _read_json, restore_file as _restore_file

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


def recover_suffix(package, original, destination, manifest, limits):
    """Splice exact retained authority; source-state replay happens separately."""
    from stratbox.core.observability.journal.stream import FileJournal, _atomic_json
    config = manifest['owners']['journal']
    cutoff = config['checkpoint']['tail']
    with FileJournal(original, segment_size=config['segment_size'], max_record_bytes=config['max_record_bytes']) as live, \
            FileJournal(package / 'journal', segment_size=config['segment_size'], max_record_bytes=config['max_record_bytes']) as saved, \
            FileJournal(destination, segment_size=config['segment_size'], max_record_bytes=config['max_record_bytes']) as pending:
        current = live.checkpoint()
        if live.stream_id != saved.stream_id or pending.stream_id != saved.stream_id:
            raise StratboxValueError('recovery.original_owner_identity_conflict')
        if current.tail < cutoff or current.tail < pending.checkpoint().tail:
            raise StratboxValueError('recovery.authoritative_tail_behind_checkpoint')
        if current.retained_after > cutoff:
            raise StratboxValueError('recovery.authoritative_suffix_expired')
        _same_journal_prefix(saved, live, cutoff)
        _same_journal_prefix(pending, live, pending.checkpoint().tail)
        copied = total = 0
        if current.tail > cutoff:
            for segment in range(cutoff // live.segment_size, (current.tail - 1) // live.segment_size + 1):
                source = live._segment(segment)
                if source is None:
                    raise StratboxValueError('recovery.authoritative_suffix_missing')
                copied += 1
                if copied > limits.max_files:
                    raise StratboxValueError('recovery.authoritative_suffix_limit')
                target = pending._active(segment)
                cold = pending._cold(segment)
                if cold.exists():
                    # A boundary segment containing a partial old tail is hot;
                    # an existing cold duplicate indicates an invalid geometry.
                    raise StratboxValueError('recovery.authoritative_segment_conflict')
                copied_identity = _restore_file(source, target, limits)
                total += copied_identity.size
                if total > limits.max_bytes:
                    raise StratboxValueError('recovery.authoritative_suffix_limit')
        retention = _read_json(package / 'journal' / 'retention.json', limits.max_manifest_bytes)
        retention['tail'] = current.tail
        # Host-defined consumers, including registrations after the package cut,
        # remain retention barriers. Missing registrations from the old cut stay
        # conservatively retained; a host may retire them explicitly afterwards.
        recovered_consumers = dict(retention['consumers'])
        for consumer, cursor in current.consumers.items():
            if consumer == 'source-state':
                continue
            if consumer in recovered_consumers and cursor < recovered_consumers[consumer]:
                raise StratboxValueError('recovery.authoritative_consumer_regressed')
            recovered_consumers[consumer] = cursor
        # This derivative owner's cursor must describe its actual restored
        # replay, never the independently advanced original projection.
        if 'source-state' in pending.checkpoint().consumers:
            recovered_consumers['source-state'] = pending.checkpoint().consumers['source-state']
        retention['consumers'] = recovered_consumers
        _atomic_json(destination / 'retention.json', retention)
        return current.tail

