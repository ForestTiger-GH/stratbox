"""fns / methods / tables / legal entities."""
from stratbox.shared.errors import StratboxTypeError, StratboxValueError
import re
from stratbox.shared.data.archives import ArchiveMemberSelection
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.physical import TableEvidenceSet, WorkbookEvidence
from stratbox.domains.russia.fns.methods.tables.legal_rows import HistoryError
from stratbox.domains.russia.fns.common.mappings import NATIONAL, SOURCE_PATTERN, PARTITIONS
from stratbox.domains.russia.fns.common.selection import native_roles, selection


def decode_part_one(inputs, settings, context):
    """Choose worksheets after package admission. Binary formats keep a broader scan."""
    from stratbox.core.formats.spreadsheets.cells import WorkbookSheetSelector
    from stratbox.core.commands.decoding import workbook_decode

    fields, scope = selection(context.parameters)
    roles = native_roles(settings.source_id, fields, scope)
    parameters = dict(context.parameters)
    if roles:
        parameters.setdefault('workbook_sheet_scope', 'method')

    def first(inventory):
        if NATIONAL not in inventory:
            raise HistoryError('fns.source.legal_kind_sheets_unexpected')
        return NATIONAL

    def related(national, inventory):
        if not roles:
            return inventory
        if not all(SOURCE_PATTERN.fullmatch(role) for role in roles):
            raise StratboxValueError('statistics.invalid_selection')
        kinds = {role.split('_')[1] for role in roles}
        # Always include the master row perimeter. Check the partition only where complete.
        for master, commercial, nonprofit in set(PARTITIONS.values()):
            if master in inventory:
                if kinds.intersection((master, commercial, nonprofit)):
                    kinds.update((commercial, nonprofit))
                kinds.add(master)
        return tuple(name for name in inventory if name in kinds
                     or re.fullmatch(r'[0-9]{2}', name) or 'федеральный округ' in name.casefold())

    selector = WorkbookSheetSelector('fns.part_one.v1', first, related)
    return workbook_decode(inputs, settings, context, sheet_selector=selector, parameters=parameters)


def _workbook_names(names):
    return tuple(name for name in names if name.casefold().endswith((".xls", ".xlsx"))
        and len(name) < 300 and not name.startswith(("/", "\\"))
        and ".." not in name.replace("\\", "/").split("/"))


def _selected_member(names):
    valid = _workbook_names(names)
    if len(set(valid)) != len(valid):
        raise HistoryError('fns.source.multiple_part_i_workbooks')
    patterns = (r"\(1\)\.xlsx?\Z", r"_I\.xlsx?\Z", r"_I_[^/\\]+\.xlsx?\Z")
    selected = [name for name in valid if any(re.search(pattern, name, re.I) for pattern in patterns)]
    if len(selected) == 1:
        return selected[0]
    if len(selected) > 1:
        raise HistoryError('fns.source.multiple_part_i_workbooks')
    if len(valid) == 1:
        if re.search(r"(?:_II(?:_[^/\\]+)?|\(2\))\.xlsx?\Z", valid[0], re.I):
            raise HistoryError('fns.source.source_only_part_ii_present')
        return valid[0]
    raise HistoryError('fns.source.part_i_workbook_unresolved')


def select_archive_members(inputs, settings, context):
    inventory = inputs['inventory']
    member = _selected_member(item.name for item in inventory.members if item.kind != 'directory')
    return {'selection': ArchiveMemberSelection(names=(member,), allow_empty=False)}


def select_tables(inputs, settings, context):
    physical = inputs["physical"]
    evidence = (physical,) if isinstance(physical, WorkbookEvidence) else tuple(physical)
    if not evidence or any(not isinstance(item, WorkbookEvidence) for item in evidence):
        raise StratboxTypeError("fns.1yur.workbook_evidence_required")
    by_name = {}
    for index, item in enumerate(evidence):
        if (item.material.source_id not in {None, settings.source_id}
                or item.workbook.identity != item.material.identity):
            raise StratboxValueError("fns.1yur.source_mismatch")
        name = str(item.material.metadata.get("member", "main" if len(evidence) == 1 else f"member-{index}.xlsx"))
        if name in by_name:
            raise StratboxValueError("fns.1yur.member_duplicate")
        by_name[name] = item
    inventory = inputs.get('inventory')
    names = tuple(by_name)
    if inventory is not None:
        names = tuple(item.name for item in inventory.members if item.kind != 'directory'
            and item.name.casefold().endswith(('.xls', '.xlsx', '.xlsb', '.xlsm')))
    member = "main" if names == ("main",) else _selected_member(names)
    selected = by_name.get(member)
    if selected is None or (inventory is not None and (len(by_name) != 1
            or inventory.parent_identity not in selected.material.lineage
            or not any(item.name == member and item.disposition == 'verified'
                and item.identity == selected.material.identity for item in inventory.members))):
        raise StratboxValueError('fns.1yur.workbook_evidence_required')
    issue_id = str(selected.material.metadata.get("issue_id", getattr(context, "parameters", {}).get("as_of", "")))
    assessment = Assessment("partial" if len(names) > 1 else "complete",
        tuple("fns.1yur.member_outside_selected_part_i:" + name for name in names if name != member))
    fields, scope = selection(context.parameters)
    tables = TableEvidenceSet((selected.workbook,), selected.material, settings.source_id,
        issue_id, assessment, {"asset_id": "main", "member": member,
            "fields": fields, "statistical_selection": scope,
            "inventory": inventory if inventory is not None else names})
    return {"tables": tables, "coverage": assessment}
