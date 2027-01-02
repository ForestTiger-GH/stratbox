# Strategy Box

Strategy Box helps analysts turn economic and banking statistics into figures they can explain, check workbooks and prepare forecasts. **Start with [a first task](01-About/README.md)** if you have a table, a draft or an unanswered request. Use the [versioned guides](03-How/README.md#current-behavior) when working with an existing installation.

## Choose a starting point

| I want to… | Read first |
| --- | --- |
| Calculate a quarter or trace a published value | [Stratbox](01-About/01-Stratbox/README.md) |
| Prepare scenarios, request an opinion or send an agreed copy | [Forecast](01-About/02-Forecast/README.md) |
| Run a host, use a browser or resume accepted work | [Engine](01-About/03-Engine/README.md) |
| Check a Windows workspace, draft or export | [Desktop](01-About/04-Desktop/README.md) |
| Respond to a request on an Android device | [Mobile](01-About/05-Mobile/README.md) |
| Choose an optional service or recover a transfer | [Plugins](01-About/06-Plugins/README.md) |

The proposed system includes hosting and Android participation. For each task distinguish the [intended capabilities](02-What/) from the [proposed procedures](03-How/README.md#target-procedures) and the evidence for a particular release. To examine assumptions, calculations and limits, follow the [scientific foundations](06-Science/).

## Who owns a decision?

The [proposed architecture](04-Architecture/README.md) identifies the component responsible for each action. Follow an analytical result from a direct calculation to a published workbook, a host decision and an interrupted delivery. Each step has its own evidence.

The [low-level design](05-LLD/README.md) gives exact decisions, failure cases and checks for individual mechanisms.

## Working with a quarterly figure

- [Current Stratbox workflows](03-How/) show how to calculate a quarter in Python, find a figure in the workbooks and check the destination after an interrupted return. Follow the versioned guide for existing behavior.
- [Quarterly obligations](02-What/01-Stratbox/01-Statistical-objects/01-Quarterly-increment.md) define what a user would be entitled to conclude from a selected pair of observations. The [proposed procedure](03-How/01-Stratbox/04-Integration-and-calculation/02-Selected-quarter-calculation.md) has a separate entry from the current library guide.

## Who will keep the answer?

For the proposed system, [prepare a calculation](03-How/01-Stratbox/01-Discovery-and-preparation/09-Preparing-an-analytical-request.md) from supplied observations or [entrust work to an application](03-How/03-Engine/03-Submission-and-supervision/01-Accepting-work-in-a-chat.md). A direct answer and a host’s obligation have different recovery paths.

## Can I return from another device?

For the proposed application, [check what survives closing Windows](03-How/04-Desktop/05-Host-attachment/01-Leaving-and-rejoining-a-host.md). A compatible Web-accessible host also lets an eligible participant [find the same work on Android](03-How/05-Mobile/01-Session-and-refresh/01-Opening-a-remote-request.md). The managed Windows arrangement has its own connection requirements.

## Existing releases and local recovery

Check the versions named in each guide. In particular, the Windows editor and the newer standalone statistical library use different core revisions.

### Recovering local work

- [Find a missing SDK action](03-How/01-Stratbox/01-Discovery-and-preparation/01-Current-action-discovery.md). Check the catalogue, selected source and outstanding conditions before submitting a request.
- Before starting again, [check which dataset a refresh saves](03-How/01-Stratbox/01-Discovery-and-preparation/03-Current-series-refresh-writes.md), [whether a managed review can be submitted](03-How/01-Stratbox/01-Discovery-and-preparation/04-Current-review-and-submission.md) or [which notebook step can repeat a transfer](03-How/01-Stratbox/05-Execution-and-evidence/04-Current-notebook-steps.md).
- After an interruption, [find the missing member of a source batch](03-How/01-Stratbox/07-Monitoring-and-recovery/05-Current-source-batch-recovery.md) or [check whether opening a standalone result can change the manifest](03-How/01-Stratbox/07-Monitoring-and-recovery/06-Current-workspace-result-recovery.md).
- [Investigate a quiet progress display](03-How/01-Stratbox/05-Execution-and-evidence/03-Current-execution-observations.md). Check a local action, look for a missed update in the journal or explain why a free worker stays idle.
- [Read the work counts for a run](03-How/01-Stratbox/05-Execution-and-evidence/01-Current-work-accounting.md). Trace an apparent saving to a shared call, a completed result or a saved workbook.

### Source, comparison or workbook

- [Find the missing month in a source cascade](03-How/01-Stratbox/05-Execution-and-evidence/02-Current-source-cascade-results.md). Two datasets can answer three requests when an optional issue fails.
- [Investigate a missing publisher notice](03-How/01-Stratbox/07-Monitoring-and-recovery/01-Current-publication-notices.md). Check the last accepted date, the subscription and the queue before another dispatch.
- [Check a saved banking form](03-How/01-Stratbox/08-Recipient-verification/01-Current-banking-form-results.md). Identify the requested banks and groups, investigate a missing date and verify an older workbook after replacement.
- [Check a Frank RG regional comparison](03-How/01-Stratbox/08-Recipient-verification/03-Current-Frank-RG-observations.md). Both dates and both regions can appear in the result while neither region has two balances.
- [Verify a saved SORS balance](03-How/01-Stratbox/08-Recipient-verification/02-Current-SORS-records.md). Open an earlier regional credit result and distinguish a rounded zero from an unresolved amount.
- [Check a saved DBF conversion](03-How/01-Stratbox/02-Collection-and-decoding/01-Current-DBF-conversions.md). Two CSV downloads can be the entire usable result for one month while the next month is missing.

### Was a seasonal estimate actually calculated?

[Inspect the submitted series and returned diagnostics](03-How/01-Stratbox/04-Integration-and-calculation/03-Current-seasonal-adjustment.md). Find out why a checked result can contain unchanged numbers and which request can return an estimate without saving it.

### Windows and forecast files

- [Find a Desktop case after interruption](03-How/04-Desktop/). This guide covers the Windows application with its specified core version.
- [Check the forecast selected in Windows](03-How/04-Desktop/03-Editing-and-inspection/01-Current-forecast-editor.md). The draft can show 115 while the selected revision still exports 110. Both buttons can replace an existing file.
- [Check a forecast edit before saving](03-How/02-Forecast/01-Import-and-comparison/01-Current-clipboard-and-draft-edits.md). Two drafts can have the same version while the same proposed balance raises one and lowers the other.
- [Check a local forecast workbook](03-How/02-Forecast/02-Calculation-and-revision/01-Current-local-forecast-revisions.md). A sealed export can show an earlier draft counter and include checks for a scenario missing from the main table.

### Optional services

- [Diagnose a provider conflict before launching again](03-How/06-Plugins/01-Discovery-and-activation/01-Current-provider-discovery.md). An empty lookup can affect the next attempt in the same Python session.
- [Compare two preflight reports for the same plan](03-How/06-Plugins/01-Discovery-and-activation/02-Current-provider-operation-checks.md). A ready HTTP provider can still lack the operation a particular read requires.
