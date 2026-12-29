"""Methods tables reporting_forms extraction."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.errors.context import reference_context
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.dbf import DbfEvidence
from stratbox.shared.data.physical import TableEvidenceSet
from stratbox.domains.russia.cbr.methods.tables.reporting_forms.geometry import FIELDS, _shape


def extract(inputs, settings, context):
    physical = inputs["physical"]
    values = (physical,) if isinstance(physical, DbfEvidence) else tuple(physical) if isinstance(physical, (tuple, list)) else ()
    if not values or any(not isinstance(item, DbfEvidence) for item in values):
        raise StratboxValueError("cbr.form_dbf_evidence_required")
    issue_ids, retained_uses = set(), []
    for item in values:
        material = item.material
        issue = str(material.metadata.get("issue_id") or context.parameters.get("issue_id", ""))
        if issue:
            issue_ids.add(issue)
        if material.source_id == "cbr.reporting_forms.publications":
            from stratbox.shared.data.source_context import SourceCoordinate, SourceUse
            expected_asset = "form-0409" + settings.code
            container = material.metadata.get("container_asset_id", material.metadata.get("asset_id"))
            parent = material.metadata.get("parent")
            expected_identity = (next((identity for identity in material.lineage
                if getattr(identity, "sha256", None) == parent), None) if parent else material.identity)
            verify = getattr(context, "verify_source_use", None)
            uses = tuple(getattr(material, "source_uses", ()))
            matched = tuple(use for use in uses if use.coordinate.source_id == material.source_id
                and use.coordinate.issue_id == issue and use.coordinate.asset_id == expected_asset
                and use.coordinate.material_identity == expected_identity)
            if (container != expected_asset or not issue or expected_identity is None or not matched
                    or verify is None or not all(verify(use) for use in matched)):
                raise StratboxValueError("cbr.form_feed_relation_unqualified")
            retained_uses.extend(matched)
            retained_uses.append(SourceUse(SourceCoordinate(source_id=settings.series_id,
                family_id=material.source_id, issue_id=issue,
                asset_id=str(material.metadata.get("member", expected_asset)), material_identity=material.identity),
                "source_dbf", "domain_validated", "sha256:" + material.identity.sha256))
        elif material.source_id not in {None, settings.series_id}:
            raise StratboxValueError("cbr.form_source_mismatch")
    if len(issue_ids) > 1 or issue_ids and context.parameters.get("issue_id") not in {None, "", next(iter(issue_ids))}:
        raise StratboxValueError("cbr.form_issue_conflict")
    admitted = tuple(item for item in values if _shape(item, settings) is not None)
    if not admitted:
        raise StratboxValueError("cbr.form_fields_unsupported", context={
            **reference_context(form=settings.code, source_ref=settings.series_id),
            'format': 'dbf', 'required_subject_fields': FIELDS[settings.code][0],
            'required_code_fields': FIELDS[settings.code][1],
            'required_value_fields': tuple(name for _, names in FIELDS[settings.code][2] for name in names)})
    metadata = {"form": settings.code, "all_members": tuple(item.material.identity for item in values),
        "source_uses": tuple(dict.fromkeys(retained_uses))}
    if settings.code == "101":
        from stratbox.domains.russia.cbr.methods.tables.reporting_forms.layouts.accounts import bank_periods
        metadata["bank_periods"] = bank_periods(values)
    tables = TableEvidenceSet(admitted, admitted[0].material, settings.series_id,
        next(iter(issue_ids), str(context.parameters.get("issue_id", ""))),
        Assessment('complete', qualifications=frozenset({'reviewed_form_geometry'})), metadata)
    return {"tables": tables, "coverage": tables.assessment}
