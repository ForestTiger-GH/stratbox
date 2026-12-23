"""Recover the physical DBF table from its verified technical pair."""
from collections.abc import Mapping
from stratbox.actions.commands._contracts import C, P
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.dbf import DbfEvidence


DEFINITION = C(
    'command.technical.restore_dbf',
    {
        'csv': P('csv', Material),
        'companion': P('companion', Material),
        'claim': P('claim', Mapping),
    },
    {
        'physical': P('physical', DbfEvidence),
        'evidence': P('evidence', Mapping),
    },
    resource='parse',
    handler='stratbox.core.commands.space_readers:restore_dbf',
    summary='Recover the physical DBF table from its verified technical pair.',
    description='Recover the physical DBF table from its verified technical pair.',
    action_stage='decode',
)
