"""Short-lived discovery results for one bound plan and its children."""
from collections import Counter
from time import monotonic

from ._space_network import PublisherAccess


class IndexPool(dict):
    """Keep immutable observation times during preview, then freeze the run's selection."""

    def __init__(self):
        super().__init__()
        self.clear()

    def clear(self):
        self.discard_entries()
        self._plan = self._access = None
        self._preview = False

    def discard_entries(self):
        super().clear()
        self._expires = {}

    def begin(self, plan, *, preview):
        """Check age only at operation boundaries, under the DataSpace writer gate."""
        identity = plan.binding, plan.digest
        if self._plan != identity:
            self.clear()
            self._plan = identity
        now = monotonic()
        for key, deadline in tuple(self._expires.items()):
            if now >= deadline:
                entry = self.pop(key)
                del self._expires[key]
                # Expiring unrelated index bytes must not reset a fresh 403 window.
                if getattr(entry, 'code', None) in {'http.forbidden', 'http.origin_suspended'}:
                    self._access = None
        if self._access is None or not self:
            self._access = PublisherAccess()
        self._preview = preview
        return self._access

    def __setitem__(self, key, value):
        if self._preview and key not in self:
            self._expires[key] = monotonic() + 60
        super().__setitem__(key, value)

    def failures(self):
        """Count failed index locators once, independently of series and HTTP retries."""
        counts = {'preflight': Counter(), 'execution': Counter()}
        for key, error in self.items():
            if isinstance(key, tuple) and len(key) == 2 and key[0] == 'index_error':
                counts['preflight' if key in self._expires else 'execution'][error.code] += 1
        return {stage: dict(sorted(values.items())) for stage, values in counts.items() if values}
