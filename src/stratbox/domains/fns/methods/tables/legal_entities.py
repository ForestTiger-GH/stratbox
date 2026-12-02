"""fns / methods / tables / legal entities."""
from stratbox.shared.errors import StratboxTypeError, StratboxValueError
import re
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.physical import TableEvidenceSet, WorkbookEvidence
from stratbox.domains.fns.methods.tables.legal_rows import HistoryError


def _selected_member(names):
    valid = [name for name in names if name.casefold().endswith((".xls", ".xlsx"))
        and len(name) < 300 and not name.startswith(("/", "\\"))
        and ".." not in name.replace("\\", "/").split("/")]
    patterns = (r"\(1\)\.xlsx?\Z", r"_I\.xlsx?\Z", r"_I_[^/\\]+\.xlsx?\Z")
    selected = [name for name in valid if any(re.search(pattern, name, re.I) for pattern in patterns)]
    if len(selected) == 1:
        return selected[0]
    if len(selected) > 1:
        raise HistoryError('fns.source.multiple_part_i_workbooks')
    if len(valid) == 1:
        if re.search(r"_II(?:_[^/\\]+)?\.xlsx?\Z", valid[0], re.I):
            raise HistoryError('fns.source.source_only_part_ii_present')
        return valid[0]
    raise HistoryError('fns.source.part_i_workbook_unresolved')


def select_tables(inputs, settings, context):
    physical = inputs["physical"]
    evidence = (physical,) if isinstance(physical, WorkbookEvidence) else tuple(physical)
    if not evidence or any(not isinstance(item, WorkbookEvidence) for item in evidence):
        raise StratboxTypeError("fns.1yur.workbook_evidence_required")
    by_name = {}
    for index, item in enumerate(evidence):
        if item.material.source_id not in {None, settings.source_id}:
            raise StratboxValueError("fns.1yur.source_mismatch")
        name = str(item.material.metadata.get("member", "main" if len(evidence) == 1 else f"member-{index}.xlsx"))
        if name in by_name:
            raise StratboxValueError("fns.1yur.member_duplicate")
        by_name[name] = item
    member = "main" if tuple(by_name) == ("main",) else _selected_member(tuple(by_name))
    selected = by_name[member]
    issue_id = str(selected.material.metadata.get("issue_id", getattr(context, "parameters", {}).get("as_of", "")))
    assessment = Assessment("partial" if len(evidence) > 1 else "complete",
        tuple("fns.1yur.member_outside_selected_part_i:" + name for name in by_name if name != member))
    tables = TableEvidenceSet((selected.workbook,), selected.material, settings.source_id,
        issue_id, assessment, {"member": member, "inventory": tuple(by_name),
                               "decoded_members": tuple(item.workbook for item in evidence)})
    return {"tables": tables, "coverage": assessment}
