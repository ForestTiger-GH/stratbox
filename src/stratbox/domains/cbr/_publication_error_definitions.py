"""Finite failures of CBR publication interpretation and workbook presentation."""
from stratbox.shared.errors import ContextField, ErrorCategory, ErrorDefinition


def _refs(*names):
    return {name: ContextField('reference') for name in names}


def _counts(*names):
    return {name: ContextField('int', minimum=0) for name in names}


DEFINITIONS = (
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
    ErrorDefinition('cbr.industry_cell_invalid', ErrorCategory.SEMANTIC, 'Industry source cell is not finite numeric data',
        'The physical source cell is a boolean, non-finite value or non-numeric token. The exact sheet reference and spreadsheet coordinate identify the rejected observation without publishing source contents.',
        'stratbox.domains.cbr.methods.tables.corporate_lending.industry.parsing', context_schema={
            'condition': ContextField('enum', required=True, allowed_values=('boolean', 'non_finite', 'non_numeric')),
            **_refs('sheet_ref', 'cell', 'value_ref')}),
    ErrorDefinition('cbr.industry_layout_invalid', ErrorCategory.SCHEMA, 'Industry source layout differs from its definition',
        'Published headers, geographic rows or unit labels fail the complete source contract. Exact observed, expected, duplicate and unknown counts qualify the rejected layout.',
        'stratbox.domains.cbr.methods.tables.corporate_lending.industry', context_schema={
            'condition': ContextField('enum', required=True, allowed_values=(
                'sheet_short', 'regions_missing', 'regions_mismatch', 'unit_conflict', 'headers_incomplete_or_ambiguous')),
            **_refs('sheet_ref', 'title_ref'),
            **_counts('expected_count', 'actual_count', 'duplicate_count', 'unknown_count')}),
    ErrorDefinition('cbr.industry_geography_invalid', ErrorCategory.SEMANTIC, 'Industry geography differs from its reviewed layout',
        'The complete geography has an unexpected size, unreviewed label or incompatible cross-release code, order or kind. A source label requires an explicit reviewed alias before admission.',
        'stratbox.domains.cbr.methods.tables.corporate_lending.industry.geography', context_schema={
            'condition': ContextField('enum', required=True, allowed_values=(
                'row_count', 'label_unreviewed', 'alignment_count', 'alignment_structure')),
            **_counts('expected_count', 'actual_count'), 'row': ContextField('int'),
            **_refs('expected_ref', 'actual_ref', 'expected_kind', 'actual_kind', 'report_date')}),
    ErrorDefinition('cbr.industry_selection_invalid', ErrorCategory.INPUT, 'Industry selection is not admissible',
        'Selection requires the typed request and a nonempty tuple of distinct published codes or the declared APK aggregate. The condition identifies the rejected selection rule.',
        'stratbox.domains.cbr.methods.tables.corporate_lending.industry.selection', context_schema={
            'condition': ContextField('enum', required=True, allowed_values=(
                'typed_selection_required', 'codes_tuple', 'codes_empty', 'code_type', 'code_duplicate', 'code_unknown')),
            **_counts('actual_count', 'duplicate_count', 'unknown_count'), **_refs('code_ref')}),
    ErrorDefinition('cbr.corporate_table_invalid', ErrorCategory.SCHEMA, 'Corporate lending source table rejected',
        'Debt or issuance workbook bytes, sheets, dates or observation keys violate the explicit source contract. Counts, missing indicators, exact digest references and source coordinates preserve the rejection evidence.',
        'stratbox.domains.cbr.methods.tables.corporate_lending', context_schema={
            'condition': ContextField('enum', required=True, allowed_values=(
                'title_unknown', 'currency_scope', 'sheet_semantics', 'report_date_missing',
                'report_date_invalid', 'digest_mismatch', 'sheets_empty', 'sheet_short',
                'sheet_duplicate', 'report_date_mismatch', 'sheet_set', 'observation_duplicate',
                'month_ambiguous', 'reference_period_mismatch')),
            'series': ContextField('enum', required=True, allowed_values=('debt', 'issuance')),
            **_refs('title_ref', 'sheet_ref', 'source_ref', 'value_ref', 'cell', 'indicator',
                'measure', 'currency_scope', 'actual_sha256', 'expected_sha256', 'expected_period', 'actual_period'),
            **_counts('actual_count', 'expected_count', 'year_count', 'month_count'),
            'report_date': ContextField('date'), 'actual_date': ContextField('date'), 'expected_date': ContextField('date'),
            'missing': ContextField('references', max_items=6), 'unexpected': ContextField('references', max_items=6)}),
    ErrorDefinition('cbr.corporate_publication_invalid', ErrorCategory.INPUT, 'Corporate lending publication selection rejected',
        'Publication dates, filename grammar, monthly release boundary or competing sources violate the selected series contract. Distinct source URLs are represented by safe logical references.',
        'stratbox.domains.cbr.methods.publications.corporate_lending', context_schema={
            'condition': ContextField('enum', required=True, allowed_values=(
                'date_invalid', 'date_range', 'source_conflict', 'filename', 'month_start_required')),
            'series': ContextField('enum', allowed_values=('debt', 'issuance')),
            **_refs('field', 'value_ref', 'first_source', 'second_source', 'source_ref'),
            'report_date': ContextField('date'), 'date_from': ContextField('date'), 'date_to': ContextField('date')}),
    ErrorDefinition('cbr.corporate_workbook_invalid', ErrorCategory.INPUT, 'Corporate lending workbook presentation rejected',
        'The prepared tables cannot supply the requested workbook axes, indicators, report dates, region descriptors or sheet names. The condition preserves the rejected presentation requirement; source calculations are unchanged.',
        'stratbox.domains.cbr.products.corporate_lending', context_schema={
            'condition': ContextField('enum', required=True, allowed_values=(
                'sheet_duplicate', 'tables_empty', 'dates_empty', 'sheet_key_fields', 'pivot_axes',
                'value_columns', 'sheet_dimensions', 'table_count', 'table_set', 'dates_mismatch',
                'region_descriptors', 'issuance_pivot_shape', 'reference_periods', 'date_invalid')),
            'series': ContextField('enum', required=True, allowed_values=('escrow', 'debt', 'issuance', 'industry')),
            **_refs('sheet_ref', 'row_dimension', 'column_dimension', 'value_ref'),
            'actual_count': ContextField('int'), 'expected_count': ContextField('int', minimum=0),
            'missing': ContextField('references', max_items=2)}),
    ErrorDefinition('cbr.sors_product_invalid', ErrorCategory.INPUT, 'SORS product selection rejected',
        'The requested pivot selector, metrics, sheet row limit or resulting rows cannot form an unambiguous SORS presentation. Counts describe the exact rejected selector or table cardinality.',
        'stratbox.domains.cbr.products.corporate_lending.sors', context_schema={
            'condition': ContextField('enum', required=True, allowed_values=(
                'selector_cardinality', 'metrics_unknown', 'sheet_row_limit', 'region_unknown',
                'region_ambiguous', 'class_unknown', 'rows_duplicate', 'sheets_empty')),
            'actual_count': ContextField('int'), 'expected_count': ContextField('int', minimum=0),
            **_refs('selector_ref'), 'unknown_metrics': ContextField('references', max_items=16)}),
)
