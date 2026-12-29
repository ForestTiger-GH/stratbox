"""rosstat / methods / tables / documents."""
from __future__ import annotations
from stratbox.shared.errors import StratboxTypeError, StratboxValueError
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.physical import DocumentEvidence, TableEvidenceSet
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.domains.russia.rosstat.common.documents import DocumentRules
from stratbox.domains.russia.rosstat.common.documents import DocumentTable


def extract(inputs, settings: DocumentRules, context):
    physical = inputs["physical"]
    if not isinstance(physical, DocumentEvidence) or not isinstance(settings, DocumentRules):
        raise StratboxTypeError("rosstat.document_rules_required")
    if physical.material.identity != settings.material_identity or not settings.review_evidence or not settings.regions:
        raise StratboxValueError("rosstat.document_review_evidence_required")
    if getattr(physical.document, "source_identity", None) != physical.material.identity:
        raise StratboxValueError("rosstat.document_physical_identity_conflict")
    if physical.material.source_id not in {None, settings.source_id}:
        raise StratboxValueError("rosstat.document_source_conflict")
    blocks = physical.document.blocks
    tables = []
    if len({region.table_id for region in settings.regions}) != len(settings.regions):
        raise StratboxValueError("rosstat.document_table_duplicate")
    for region in settings.regions:
        context.checkpoint()
        if region.block_ordinal >= len(blocks):
            raise StratboxValueError("rosstat.document_block_missing")
        block = blocks[region.block_ordinal]
        if block.kind not in {"page", "paragraph"}:
            raise StratboxValueError("rosstat.document_text_required")
        lines = block.text.splitlines()
        if region.last_line > len(lines):
            raise StratboxValueError("rosstat.document_region_outside_source")
        rows = []
        for line in lines[region.first_line - 1:region.last_line]:
            if region.separator is not None:
                row = tuple(line.split(region.separator))
            else:
                if any(start > len(line) for start in region.column_starts):
                    raise StratboxValueError("rosstat.document_short_line")
                ends = (*region.column_starts[1:], len(line))
                row = tuple(line[start:end] for start, end in zip(region.column_starts, ends))
            if len(row) != region.columns:
                raise StratboxValueError("rosstat.document_width_mismatch")
            rows.append(row)
        tables.append(DocumentTable(region.table_id, tuple(rows), block.page, region.block_ordinal))
    assessment = Assessment("partial", qualifications=frozenset({"explicit_reviewed_text_regions", "source_document_retained"}))
    result = TableEvidenceSet(tuple(tables), physical.material, settings.source_id,
        str(context.parameters.get("issue_id", physical.material.metadata.get("issue_id", ""))), assessment,
        {"rules_basis": fingerprint(settings), "review_evidence": settings.review_evidence})
    return {"tables": result, "coverage": assessment}
