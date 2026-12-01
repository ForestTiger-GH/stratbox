"""Finite expectation contract and evaluation failures."""
from stratbox.shared.errors.contracts import ErrorCategory, ErrorDefinition

DEFINITIONS = (
    ErrorDefinition('expectation.conflicting_counts', ErrorCategory.INPUT, 'Conflicting counts', 'Coverage counts do not reconcile required members with satisfied, missing and unobserved members.', 'stratbox.shared.data.expectations'),
    ErrorDefinition('expectation.duplicate_axis', ErrorCategory.INPUT, 'Duplicate axis', 'A typed membership coordinate repeats an axis.', 'stratbox.shared.data.expectations'),
    ErrorDefinition('expectation.duplicate_member', ErrorCategory.INPUT, 'Duplicate member', 'A finite expected membership repeats an exact semantic member.', 'stratbox.shared.data.expectations'),
    ErrorDefinition('expectation.invalid_alternative_minimum', ErrorCategory.INPUT, 'Invalid alternative minimum', 'An alternative obligation requires a bounded positive minimum within its member set.', 'stratbox.shared.data.expectations'),
    ErrorDefinition('expectation.invalid_alternatives', ErrorCategory.INPUT, 'Invalid alternatives', 'Alternative obligations must be typed, bounded and uniquely named.', 'stratbox.shared.data.expectations'),
    ErrorDefinition('expectation.invalid_budget', ErrorCategory.INPUT, 'Invalid budget', 'Coverage evaluation budgets and duplicate policy are invalid.', 'stratbox.shared.data.expectations'),
    ErrorDefinition('expectation.invalid_closure', ErrorCategory.INPUT, 'Invalid closure', 'Expected membership closure requires an explicit Boolean fact.', 'stratbox.shared.data.expectations'),
    ErrorDefinition('expectation.invalid_coordinate', ErrorCategory.INPUT, 'Invalid coordinate', 'A membership coordinate requires bounded named string axes.', 'stratbox.shared.data.expectations'),
    ErrorDefinition('expectation.invalid_counts', ErrorCategory.INPUT, 'Invalid counts', 'Coverage counts require bounded nonnegative integers.', 'stratbox.shared.data.expectations'),
    ErrorDefinition('expectation.invalid_evaluation', ErrorCategory.INPUT, 'Invalid evaluation', 'The coverage phase, outcome, closure or count record is invalid.', 'stratbox.shared.data.expectations'),
    ErrorDefinition('expectation.invalid_evaluation_request', ErrorCategory.INPUT, 'Invalid evaluation request', 'Coverage evaluation requires a typed independent expectation and declared phase.', 'stratbox.shared.data.expectations'),
    ErrorDefinition('expectation.invalid_identity', ErrorCategory.INPUT, 'Invalid identity', 'A membership scope, basis or proof identity is missing or oversized.', 'stratbox.shared.data.expectations'),
    ErrorDefinition('expectation.invalid_limitations', ErrorCategory.INPUT, 'Invalid limitations', 'Membership limitations require bounded semantic reason identifiers.', 'stratbox.shared.data.expectations'),
    ErrorDefinition('expectation.invalid_member_kind', ErrorCategory.INPUT, 'Invalid member kind', 'The expected member kind is outside the finite semantic vocabulary.', 'stratbox.shared.data.expectations'),
    ErrorDefinition('expectation.invalid_members', ErrorCategory.INPUT, 'Invalid members', 'Membership must be a bounded tuple of typed exact member keys.', 'stratbox.shared.data.expectations'),
    ErrorDefinition('expectation.member_limit', ErrorCategory.RESOURCE, 'Member limit', 'The expected membership exceeds the admitted finite member budget.', 'stratbox.shared.data.expectations'),
    ErrorDefinition('expectation.observation_limit', ErrorCategory.RESOURCE, 'Observation limit', 'The observation stream exceeded the admitted scan budget before completion.', 'stratbox.shared.data.expectations'),
    ErrorDefinition('expectation.overlapping_obligations', ErrorCategory.SEMANTIC, 'Overlapping obligations', 'Required, optional and alternative obligations overlap ambiguously.', 'stratbox.shared.data.expectations'),
    ErrorDefinition('expectation.scope_mismatch', ErrorCategory.SEMANTIC, 'Scope mismatch', 'An observed or expected member belongs to a different semantic scope.', 'stratbox.shared.data.expectations'),
    ErrorDefinition('expectation.unproved_complete', ErrorCategory.SEMANTIC, 'Unproved complete', 'Complete coverage contradicts open observation, missing members or unresolved conflicts.', 'stratbox.shared.data.expectations'),
)
