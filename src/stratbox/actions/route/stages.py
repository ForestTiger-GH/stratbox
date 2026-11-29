"""Derived reference-route index of the individual authored command stages."""
from ..commands._manifest import DEFINITIONS
from ..model import freeze
from ..model.stages import ACTION_STAGES

STAGES = freeze({stage: tuple(definition.id for definition in DEFINITIONS
    if definition.action_stage == stage) for stage in sorted(ACTION_STAGES)})
