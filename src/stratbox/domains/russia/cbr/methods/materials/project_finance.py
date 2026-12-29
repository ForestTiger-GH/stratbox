"""Bounded HTML survey decoding shared by managed and regional routes."""

import re
from types import SimpleNamespace

from stratbox.shared.data.physical import DocumentBlock, DocumentEvidence, DocumentStructure
from stratbox.shared.errors import StratboxValueError


def escrow_html(material):
    context = SimpleNamespace(parameters={}, checkpoint=lambda: None)
    return decode_document({"material": material}, None, context)["physical"]


def decode_document(inputs, settings, context):
    from stratbox.core.materials.access import bounded_material_bytes
    from stratbox.domains.russia.cbr.methods.tables.service_network.bank_offices.parser import (
        MAX_HTML, CaptureError, SourceScanner, expanded_grid,
    )
    material = inputs["material"]
    data = bounded_material_bytes(material, context,
        max_bytes=min(MAX_HTML, context.parameters.get("max_materialized_bytes", MAX_HTML)))
    scanner = SourceScanner()
    blocks = []
    try:
        scanner.feed(data.decode("utf-8-sig"))
        scanner.close()
        for table in scanner.tables:
            context.checkpoint()
            # Preserve physical column positions, including merged titles.
            rows = tuple(tuple("" if i and cell is grid[i - 1] else cell.text
                               for i, cell in enumerate(grid)) for grid in expanded_grid(table.rows))
            blocks.append(DocumentBlock(len(blocks), "table", rows=rows))
    except (UnicodeDecodeError, CaptureError) as error:
        raise StratboxValueError("cbr.escrow_table_unresolved") from error
    # The version selector contains historical dates of other releases.
    # Only the dated caption belonging to the survey identifies its table.
    for i, caption in enumerate(scanner.outside_text):
        if "информация о проектном финансировании" in " ".join(caption.casefold().split()):
            for line in scanner.outside_text[i:i + 10]:
                if re.fullmatch(r"на\s+\d\d\.\d\d\.\d{4}", line.strip(), re.I):
                    blocks.append(DocumentBlock(len(blocks), "paragraph", text=line))
                    break
    return {"physical": DocumentEvidence(material, DocumentStructure("html", tuple(blocks), material.identity))}
