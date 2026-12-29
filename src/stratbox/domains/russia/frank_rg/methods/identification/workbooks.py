"""frank rg / methods / identification / workbooks."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError
from collections.abc import Mapping
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.materials.attribution import IdentifiedMaterial, SourceClaim
from stratbox.shared.data.materials.carriers import Material
from stratbox.domains.russia.frank_rg.common.delivery_settings import DeliverySettings
from stratbox.domains.russia.frank_rg.methods.publications.recognition import recognize


def _native_format(material):
    from io import BytesIO
    from zipfile import BadZipFile, ZipFile
    if material.data.startswith(b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"):
        return "xls"
    try:
        with ZipFile(BytesIO(material.data)) as archive:
            if len(archive.infolist()) > 20000:
                raise StratboxValueError("frg.workbook_member_limit")
            names = set(archive.namelist())
            if "[Content_Types].xml" not in names:
                raise StratboxValueError("frg.workbook_envelope_required")
            if "xl/workbook.bin" in names:
                return "xlsb"
            if "xl/workbook.xml" not in names:
                raise StratboxValueError("frg.workbook_envelope_required")
            content = archive.getinfo("[Content_Types].xml")
            if content.file_size > 1024 * 1024:
                raise StratboxValueError("frg.workbook_envelope_limit")
            return "xlsm" if b"macroEnabled" in archive.read(content) else "xlsx"
    except BadZipFile as error:
        raise StratboxValueError("frg.workbook_envelope_required") from error


def identify(inputs, settings: DeliverySettings, context):
    from stratbox.shared.data.materials.inspection import MaterialInspection
    from stratbox.shared.data.materials.carriers import StagedMaterialRef
    from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
    from stratbox.shared.data.materials.acquisition import ReadEvidence
    from stratbox.shared.data.source_context import SourceCoordinate, SourceUse
    supplied = inputs["material"]
    material = supplied.material if isinstance(supplied, IdentifiedMaterial) else supplied
    if not isinstance(material, (Material, ImmutableMaterialRef, StagedMaterialRef)):
        raise StratboxValueError("frg.material_claim_required")
    asset = inputs.get("asset")
    metadata = material.metadata
    claim = inputs.get("claim") or SourceClaim(settings.source_id,
        asset.issue_id if asset is not None else str(context.parameters.get("issue_id", metadata.get("issue_id", ""))))
    if not isinstance(claim, SourceClaim) or claim.source_id != settings.source_id:
        raise StratboxValueError("frg.material_claim_required")
    if material.source_id not in {None, claim.source_id} or asset is not None and asset.source_id != claim.source_id:
        raise StratboxValueError("frg.material_source_conflict")
    if metadata.get("issue_id") not in {None, "", claim.issue_id} or asset is not None and asset.issue_id != claim.issue_id:
        raise StratboxValueError("frg.material_issue_conflict")
    inspection = inputs.get("inspection")
    detected = None
    if inspection is not None:
        if not isinstance(inspection, MaterialInspection) or inspection.identity != material.identity:
            raise StratboxValueError("frg.material_inspection_conflict")
        verify = getattr(context, "verify_material_inspection", None)
        if verify is not None and verify(inspection, material):
            detected = inspection.format
    if detected is None and isinstance(material, Material):
        detected = _native_format(material)
    if detected not in settings.formats or inspection is not None and inspection.format != detected:
        raise StratboxValueError("frg.workbook_envelope_required")
    filename = metadata.get("filename") or (asset.metadata.get("filename") if asset is not None else None)
    qualifications = {"caller_asserted_source", "native_envelope_verified"}
    if filename:
        rule, period, format, diagnostic = recognize(str(filename))
        if rule is not None and rule.source_id != claim.source_id:
            raise StratboxValueError("frg.filename_source_conflict")
        if format != detected:
            raise StratboxValueError("frg.filename_format_conflict")
        if diagnostic is None:
            if claim.issue_id and claim.issue_id != period.text:
                raise StratboxValueError("frg.filename_issue_conflict")
            claim = SourceClaim(claim.source_id, period.text, claim.asset_id, "recognized")
            qualifications = {"filename_attribution", "native_envelope_verified", "economic_meaning_requires_table_rules"}
    if not claim.issue_id:
        raise StratboxValueError("frg.publication_issue_required")
    uses = tuple(getattr(supplied, "source_uses", ()))
    evidence = inputs.get("evidence")
    if isinstance(evidence, ReadEvidence):
        if evidence.material_identity != material.identity or asset is not None and evidence.location != asset.locator:
            raise StratboxValueError("frg.delivered_material_changed")
        accepted = getattr(context, "accepted_input", None)
        record = accepted("evidence") if accepted is not None else None
        producer = record.get("produced_by") if isinstance(record, Mapping) else getattr(record, "produced_by", None)
        if producer == "command.material.read" and claim.attribution == "recognized":
            uses += (SourceUse(SourceCoordinate(source_id=claim.source_id, issue_id=claim.issue_id,
                asset_id=claim.asset_id, material_identity=material.identity), "delivered_material",
                "filename_attribution", "sha256:" + material.identity.sha256),)
    assessment = Assessment("complete", qualifications=frozenset(qualifications))
    return {"material": IdentifiedMaterial(material, claim, assessment,
        source_uses=tuple(dict.fromkeys(uses))), "assessment": assessment}
