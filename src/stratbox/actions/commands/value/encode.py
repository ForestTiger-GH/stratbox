"""command.value.encode: authored command contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.products import EncodedProduct
from stratbox.actions.commands._contracts import C, P, PortContract

DEFINITION = C(
    'command.value.encode',
    {
        'value': PortContract(
            'typed_value',
            alternatives=frozenset({'dataset', 'view', 'physical', 'tables', 'timeseries', 'certified_values'}),
        ),
    },
    {'representation': P('representation', (EncodedProduct, Material, bytes))},
    handler='stratbox.core.commands.serialization:value_encode',
    summary='Encode an admitted typed value in the portable semantic format.',
    description='Encode an admitted typed value in the portable semantic format.',
    parameters=parameter_contracts(('format', 'issue_id', 'max_bytes', 'source_id')),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    qualification_producers=frozenset({'artifact_representation'}),
    data_stages={'representation': 'representation'},
    action_stage='retain',
    direct_errors=(
        ErrorRef('codec.conflicting_type'),
        ErrorRef('codec.cyclic_value'),
        ErrorRef('codec.derived_field_mismatch'),
        ErrorRef('codec.envelope_not_admitted'),
        ErrorRef('codec.explicit_scientific_codec_required'),
        ErrorRef('codec.fields_invalid'),
        ErrorRef('codec.invalid_admitted_type'),
        ErrorRef('codec.invalid_limits'),
        ErrorRef('codec.invalid_registry_entry'),
        ErrorRef('codec.invalid_semantic_type'),
        ErrorRef('codec.invalid_type_schema'),
        ErrorRef('codec.mapping_invalid'),
        ErrorRef('codec.mutable_type_not_admitted'),
        ErrorRef('codec.ndarray_dtype_not_admitted'),
        ErrorRef('codec.output_limit'),
        ErrorRef('codec.session_local_value'),
        ErrorRef('codec.structure_limit'),
        ErrorRef('codec.type_mismatch'),
        ErrorRef('codec.type_not_admitted'),
        ErrorRef('codec.unsupported_schema'),
        ErrorRef('codec.unsupported_type_schema'),
        ErrorRef('dataframe.dtype_unsupported'),
        ErrorRef('dataframe.scalar_unsupported'),
        ErrorRef('dataframe.timezone_unsupported'),
        ErrorRef('identity.cyclic_value'),
        ErrorRef('identity.decimal_nan'),
        ErrorRef('identity.opaque_value'),
        ErrorRef('identity.structure_limit'),
        ErrorRef('product.assessment_required'),
    ),
)
