"""Read confirmed retention receipts from the execution result."""
from dataclasses import replace
from stratbox.shared.data.materials.attribution import IdentifiedMaterial


def retained_material(result):
    """Keep the verified attribution shell while releasing its staged carrier."""
    result.require()
    if result.output('receipt').status != 'confirmed':
        raise RuntimeError('The supplied original has no confirmed retention receipt.')
    material, reference = result.output('material'), result.output('reference')
    return (replace(material, material=reference)
            if isinstance(material, IdentifiedMaterial) else reference), reference
