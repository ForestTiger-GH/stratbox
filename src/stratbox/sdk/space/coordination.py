"""Short-lived process coordination under a private, persistent state directory."""
from __future__ import annotations

from contextlib import ExitStack, contextmanager
import math
import os
from time import monotonic, sleep

from stratbox.core.storage.ownership_lock import held_anchor


@contextmanager
def wait_for_owner(path, *, timeout=3600, label="task"):
    """Release on interruption or process exit. Never remove the lock anchor."""
    if type(timeout) not in (int, float) or not math.isfinite(timeout) or timeout < 0:
        raise ValueError("directory.invalid_timeout")
    if path.parent.resolve() != path.parent:
        raise ValueError("directory.invalid_state")
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    deadline = monotonic() + timeout
    notified = False
    with ExitStack() as owner:
        while True:
            try:
                owner.enter_context(held_anchor(path))
                break
            except OSError as exc:
                # Windows byte-range locks report a sharing conflict as EACCES.
                if not isinstance(exc, BlockingIOError) and not (
                        os.name == "nt" and isinstance(exc, PermissionError) and exc.filename is None):
                    raise
                remaining = deadline - monotonic()
                if remaining <= 0:
                    raise TimeoutError("directory." + label + "_busy") from None
                if not notified:
                    print("Waiting for another " + label + " in this workspace.", flush=True)
                    notified = True
                sleep(min(0.25, remaining))
        yield
