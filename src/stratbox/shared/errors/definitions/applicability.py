"""Canonical applicability failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('applicability.date', ErrorCategory.CATALOG, 'Date', 'The date condition is established by Applicability.assess when period and (self.date_from and period < self.date_from or (self.date_until and period > self.date_until)).', 'stratbox.actions.model.domains', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('applicability.date_range', ErrorCategory.CATALOG, 'Date range', 'The date range condition is established by Applicability.__post_init__ when self.date_from and self.date_until and (self.date_from > self.date_until).', 'stratbox.actions.model.domains', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('applicability.format', ErrorCategory.CATALOG, 'Format', 'The format condition is established by Applicability.assess when accepted and facts.get(key) is not None and (facts[key] not in accepted).', 'stratbox.actions.model.domains', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('applicability.predicate', ErrorCategory.CATALOG, 'Predicate', "The predicate condition is established by Applicability.assess when hasattr(predicate, 'accepts') and (not predicate.accepts(facts)).", 'stratbox.actions.model.domains', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('applicability.source_id', ErrorCategory.CATALOG, 'Source id', 'The source id condition is established by Applicability.assess when accepted and facts.get(key) is not None and (facts[key] not in accepted).', 'stratbox.actions.model.domains', context_schema={'subject': ContextField('reference')}),
)
