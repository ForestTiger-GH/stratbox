"""Concrete local defaults and explicit construction helpers."""
from __future__ import annotations

from stratbox.core.runtime.bundle import Providers
from stratbox.core.storage.filestore import FileStore, LocalFileStore
from stratbox.core.runtime.secrets import EnvSecretProvider, SecretProvider
from stratbox.shared.execution import DEFAULT_PARALLELISM


def local_providers(*, root: str | None = None, secret_prefix: str = 'STRATBOX_',
                    network_parallelism: int = DEFAULT_PARALLELISM) -> Providers:
    """Construct an independent bundle for its caller to own."""
    from stratbox.core.network.transport import RequestsTransport

    return Providers(LocalFileStore(root), RequestsTransport(per_origin=network_parallelism),
                     EnvSecretProvider(prefix=secret_prefix))


def local_provider(role, *, capacities, base_directory):
    if role == 'filestore':
        return LocalFileStore(base_directory=base_directory)
    if role == 'http':
        from stratbox.core.network.transport import RequestsTransport

        return RequestsTransport(per_origin=capacities.get('network', 1))
    if role == 'secrets':
        return EnvSecretProvider(prefix='STRATBOX_')
    if role == 'excel_styles':
        from stratbox.core.rendering.excel.registry import BUILTIN_STYLES

        return BUILTIN_STYLES
    raise KeyError(role)


def default_filestore(store: FileStore | None = None) -> FileStore:
    return store if store is not None else LocalFileStore()


def default_secrets(secrets: SecretProvider | None = None) -> SecretProvider:
    return secrets if secrets is not None else EnvSecretProvider(prefix='STRATBOX_')
