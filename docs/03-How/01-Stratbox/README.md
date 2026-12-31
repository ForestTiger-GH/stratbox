# Stratbox calculations and workbooks

## Current library

[Open a saved SORS result](08-Recipient-verification/02-Current-SORS-records.md). [Verify one table or all six](08-Recipient-verification/02-Current-SORS-records.md#2-one-table-or-the-entire-edition), [compare labels](08-Recipient-verification/02-Current-SORS-records.md#3-matching-execution-labels), [interpret a zero or an exact value](08-Recipient-verification/02-Current-SORS-records.md#5-zero-point-or-unavailable) or [recover after a lost reply](08-Recipient-verification/02-Current-SORS-records.md#6-recovery-after-a-lost-reply).

[Inspect a saved DBF conversion](02-Collection-and-decoding/01-Current-DBF-conversions.md). [Explain a partial result](02-Collection-and-decoding/01-Current-DBF-conversions.md#3-why-is-a-strict-run-partial), [verify a CSV pair](02-Collection-and-decoding/01-Current-DBF-conversions.md#4-check-one-csv-and-its-companion), [compare downloads with replay](02-Collection-and-decoding/01-Current-DBF-conversions.md#5-what-can-another-reader-receive) or [investigate a banking reader refusal](02-Collection-and-decoding/01-Current-DBF-conversions.md#6-why-can-a-banking-calculation-decline-the-pair).

[Inspect `cascade.sources.refresh`](05-Execution-and-evidence/02-Current-source-cascade-results.md). [Match the issues to the values](05-Execution-and-evidence/02-Current-source-cascade-results.md#3-match-datasets-to-requested-positions), [explain a failed member](05-Execution-and-evidence/02-Current-source-cascade-results.md#5-why-did-one-member-fail) or [check what survived interruption](05-Execution-and-evidence/02-Current-source-cascade-results.md#6-what-survives-interruption-or-release).

[Read the work counts](05-Execution-and-evidence/01-Current-work-accounting.md) in the SDK and notebooks. Inspect [an action after closure](05-Execution-and-evidence/01-Current-work-accounting.md#2-read-one-action), [an avoided call after failure](05-Execution-and-evidence/01-Current-work-accounting.md#3-why-was-a-call-counted-as-avoided), [a retry in a group](05-Execution-and-evidence/01-Current-work-accounting.md#4-check-pages-and-earlier-attempts) or [a reused workbook](05-Execution-and-evidence/01-Current-work-accounting.md#6-which-run-produced-this-workbook).

[Find an action in the SDK](01-Discovery-and-preparation/01-Current-action-discovery.md). Diagnose [an empty search](01-Discovery-and-preparation/01-Current-action-discovery.md#2-diagnose-an-empty-filtered-search), [check a register extraction](01-Discovery-and-preparation/01-Current-action-discovery.md#3-check-one-extraction-against-the-intended-source), [recover a missing requirement](01-Discovery-and-preparation/01-Current-action-discovery.md#4-recover-details-missing-from-a-short-description) or [inspect a prepared request](01-Discovery-and-preparation/01-Current-action-discovery.md#5-inspect-a-prepared-request).

[Check a publication notice](07-Monitoring-and-recovery/01-Current-publication-notices.md) in 26.1229.1437. [Read the dispatch report](07-Monitoring-and-recovery/01-Current-publication-notices.md#4-read-the-dispatch-report), [investigate a blocked queue](07-Monitoring-and-recovery/01-Current-publication-notices.md#5-why-does-the-next-notice-never-appear) or [return after a lost reply](07-Monitoring-and-recovery/01-Current-publication-notices.md#6-return-after-losing-the-reply).

[Open a saved banking form result](08-Recipient-verification/01-Current-banking-form-results.md) to compare the requested and observed subjects. [Diagnose a missing date](08-Recipient-verification/01-Current-banking-form-results.md#3-why-is-a-date-missing-from-the-workbook), [verify an earlier workbook](08-Recipient-verification/01-Current-banking-form-results.md#4-verify-the-selected-workbook) or [return to the notebook](08-Recipient-verification/01-Current-banking-form-results.md#6-return-to-the-notebook).

[Trace a blank in form 802](08-Recipient-verification/01-Current-banking-form-results.md#which-source-field-explains-a-blank-in-form-802) from the workbook to the selected source rows. Check a banking group, a dated stock and the difference between a missing code and a blank field.

For a single quarter, [prepare both closing amounts](04-Integration-and-calculation/01-Current-quarterly-workflows.md#1-direct-quarterly-conversion). Choose the [local Python function](04-Integration-and-calculation/01-Current-quarterly-workflows.md#11-calculate-directly-in-python) or [SDK preview and invocation](04-Integration-and-calculation/01-Current-quarterly-workflows.md#12-preview-and-invoke-through-the-sdk). The SDK section also explains why an import can mention Forecast before a statistical calculation starts.

[Quarterly workflows in 26.1229.1437](04-Integration-and-calculation/01-Current-quarterly-workflows.md) covers an isolated difference, a monthly breakdown, historical selection, a retained fiscal result and local workbook publication. For a discrepancy, go to [country cells and missing rows](04-Integration-and-calculation/01-Current-quarterly-workflows.md#5-country-series-in-both-workbooks). For an uncertain write, start with [destination checks](04-Integration-and-calculation/01-Current-quarterly-workflows.md#6-local-publication-and-uncertain-returns).

If a notebook subtraction differs from the calculated flow, [check the working precision and input limits](04-Integration-and-calculation/01-Current-quarterly-workflows.md#how-many-digits-does-each-calculation-use).

## Target procedure

[Calculate a single quarter from a fixed selection](04-Integration-and-calculation/02-Selected-quarter-calculation.md) describes the proposed QI-1 calculation. For a lost answer or a revised observation, use [failure and operating limits](04-Integration-and-calculation/02-Selected-quarter-calculation.md#5-failure-and-operating-limits).

[Find the steps for each quarterly requirement](04-Integration-and-calculation/02-Selected-quarter-calculation.md#6-which-steps-satisfy-each-requirement), including how the call protects a withheld amount and how a reader can detect a change of issue.
