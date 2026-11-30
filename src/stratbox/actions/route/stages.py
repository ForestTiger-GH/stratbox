"""Derived reference-route index of the individual authored command stages."""
from stratbox.actions.commands._manifest import DEFINITIONS
from stratbox.actions.model import freeze
from stratbox.actions.model.stages import ACTION_STAGES

STAGES = freeze({stage: tuple(definition.id for definition in DEFINITIONS
    if definition.action_stage == stage) for stage in sorted(ACTION_STAGES)})
