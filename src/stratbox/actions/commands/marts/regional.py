"""Render the regional slice of a verified records snapshot."""
from collections.abc import Mapping

from stratbox.actions.commands._contracts import C, P
from stratbox.actions.model import SourceBindingPolicy

DEFINITION = C('command.marts.regional',
    {'records': P('economic_records', Mapping), 'proof': P('economic_snapshot', str, required=False)},
    {'regional': P('economic_edition', Mapping)},
    handler='stratbox.actions.products.economic_marts.runtime:regional',
    resource='render', source_binding=SourceBindingPolicy(bind_target=False),
    action_stage='render', summary='Project the regional records into verified Excel worksheets.')
