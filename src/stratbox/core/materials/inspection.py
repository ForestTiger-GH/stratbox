"""Prepare requests, acquire and inspect supplied materials through explicit providers."""
from __future__ import annotations
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.shared.data.configuration import parameter
from stratbox.core.materials.access import physical_material as _carrier


def material_inspect(inputs, settings, parameters, context):
    """Recognize a physical envelope without materializing a complete file."""
    from stratbox.shared.data.materials.inspection import MaterialInspection
    from zipfile import ZipFile
    import struct
    original = _carrier(inputs["material"])
    identity = original.identity
    metadata_limit = parameter(parameters, settings, "max_inspection_bytes", 16 * 1024 * 1024)
    max_entries = parameter(parameters, settings, "max_entries", 100000)
    name = str(original.metadata.get("member", original.metadata.get("filename", "")))
    suffix = name.rsplit(".", 1)[-1].lower()
    details, qualifications = {}, {"complete_identity", "signature"}
    with context.open_material(original) as stream:
        head = stream.read(4096)
        if head.startswith(b"PK"):
            from stratbox.core.formats.archives.members import ArchiveLimits, admit_zip_directory
            limits = ArchiveLimits(members=max_entries, packed_bytes=max(identity.size, 1),
                metadata_bytes=metadata_limit)
            admit_zip_directory(stream, identity.size, limits)
            with ZipFile(stream) as archive:
                names = {item.filename for item in archive.infolist()}
                fmt = "xlsx" if "xl/workbook.xml" in names else "xlsb" if "xl/workbook.bin" in names else "docx" if "word/document.xml" in names else "zip"
                if fmt == "xlsx" and "[Content_Types].xml" in names:
                    part = archive.getinfo("[Content_Types].xml")
                    if part.file_size > min(metadata_limit, 1024 * 1024):
                        raise ExecutionFailure("inspection.content_types_limit")
                    with archive.open(part) as content:
                        types = content.read(min(metadata_limit, 1024 * 1024) + 1)
                    if len(types) != part.file_size:
                        raise ExecutionFailure("inspection.content_types_size_mismatch")
                    if getattr(context, "budget", None):
                        context.budget.charge("decoded_bytes",len(types))
                    if b"macroEnabled" in types:
                        fmt = "xlsm"
                details = {"entries": len(names)}
                qualifications.add("envelope")
        elif head.startswith(b"Rar!\x1a\x07"):
            fmt = "rar"
        elif head.startswith(b"%PDF-"):
            fmt = "pdf"
        elif head.startswith(b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"):
            fmt = "doc" if suffix == "doc" else "xls"
        elif head.lstrip().lower().startswith((b"<!doctype html", b"<html", b"<head", b"<body")):
            fmt = "html"
        elif len(head) >= 32 and head[0] in {0x03, 0x83, 0x30, 0x31, 0x32, 0x43, 0x63, 0x8B, 0xCB, 0xF5}:
            header_length, record_length = struct.unpack_from("<HH", head, 8)
            fmt = "dbf" if 32 <= header_length <= identity.size and record_length > 0 else "unknown"
        elif head.lstrip().startswith((b"{", b"[")):
            fmt = "json"
        elif suffix in {"csv", "tsv", "txt"}:
            fmt = suffix
        else:
            fmt = "unknown"
    return {"inspection": MaterialInspection(identity, fmt, original.media_type,
        getattr(original, "provider_scope", None), frozenset(qualifications),
        () if fmt != "unknown" else ("inspection.format_unknown",), details)}
