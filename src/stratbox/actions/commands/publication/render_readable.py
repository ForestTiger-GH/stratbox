"""Render an admitted release with the publisher's fidelity checks."""
from collections.abc import Mapping
from stratbox.actions.commands._contracts import C, P, READABLE
from stratbox.shared.data.publications import AssetSelection
from stratbox.shared.errors import ErrorRef

DEFINITION = C(
    'command.publication.render_readable',
    {'selection': P('selection', AssetSelection), 'material': READABLE},
    {'document': P('publication_document', Mapping)},
    specialize=True, handler='stratbox.core.commands.publications:publication_scan',
    summary='Verify and render a selected article into a readable document.',
    resource='render', action_stage='inspect',
    direct_errors=(ErrorRef('publication.source_specification_required'),),
)
