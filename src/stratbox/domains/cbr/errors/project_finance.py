"""Project finance failures."""
from stratbox.shared.errors import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice
from stratbox.domains.cbr.errors._fields import _FORM_PERIOD, _refs, _counts

DEFINITIONS = (
        ErrorDefinition('cbr.escrow_no_observations', ErrorCategory.SEMANTIC, 'Escrow no observations', 'The escrow no observations condition is established by interpret when not output.', 'stratbox.domains.cbr.methods.interpretation.project_finance'),
        ErrorDefinition('cbr.escrow_physical_evidence_required', ErrorCategory.SEMANTIC, 'Escrow physical evidence required', 'The escrow physical evidence required condition is established by extract when not (isinstance(physical, DocumentEvidence)).', 'stratbox.domains.cbr.methods.tables.project_finance.extraction'),
        ErrorDefinition('cbr.escrow_source_mismatch', ErrorCategory.SEMANTIC, 'Escrow source mismatch', 'The escrow source mismatch condition is established by extract when material.source_id not in {None, settings.series_id}.', 'stratbox.domains.cbr.methods.tables.project_finance.extraction'),
        ErrorDefinition('cbr.escrow_table_ambiguous', ErrorCategory.SEMANTIC, 'Escrow table ambiguous', 'The escrow table ambiguous condition is established by extract when len(selected) != 1.', 'stratbox.domains.cbr.methods.tables.project_finance.extraction'),
        ErrorDefinition('cbr.escrow_table_evidence_required', ErrorCategory.SEMANTIC, 'Escrow table evidence required', 'The escrow table evidence required condition is established by interpret when not isinstance(tables, TableEvidenceSet) or tables.source_id != settings.series_id or tables.material is None.', 'stratbox.domains.cbr.methods.interpretation.project_finance'),
        ErrorDefinition('cbr.escrow_table_unresolved', ErrorCategory.SEMANTIC, 'Escrow table unresolved', 'The escrow table unresolved condition is established by extract when len(selected) != 1.', 'stratbox.domains.cbr.methods.tables.project_finance.extraction'),
        ErrorDefinition('escrow.duplicate_observation', ErrorCategory.SEMANTIC, 'Duplicate observation', "The duplicate observation condition is established by build_escrow_pivot when df_ind.duplicated(['\\u0420\\u0435\\u0433\\u0438\\u043e\\u043d', '\\u0414\\u0430\\u0442\\u0430']).any().", 'stratbox.domains.cbr.products.project_finance.pivots'),
        ErrorDefinition('escrow.indicator_invalid', ErrorCategory.SEMANTIC, 'Indicator invalid', "The indicator invalid condition is established by EscrowIndicatorSpec.__post_init__ when not self.code or not self.canonical_name or self.value_kind not in {'number', 'percent'} or (not self.unit) or (self.quantity_kind not in {'stock', 'flow', 'ratio', 'index', 'count', None}) or (not Decimal(self.scale).is_finite()) or (Decimal(self.scale) <= 0) or (not self.definition_id).", 'stratbox.domains.cbr.methods.tables.project_finance.contracts'),
        ErrorDefinition('cbr.escrow_source_invalid', ErrorCategory.SCHEMA, 'Escrow source contract rejected',
        'A source date, reviewed header, indicator or geographic row hierarchy cannot be admitted. Row coordinates count from one within the supplied data section; column coordinates count from one within the source sheet. Counts retain the observed extent and the required minimum.',
        'stratbox.domains.cbr.methods.tables.project_finance', context_schema={
            'condition': ContextField('enum', required=True, allowed_values=(
                'header_unresolved', 'sheet_unresolved', 'date_required', 'date_invalid',
                'indicator_unknown', 'indicator_ambiguous', 'columns_short', 'indicator_duplicate',
                'headers_unknown', 'indicators_insufficient', 'region_before_district',
                'unexpected_row', 'rows_missing', 'total_missing')),
            **_refs('source_ref', 'header_ref', 'indicator', 'first_ref', 'second_ref', 'value_ref'),
            **_counts('actual_count', 'minimum_count', 'unknown_count', 'candidate_count'),
            'row': ContextField('int', minimum=1), 'column': ContextField('int', minimum=1),
            'candidates': ContextField('references', max_items=16)}),
)
