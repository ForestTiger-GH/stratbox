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
