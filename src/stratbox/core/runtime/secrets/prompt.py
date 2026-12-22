"""Session-local, foreground-only secret entry."""
from __future__ import annotations

import getpass
import threading
import warnings

from stratbox.core.runtime.secrets.contracts import SecretProvider


class PromptSecretProvider(SecretProvider):
    def __init__(self):
        self._cache: dict[str, str] = {}
        self._lock = threading.RLock()
        self._closed = False

    def close(self):
        with self._lock:
            self._closed = True
            self._cache.clear()

    def get_secret(self, key: str) -> str | None:
        with self._lock:
            if self._closed:
                raise RuntimeError("secret.closed")
            if key in self._cache:
                return self._cache[key]
            if threading.current_thread() is not threading.main_thread():
                raise RuntimeError("secret.foreground_required")
            try:
                with warnings.catch_warnings():
                    warnings.simplefilter("error", getpass.GetPassWarning)
                    value = getpass.getpass(f"Enter secret for '{key}': ")
            except (getpass.GetPassWarning, EOFError, OSError, KeyboardInterrupt):
                raise RuntimeError("secret.input_unavailable") from None
            if not isinstance(value, str) or not value:
                return None
            self._cache[key] = value
            return value
