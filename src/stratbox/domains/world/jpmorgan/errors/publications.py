"""Publication discovery errors."""
from stratbox.shared.errors.contracts import ErrorCategory, ErrorDefinition

DEFINITIONS = (
    ErrorDefinition("jpmorgan.index.invalid", ErrorCategory.SEMANTIC,
        "Unverified publication index",
        "The index structure, publisher scope, or dated entries cannot establish a reliable latest day.",
        "stratbox.domains.world.jpmorgan.errors.publications"),
)
