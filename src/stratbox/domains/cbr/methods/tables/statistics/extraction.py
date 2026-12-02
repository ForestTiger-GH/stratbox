"""Methods tables statistics extraction."""
from stratbox.shared.errors import StratboxValueError
from dataclasses import dataclass
import re
from stratbox.shared.data.physical import TableEvidenceSet, WorkbookEvidence
from stratbox.shared.identity import ByteIdentity


@dataclass(frozen=True)
class SourceWorkbook:
    __semantic_type_id__ = 'domain.cbr.methods.tables.statistics.extraction.source_workbook'
    series_id: str
    issue_id: str
    source_identity: ByteIdentity
    sheets: tuple
    asset_id: str = "main"
    lineage: tuple = ()


def sheet_variant(settings, name):
    matches = tuple(item for item in settings.variants if re.fullmatch(item.sheet_pattern, name, re.I))
    if len(matches) > 1:
        raise StratboxValueError("cbr.statistics.sheet_variant_ambiguous")
    return matches[0] if matches else None


def extract(inputs, settings, context):
    evidence = inputs["physical"]
    if not isinstance(evidence, WorkbookEvidence):
        raise StratboxValueError("cbr.workbook_physical_evidence_required")
    if evidence.material.source_id not in {None, settings.series_id}:
        raise StratboxValueError("cbr.workbook_source_mismatch")
    if evidence.workbook.identity != evidence.material.identity:
        raise StratboxValueError("cbr.workbook_material_identity_mismatch")
    tables = TableEvidenceSet(tuple(evidence.workbook.sheets), evidence.material, settings.series_id,
        str(context.parameters.get("issue_id", evidence.material.metadata.get("issue_id", ""))),
        evidence.assessment, {"asset_id": context.parameters.get("asset_id", evidence.material.metadata.get("asset_id", "main"))})
    return {"tables": tables, "coverage": tables.assessment}
