"""First attachment and resource admission for one runtime owner."""
from concurrent.futures import Future
from contextlib import contextmanager
from threading import Condition, get_ident

from stratbox.shared.errors.failures import ExecutionFailure


class SessionAttachment:
    def __init__(self, closed_error, *, cleanup=None):
        self._condition = Condition()
        self._closed_error = closed_error
        self._cleanup = cleanup
        self._session = None
        self._opening = None
        self._starter = None
        self._closing = self._cancel = False
        self._administrator = None
        self._users = {}
        self._finisher = None
        self._finished = False
        self._cleanup_failures = ()

    def _check_open(self):
        if self._closing:
            raise self._closed_error()

    def session_if_started(self):
        with self._condition:
            return self._session

    def attach(self, create):
        thread = get_ident()
        with self._condition:
            while self._administrator is not None and self._session is None:
                self._check_open()
                if self._administrator == thread:
                    raise ExecutionFailure('execution.reentrant_wait')
                self._condition.wait()
            self._check_open()
            if self._session is not None:
                return self._session
            starter = self._opening is None
            if starter:
                self._opening, self._starter = Future(), thread
            elif self._starter == thread:
                raise ExecutionFailure('execution.reentrant_wait')
            opening = self._opening
        if not starter:
            session = opening.result()
            with self._condition:
                self._check_open()
            return session

        try:
            session = create()
        except BaseException as error:
            with self._condition:
                self._opening = self._starter = None
                opening.set_exception(error)
                self._condition.notify_all()
            try:
                self._finish_unused()
            except BaseException:
                # The attach attempt retains its original failure.
                pass
            raise

        with self._condition:
            self._session = session
            self._opening = self._starter = None
            closing, cancel = self._closing, self._cancel
            opening.set_result(session)
            self._condition.notify_all()
        if closing:
            session.close(wait=False, cancel=cancel)
            raise self._closed_error()
        return session

    @contextmanager
    def administration(self):
        """Serialize an admin cut with the first attachment and other cuts."""
        thread = get_ident()
        with self._condition:
            while self._opening is not None or self._administrator is not None:
                self._check_open()
                if thread in (self._starter, self._administrator):
                    raise ExecutionFailure('execution.reentrant_wait')
                self._condition.wait()
            self._check_open()
            self._administrator = thread
            session = self._session
        try:
            yield session
        finally:
            with self._condition:
                self._administrator = None
                self._condition.notify_all()
            self._finish_unused()

    @contextmanager
    def resource_use(self, *, draining=False):
        """Protect a finite owner operation even when the SDK stops accepting."""
        thread = get_ident()
        with self._condition:
            if self._finisher is not None or self._finished or self._closing and not draining:
                raise self._closed_error()
            self._users[thread] = self._users.get(thread, 0) + 1
        try:
            yield
        finally:
            with self._condition:
                self._users[thread] -= 1
                if not self._users[thread]:
                    del self._users[thread]
                self._condition.notify_all()
            self._finish_unused()

    def close(self, *, wait, cancel):
        thread = get_ident()
        with self._condition:
            self._closing = True
            self._cancel |= cancel
            self._condition.notify_all()
            wait = wait and thread not in (self._starter, self._administrator, self._finisher) and thread not in self._users
            if wait:
                self._condition.wait_for(lambda: self._opening is None)
            session = self._session
        if session is not None:
            session.close(wait=wait, cancel=cancel)
        else:
            failures = self._finish_unused(wait=wait)
            if failures:
                raise failures[0]

    def _finish_unused(self, *, wait=False):
        with self._condition:
            if not self._closing or self._opening is not None or self._session is not None:
                return ()
        return self._finish(wait=wait)

    def finish(self):
        """Terminal service cleanup after admitted work has settled."""
        return self._finish(wait=True)

    def _finish(self, *, wait):
        if self._cleanup is None:
            return ()
        thread = get_ident()
        with self._condition:
            self._closing = True
            self._condition.notify_all()
            if self._finisher == thread:
                return ()

            def available():
                return self._finished or (
                    self._finisher is None and self._administrator is None and not self._users)

            if wait:
                self._condition.wait_for(available)
            if self._finished:
                return self._cleanup_failures
            if not available():
                return ()
            self._finisher = thread
        failures = ()
        try:
            failures = self._cleanup()
        finally:
            with self._condition:
                self._cleanup_failures = failures
                self._finished = True
                self._finisher = None
                self._condition.notify_all()
        return failures
