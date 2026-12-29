"""Project finance failures."""
from stratbox.shared.errors import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice
from stratbox.domains.russia.cbr.errors._fields import _FORM_PERIOD, _refs, _counts

DEFINITIONS = (
        ErrorDefinition('cbr.escrow_no_observations', ErrorCategory.SEMANTIC, 'No escrow observations were interpreted', 'The extracted escrow table produced no geographic and indicator observations. Confirm its data rows and reviewed indicator mapping before using the publication as an observation dataset.', 'stratbox.domains.russia.cbr.methods.interpretation.project_finance'),
        ErrorDefinition('cbr.escrow_physical_evidence_required', ErrorCategory.SEMANTIC, 'Decoded escrow publication required', 'Escrow table selection requires decoded workbook or document-table evidence bound to its original material. Decode the publication through the matching format action before extracting its table.', 'stratbox.domains.russia.cbr.methods.tables.project_finance.extraction'),
        ErrorDefinition('cbr.escrow_source_mismatch', ErrorCategory.SEMANTIC, 'Escrow publication source differs', 'The decoded publication is attributed to another source. Supply the selected escrow publication and its qualified source attribution before table extraction.', 'stratbox.domains.russia.cbr.methods.tables.project_finance.extraction'),
        ErrorDefinition('cbr.escrow_table_ambiguous', ErrorCategory.SEMANTIC, 'Several escrow tables match', 'Several tables match the reviewed escrow headers, so the extractor cannot identify one table unambiguously. Verify the selected publication and use a reviewed layout that distinguishes the intended table.', 'stratbox.domains.russia.cbr.methods.tables.project_finance.extraction'),
        ErrorDefinition('cbr.escrow_table_evidence_required', ErrorCategory.SEMANTIC, 'Source-bound escrow table evidence required', 'Escrow interpretation requires extracted tables bound to the selected source and original material. Run escrow table extraction for that publication and retain its exact evidence.', 'stratbox.domains.russia.cbr.methods.interpretation.project_finance'),
        ErrorDefinition('cbr.escrow_table_unresolved', ErrorCategory.SEMANTIC, 'Reviewed escrow table was not found', 'No table in the supplied publication matches the reviewed escrow headers. Verify the publication and physical format, and qualify a historical layout when its structure differs.', 'stratbox.domains.russia.cbr.methods.tables.project_finance.extraction'),
        ErrorDefinition('escrow.duplicate_observation', ErrorCategory.SEMANTIC, 'Escrow observations collide', 'The selected escrow indicator has several observations for one region and date. Resolve source revisions or duplicate rows before building its regional history pivot.', 'stratbox.domains.russia.cbr.products.project_finance.pivots'),
        ErrorDefinition('escrow.indicator_invalid', ErrorCategory.SEMANTIC, 'Escrow indicator definition is invalid', 'The escrow metric definition lacks a required identity, label or unit, uses an unsupported value or quantity kind, or has an invalid scale. Supply a reviewed definition with a finite positive scale; retain an unknown quantity basis explicitly when the publication leaves it unspecified.', 'stratbox.domains.russia.cbr.methods.tables.project_finance.contracts'),
        ErrorDefinition('cbr.escrow_source_invalid', ErrorCategory.SCHEMA, 'Escrow source contract rejected',
        'A source date, reviewed header, indicator or geographic row hierarchy cannot be admitted. Row coordinates count from one within the supplied data section; column coordinates count from one within the source sheet. Counts retain the observed extent and the required minimum.',
        'stratbox.domains.russia.cbr.methods.tables.project_finance', context_schema={
            'condition': ContextField('enum', required=True, allowed_values=(
                'header_unresolved', 'sheet_unresolved', 'date_required', 'date_invalid',
                'indicator_unknown', 'indicator_ambiguous', 'columns_short', 'indicator_duplicate',
                'headers_unknown', 'indicators_insufficient', 'region_before_district',
                'unexpected_row', 'rows_missing', 'total_missing', 'unit_conflict', 'territory_duplicate')),
            **_refs('source_ref', 'header_ref', 'indicator', 'first_ref', 'second_ref', 'value_ref'),
            **_counts('actual_count', 'minimum_count', 'unknown_count', 'candidate_count'),
            'row': ContextField('int', minimum=1), 'column': ContextField('int', minimum=1),
            'candidates': ContextField('references', max_items=16)}),
)
