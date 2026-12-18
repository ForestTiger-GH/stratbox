"""Canonical cascade failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition

_MEMBER = {'index': ContextField('int', required=True, minimum=0),
           'field': ContextField('reference', required=True)}
_OWNER = 'stratbox.actions.cascades._members'

DEFINITIONS = (
    ErrorDefinition('cascade.members_required', ErrorCategory.SEMANTIC, 'Members required',
        'The selected cascade requires a nonempty collection.', 'stratbox.actions.cascades._composition'),
    ErrorDefinition('cascade.scenario_required', ErrorCategory.SEMANTIC, 'Scenario required',
        'A cascade member must name a scenario.', _OWNER,
        context_schema={'index': ContextField('int', minimum=0), 'field': ContextField('reference')}),
    ErrorDefinition('cascade.member_invalid', ErrorCategory.INPUT, 'Invalid source request',
        'Check the member field and the registered scenario identifier.', _OWNER, context_schema=_MEMBER),
    ErrorDefinition('cascade.member_output_invalid', ErrorCategory.INPUT, 'Invalid member output',
        'Select only the single scenario output collected by this cascade.', _OWNER, context_schema=_MEMBER),
    ErrorDefinition('cascade.member_policy_unsupported', ErrorCategory.INPUT, 'Unsupported member policy',
        'A source cascade cannot preserve a separate time anchor or execution policy for a child request.',
        _OWNER, context_schema=_MEMBER),
    ErrorDefinition('cascade.mixed_members', ErrorCategory.INPUT, 'Mixed cascade inputs',
        'Provide either source requests or physical materials in one collection.', _OWNER, context_schema=_MEMBER),
)
