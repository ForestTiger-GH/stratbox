"""Bound adapters for qualified material intake, attribution and inspection."""
from stratbox.core.materials import acquisition, attribution, intake, inspection
from stratbox.core.publication import artifacts


def request_prepare(inputs, settings, context):
    return intake.request_prepare(inputs, settings, context.parameters, context)


def material_read(inputs, settings, context):
    return intake.material_read(inputs, settings, context.parameters, context)


def material_list(inputs, settings, context):
    return intake.material_list(inputs, settings, context.parameters, context)


def material_identify(inputs, settings, context):
    return attribution.material_identify(inputs, settings, context.parameters, context)


def material_select(inputs, settings, context):
    return attribution.material_select(inputs, settings, context.parameters, context)


def material_inspect(inputs, settings, context):
    return inspection.material_inspect(inputs, settings, context.parameters, context)


def material_fetch(inputs, settings, context):
    return acquisition.material_fetch(inputs, settings, context.parameters, context)


def material_receive(inputs, settings, context):
    acquired = acquisition.material_fetch(inputs, settings, context.parameters, context, placement="staged")
    retained = artifacts.artifact_commit(
        {"material": acquired["material"], "destination": inputs["destination"]},
        settings, context.parameters, context)
    return {"reference": retained["reference"], "evidence": acquired["evidence"],
            "receipt": retained["receipt"], "request": acquired["request"]}
