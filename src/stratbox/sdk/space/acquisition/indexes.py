"""One publisher observation per address, with independent series selection."""
from __future__ import annotations

from collections import Counter
from copy import copy
from dataclasses import replace
from threading import Event, RLock
from time import monotonic

from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.errors import StratboxError

from stratbox.sdk.space.acquisition.network import PublisherAccess

INDEX_FAILURES = frozenset({
    'http.origin_suspended', 'http.forbidden', 'http.rate_limited', 'http.server_error',
    'http.connection_failed', 'http.timeout', 'http.unauthorized', 'http.not_found',
    'http.response_failed', 'http.truncated',
})


def index_locator(definition):
    """Both a feed and a series can describe a shared publication index."""
    publication = getattr(definition, 'publication', getattr(definition, 'settings', definition))
    return (getattr(publication, 'locator', None) or getattr(publication, 'landing_url', None)
            or getattr(definition, 'landing_url', None))


class IndexPool:
    """A plan's writer gate owns lifetime. Readers synchronize only on missing URLs."""

    def __init__(self):
        self._lock = RLock()
        self._pending = {}
        self.close()

    def close(self):
        with self._lock:
            self.invalidate_session()
            self._plan = self._access = None
            self._preview = False

    def invalidate_session(self):
        """Discard observations, preserving the publisher's admission limits."""
        with self._lock:
            self._entries = {}
            self._pages = {}
            self._expires = {}
            for waiter in self._pending.values():
                waiter.set()
            self._pending.clear()

    def begin(self, plan, *, preview):
        """Check observation age once, before admitting any children of this plan."""
        with self._lock:
            identity = plan.binding, plan.digest
            if self._plan != identity:
                self.close()
                self._plan = identity
            now = monotonic()
            for key, deadline in tuple(self._expires.items()):
                if now >= deadline:
                    entry = self._entries.pop(key)
                    self._pages.pop(key, None)
                    del self._expires[key]
                    if getattr(entry, 'code', None) in {'http.forbidden', 'http.origin_suspended'}:
                        self._access = None
            if self._access is None:
                self._access = PublisherAccess()
            self._preview = preview
            return self._access

    def observed(self, locator):
        """Return only neutral material. No caller receives a writable cache entry."""
        with self._lock:
            entry = self._entries.get(locator)
            return entry if isinstance(entry, Material) else None

    def check(self, source, query, invoke, *, locator):
        """Run operation.source.check, sharing final HTTP failures and buffered index bytes.

        No lock is held during an invocation, during a wait or while copying an
        exception. A cancelled or failed leader always releases its waiters.
        """
        if not locator:
            return invoke({'query': query})
        key = (locator, getattr(source, 'id', source), query)
        leader = cached = None
        while True:
            with self._lock:
                entry = self._entries.get(key, self._entries.get(locator))
                if entry is not None and (not isinstance(entry, Material) or locator not in self._pages):
                    break
                waiting = self._pending.get(locator)
                if waiting is None:
                    leader = self._pending[locator] = Event()
                    cached = self._pages.get(locator)
                    break
            waiting.wait()
        if isinstance(entry, Material) and leader is None:
            return invoke({'query': query, 'index': entry})
        if entry is not None and not isinstance(entry, Material):
            raise copy(entry)
        observation = pages = None
        slot = locator
        try:
            # A neutral root alone does not close an annual catalog. Reuse admitted
            # cards and let the remote operation request only still-unseen links.
            inputs = {'query': query}
            if isinstance(entry, Material):
                inputs.update(index=entry, cached_pages=cached)
            checked = invoke(inputs)
            evidence = checked.get('evidence')
            if isinstance(evidence, Material):
                observation = replace(evidence, source_id=None)
                if 'pages' in checked:
                    pages = tuple(cached or ()) + tuple(checked['pages'])
            return checked
        except (StratboxError, OSError, ValueError) as error:
            if isinstance(error, StratboxError):
                if error.outcome != 'failed':
                    raise
                if error.code in INDEX_FAILURES:
                    observation = copy(error)
                elif error.code.startswith(('source.', 'selection.')):
                    slot, observation = key, copy(error)
            elif isinstance(error, ValueError):
                slot, observation = key, copy(error)
            raise
        finally:
            with self._lock:
                if self._pending.get(locator) is leader:
                    del self._pending[locator]
                    leader.set()
                    if observation is not None:
                        self._entries[slot] = observation
                        if pages is not None:
                            self._pages[slot] = pages
                        if self._preview:
                            self._expires[slot] = monotonic() + 60

    def check_action(self, box, source, query, invoke):
        definition = box.sources.source(getattr(source, 'id', source))
        return self.check(source, query, lambda inputs: invoke(box, 'operation.source.check', inputs, source),
                          locator=index_locator(definition))

    def summary(self):
        """Count final failed locators once, independently of series and HTTP retries."""
        counts = {'preflight': Counter(), 'execution': Counter()}
        with self._lock:
            for key, error in self._entries.items():
                if isinstance(key, str) and isinstance(error, StratboxError):
                    counts['preflight' if key in self._expires else 'execution'][error.code] += 1
        return {stage: dict(sorted(values.items())) for stage, values in counts.items() if values}
