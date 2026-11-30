"""Explicit reentrant coordinator boundaries around external callbacks and I/O."""
from contextlib import contextmanager
from functools import wraps


def synchronized(method):
    @wraps(method)
    def guarded(owner, *args, **kwargs):
        with owner._condition:
            return method(owner, *args, **kwargs)
    return guarded


@contextmanager
def outside(condition):
    """Suspend the full reentrant condition lease and restore its exact depth.

    Condition uses these same lock hooks for wait(). A single release would
    leave nested diagnostic/effect publication holding the general lock.
    State-dependent commits must recheck their conditions after this boundary.
    """
    if not condition._is_owned():
        yield
        return
    state = condition._release_save()
    try:
        yield
    finally:
        condition._acquire_restore(state)
