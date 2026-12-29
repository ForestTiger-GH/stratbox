"""Methods materials territorial_document."""
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.data.physical import DocumentEvidence
from stratbox.shared.data.materials.carriers import Material


def decode_document(inputs, settings, context):
    from stratbox.core.materials.access import bounded_material_bytes, physical_material
    from stratbox.domains.russia.cbr.methods.tables.service_network.bank_offices.parser import MAX_HTML, SourceScanner
    from stratbox.shared.data.materials.attribution import IdentifiedMaterial
    from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
    from stratbox.shared.data.materials.carriers import StagedMaterialRef
    original = inputs["material"]
    carrier = physical_material(original)
    material = original if isinstance(original, IdentifiedMaterial) else carrier
    if not isinstance(carrier, (Material, ImmutableMaterialRef, StagedMaterialRef)) or material.source_id not in {None, settings.series_id}:
        raise StratboxValueError("cbr.office_material_required")
    limit = context.parameters.get("max_materialized_bytes", 32 * 1024 * 1024)
    if type(limit) is not int or limit < 1:
        raise StratboxValueError("cbr.office_html_limit")
    if material.identity.size > MAX_HTML:
        raise StratboxValueError("cbr.office_html_limit")
    data = bounded_material_bytes(original, context, max_bytes=min(limit, MAX_HTML))
    scanner = SourceScanner()
    scanner.feed(data.decode(material.charset or "utf-8"))
    scanner.close()
    context.checkpoint()
    return {"physical": DocumentEvidence(material, scanner.snapshot())}
