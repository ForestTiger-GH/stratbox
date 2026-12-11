"""Document format selection and provider conversion."""
from __future__ import annotations

from io import BytesIO

from stratbox.core.formats import docx, pdf
from stratbox.core.materials.access import bounded_material_bytes, material_properties, open_material, physical_material
from stratbox.core.materials.attribution import buffered_material, evidence_original
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.configuration import parameter
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.physical import ConvertedMaterial, DocumentEvidence, DocumentStructure
from stratbox.shared.errors.failures import ExecutionFailure


def document_decode(inputs, settings, parameters, context):
    original = inputs["material"]
    material = evidence_original(original)
    if material.identity.size > parameter(parameters, settings, "max_bytes", 128 * 1024**2):
        raise ExecutionFailure("document.input_limit")
    budget = getattr(context, "budget", None)
    max_text_bytes = parameter(parameters, settings, "max_text_bytes", 32 * 1024**2)
    with open_material(original, context) as stream:
        signature = stream.read(8)
        stream.seek(0)
        if signature.startswith(b"PK"):
            blocks = tuple(docx.physical_blocks(stream, material.identity.size, budget=budget,
                checkpoint=context.checkpoint, max_cells=parameter(parameters, settings, "max_cells", 5_000_000),
                max_text_bytes=max_text_bytes))
            fmt, findings = "docx", ("Main body paragraphs and table grids only; merged cells may repeat.",)
        elif signature.startswith(b"%PDF-"):
            blocks = tuple(pdf.physical_blocks(stream, budget=budget, checkpoint=context.checkpoint,
                max_pages=parameter(parameters, settings, "max_pages", 10_000), max_text_bytes=max_text_bytes))
            fmt, findings = "pdf", ("Text extraction only; table geometry and OCR are not established.",)
        else:
            raise ExecutionFailure("document.format_unsupported")
    findings = (*findings, *(block.text for block in blocks if block.kind == "error"))
    assessment = Assessment("partial", findings)
    return {"physical": DocumentEvidence(material, DocumentStructure(fmt, blocks, material.identity, assessment), assessment)}


def document_convert(inputs, settings, parameters, context):
    original = inputs["material"]
    descriptor, properties = physical_material(original), material_properties(original)
    material = Material(bounded_material_bytes(original, context,
        max_bytes=parameter(parameters, settings, "max_materialized_bytes", 32 * 1024**2)),
        media_type=getattr(descriptor, "media_type", "application/octet-stream"),
        charset=getattr(descriptor, "charset", None), **properties)
    converter = context.provider("document_converter")
    limit = parameter(parameters, settings, "max_bytes", 128 * 1024 * 1024)
    converted = converter.convert(material, target_format="docx", max_bytes=limit, checkpoint=context.checkpoint)
    converted = buffered_material(converted)
    if converted.source_id not in {None, material.source_id} or len(converted.data) > limit or not converted.data.startswith(b"PK"):
        raise ExecutionFailure("document.conversion_invalid")
    with BytesIO(converted.data) as stream:
        docx.admit_docx(stream, len(converted.data), budget=getattr(context, "budget", None),
            checkpoint=context.checkpoint)
    converted = Material(converted.data, "application/vnd.openxmlformats-officedocument.wordprocessingml.document", material.source_id,
        metadata={"converted_from": material.identity.sha256}, lineage=(*material.lineage, material.identity),
        source_uses=material.source_uses)
    return {"material": converted, "evidence": ConvertedMaterial(converted, material.identity, str(getattr(converter, "provider_id", type(converter).__name__)))}
