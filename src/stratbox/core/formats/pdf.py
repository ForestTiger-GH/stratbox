"""PDF text reading; extraction failures propagate instead of becoming empty text."""

from __future__ import annotations

from stratbox.core.storage.filestore.ports import FileStore
from stratbox.core.runtime.providers import default_filestore
from stratbox.core.runtime.dependencies import require_extra
from stratbox.core.limits import BudgetError
from stratbox.shared.data.physical import DocumentBlock
from stratbox.shared.errors.failures import ExecutionFailure


def read_text(
    path: str,
    store: FileStore | None = None,
    *,
    max_pages: int | None = None,
) -> str:
    pages = read_pages_text(path, store=store, max_pages=max_pages)
    return "\n\n".join(pages)


def read_pages_text(
    path: str,
    store: FileStore | None = None,
    *,
    max_pages: int | None = None,
) -> list[str]:
    fs = default_filestore(store)

    pypdf = require_extra("pypdf", "pdf")

    data = fs.read_bytes(path)

    from io import BytesIO

    reader = pypdf.PdfReader(BytesIO(data))

    out: list[str] = []
    total = len(reader.pages)
    limit = total if max_pages is None else min(int(max_pages), total)

    for i in range(limit):
        page = reader.pages[i]
        txt = page.extract_text() or ""
        out.append(txt)

    return out


def physical_blocks(stream, *, budget, checkpoint, max_pages, max_text_bytes):
    """Bound retained extraction between page calls.

    The library allocates a page's extracted text inside its opaque call.
    """
    checkpoint()
    reader = require_extra('pypdf', 'pdf').PdfReader(stream, strict=True)
    if reader.is_encrypted or len(reader.pages) > max_pages:
        raise ExecutionFailure("document.pdf_limits")
    checkpoint()
    text_bytes = 0
    for index in range(len(reader.pages)):
        checkpoint()
        if budget is not None:
            budget.check("decoded_bytes", 1)
        page = reader.pages[index]
        try:
            text = page.extract_text() or ""
        except BudgetError:
            raise
        except Exception as error:
            checkpoint()
            if budget is not None:
                budget.charge('objects', 1)
            yield DocumentBlock(index, "error", "page_text_extraction_failed:" + type(error).__name__,
                index + 1, locator=f"page:{index+1}")
            continue
        checkpoint()
        size = len(text.encode("utf-8"))
        text_bytes += size
        if text_bytes > max_text_bytes:
            raise ExecutionFailure("document.text_limit")
        if budget is not None:
            budget.charge("decoded_bytes", size)
            budget.charge('objects', 1)
        yield DocumentBlock(index, "page", text, index + 1, locator=f"page:{index+1}")
