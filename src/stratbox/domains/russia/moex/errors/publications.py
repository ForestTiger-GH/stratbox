"""Failures to qualify a release listing or prepare one of its requests."""
from stratbox.shared.errors.contracts import ErrorCategory, ErrorDefinition

DEFINITIONS = (
    ErrorDefinition('moex.request.invalid', ErrorCategory.SEMANTIC, 'Invalid news request',
        'Only the declared news list, a bounded page or one selected trading release is admissible.',
        'stratbox.domains.russia.moex.errors.publications'),
    ErrorDefinition('moex.index.invalid', ErrorCategory.SEMANTIC, 'Unverified news page',
        'The page does not establish a bounded Russian news list with dated, identifiable entries.',
        'stratbox.domains.russia.moex.errors.publications'),
    ErrorDefinition('moex.index.conflict', ErrorCategory.SEMANTIC, 'Inconsistent news list',
        'The same news ID has conflicting metadata or the news list is out of chronological order.',
        'stratbox.domains.russia.moex.errors.publications'),
    ErrorDefinition('moex.index.pagination', ErrorCategory.SEMANTIC, 'Unverified news pagination',
        'The page sequence has a gap, a foreign address or a conflicting next link.',
        'stratbox.domains.russia.moex.errors.publications'),
)
