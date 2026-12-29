# Reporting-form calculations

This package owns reviewed form mappings, formula evaluation and their scientific
input requirements. Source extraction and financial-model acceptance have
separate scopes; a readable source field alone does not supply a missing model.

An actual accepted calculation can emit a scientific evaluation for its selected
model operands through `context.qualify`. The proof binds the exact input
occurrence, model CSV bytes, selected subjects and checked units, period and
perimeter. Missing operands remain unknown. The canonical owner resolves the
declared method rule and rechecks source qualification; constructing a dataset
or replaying a model value alone supplies no qualification authority.

Calculation purposes are bound by the [domain catalog](../../domain.py).
[Reporting-form layouts](../../methods/tables/reporting_forms/) own the source
geometry, and [products](../../products/reporting_forms/) own presentation.

See [form semantics and missing periods](../../../../../../../docs_old/2.0/current-how/cbr-forms-semantic-model-and-missing-periods.md).
