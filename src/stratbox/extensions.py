"""Stable, lazy access to host integration contracts.

A release may reorganize implementations behind these exports. Incompatible
changes require a new generation. Importing the facade never opens a resource.
"""
from importlib import import_module

GENERATION = 2
CAPABILITIES = frozenset({
    "http", "directory", "delivery", "styles", "notebook", "history", "secrets", "binding", "settings", "launch_policy",
    "notebook_home",
})
_EXPORTS = {
    "validate_settings": "stratbox.sdk.launch_settings",
    "private_state_directory": "stratbox.sdk.launch_settings",
    "LaunchError": "stratbox.sdk.launch_settings",
    "resolve_settings": "stratbox.sdk.launch_settings",
    "read_settings": "stratbox.sdk.launch_settings",
    "selected_settings": "stratbox.sdk.launch_settings",
    "bind_settings": "stratbox.sdk.launch_settings",
    "RootRequest": "stratbox.sdk.binding",
    "ObjectGrant": "stratbox.sdk.binding",
    "bind_local": "stratbox.sdk.binding",
    "BUILTIN_STYLES": "stratbox.core.rendering.excel.registry",
    "BlockStyle": "stratbox.core.rendering.excel.models",
    "ByteIdentity": "stratbox.shared.identity",
    "CapabilityRequirement": "stratbox.core.runtime",
    "DataSpace": "stratbox.sdk.space",
    "ExcelStylesRegistry": "stratbox.core.rendering.excel.registry",
    "FileStat": "stratbox.core.storage.filestore",
    "FileStore": "stratbox.core.storage.filestore",
    "FontTheme": "stratbox.core.rendering.excel.models",
    "HandoffEvidence": "stratbox.transfer",
    "HostRoot": "stratbox.sdk.space",
    "HttpRequest": "stratbox.core.network.contracts",
    "HttpResponse": "stratbox.core.network.contracts",
    "HttpsEndpoint": "stratbox.core.network",
    "HttpsRoute": "stratbox.core.network",
    "LazyProvider": "stratbox.core.runtime",
    "LocalFileStore": "stratbox.core.storage.filestore",
    "MissingExtra": "stratbox.core.runtime.dependencies",
    "MutationRejected": "stratbox.transfer",
    "PromptSecretProvider": "stratbox.core.runtime.secrets.prompt",
    "ProviderBinding": "stratbox.core.runtime",
    "ProviderPolicy": "stratbox.core.runtime",
    "ProviderScope": "stratbox.core.runtime",
    "Providers": "stratbox.core.runtime",
    "PublicationError": "stratbox.sdk.space",
    "RequestsTransport": "stratbox.core.network",
    "RoutedTransport": "stratbox.core.network",
    "RuntimeConfiguration": "stratbox.core.runtime",
    "SecretProvider": "stratbox.core.runtime.secrets",
    "SharedRoot": "stratbox.sdk.space",
    "StyleSpec": "stratbox.core.rendering.excel.models",
    "TransferIntent": "stratbox.transfer",
    "TransferPayload": "stratbox.transfer",
    "check_requirements": "stratbox.sdk.notebook_requirements",
    "child_path": "stratbox.core.storage.filestore.paths",
    "coverage_digest": "stratbox.transfer",
    "diagnostic": "stratbox.sdk.space.results.shared_directory",
    "activate_sources": "stratbox.sdk.source_layout",
    "bind_source_factory": "stratbox.core.runtime.discovery",
    "discover_provider_factory": "stratbox.core.runtime.discovery",
    "file_identity": "stratbox.core.storage.bytes",
    "implementation_identity": "stratbox.shared.build",
    "install_location_resolver": "stratbox.sdk.notebook",
    "observed": "stratbox.sdk.space.results.shared_directory",
    "open_client": "stratbox.sdk.notebook",
    "read_bounded_bytes": "stratbox.core.storage.bytes",
    "visible": "stratbox.sdk.space.results.shared_directory",
    "write_verified_bytes": "stratbox.core.storage.bytes",
}
__all__ = ["GENERATION", "CAPABILITIES", "require_interface", *sorted(_EXPORTS)]


def require_interface(generation, capabilities=()):
    """Check API compatibility separately from any installation approval."""
    if type(generation) is not int or generation != GENERATION:
        raise RuntimeError("interface.generation")
    if isinstance(capabilities, str) or not CAPABILITIES.issuperset(capabilities):
        raise RuntimeError("interface.capabilities")
    return GENERATION


def __getattr__(name):
    if name not in _EXPORTS:
        raise AttributeError(name)
    value = getattr(import_module(_EXPORTS[name]), name)
    globals()[name] = value
    return value


def __dir__():
    return sorted(set(globals()).union(__all__))
