"""Technical offers and result contracts for the command filestore."""
from collections.abc import Mapping
from dataclasses import dataclass
from inspect import getattr_static
from pathlib import PurePath
from types import MappingProxyType, MemberDescriptorType

from stratbox.core.storage.filestore.ports import file_reader_method, implemented_file_method
from stratbox.core.storage.filestore.types import FileStat, FileVersion
from stratbox.shared.data.materials.effects import NamedMaterialReceipt
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.shared.identity import ByteIdentity


_OPERATIONS = {
    'read': ('open_read', 'open'),
    'enumerate': ('list', 'listdir'),
    'stat': ('stat',),
    'inspect': ('inspect_file', 'inspect_file_budgeted'),
    'scope': ('storage_scope',),
    'validate_destination': ('validate_named_destination',),
    'validate_layout': ('validate_delivery_layout',),
    'observe_transition': ('inspect_named_transition',),
}
FILE_READ_OPERATIONS = MappingProxyType({
    method: operation for operation, methods in _OPERATIONS.items()
    for method in methods if method != 'open'
})
FILE_MUTATIONS = frozenset({
    'stage_write', 'stage_content', 'create_if_absent', 'replace_if_revision', 'create_immutable',
    'remove_expected', 'rename_expected', 'record_named_transition', 'apply_named_mutation',
    'guard_directory', 'makedirs',
})
_METADATA_TYPES = {'provider_id': str, 'scope_id': str, 'immutable_content': bool}


def _scalar(adapter, name, expected):
    value = getattr_static(adapter, name, None)
    if isinstance(value, MemberDescriptorType):
        try:
            value = value.__get__(adapter, type(adapter))
        except AttributeError:
            return None
    return value if type(value) is expected else None


@dataclass(frozen=True, slots=True)
class FileOffer:
    """Frozen technical offers of one selected adapter instance."""

    operations: frozenset[str]
    methods: frozenset[str]
    metadata: Mapping[str, str | bool]

    @classmethod
    def snapshot(cls, adapter):
        names = (FILE_MUTATIONS | FILE_READ_OPERATIONS.keys()) - {'open_read'}
        methods = frozenset(name for name in names if implemented_file_method(adapter, name))
        reader = file_reader_method(adapter)
        if reader is not None:
            methods |= {reader}
        # A plain adapter can still describe its scope using storage's
        # established scalar and type-based fallback.
        operations = frozenset(operation for operation, variants in _OPERATIONS.items()
            if methods.intersection(variants) and (operation != 'inspect' or 'inspect_file' in methods))
        metadata = {name: _scalar(adapter, name, kind) for name, kind in _METADATA_TYPES.items()}
        metadata = {name: value for name, value in metadata.items() if value is not None}
        return cls(operations | {'scope'}, methods, MappingProxyType(metadata))


def file_access_failure(operation, *, undeclared=False, selection=False):
    if not isinstance(operation, str) or not operation.isidentifier() or len(operation) > 80:
        operation = 'operation'
    context = {'subject': 'filestore.' + operation}
    if selection:
        context['phase'] = 'selection'
    return ExecutionFailure('provider.undeclared' if undeclared else 'provider.capability_missing',
        context=context)


def check_file_layout(offer, policy):
    """Check technical write readiness through the nonmutating layout port."""
    if 'stage_write' not in offer.methods:
        raise ExecutionFailure('storage.conditional_staging_required')
    if policy == 'replace_if_matches' and not {'inspect_file', 'guard_directory'} <= offer.methods:
        raise ExecutionFailure('storage.conditional_provider_required')


def _inventory(method, result):
    if method == 'listdir':
        for item in result:
            if type(item) is not str:
                raise ExecutionFailure('storage.list_protocol')
            yield item
        return
    for item in result:
        if (not isinstance(item, Mapping)
                or type(item.get('path')) is not str or type(item.get('filename')) is not str
                or item.get('size') is not None and type(item['size']) is not int
                or item.get('mtime') is not None and type(item['mtime']) not in {int, float}):
            raise ExecutionFailure('storage.list_protocol')
        yield {name: item[name] for name in ('path', 'filename', 'size', 'mtime') if name in item}


def checked_file_result(method, operation, result):
    """Keep live adapter values out of the command's observation surface."""
    if operation == 'enumerate':
        try:
            return _inventory(method, iter(result))
        except TypeError as error:
            raise ExecutionFailure('storage.list_protocol') from error
    if operation == 'stat':
        if (type(result) is FileStat and type(result.path) is str
                and all(type(value) is bool for value in (result.is_file, result.is_dir, result.is_symlink))
                and (result.size is None or type(result.size) is int)
                and all(type(value) in {int, float, type(None)} for value in (result.mtime, result.atime, result.ctime))):
            return result
    elif operation == 'inspect':
        if (type(result) is FileVersion and type(result.path) is str
                and type(result.revision) is str and type(result.identity) is ByteIdentity):
            return result
    elif operation == 'observe_transition':
        if result is None or (type(result) is NamedMaterialReceipt
                and type(result.identity) in {ByteIdentity, type(None)}
                and all(type(value) is str for value in (result.destination, result.provider_scope,
                    result.operation, result.status, result.guarantee))):
            return result
    elif operation == 'validate_layout':
        if result is None:
            return None
    elif operation == 'validate_destination':
        # Older LocalFileStore adapters return the checked coordinate. The
        # operation only communicates validation success to the caller.
        if result is None or type(result) is str or isinstance(result, PurePath):
            return None
    raise file_access_failure(operation)
