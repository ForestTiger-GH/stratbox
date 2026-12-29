"""Shared external debt identity."""
FAMILY_ID = 'cbr.external_debt'

from stratbox.domains.russia.cbr.common.contracts import TableVariant

EXTERNAL_DEBT_VARIANTS = (TableVariant('table_1', '\\d{4}-\\d{4}', 'statistics', 'stock', 'as_of', ('source_hierarchy', 'layout_vintage', 'maturity_basis'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'External debt sectors, instruments, currencies and maturity labels; overlapping layout vintages remain independent until explicitly reconciled.'),)
