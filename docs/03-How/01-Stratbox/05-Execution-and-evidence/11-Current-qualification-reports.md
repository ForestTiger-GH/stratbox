# Can a passing report support this use?

**A report can count a passed test and allow zero tests to support its conclusions.** Check the evidence for the decision you need before using the headline count. If the test report was repaired, [compare it with the original failure](#3-what-did-the-repair-change).

This guide covers existing reports from the Stratbox `26.1229.1437` tools at `9340d34e` with schema `stratbox.wave-vi-traceability/1` and their supporting reports. You need the relevant reports and access to their evidence. Similar earlier reports can use different rules. No test run or new download is needed for this inspection.

## Contents

1. Choose the decision that matters.
2. Check whether a recorded pass counts.
3. Inspect a repaired test report.
4. Distinguish a controlled check from real input coverage.
5. Check limits, examples and the installed edition.

## 1. Which decision is this?

Start with the exact source edition and the reporting tools that produced the file. Read `verdicts` and the selected entry's `open_scope`. Locate its numbered rows in `requirements`. A row can affect several decisions.

| Entry | Question | What to inspect |
| --- | --- | --- |
| `VER-01` | Did the declared catalogue survive the transition? | Earlier and current contracts, mappings, missing entries, nested publication commands and reasons for retirement. |
| `VER-02` | Did the controlled operations meet their stated conditions? | Eligible execution, required rows and all ten controlled routes. |
| `VER-03` | Did the evidence cover the publisher and historical cases? | Exact materials, issues, layouts, economic checks and the scope on each route. |
| `VER-04` | Did the required workloads meet their operating limits? | `DONE-19` and `DONE-20`, including actual measurements and unresolved costs. |
| `VER-05` | What supports readiness of the delivered package? | `DONE-23` through `DONE-25` and the actual installed-release report. |

For a particular row, check the claim, scope, owner, expected and actual outcomes, prerequisites, evidence, limitations and reasons. A failed prerequisite can leave several other rows incomplete. An entry labelled `passed` can still carry a default `actual_outcome` of `not_established` if that field was omitted. Consult the actual evidence before repeating the claim.

The migration comparison starts at prior entries. A new action can appear in the current count without having a migration row of its own. Check current additions in the full inventory. Confirm that each selected key has one intended owner. A changed contract can receive a positive migration disposition while still changing the answer for a customer.

## 2. Can I use the passed cases?

Read `problems`, `node_evidence_eligible`, `eligible_node_count`, `executed_counts` and `skipped_nodes` together. If those eligibility fields are absent, establish the writer's checks before relying on its counts.

Suppose the XML records one pass. The receipt describes a different source edition. The report can still show one executed pass, false eligibility and zero eligible cases. Withhold every claim requiring that execution on this edition. Inspect separately any claim supported entirely by a different verified report. An eligible case can also be a skip. A mandatory case must actually pass.

For a complete original run, match the receipt and test XML to their recorded identities. Check process success, absence of interruption, the source and test files, the examples and the Python scripts before and after the run. Compare independently collected names with executed names including classes and parameter choices. Look for duplicates, missing cases and unexpected failures. A matching total could hide one missing and one extra case.

There are ten controlled routes with 21 test references to 20 distinct functions in this edition. One test preserves an unknown form as physical material without creating a numerical series. Both the original archive and selected reporting routes use it. If that case is skipped, both routes lose a mandatory check. Its success cannot establish the numerical meaning of the preserved form.

## 3. What did the repair change?

A suite named `wave-vi-verified-file-scope-aggregate` combines observations. Look for the merge proof, original receipt and XML, the full test files before and after the repair, all replacement receipts and the collection for the final edition. Keep the failed original.

Suppose A failed and B passed in one file. C passed in another. A reviewer corrected a test allowance and repeated the whole first file.

| What survived | Conclusion |
| --- | --- |
| A and B both passed on repeat, C is unchanged | The aggregate can report three passes when the input and comparison checks hold. The original run still failed. |
| A passed, B disappeared or was skipped | The new result does not preserve both obligations. |
| A and B passed, C originally failed outside the repeat | C remains an unresolved failure. |
| All names survived, but A now checks only that a file exists | Read the changed assertion. The earlier requirement for correct contents still needs evidence. |

Check that every changed test file is covered, all original assertions remain represented, the final collection matches the combined evidence and the product source stayed fixed. Make sure a retained case did not depend on a changed helper or example. The report can list a changed example without requiring its earlier and later versions to agree. Check separately any scripts used by retained tests. The complete original run and the derived report have different checks here. If an original is unavailable, state which part you can still establish.

## 4. What did the input establish?

In a readiness report, separate a declaration from the rows for its particular evidence. One declaration with two checks produces three rows. Keep a nested publication binding distinct from the main record. Read `scope_origin`, `occurrence`, `assertion_outcome`, `execution_outcome` and `qualification_outcome` in the detailed rows. A controlled assertion can pass with `refused` as the execution outcome. The method may have behaved correctly by declining an unsuitable input. For present applicability [inspect the selected source](../01-Discovery-and-preparation/07-Current-publisher-sources.md#4-can-the-selected-source-perform-the-operation).

For publisher evidence, match the original materials, qualifications and the claim about this issue. A count of distinct byte identities can hide repeated content across dates. A probe that saved bytes still needs attribution and interpretation. A source generator identifies how a controlled fixture was made. Inspect which inputs were actually supplied. A three-member archive cannot establish coverage of a required 35-form, 197-member collection. A small successful numerical case cannot establish the seven required full cases.

## 5. What can I say about cost and delivery?

The carried-cost report addresses 32 named observations and a separate first entry in the product report's `open_cost_flags`. Check the exact file and position as well as the named IDs. Keep the ten carried requirements separate. A passed accounting check can coexist with incomplete qualification. A scoped historical decision covers the named comparison and its limits. If the decision file is absent, distinguish an earlier report of acceptance from what you can establish now. For a new claim [check the actual timing and cost basis](08-Current-timing-reports.md#6-what-did-a-cost-decision-settle).

For the example report, check the names, example identities, inputs, interpreter, run dates where available and logs. Twenty rows are expected. Seventeen profiles exercise examples under controlled conditions. Two use separate function tests. One only asks for command help. A selective repeat can retain older entries. Check the names and versions of those entries independently. A passing help inquiry leaves the numerical result open. The notebook goals require their [own checks](05-Current-local-notebook-checks.md).

Finally match the installed-release evidence to the exact package used, both distribution forms where required and the relevant environment. Keep the [scope of a comparison](07-Current-comparison-reports.md#6-what-can-another-reader-rely-on) in the conclusion. For example, “The archive preserved the supplied bytes. The numerical interpretation remains open. The timing covers the controlled example only.”
