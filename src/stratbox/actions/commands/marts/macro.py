"""Render the macro slice of a verified records snapshot."""
from collections.abc import Mapping

from stratbox.actions.commands._contracts import C, P
from stratbox.actions.model import SourceBindingPolicy

DEFINITION = C('command.marts.macro',
    {'records': P('economic_records', Mapping),
     'regional_snapshot': P('economic_snapshot', str, required=False),
     'regional_audit': P('economic_audit', bytes, required=False),
     'regional_evidence': P('economic_evidence', Mapping, required=False)},
    {'macro': P('economic_edition', Mapping)},
    handler='stratbox.actions.products.economic_marts.runtime:macro',
    resource='render', source_binding=SourceBindingPolicy(bind_target=False),
    action_stage='render', summary='Project the macro records into verified Excel worksheets.')
