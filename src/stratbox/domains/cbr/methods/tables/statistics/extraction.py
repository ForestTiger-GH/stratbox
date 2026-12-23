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
    from .matching import variant
    return variant(settings, name)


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


def decode(inputs, settings, context):
    """Select by declared role after package admission, independently of tab order."""
    from stratbox.core.formats.spreadsheets.cells import WorkbookSheetSelector
    from stratbox.core.commands.decoding import workbook_decode
    from .matching import role

    fields = context.parameters.get('fields')
    if not fields:
        return workbook_decode(inputs, settings, context)

    def selected(names):
        groups = {}
        for name in names:
            key = role(settings, name)
            if key in fields:
                groups.setdefault(key, []).append(name)
        return tuple(v[0] for v in groups.values() if len(v) == 1)

    def first(names):
        chosen = selected(names)
        if not chosen:
            raise StratboxValueError('statistics.invalid_selection')
        return chosen[0]

    from stratbox.shared.data.codecs.identity import fingerprint
    rule = 'cbr.sheet.v2.' + fingerprint((settings.series_id, tuple(sorted(fields))))
    selector = WorkbookSheetSelector(rule, first, lambda primary, names: selected(names), visible_only=True)
    return workbook_decode(inputs, settings, context, sheet_selector=selector,
                           parameters=dict(context.parameters, workbook_sheet_scope='method'))
