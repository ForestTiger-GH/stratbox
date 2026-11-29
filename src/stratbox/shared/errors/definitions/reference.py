"""Packaged reference integrity, qualification and interpretation failures."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition


DEFINITIONS = (
    ErrorDefinition('reference.manifest_invalid', ErrorCategory.SCHEMA, 'Invalid reference manifest',
        'A reference declaration violates the owned package, asset, identity, metadata or validity contract. The condition identifies the rejected requirement before any asset gains reference authority.',
        'stratbox.shared.reference.assets', context_schema={
            'condition': ContextField('enum', required=True, allowed_values=(
                'package_unowned', 'identity_mismatch', 'independent_release', 'assets_required',
                'asset_role_path', 'asset_metadata', 'media_type', 'origin_kind', 'roles_incomplete',
                'validity_interval', 'malformed', 'asset_path', 'asset_path_escape', 'metadata_text', 'metadata_date')),
            'package': ContextField('reference'), 'role': ContextField('reference'),
            'field': ContextField('enum', allowed_values=('path', 'publisher', 'curator', 'source_url',
                'origin_kind', 'published_at', 'effective_from', 'effective_to')),
            'missing_roles': ContextField('references', max_items=8),
            'effective_from': ContextField('date'), 'effective_to': ContextField('date')}),
    ErrorDefinition('reference.manifest_missing', ErrorCategory.CONFIGURATION, 'Reference manifest unavailable',
        'The owned reference package or its required manifest cannot be found in the installed distribution.',
        'stratbox.shared.reference.assets', context_schema={'package': ContextField('reference', required=True)}),
    ErrorDefinition('reference.asset_missing', ErrorCategory.CONFIGURATION, 'Reference asset unavailable',
        'A declared reference asset is absent from the package. Its role cannot supply verified reference content.',
        'stratbox.shared.reference.assets', context_schema={
            'reference_id': ContextField('reference', required=True), 'role': ContextField('reference', required=True)}),
    ErrorDefinition('reference.asset_integrity_mismatch', ErrorCategory.VALIDATION, 'Reference bytes differ from the declaration',
        'The observed reference asset byte count or SHA-256 differs from its declared identity. The unverified bytes are rejected before decoding.',
        'stratbox.shared.reference.assets', context_schema={
            'reference_id': ContextField('reference', required=True), 'role': ContextField('reference', required=True),
            'expected_sha256': ContextField('reference', required=True, max_length=64),
            'actual_sha256': ContextField('reference', required=True, max_length=64),
            'expected_size': ContextField('int', required=True, minimum=0),
            'actual_size': ContextField('int', required=True, minimum=0)}),
    ErrorDefinition('reference.role_undeclared', ErrorCategory.INPUT, 'Reference role is undeclared',
        'The requested asset role is absent from the selected reference definition. An unavailable textual role remains explicitly null.',
        'stratbox.shared.reference.assets', context_schema={
            'reference_id': ContextField('reference', required=True),
            'role': ContextField('reference', required=True, nullable=True)}),
    ErrorDefinition('reference.receipt_cardinality', ErrorCategory.VALIDATION, 'Reference receipt count differs',
        'Qualification requires exactly one use of the selected reference and role; the supplied receipt count differs.',
        'stratbox.shared.reference.assets', context_schema={
            'reference_id': ContextField('reference', required=True), 'role': ContextField('reference', required=True),
            'expected_count': ContextField('int', required=True, minimum=1, maximum=1),
            'actual_count': ContextField('int', required=True, minimum=0)}),
    ErrorDefinition('reference.receipt_unqualified', ErrorCategory.VALIDATION, 'Reference receipt does not prove the selected content',
        'The matching reference receipt differs in its role, exact bytes, snapshot basis, media type or inline availability. The mismatched fields identify the missing evidence.',
        'stratbox.shared.reference.assets', context_schema={
            'reference_id': ContextField('reference', required=True), 'role': ContextField('reference', required=True),
            'mismatched_fields': ContextField('references', required=True, max_items=5)}),
    ErrorDefinition('reference.banks_invalid', ErrorCategory.SEMANTIC, 'Bank reference contract rejected',
        'Bank aliases, selection, official columns or caller name controls violate their explicit reference contract. The condition and available row or field identify the rejected rule without publishing source captions.',
        'stratbox.shared.reference.banks', context_schema={
            'condition': ContextField('enum', required=True, allowed_values=(
                'aliases_columns', 'alias_empty', 'alias_conflict', 'alias_chain', 'selection_columns',
                'selection_enabled', 'legacy_columns', 'legacy_sort', 'official_columns',
                'registration_identifier', 'name_type', 'name_option')),
            'role': ContextField('enum', allowed_values=('aliases', 'default_selection', 'legacy_selection', 'official_xlsx')),
            'row': ContextField('int', minimum=1), 'invalid_count': ContextField('int', minimum=1),
            'missing_columns': ContextField('references', max_items=8),
            'alias_ref': ContextField('reference'), 'registration_ref': ContextField('reference'),
            'expected_canonical': ContextField('reference'), 'actual_canonical': ContextField('reference'),
            'field': ContextField('enum', allowed_values=('placement', 'case_mode', 'drop_bank'))}),
    ErrorDefinition('reference.geography_invalid', ErrorCategory.SEMANTIC, 'Geography reference contract rejected',
        'A territory rule, alias row or matching context lacks valid identity, review evidence, kind, interval or contextual restriction. Supplied labels never acquire reference authority through this failure.',
        'stratbox.shared.reference.geography', context_schema={
            'condition': ContextField('enum', required=True, allowed_values=(
                'rule_type', 'rule_identity', 'rule_duplicate', 'kind_or_alias', 'context_restriction',
                'validity_date', 'validity_interval', 'empty_ruleset', 'aliases_columns', 'alias_row',
                'alias_kind', 'name_type', 'context_date', 'context_kind', 'context_field', 'context_namespace')),
            'row': ContextField('int', minimum=1), 'rule_ref': ContextField('reference'),
            'missing_columns': ContextField('references', max_items=16),
            'field': ContextField('enum', allowed_values=('source_family', 'perimeter_id', 'effective_from',
                'effective_to', 'source_code', 'code_namespace', 'perimeter_hint', 'as_of', 'observed_kind')),
            'effective_from': ContextField('date'), 'effective_to': ContextField('date')}),
    ErrorDefinition('reference.okved_schema_invalid', ErrorCategory.SCHEMA, 'OKVED2 reference columns are incomplete',
        'The classification data lacks one or more required section, code or name columns; a classification cannot be constructed from the supplied schema.',
        'stratbox.shared.reference.okved2.registry', context_schema={
            'missing_columns': ContextField('references', required=True, max_items=3)}),
)
