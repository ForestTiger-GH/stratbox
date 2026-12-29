"""Publication discovery errors."""
from stratbox.shared.errors.contracts import ErrorCategory, ErrorDefinition

DEFINITIONS = (
    ErrorDefinition("domrf.index.invalid", ErrorCategory.SEMANTIC,
        "Unverified publication index",
        "The index structure, publisher scope, or dated entries cannot establish a reliable latest day.",
        "stratbox.domains.russia.domrf.errors.publications"),
)
