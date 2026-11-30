"""Contiguous fact streams with explicit, consumer-safe retention checkpoints."""
from stratbox.shared.errors import StratboxRuntimeError, StratboxValueError
from dataclasses import fields, is_dataclass
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from threading import RLock
from typing import Mapping
from uuid import uuid4
import json
import os
import tempfile

from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.portable import restore_tree
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.journal import JournalFact, JournalPage, JournalCheckpoint, _integer

_MAX_PAGE = 10000
_MAX_SCAN = 100000
_MAX_CONSUMERS = 10000


def _consumer(value):
    if not isinstance(value, str) or not value or len(value) > 512:
        raise StratboxValueError("journal.consumer_id_invalid")
    return value


def _fsync_directory(directory):
    if os.name == "nt":
        return
    descriptor = os.open(directory, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def _atomic_json(path, value):
    descriptor, temporary = tempfile.mkstemp(dir=path.parent, prefix="checkpoint-")
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(json.dumps(value, sort_keys=True, separators=(",", ":")).encode())
            stream.flush(); os.fsync(stream.fileno())
        os.replace(temporary, path)
        _fsync_directory(path.parent)
    finally:
        Path(temporary).unlink(missing_ok=True)


def _preflight_metadata(value, limit, *, event_kind=None):
    """Bound work before creating detached metadata buffers; exact charging follows."""
    remaining = limit
    active = set()
    def exceeded(additional=0):
        context = {'limit_bytes':limit,'observed_minimum_bytes':limit-remaining+additional}
        if event_kind is not None: context['event_kind'] = event_kind
        return StratboxValueError('journal.record_limit',context=context)
    def visit(part, depth=0):
        nonlocal remaining
        remaining -= 1
        if remaining < 0:
            raise exceeded()
        if depth > 128:
            raise StratboxValueError("journal.data_nesting_limit")
        if isinstance(part, (str, bytes)):
            if len(part) > remaining:
                raise exceeded(len(part))
            remaining -= len(part.encode() if isinstance(part, str) else part)
            if remaining < 0:
                raise exceeded()
        elif part is None or isinstance(part, (bool, float, date, time, timedelta, Decimal)):
            return
        elif isinstance(part, int):
            if part.bit_length() > max(1, remaining) * 4:
                raise exceeded((part.bit_length()+3)//4)
        elif isinstance(part, (Mapping, tuple, list, set, frozenset)) or is_dataclass(part) and not isinstance(part, type):
            if id(part) in active:
                raise StratboxValueError("journal.data_cycle")
            active.add(id(part))
            if isinstance(part, Mapping):
                for key, item in part.items():
                    visit(key, depth + 1); visit(item, depth + 1)
            elif is_dataclass(part):
                for item in fields(part): visit(getattr(part, item.name), depth + 1)
            else:
                for item in part: visit(item, depth + 1)
            active.remove(id(part))
    visit(value)


def _record_bytes(fact):
    obj = {item.name: getattr(fact, item.name) for item in fields(fact)}
    obj.update(data=canonical_tree(fact.data), occurred_at=fact.occurred_at.isoformat())
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode() + b"\n"


class _Retention:
    def checkpoint(self):
        with self._lock:
            return JournalCheckpoint(self.stream_id, self._floor, self._archived, self._tail, self._consumers)

    def register_consumer(self, consumer_id, *, after=0):
        """Protect unread facts before consumption; existing registration is idempotent."""
        _consumer(consumer_id)
        _integer(after, "journal.invalid_cursor")
        with self._lock:
            self._before_mutation()
            if consumer_id in self._consumers:
                current = self._consumers[consumer_id]
                if after not in (0, current):
                    raise StratboxValueError("journal.consumer_already_registered")
                return current
            if not self._floor <= after <= self._tail:
                raise StratboxValueError("journal.cursor_expired" if after < self._floor else "journal.cursor_ahead")
            if len(self._consumers) >= _MAX_CONSUMERS:
                raise StratboxRuntimeError("journal.consumer_capacity_exhausted")
            self._consumers[consumer_id] = after
            self._save_checkpoint()
            return after

    def acknowledge(self, consumer_id, page):
        """Advance only after the consumer has durably retained every selected intent."""
        _consumer(consumer_id)
        if not isinstance(page, JournalPage) or page.stream_id != self.stream_id:
            raise StratboxValueError("journal.stream_identity_conflict")
        with self._lock:
            self._before_mutation()
            if consumer_id not in self._consumers:
                raise StratboxValueError("journal.consumer_not_registered")
            previous = self._consumers[consumer_id]
            if page.scanned_through <= previous:
                return previous
            if page.after != previous or page.scanned_through > self._tail:
                raise StratboxValueError("journal.consumer_coverage_gap")
            expected = self.read_page(after=page.after, limit=_MAX_PAGE,
                run_id=page.filters.get("run_id"), scan_limit=page.scanned_through - page.after,
                max_bytes=max(1, sum(len(_record_bytes(fact)) for fact in page.facts)))
            if expected.scanned_through != page.scanned_through or fingerprint(expected.facts) != fingerprint(page.facts):
                raise StratboxValueError("journal.consumer_page_conflict")
            self._consumers[consumer_id] = page.scanned_through
            self._save_checkpoint()
            return page.scanned_through

    def unregister_consumer(self, consumer_id):
        """Release a caught-up consumer; lagging registrations cannot be discarded."""
        with self._lock:
            self._before_mutation()
            if consumer_id not in self._consumers:
                return False
            if self._consumers[consumer_id] != self._tail:
                raise StratboxValueError("journal.consumer_lagging")
            del self._consumers[consumer_id]
            self._save_checkpoint()
            return True

    def _prune_allowed(self, through):
        _integer(through, "journal.invalid_cursor")
        if not self._consumers:
            raise StratboxValueError("journal.consumer_checkpoint_required")
        if through > min(self._consumers.values()):
            raise StratboxValueError("journal.consumer_lagging")
        if through > self._tail:
            raise StratboxValueError("journal.cursor_ahead")

    def _page(self, iterator, after, limit, run_id, scan_limit):
        _integer(after, "journal.invalid_page")
        _integer(limit, "journal.invalid_page", minimum=1, maximum=_MAX_PAGE)
        _integer(scan_limit, "journal.invalid_scan_limit", minimum=1, maximum=_MAX_SCAN)
        if after < self._floor:
            raise StratboxValueError("journal.cursor_expired")
        if after > self._tail:
            raise StratboxValueError("journal.cursor_ahead")
        selected, scanned = [], after
        for fact in iterator:
            if fact.sequence != scanned + 1:
                raise StratboxValueError("journal.coverage_gap")
            scanned = fact.sequence
            if run_id is None or fact.run_id == run_id:
                selected.append(fact)
            if scanned - after == scan_limit or len(selected) == limit:
                break
        return JournalPage(self.stream_id, after, scanned, tuple(selected), self._tail,
            self._floor, {} if run_id is None else {"run_id": run_id})

    def read(self, after=0, limit=1000, *, run_id=None, scan_limit=10000):
        page = self.read_page(after=after, limit=limit, run_id=run_id, scan_limit=scan_limit)
        # A bare tuple cannot report a scanned interval or its continuation.
        if page.has_more and page.scanned_through - page.after >= scan_limit and len(page.facts) < limit:
            raise StratboxValueError("journal.scan_limit")
        return page.facts


from stratbox.core.observability.journal.sqlite import MemoryJournal, SQLiteJournal
