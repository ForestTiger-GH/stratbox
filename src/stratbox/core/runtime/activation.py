"""One execution environment on top of a scoped provider owner."""
from __future__ import annotations

from dataclasses import dataclass

from stratbox.core.runtime.configuration import RuntimeConfiguration
from stratbox.core.runtime.resolution import ProviderScope, _failure
from stratbox.shared.errors import StratboxTypeError


def discover_provider_factory():
    from stratbox.core.runtime.discovery import discover_provider_factory as discover

    return discover()


@dataclass(frozen=True, slots=True)
class RuntimeBasis:
    activation_id: str
    kind: str
    journal_stream_id: str
    configuration_identity: str


class RuntimeActivation(ProviderScope):
    """Attach the journal, work identity and single service reservation."""

    def __init__(self, configuration: RuntimeConfiguration, *, store, kind='memory', resources=None):
        stream_id = getattr(getattr(store, 'journal', None), 'stream_id', None)
        if not isinstance(stream_id, str) or not stream_id:
            raise StratboxTypeError('evidence.provider_unsupported')
        super().__init__(configuration, resources=resources)
        self.store = store
        self.kind = kind
        self._claimed = False
        self.basis = RuntimeBasis(self.activation_id, kind, stream_id, configuration.identity(kind))

    @staticmethod
    def _discover():
        return discover_provider_factory()

    def claim_service(self):
        with self._condition:
            self._check_open()
            if self._claimed:
                raise _failure('provider.binding_conflict', None, 'selection')
            self._claimed = True

    def release_service(self):
        """Release an attachment reservation after construction has rolled back."""
        with self._condition:
            self._claimed = False
