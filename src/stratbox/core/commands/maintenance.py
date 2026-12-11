"""Bound adapters for finite conditional file maintenance."""
import stratbox.core.materials.maintenance as mechanisms


def material_maintenance_plan(inputs, settings, context):
    return mechanisms.material_maintenance_plan(inputs, settings, context.parameters, context)


def material_maintenance_apply(inputs, settings, context):
    return mechanisms.material_maintenance_apply(inputs, settings, context.parameters, context)
