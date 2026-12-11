"""
docx — чтение/запись DOCX поверх FileStore.

Важно:
- Формат .doc (старый бинарный Word) намеренно не разбирается: его лучше хранить как bytes.
- Для .docx используется python-docx (обычно уже установлен в окружении).

Основные сценарии:
- read_text(): получить весь текст документа одной строкой
- write_text(): быстро сформировать простой DOCX из текста (без сложного форматирования)
"""

from __future__ import annotations

from io import BytesIO
from typing import Iterable

from stratbox.core.storage.filestore.ports import FileStore
from stratbox.core.storage.bytes import read_bytes, write_bytes
from stratbox.core.runtime.dependencies import require_extra
from stratbox.core.formats.archives.members import open_zip_stream
from stratbox.core.formats.xml import inspect_xml
from stratbox.shared.data.physical import DocumentBlock
from stratbox.shared.errors.failures import ExecutionFailure


def read_text(path: str, store: FileStore | None = None) -> str:
    """Читает DOCX и возвращает весь текст документа."""
    docx = require_extra('docx', 'documents')

    data = read_bytes(path, store=store)
    bio = BytesIO(data)
    d = docx.Document(bio)
    parts: list[str] = []
    for p in d.paragraphs:
        if p.text:
            parts.append(p.text)
    return "\n".join(parts)


def write_text(path: str, text: str | Iterable[str], store: FileStore | None = None) -> None:
    """
    Пишет простой DOCX, где каждая строка — отдельный абзац.

    text:
      - str: многострочный текст
      - Iterable[str]: набор строк/абзацев
    """
    docx = require_extra('docx', 'documents')

    d = docx.Document()

    if isinstance(text, str):
        lines = text.splitlines()
    else:
        lines = list(text)

    for line in lines:
        d.add_paragraph(str(line))

    out = BytesIO()
    d.save(out)
    write_bytes(path, out.getvalue(), store=store)


def admit_docx(stream, size, *, budget, checkpoint):
    """Check all XML package parts before the document library opens the ZIP."""
    manifest = "[Content_Types].xml"
    with open_zip_stream(stream, size, budget=budget) as package:
        names = set(package.namelist())
        if not {manifest, "word/document.xml", "_rels/.rels"} <= names:
            raise ExecutionFailure("document.docx_required")
        known_extensions = {name.rsplit(".", 1)[-1].lower() for name in names}
        xml_extensions = {"xml", "rels"}
        xml_parts = set()

        def content_type(element, attributes):
            mime = attributes.get("ContentType", "").split(";", 1)[0].strip().lower()
            if not (mime.endswith("+xml") or mime in {"text/xml", "application/xml"}):
                return
            kind = element.rsplit("}", 1)[-1]
            if kind == "Default":
                extension = attributes.get("Extension", "").lower()
                if extension in known_extensions:
                    xml_extensions.add(extension)
            elif kind == "Override":
                name = attributes.get("PartName", "").lstrip("/")
                if name in names:
                    xml_parts.add(name)

        with package.open(manifest) as part:
            inspect_xml(part, budget=budget, checkpoint=checkpoint, start=content_type)
        for info in package.infolist():
            checkpoint()
            if info.is_dir() or info.filename == manifest:
                continue
            if info.filename in xml_parts or info.filename.rsplit(".", 1)[-1].lower() in xml_extensions:
                with package.open(info) as part:
                    inspect_xml(part, budget=budget, checkpoint=checkpoint)
            elif budget is not None:
                budget.charge("decoded_bytes", info.file_size)
    stream.seek(0)


def physical_blocks(stream, size, *, budget, checkpoint, max_cells, max_text_bytes):
    Document = require_extra('docx', 'documents').Document
    Table = require_extra('docx.table', 'documents').Table
    Paragraph = require_extra('docx.text.paragraph', 'documents').Paragraph
    admit_docx(stream, size, budget=budget, checkpoint=checkpoint)
    checkpoint()
    document = Document(stream)
    checkpoint()
    cells = text_bytes = ordinal = 0

    def account_text(value):
        nonlocal text_bytes
        checkpoint()
        size = len(value.encode("utf-8"))
        text_bytes += size
        if text_bytes > max_text_bytes:
            raise ExecutionFailure("document.text_limit")
        if budget is not None:
            budget.charge('decoded_bytes', size)
        return value

    for index, node in enumerate(document.element.body):
        checkpoint()
        tag = node.tag.rsplit("}", 1)[-1]
        if tag == "p":
            if budget is not None:
                budget.charge('objects', 1)
            yield DocumentBlock(ordinal, "paragraph", account_text(Paragraph(node, document).text),
                locator=f"body:{index}")
        elif tag == "tbl":
            rows = []
            if budget is not None:
                budget.charge('objects', 1)
            for row in Table(node, document).rows:
                checkpoint()
                width = sum(cell.grid_span for cell in row._tr.tc_lst)
                cells += width
                if cells > max_cells:
                    raise ExecutionFailure("document.structure_limit")
                if budget is not None:
                    budget.charge("cells", width)
                    budget.charge('objects', 1)
                rows.append(tuple(account_text(cell.text) for cell in row.cells))
            yield DocumentBlock(ordinal, "table", rows=tuple(rows), locator=f"body:{index}")
        else:
            continue
        ordinal += 1
