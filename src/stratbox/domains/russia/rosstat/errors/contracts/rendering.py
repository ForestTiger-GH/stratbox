"""Declared rendering binding failures."""
from stratbox.shared.errors import ErrorRef

METHODS_PRODUCTS_RENDER_MONTHLY_WORKBOOK = (
    ErrorRef('cells.scalar_unsupported'),
    ErrorRef('codec.cyclic_value'),
    ErrorRef('codec.invalid_limits'),
    ErrorRef('codec.invalid_semantic_type'),
    ErrorRef('codec.invalid_type_schema'),
    ErrorRef('codec.ndarray_dtype_not_admitted'),
    ErrorRef('codec.structure_limit'),
    ErrorRef('dataframe.dtype_unsupported'),
    ErrorRef('dataframe.scalar_unsupported'),
    ErrorRef('dataframe.timezone_unsupported'),
    ErrorRef('identity.cyclic_value'),
    ErrorRef('identity.decimal_nan'),
    ErrorRef('identity.opaque_value'),
    ErrorRef('identity.structure_limit'),
    ErrorRef('product.assessment_required'),
    ErrorRef('provider.optional_dependency_missing'),
    ErrorRef('rosstat.kep2.boolean_setting_required'),
    ErrorRef('rosstat.kep2.date_cells_invalid'),
    ErrorRef('rosstat.kep2.display_date_invalid'),
    ErrorRef('rosstat.kep2.freeze_panes_invalid'),
    ErrorRef('rosstat.kep2.header_row_invalid'),
    ErrorRef('rosstat.kep2.headers_invalid'),
    ErrorRef('rosstat.kep2.missing_display_invalid'),
    ErrorRef('rosstat.kep2.monthly_view_required'),
    ErrorRef('rosstat.kep2.number_format_invalid'),
    ErrorRef('rosstat.kep2.product_duplicate_cell'),
    ErrorRef('rosstat.kep2.product_empty'),
    ErrorRef('rosstat.kep2.sheet_name_invalid'),
    ErrorRef('rosstat.kep2.workbook_settings_invalid'),
    ErrorRef('workbook.numeric_token_limit'),
)

METHODS_PRODUCTS_RENDER_MONTHLY = (
    *METHODS_PRODUCTS_RENDER_MONTHLY_WORKBOOK,
    ErrorRef('rosstat.kep2.format_unsupported'),
)
