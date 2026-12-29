"""Methods materials identification."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError
from collections.abc import Mapping
from pathlib import PurePosixPath
import re
from urllib.parse import urlsplit
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.publications import PublicationAsset
from stratbox.shared.data.materials.attribution import IdentifiedMaterial, SourceClaim
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.materials.acquisition import (
    RequestSpec, FetchEvidence, RetainedRepresentation, representation_identity, request_identity,
)
from stratbox.domains.russia.cbr.common.access import CBR_ACCESS
from stratbox.domains.russia.cbr.methods.publications._shared import _allowed, _asset_matches, _date, _escrow_issue, _filename_issue, _parameters


def _inline_format(value):
    """Physical fallback for already buffered input; no provider access."""
    data = value.data
    if data.startswith((b"Rar!\x1a\x07\x00", b"Rar!\x1a\x07\x01\x00")):
        return "rar"
    if data.startswith(b"PK"):
        from io import BytesIO
        from zipfile import BadZipFile, ZipFile
        try:
            with ZipFile(BytesIO(data)) as archive:
                if len(archive.infolist()) > 20000:
                    raise StratboxValueError("cbr.material_archive_member_limit")
                names = set(archive.namelist())
                if {"[Content_Types].xml", "xl/workbook.xml"} <= names:
                    content_types = archive.getinfo("[Content_Types].xml")
                    if content_types.file_size > 1_000_000:
                        raise StratboxValueError("cbr.material_content_types_limit")
                    if ("xl/vbaProject.bin" in names
                            or b"macroenabled" in archive.read(content_types).lower()):
                        return "xlsm"
                    return "xlsx"
                if {"[Content_Types].xml", "xl/workbook.bin"} <= names:
                    return "xlsb"
                return "zip"
        except BadZipFile as error:
            raise StratboxValueError("cbr.material_archive_envelope_invalid") from error
    if data.startswith(b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"):
        return "xls"
    if data.lstrip().lower().startswith((b"<!doctype html", b"<html", b"<head", b"<body")):
        return "html"
    if len(data) >= 32 and data[0] in {0x02, 0x03, 0x04, 0x05, 0x30, 0x31, 0x32, 0x43, 0x63, 0x83, 0x8B, 0xCB, 0xF5}:
        return "dbf"
    raise StratboxValueError("cbr.material_format_signature_required")


def _inspected_format(value, inspection, context):
    from stratbox.shared.data.materials.inspection import MaterialInspection
    if inspection is not None:
        if not isinstance(inspection, MaterialInspection) or inspection.material_identity != value.identity:
            raise StratboxValueError("cbr.material_inspection_mismatch")
        verify = getattr(context, "verify_material_inspection", None)
        if verify is not None and verify(inspection, value):
            return inspection.format
    if isinstance(value, Material):
        detected = _inline_format(value)
        if inspection is not None and inspection.format != detected:
            raise StratboxValueError("cbr.material_inspection_mismatch")
        return detected
    raise StratboxValueError("cbr.accepted_material_inspection_required")


def _form_coordinates(locator):
    match = re.fullmatch(r"(?P<form>\d{3})-(?P<date>\d{8})\.(?:rar|zip|dbf)",
        PurePosixPath(urlsplit(locator).path).name, re.I)
    if match is None or _date(match["date"]) is None:
        raise StratboxValueError("cbr.form_locator_unqualified")
    return "form-0409" + match["form"], _date(match["date"])


def _observed_locator(fetch, request):
    """Resolve privacy-safe transport evidence without inventing a path."""
    from hashlib import sha256
    if not isinstance(request, RequestSpec):
        return None
    identity = sha256(request.url.encode()).hexdigest()
    if fetch.route_id is not None:
        return request.url if fetch.logical_target_identity == identity else None
    locator = fetch.effective_locator
    if locator is None:
        return request.url if fetch.actual_target_identity == identity else None
    parts = urlsplit(locator)
    if parts.path in {"", "/"}:
        if (parts.scheme != "https" or parts.hostname not in CBR_ACCESS.hosts
                or parts.username or parts.password or parts.fragment or parts.query or parts.port not in {None, 443}):
            raise StratboxValueError("cbr.material_request_mismatch")
        return request.url if fetch.actual_target_identity == identity else None
    return _allowed(locator)


def identify(inputs, settings, context):
    from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
    from stratbox.shared.data.materials.carriers import StagedMaterialRef
    from stratbox.shared.data.source_context import SourceCoordinate, SourceUse
    supplied = inputs["material"]
    value = supplied.material if isinstance(supplied, IdentifiedMaterial) else supplied
    if not isinstance(value, (Material, ImmutableMaterialRef, StagedMaterialRef)):
        raise StratboxValueError("cbr.material_claim_required")
    asset, request, fetch = inputs.get("asset"), inputs.get("request"), inputs.get("evidence")
    retained = inputs.get("retained")
    retained_use = None
    if (fetch is None and isinstance(value, ImmutableMaterialRef) and isinstance(retained, RetainedRepresentation)
            and retained.reference == value and value.effect_id is not None):
        fetch, retained_use = retained.evidence, retained.evidence_use
    if asset is not None and (not isinstance(asset, PublicationAsset) or not _asset_matches(asset, settings)
            or asset.format not in settings.formats):
        raise StratboxValueError("cbr.material_asset_mismatch")
    origin = asset.source_id if asset is not None else value.source_id or settings.series_id
    relation = origin != settings.series_id
    if origin not in {settings.series_id, getattr(settings, "feed_id", None)}:
        raise StratboxValueError("cbr.material_source_mismatch")
    declared_claim = inputs.get("claim") or (supplied.claim if isinstance(supplied, IdentifiedMaterial) else None)
    issue = asset.issue_id if asset is not None else str(_parameters(context).get("issue_id",
        value.metadata.get("issue_id") or (declared_claim.issue_id if isinstance(declared_claim, SourceClaim) else "")))
    asset_id = asset.asset_id if asset is not None else str(value.metadata.get("asset_id")
        or (declared_claim.asset_id if isinstance(declared_claim, SourceClaim) else "main"))
    if relation and asset_id != settings.feed_asset_id:
        raise StratboxValueError("cbr.material_asset_mismatch")
    if request is not None:
        if not isinstance(request, RequestSpec) or request.source_id != origin:
            raise StratboxValueError("cbr.material_request_mismatch")
        _allowed(request.url)
        if asset is not None and request.url != asset.locator:
            raise StratboxValueError("cbr.material_asset_mismatch")
        if (settings.locator and settings.publication_kind in {"fixed", "page"}
                and request.url != settings.locator):
            raise StratboxValueError("cbr.material_request_mismatch")
        path = urlsplit(request.url).path
        if settings.filename_pattern:
            match = re.search(settings.filename_pattern, path, re.I)
            if match is None:
                raise StratboxValueError("cbr.material_request_mismatch")
            token = match.groupdict().get("date")
            located_issue = _filename_issue(token, settings.publication_kind)
            if token and located_issue != issue:
                raise StratboxValueError("cbr.material_issue_mismatch")
        if settings.publication_kind == "escrow_index":
            fmt = PurePosixPath(path).suffix.lstrip(".").lower()
            if _escrow_issue(path, fmt) != issue:
                raise StratboxValueError("cbr.material_issue_mismatch")
    request_matches = (isinstance(request, RequestSpec) and isinstance(fetch, FetchEvidence)
        and fetch.request_identity == request_identity(request))
    if retained_use is not None and isinstance(request, RequestSpec) and isinstance(fetch, FetchEvidence):
        if fetch.status_code == 304 and '*' not in retained.vary:
            request_matches = representation_identity(request, vary=retained.vary) == fetch.representation_identity
    verified = (request_matches and fetch.material_identity == value.identity
        and (200 <= fetch.status_code < 300 or fetch.status_code == 304
            and getattr(fetch, "validation_kind", "body") == "retained_validation"
            and bool(getattr(fetch, "retained_effect_id", None))
            and bool(getattr(fetch, "representation_identity", None))))
    if verified:
        if retained_use is not None:
            verify = getattr(context, "verify_acquisition_evidence", None)
            verified = (verify is not None and fetch.retained_effect_id in {None, value.effect_id}
                and verify(fetch, accepted_use_ref=retained_use))
        else:
            accepted = getattr(context, "accepted_input", None)
            record = accepted("evidence") if accepted is not None else None
            producer = record.get("produced_by") if isinstance(record, Mapping) else getattr(record, "produced_by", None)
            verified = producer in {"command.material.fetch", "command.material.receive"}
    observed_locator = _observed_locator(fetch, request) if isinstance(fetch, FetchEvidence) else None
    if verified and observed_locator != request.url:
        verified = False
    transport_verified = verified
    if (verified and settings.publication_kind == "escrow_index"
            and "/collection/collection/file/" in urlsplit(request.url).path.lower()):
        # An opaque collection number plus a date cannot prove table membership.
        verified = False
    if not verified:
        verify_use = getattr(context, "verify_source_use", None)
        verified = verify_use is not None and any(use.coordinate.source_id == origin
            and use.coordinate.issue_id == (issue or None) and use.coordinate.asset_id == asset_id
            and use.coordinate.material_identity == value.identity and verify_use(use)
            for use in getattr(supplied, "source_uses", ()))
    claim = declared_claim or SourceClaim(origin, issue, asset_id,
        "verified" if verified else "recognized" if transport_verified else "asserted")
    if not isinstance(claim, SourceClaim) or claim.source_id != origin or value.source_id not in {None, origin}:
        raise StratboxValueError("cbr.material_source_mismatch")
    rolling = (claim.issue_id == 'rolling' and settings.publication_kind == 'fixed'
               and not settings.issue_required)
    if not rolling and (claim.issue_id or settings.issue_required):
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", claim.issue_id) or _date(claim.issue_id) != claim.issue_id:
            raise StratboxValueError("cbr.issue_date_invalid")
    if claim.issue_id != issue or claim.asset_id != asset_id:
        raise StratboxValueError("cbr.material_asset_mismatch")
    if value.metadata.get("issue_id") not in {None, "", issue} or value.metadata.get("asset_id") not in {None, "", asset_id}:
        raise StratboxValueError("cbr.material_asset_mismatch")
    if claim.attribution == "verified" and not verified:
        raise StratboxValueError("cbr.verified_attribution_requires_evidence")
    if origin == "cbr.reporting_forms.publications":
        locator = asset.locator if asset is not None else request.url if request is not None else None
        if locator is None or _form_coordinates(locator) != (asset_id, issue):
            raise StratboxValueError("cbr.form_locator_unqualified")
        if observed_locator is not None and _form_coordinates(observed_locator) != (asset_id, issue):
            raise StratboxValueError("cbr.form_locator_unqualified")
    if relation and not verified:
        raise StratboxValueError("cbr.feed_relation_verified_origin_required")
    detected = _inspected_format(value, inputs.get("inspection"), context)
    if detected not in settings.formats:
        raise StratboxValueError("cbr.material_format_unavailable")
    if asset is not None and detected != asset.format:
        raise StratboxValueError("cbr.material_asset_format_mismatch")
    media = value.media_type.partition(";")[0].strip().lower()
    declared = {"application/rar": "rar", "application/x-rar": "rar", "application/x-rar-compressed": "rar",
        "application/zip": "zip", "application/x-zip-compressed": "zip", "text/html": "html",
        "application/xhtml+xml": "html", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": "xlsx",
        "application/vnd.ms-excel": "xls"}.get(media)
    if declared is not None and detected != declared and not (declared == "zip" and detected in {"xlsx", "xlsb"}):
        raise StratboxValueError("cbr.material_media_signature_mismatch")
    uses = tuple(getattr(supplied, "source_uses", ())) or tuple(getattr(value, "source_uses", ()))
    if verified:
        uses += (SourceUse(SourceCoordinate(source_id=origin, issue_id=issue or None,
            asset_id=asset_id, material_identity=value.identity), "publication_acquisition", "verified",
            "sha256:" + value.identity.sha256),)
    elif transport_verified:
        uses += (SourceUse(SourceCoordinate(source_id=origin, issue_id=issue or None,
            asset_id=asset_id, material_identity=value.identity), "publication_acquisition",
            "explicit_selected_asset", "sha256:" + value.identity.sha256),)
    if relation:
        uses += (SourceUse(SourceCoordinate(source_id=settings.series_id, family_id=settings.feed_id,
            issue_id=issue, asset_id=asset_id, material_identity=value.identity), "publication_membership",
            "domain_validated", "sha256:" + value.identity.sha256),)
    uses = tuple(dict.fromkeys(uses))
    assessment = Assessment("complete", qualifications=frozenset({"physical_envelope_verified",
        "verified_source" if verified else "explicit_selected_asset" if transport_verified else "caller_asserted_source"}))
    return {"material": IdentifiedMaterial(value, claim, assessment, source_uses=uses), "assessment": assessment}
