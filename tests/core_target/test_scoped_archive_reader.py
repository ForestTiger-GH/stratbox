"""The archive port exposes bounded read handles, never extraction authority."""
from contextlib import contextmanager
from dataclasses import replace
from io import BytesIO

import pytest

from stratbox.core.formats.archives.members import ArchiveError, ArchiveLimits, ArchiveMember
from stratbox.core.runtime.access import scoped_provider
from stratbox.sdk import StrategyBox
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.errors.failures import ExecutionFailure


class Reader:
    def __init__(self, members=None):
        self.payload = b'exact original member'
        self.records = members or (ArchiveMember('000101.dbf', len(self.payload),
            compressed_size=7, compression='rar'),)
        self.events, self.streams = [], []

    @contextmanager
    def open(self, stream, *, limits):
        assert stream.read(6) == b'Rar!\x1a\x07'
        self.events.append('archive.enter')
        reader = self

        class Contents:
            archive = reader

            def members(self):
                return reader.records

            @contextmanager
            def open(self, name):
                reader.events.append(('member.enter', name))
                raw = BytesIO(reader.payload)
                reader.streams.append(raw)
                try:
                    yield raw
                except BaseException as error:
                    reader.events.append(('member.error', type(error).__name__))
                    raise
                finally:
                    raw.close()
                    reader.events.append(('member.exit', name))

            def extractall(self, destination):
                raise AssertionError('Extraction must remain unavailable')

        try:
            yield Contents()
        except BaseException as error:
            self.events.append(('archive.error', type(error).__name__))
            raise
        finally:
            self.events.append('archive.exit')


def selected(reader):
    return scoped_provider('archive_reader', reader, active_claims=lambda: frozenset())


def test_sdk_rar_shaped_input_uses_explicit_read_port_without_effects():
    reader = Reader()
    material = Material(b'Rar!\x1a\x07finite explicit-provider fixture')
    with StrategyBox(providers={'archive_reader': reader}) as box:
        with box.invoke('command.archive.inspect', inputs={'material': material}) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            assert result.output('inventory').members[0].name == '000101.dbf'
            assert not result.effects
        with box.invoke('command.archive.unpack', inputs={'material': material}) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            assert result.output('members')[0].data == reader.payload
            assert result.output('assessment').complete
            assert not result.effects
    assert reader.events.count('archive.enter') == reader.events.count('archive.exit') == 2
    assert all(stream.closed for stream in reader.streams)


def test_archive_contents_and_member_stream_hide_mutations_and_internals():
    reader = Reader()
    with selected(reader).open(BytesIO(b'Rar!\x1a\x07'), limits=ArchiveLimits()) as contents:
        assert contents.members() == reader.records
        assert contents.members()[0] is not reader.records[0]
        for name in ('archive', '_contents', '_stack', 'extractall', 'write'):
            assert not hasattr(contents, name)
        with contents.open('000101.dbf') as stream:
            assert stream.read(5) == b'exact'
            assert stream.tell() == 5
            assert stream.seek(0) == 0
            assert not hasattr(stream, '_stream')
            for name, argument in (('write', b'x'), ('writelines', [b'x']), ('truncate', 0)):
                with pytest.raises(ExecutionFailure, match='effect.inactive_authority'):
                    getattr(stream, name)(argument)
        assert stream.closed
    assert reader.streams[0].closed


def test_outer_close_revokes_facade_and_closes_escaped_member():
    reader = Reader()
    with selected(reader).open(BytesIO(b'Rar!\x1a\x07'), limits=ArchiveLimits()) as contents:
        pending = contents.open('000101.dbf')
        opened = contents.open('000101.dbf')
        stream = opened.__enter__()
        assert stream.read(1) == b'e'
    assert reader.streams[0].closed and stream.closed
    with pytest.raises(ValueError, match='closed'):
        stream.read(1)
    with pytest.raises(ValueError, match='closed'):
        contents.members()
    with pytest.raises(ValueError, match='closed'):
        pending.__enter__()
    assert reader.events.count(('member.exit', '000101.dbf')) == 1
    opened.__exit__(None, None, None)
    assert reader.events.count(('member.exit', '000101.dbf')) == 1


def test_exception_reaches_each_backend_context_once():
    reader = Reader()
    with pytest.raises(LookupError, match='original failure'):
        with selected(reader).open(BytesIO(b'Rar!\x1a\x07'), limits=ArchiveLimits()) as contents:
            with contents.open('000101.dbf'):
                raise LookupError('original failure')
    assert reader.events == ['archive.enter', ('member.enter', '000101.dbf'),
        ('member.error', 'LookupError'), ('member.exit', '000101.dbf'),
        ('archive.error', 'LookupError'), 'archive.exit']


@pytest.mark.parametrize('bad', [object(), replace(ArchiveMember('valid', 1), size=True)])
def test_nonprimitive_archive_metadata_is_rejected_and_closes_backend(bad):
    reader = Reader((bad,))
    with pytest.raises(ArchiveError, match='archive.reader_contract_invalid'):
        with selected(reader).open(BytesIO(b'Rar!\x1a\x07'), limits=ArchiveLimits()):
            pytest.fail('Malformed metadata reached the handler')
    assert reader.events == ['archive.enter', ('archive.error', 'ArchiveError'), 'archive.exit']


def test_archive_metadata_copy_is_bounded_and_unknown_names_are_refused():
    reader = Reader((ArchiveMember('one', 1), ArchiveMember('two', 1)))
    with pytest.raises(ArchiveError, match='archive.inventory_limit'):
        with selected(reader).open(BytesIO(b'Rar!\x1a\x07'), limits=ArchiveLimits(members=1)):
            pytest.fail('An over-budget inventory reached the handler')
    reader = Reader()
    with selected(reader).open(BytesIO(b'Rar!\x1a\x07'), limits=ArchiveLimits()) as contents:
        with pytest.raises(ArchiveError, match='archive.selected_member_missing'):
            contents.open('../000101.dbf')
    assert not reader.streams


def test_metadata_byte_budget_and_exact_source_flags_are_preserved():
    reader = Reader((ArchiveMember('é', 3, directory=True, regular=False,
        encrypted=True, compressed_size=2, compression='x'),))
    with pytest.raises(ArchiveError, match='archive.inventory_limit'):
        with selected(reader).open(BytesIO(b'Rar!\x1a\x07'),
                limits=ArchiveLimits(metadata_bytes=2)):
            pytest.fail('UTF-8 metadata bytes exceeded the admitted budget')
    with selected(reader).open(BytesIO(b'Rar!\x1a\x07'),
            limits=ArchiveLimits(metadata_bytes=3)) as contents:
        assert contents.members() == reader.records
