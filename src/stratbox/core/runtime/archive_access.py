"""Read-only, lifetime-bound views of the explicit archive-reader port."""
from contextlib import ExitStack
import sys

from stratbox.core.formats.archives.members import ArchiveError, ArchiveMember
from stratbox.core.runtime.access import _Opaque, _ScopedStream, _get, _set


class _MemberManager(_Opaque):
    __slots__ = ('_manager', '_parent', '_stack', '_stream', '_closed')

    def __init__(self, manager, parent):
        for key, value in (('_manager', manager), ('_parent', parent),
                ('_stack', None), ('_stream', None), ('_closed', False)):
            _set(self, key, value)

    def __enter__(self):
        _get(_get(self, '_parent'), '_check')()
        if _get(self, '_closed') or _get(self, '_stack') is not None:
            raise ValueError('Archive member context has already been used')
        stack = ExitStack()
        try:
            raw = stack.enter_context(_get(self, '_manager'))
            resources = _get(_get(self, '_parent'), '_resources')
            stream = (_ScopedStream(raw, guard=resources.check)
                      if resources is not None else _ScopedStream(raw))
            _set(self, '_stack', stack)
            _set(self, '_stream', stream)
            _get(_get(self, '_parent'), '_stack').push(self)
            return stream
        except BaseException:
            _set(self, '_closed', True)
            stack.__exit__(*sys.exc_info())
            raise

    def __exit__(self, *exc):
        if _get(self, '_closed'):
            return None
        _set(self, '_closed', True)
        stream, stack = _get(self, '_stream'), _get(self, '_stack')
        try:
            return stack.__exit__(*exc) if stack is not None else None
        finally:
            if stream is not None:
                _set(stream, '_closed', True)


class _Contents(_Opaque):
    __slots__ = ('_contents', '_stack', '_members', '_names', '_closed', '_resources')

    def __init__(self, contents, stack, limits, resources):
        members, metadata = [], 0
        for member in contents.members():
            if (type(member) is not ArchiveMember or type(member.name) is not str
                    or type(member.size) is not int
                    or any(type(getattr(member, name)) is not bool
                        for name in ('directory', 'regular', 'encrypted'))
                    or member.compressed_size is not None and type(member.compressed_size) is not int
                    or member.compression is not None and type(member.compression) is not str):
                raise ArchiveError('archive.reader_contract_invalid')
            compression = member.compression or ''
            if (len(members) >= limits.members
                    or len(member.name) + len(compression) > limits.metadata_bytes - metadata):
                raise ArchiveError('archive.inventory_limit')
            try:
                metadata += len(member.name.encode('utf-8')) + len(compression.encode('utf-8'))
            except UnicodeEncodeError as error:
                raise ArchiveError('archive.reader_contract_invalid') from error
            if metadata > limits.metadata_bytes:
                raise ArchiveError('archive.inventory_limit')
            members.append(ArchiveMember(member.name, member.size, member.directory,
                member.regular, member.encrypted, member.compressed_size, member.compression))
        for key, value in (('_contents', contents), ('_stack', stack),
                ('_members', tuple(members)), ('_names', frozenset(item.name for item in members)),
                ('_closed', False), ('_resources', resources)):
            _set(self, key, value)

    def _check(self):
        resources = _get(self, '_resources')
        if resources is not None:
            resources.check()
        if _get(self, '_closed'):
            raise ValueError('Archive context is closed')

    def members(self):
        _get(self, '_check')()
        return _get(self, '_members')

    def open(self, name):
        _get(self, '_check')()
        if type(name) is not str or name not in _get(self, '_names'):
            raise ArchiveError('archive.selected_member_missing')
        return _MemberManager(_get(self, '_contents').open(name), self)


class ScopedArchiveManager(_Opaque):
    __slots__ = ('_manager', '_limits', '_stack', '_contents', '_closed', '_resources', '_release')

    def __init__(self, manager, limits, *, resources=None):
        for key, value in (('_manager', manager), ('_limits', limits),
                ('_stack', None), ('_contents', None), ('_closed', False),
                ('_resources', resources), ('_release', None)):
            _set(self, key, value)

    def __enter__(self):
        resources = _get(self, '_resources')
        if resources is not None:
            resources.check()
        if _get(self, '_closed') or _get(self, '_stack') is not None:
            raise ValueError('Archive context has already been used')
        stack = ExitStack()
        try:
            raw = stack.enter_context(_get(self, '_manager'))
            contents = _Contents(raw, stack, _get(self, '_limits'), resources)
            _set(self, '_stack', stack)
            _set(self, '_contents', contents)
            if resources is not None:
                def finish(error):
                    self.__exit__(type(error) if error is not None else None, error,
                                  error.__traceback__ if error is not None else None)
                _set(self, '_release', resources.add(finish))
            return contents
        except BaseException:
            _set(self, '_closed', True)
            stack.__exit__(*sys.exc_info())
            raise

    def __exit__(self, *exc):
        if _get(self, '_closed'):
            return None
        _set(self, '_closed', True)
        contents, stack = _get(self, '_contents'), _get(self, '_stack')
        if contents is not None:
            _set(contents, '_closed', True)
        try:
            return stack.__exit__(*exc) if stack is not None else None
        finally:
            release = _get(self, '_release')
            if release is not None:
                release()
