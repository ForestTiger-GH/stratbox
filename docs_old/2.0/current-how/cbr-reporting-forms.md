# Reporting forms and declared financial models

Reporting-form routes separate archive selection, DBF/workbook decoding, source field interpretation, semantic validation, explicit model calculation and product rendering. Dated account-plan and chapter rules remain domain knowledge. Absent optional fields, blank cells, zeros, wrong numeric dialects and incomplete source geometry keep distinct outcomes.

Financial calculation requires the declared unit, scale, period, account-plan namespace, source fields and model applicability. The six packaged model CSVs are verified individually in source and installed distributions. Scientific provenance identifies the actual source bank, source period and contributing fields.

Forms 134 and 803 retain source-field extraction. Complete reviewed financial equation models for those forms require authoritative model evidence; the library does not invent them. Missing model evidence yields an explicit unsupported calculation.

## Revisions and selected registrations

Managed Forms keeps the accepted registration set with the form code, reporting
date and publisher digest. The registration namespace and identifier determine
membership. Labels and display order affect the workbook only. A replacement
file containing other banks can produce a valid empty selection. Its header-only
source table has `row_count=0` and `selection_status=no_selected_subjects`.
This receipt supersedes earlier numbers for that source revision and preserves
historical receipts. A different set may reuse matching records at the current
digest. An older archive cannot fill a new selection silently.

For each form, `publication_coverage` describes the requested issue inventory.
`numerical_coverage` also considers absent subjects and the history assessment.
`included_issues` identifies model inputs and `absent_subject_issues` identifies
dates with missing registrations. On a closed April–May request, an accepted May
file without the bank can yield complete publication coverage, partial numerical
coverage and only April in the workbook. Strict publication mode still accepts
a valid publisher file whose selected bank is absent.

See [chapter-aware rules](cbr-forms-chapter-aware-calculation.md), [period and model semantics](cbr-forms-semantic-model-and-missing-periods.md), and [CBR routes](cbr-data-pipeline.md).
