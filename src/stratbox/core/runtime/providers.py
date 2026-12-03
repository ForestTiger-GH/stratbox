"""Concrete local defaults composed over neutral environment discovery."""
from __future__ import annotations
from stratbox.core.runtime.bundle import Providers
from stratbox.core.runtime.discovery import active_providers
from stratbox.core.storage.filestore import FileStore, LocalFileStore
from stratbox.core.network.transport import RequestsTransport
from stratbox.core.runtime.secrets import EnvSecretProvider, SecretProvider
from stratbox.shared.execution import DEFAULT_PARALLELISM

def local_providers(*, root: str | None = None, secret_prefix: str = "STRATBOX_",
                    network_parallelism: int = DEFAULT_PARALLELISM) -> Providers:
    return Providers(LocalFileStore(root), RequestsTransport(per_origin=network_parallelism),
                     EnvSecretProvider(prefix=secret_prefix))


def default_filestore(store: FileStore | None = None) -> FileStore:
    if store is not None:
        return store
    active = active_providers()
    return active.filestore if active is not None else LocalFileStore()


def default_secrets(secrets: SecretProvider | None = None) -> SecretProvider:
    if secrets is not None:
        return secrets
    active = active_providers()
    return active.secrets if active is not None else EnvSecretProvider(prefix="STRATBOX_")

