"""Canonical dataframe failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('dataframe.axis_invalid', ErrorCategory.SCHEMA, 'Axis invalid', 'The dataframe contract rejected the operation: axis invalid.', 'stratbox.shared.dataframe'),
    ErrorDefinition('dataframe.axis_noncanonical', ErrorCategory.SCHEMA, 'Axis noncanonical', 'The dataframe contract rejected the operation: axis noncanonical.', 'stratbox.shared.dataframe'),
    ErrorDefinition('dataframe.descriptor_invalid', ErrorCategory.SCHEMA, 'Descriptor invalid', 'The dataframe contract rejected the operation: descriptor invalid.', 'stratbox.shared.dataframe'),
    ErrorDefinition('dataframe.dtype_invalid', ErrorCategory.SCHEMA, 'Dtype invalid', 'The dataframe contract rejected the operation: dtype invalid.', 'stratbox.shared.dataframe'),
    ErrorDefinition('dataframe.dtype_noncanonical', ErrorCategory.SCHEMA, 'Dtype noncanonical', 'The dataframe contract rejected the operation: dtype noncanonical.', 'stratbox.shared.dataframe'),
    ErrorDefinition('dataframe.dtype_unsupported', ErrorCategory.SCHEMA, 'Dtype unsupported', 'The dataframe contract rejected the operation: dtype unsupported.', 'stratbox.shared.dataframe'),
    ErrorDefinition('dataframe.geometry_mismatch', ErrorCategory.SCHEMA, 'Geometry mismatch', 'The dataframe contract rejected the operation: geometry mismatch.', 'stratbox.shared.dataframe'),
    ErrorDefinition('dataframe.noncanonical_values', ErrorCategory.SCHEMA, 'Noncanonical values', 'The dataframe contract rejected the operation: noncanonical values.', 'stratbox.shared.dataframe'),
    ErrorDefinition('dataframe.scalar_invalid', ErrorCategory.SCHEMA, 'Scalar invalid', 'The dataframe contract rejected the operation: scalar invalid.', 'stratbox.shared.dataframe'),
    ErrorDefinition('dataframe.scalar_noncanonical', ErrorCategory.SCHEMA, 'Scalar noncanonical', 'The dataframe contract rejected the operation: scalar noncanonical.', 'stratbox.shared.dataframe'),
    ErrorDefinition('dataframe.scalar_unsupported', ErrorCategory.SCHEMA, 'Scalar unsupported', 'The dataframe contract rejected the operation: scalar unsupported.', 'stratbox.shared.dataframe'),
    ErrorDefinition('dataframe.temporal_invalid', ErrorCategory.SCHEMA, 'Temporal invalid', 'The dataframe contract rejected the operation: temporal invalid.', 'stratbox.shared.dataframe'),
    ErrorDefinition('dataframe.temporal_kind_invalid', ErrorCategory.SCHEMA, 'Temporal kind invalid', 'The dataframe contract rejected the operation: temporal kind invalid.', 'stratbox.shared.dataframe'),
    ErrorDefinition('dataframe.temporal_noncanonical', ErrorCategory.SCHEMA, 'Temporal noncanonical', 'The dataframe contract rejected the operation: temporal noncanonical.', 'stratbox.shared.dataframe'),
    ErrorDefinition('dataframe.timezone_invalid', ErrorCategory.SCHEMA, 'Timezone invalid', 'The dataframe contract rejected the operation: timezone invalid.', 'stratbox.shared.dataframe'),
    ErrorDefinition('dataframe.timezone_unsupported', ErrorCategory.SCHEMA, 'Timezone unsupported', 'The dataframe contract rejected the operation: timezone unsupported.', 'stratbox.shared.dataframe'),
)
