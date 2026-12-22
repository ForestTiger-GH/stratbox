"""command.publication.scan: authored command contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.shared.data.publications import PublicationListing
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.materials.attribution import IdentifiedMaterial
from stratbox.actions.commands._contracts import ASSESSMENT, C, P, PortContract

DEFINITION = C(
    'command.publication.scan',
    {
        'query': P('query', required=False),
        'prior': P('listing', PublicationListing, required=False),
        'pages': P('result_collection', tuple, required=False),
        'index': PortContract(
            'index',
            (Material, IdentifiedMaterial, tuple),
            alternatives=frozenset({'material', 'inventory'}),
        ),
    },
    {'listing': P('listing', PublicationListing), 'coverage': ASSESSMENT},
    specialize=True,
    handler='stratbox.core.commands.publications:publication_scan',
    summary='Interpret a publisher listing through the selected domain specification.',
    description='Interpret a publisher listing through the selected domain specification.',
    parameters=parameter_contracts(('format', 'issue_id', 'source_id')),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    data_stages={},
    action_stage='inspect',
    direct_errors=(ErrorRef('publication.source_specification_required'),),
)
