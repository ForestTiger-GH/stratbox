"""Recognize physical bytes independently of names and scientific readiness."""
from __future__ import annotations

import csv
import struct
from io import StringIO
from zipfile import ZipFile

from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.shared.data.configuration import parameter
from stratbox.shared.data.materials.inspection import MaterialInspection
from stratbox.core.materials.access import open_material, physical_material


def _text_format(head):
    try:
        text = head.decode('utf-8-sig')
    except UnicodeDecodeError:
        return 'unknown'
    if any(ord(char) < 32 and char not in '\n\r\t' for char in text):
        return 'unknown'
    stripped = text.lstrip()
    if stripped.startswith(('{', '[')):
        return 'json'
    lines = tuple(line for line in text.splitlines() if line.strip())[:8]
    if len(lines) >= 2:
        for delimiter, name in (('\t', 'tsv'), (',', 'csv'), (';', 'csv')):
            rows = tuple(csv.reader(StringIO('\n'.join(lines)), delimiter=delimiter))
            if rows and len(rows[0]) > 1 and len({len(row) for row in rows}) == 1:
                return name
    return 'text' if text.strip() else 'unknown'


def material_inspect(inputs, settings, parameters, context):
    """Return the recognized envelope and any discrepancy with the declaration.

    Signature evidence establishes physical format only. Decoders establish
    complete structure, and competent domain methods establish interpretation.
    """
    original = physical_material(inputs['material'])
    identity = original.identity
    metadata_limit = parameter(parameters, settings, 'max_inspection_bytes', 16 * 1024 * 1024)
    max_entries = parameter(parameters, settings, 'max_entries', 100000)
    if (type(metadata_limit) is not int or metadata_limit < 1
            or type(max_entries) is not int or max_entries < 1):
        raise ExecutionFailure('inspection.limits_invalid')
    name = str(original.metadata.get('member', original.metadata.get('filename', '')))
    suffix = name.rsplit('.', 1)[-1].lower() if '.' in name else None
    declared = parameter(parameters, settings, 'format') or original.metadata.get('format') or suffix
    declared = str(declared).lower().lstrip('.') if declared else None
    details, qualifications, findings = {}, {'complete_identity', 'signature'}, []
    status = 'recognized'
    with open_material(original, context) as stream:
        head = stream.read(min(4096, metadata_limit))
        if head.startswith(b'PK'):
            from stratbox.core.formats.archives.members import ArchiveLimits, admit_zip_directory
            limits = ArchiveLimits(members=max_entries, packed_bytes=max(identity.size, 1),
                metadata_bytes=metadata_limit)
            admit_zip_directory(stream, identity.size, limits)
            with ZipFile(stream) as archive:
                entries = archive.infolist()
                names = {item.filename for item in entries}
                envelopes = [fmt for marker, fmt in (
                    ('xl/workbook.xml', 'xlsx'), ('xl/workbook.bin', 'xlsb'),
                    ('word/document.xml', 'docx'), ('ppt/presentation.xml', 'pptx')) if marker in names]
                fmt = envelopes[0] if len(envelopes) == 1 else 'zip'
                if len(envelopes) > 1:
                    status = 'ambiguous'
                    findings.append('inspection.ambiguous_envelope')
                if any(item.flag_bits & 1 for item in entries):
                    status = 'encrypted'
                    findings.append('inspection.encrypted')
                if fmt == 'xlsx' and '[Content_Types].xml' in names and status != 'encrypted':
                    part = archive.getinfo('[Content_Types].xml')
                    if part.file_size > min(metadata_limit, 1024 * 1024):
                        raise ExecutionFailure('inspection.content_types_limit')
                    with archive.open(part) as content:
                        types = content.read(min(metadata_limit, 1024 * 1024) + 1)
                    if len(types) != part.file_size:
                        raise ExecutionFailure('inspection.content_types_size_mismatch')
                    if getattr(context, 'budget', None):
                        context.budget.charge('decoded_bytes', len(types))
                    if b'macroEnabled' in types:
                        fmt = 'xlsm'
                details = {'entries': len(entries)}
                qualifications.add('envelope')
        elif head.startswith(b'Rar!\x1a\x07'):
            fmt = 'rar'
        elif head.startswith(b'%PDF-'):
            fmt = 'pdf'
        elif head.startswith(b'\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1'):
            fmt, status = 'ole', 'ambiguous'
            # The extension cannot distinguish legacy compound formats.
            # Decoding remains independently available when this optional
            # envelope reader is absent.
            try:
                import olefile
            except ImportError:
                findings.append('inspection.compound_reader_unavailable')
            else:
                stream.seek(0)
                with olefile.OleFileIO(stream) as document:
                    parts = document.listdir()
                    if len(parts) > max_entries:
                        raise ExecutionFailure('inspection.entries_limit')
                    streams = {tuple(part) for part in parts}
                    if ('EncryptedPackage',) in streams:
                        fmt, status = 'ooxml', 'encrypted'
                    else:
                        candidates = [kind for marker, kind in (
                            ('Workbook', 'xls'), ('Book', 'xls'), ('WordDocument', 'doc'),
                            ('PowerPoint Document', 'ppt')) if (marker,) in streams]
                        candidates = tuple(dict.fromkeys(candidates))
                        if len(candidates) == 1:
                            fmt, status = candidates[0], 'recognized'
        elif head.lstrip().lower().startswith((b'<!doctype html', b'<html', b'<head', b'<body')):
            fmt = 'html'
        elif len(head) >= 32 and head[0] in {0x03, 0x83, 0x30, 0x31, 0x32, 0x43, 0x63, 0x8B, 0xCB, 0xF5}:
            header_length, record_length = struct.unpack_from('<HH', head, 8)
            fmt = 'dbf' if 32 <= header_length <= identity.size and record_length > 0 else 'unknown'
        else:
            fmt = _text_format(head)
    if fmt == 'unknown':
        status = 'unknown'
        findings.append('inspection.format_unknown')
    equivalents = ({'csv', 'tsv', 'txt', 'text'} if fmt in {'text', 'csv', 'tsv'}
        else {'xlsx', 'xlsm'} if fmt in {'xlsx', 'xlsm'} else {fmt})
    if declared is not None and declared not in equivalents and status == 'recognized':
        status = 'mismatch'
        findings.append('inspection.declared_format_mismatch')
    return {'inspection': MaterialInspection(identity, fmt, original.media_type,
        getattr(original, 'provider_scope', None), frozenset(qualifications),
        tuple(findings), details, declared, status)}
