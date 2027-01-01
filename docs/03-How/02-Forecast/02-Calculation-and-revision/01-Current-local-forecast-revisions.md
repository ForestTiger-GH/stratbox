# Current local forecast revisions in the Python SDK

A workbook can show draft version 3 immediately after the author seals version 5. **Start with the full revision identifier on the Basis sheet.** The current draft, the stored revision and the copy in front of you answer different questions.

This guide covers `stratbox.sdk.forecasting.ForecastWorkspace` with its local SQLite store in Stratbox `26.1229.1437`, revision `40137c4b`. It describes direct Python calls and the expected contents of an unmodified export. An application can make its own choices about selection and replacement. If you have only the workbook, sections 1 and 4 explain what you can check. The examples below use `CellKey`, `FactSelection`, `ForecastExportOptions`, `lending_forecast` and `parse_period` from `stratbox.sdk.forecasting`.

## Contents

1. Identify a sealed revision or a draft.
2. Recover the historical inputs behind a value.
3. Explain an earlier version after a new seal.
4. Inspect the other sheets before sharing.
5. Check the destination after an interrupted export.

## 1. Which revision did I receive?

On `Basis`, read the field names in column A and the values in B. Keep the original file while you investigate.

| Field in this export | What to check |
| --- | --- |
| B2 · Status | A revision export says `sealed`. A draft export says `draft` and can contain unresolved errors. |
| B3–B4 · Document and Title | Use the document ID for lookup. A title alone can describe several documents. |
| B5 · Draft version | For a seal, this is the counter in the saved revision. The current draft can have advanced. |
| B6 · Revision | Record the complete identifier for a seal. A draft has no revision identifier here. |
| B7–B9 · Forecast schema, Rule version and Calculation precision | Compare the stored representation and settings. These do not identify the software build that ran the calculation. |
| B10–B13 · Fact fields, when present | Keep the cutoff, stream, accepted use and value identity together. They can still be present when the table leaves out historical amounts. |

These fields tell you what the copy says. To check a particular file against a known export, use the separate receipt in section 5. A local seal by itself establishes no approval, release to an audience or delivery to another person.

If a sealed workbook contains an error, [compare the calculation checks with the evidence of the original seal](02-Current-forecast-rule-checks.md#6-what-does-a-seal-establish). The writer labels the subject it received. The stored revision alone cannot establish that the workspace checked eligibility.

With authorized access to the original workspace, use its known database. Check the location **before** constructing a workspace from a path. The constructor can create a directory and initialize a database at an unused path.

For an existing workspace `ws`, let `document_id` and `revision_id` be the values from B3 and B6. For a sealed copy inspect the following objects.

```python
sealed = ws.load_revision(revision_id)
saved = sealed.document
calculation = ws.evaluate_revision(revision_id)
```

Compare `sealed.id`, `saved.id` and `saved.version` to B6, B3 and B5. Use `ws.list_revisions(document_id)` to check the stored revisions and `ws.load(document_id)` to inspect the live draft separately. On `forecast.revision_missing`, recheck the store and full identifier. A fresh export of the live draft cannot recover a missing revision. An inaccessible store leaves the comparison open.

## 2. What history can I recover?

If `saved.facts` is present, inspect its `reference`, `cutoff` and `values`. Each saved historical value gives the indicator ID, period, normalized decimal amount and unit. The ordinary fact loader also retains an observation identity for the selected row. In the recalculation, look up a `CellKey` by indicator ID, scenario ID and period. The cell's `origin` distinguishes a historical `fact`, an `entered` value and a `derived` value. A historical cell carries its `fact_reference`. For example, `key = CellKey("corporate", "base", parse_period("2027"))` identifies the annual entry used below.

The same historical inputs feed every scenario. Recalculating the revision uses the saved values and rules with the current evaluator. It does not fetch a corrected series. You can have enough information to reproduce a level while lacking the original table needed to check the selection.

For a disputed amount, distinguish three checks.

1. **Which number was used?** For the historical coordinate use its own key, such as `CellKey("corporate", "base", parse_period("2026"))`. Compare the saved decimal and unit to the corresponding cell in `calculation.cells`. For a derived result inspect its rule and input coordinates. A value of 100 at scale 1,000 becomes 100,000 in the base unit.
2. **Was the right row selected?** Recover the accepted dataset and the original selection criteria where available. The saved row identity alone cannot tell you a scale inherited from dataset metadata. Check the metric, geography, calendar, scale and value status. A unique row may still be the wrong series. A reconstructed value can pass the loader.
3. **Was it available in time?** Match the exact release and evidence of availability to the forecast date. A correction first published in February for a balance at 31 December passes the same period-end test as a January release. The recorded cutoff alone cannot prove what was known in January.

For a separate source check, `ws.load_facts(reader, reference, cutoff=day, selections=selections)` asks the evidence reader for the accepted dataset. This requires the original reference and a nonempty collection of `FactSelection` objects. For example, `FactSelection("retail", parse_period("2026"), "RUB", {"metric": "retail"})` expects a matching annual retail row. The additional filter supplies the metric. The first argument names the destination indicator.

The default request limit is 4 MiB and the reader can impose its own limit. An unavailable payload prevents that check. Two rows matching the period and filters give `forecast.facts_ambiguous` before unit conversion. A missing row, unsuitable unit or period ending after the cutoff can give `forecast.facts_invalid`. Preserve the original selection while investigating. A newly selected dataset answers a new question.

## 3. Why is the sealed counter older?

The local revision ID depends on the authored document, including its selected facts, assumptions, rules, note and document ID. The changing draft counter is stored alongside that content and left out of the ID calculation. When identical authored content is sealed again, the original revision row survives.

Consider a new one-year `lending_forecast` for 2027 with scenarios `base` and `high`, 2026 corporate and retail balances of 100 and 50 RUB and `entered_growth=frozenset({"retail"})`. Enter just these six values in one patch, with no note.

| Scenario | Annual corporate balance | December corporate balance | Annual retail growth as a ratio |
| --- | ---: | ---: | ---: |
| base | 110.005 | 111.009 | 0.10 |
| high | 125 | 120 | 0.20 |

The retail forecasts are 55 and 60. The December corporate balances determine the fourth-quarter closes. Each of those differs from the entered annual corporate figure.

| Draft | What happened | What to look for |
| ---: | --- | --- |
| 1 | Applied the six entries | An applicable patch can save a draft with errors. Annual corporate differences are −1.004 and +5. Both block sealing. |
| 2 | Chose `entered` for the base annual corporate level | The base difference becomes a warning. The high scenario still blocks sealing. |
| 3 | Chose `entered` for the high annual corporate level and sealed | Both differences remain as warnings. The first stored revision contains draft counter 3. |
| 4 | Added a note, with no other change | The draft has changed. Leave this version unsealed. |
| 5 | Undid the note edit, then sealed again | The draft counter is 5. The authored content matches version 3 exactly. The returned revision still has counter 3. |

The choice in the table is a decision about which value to use. It requires a basis of its own. For a calculation rule, `ws.select_authority(document_id, key, "entered", expected_version=1)` is the first choice above when `key` identifies corporate, base and 2027. Choosing `derived` instead would use the fourth-quarter close and change the dependent annual growth. Inspect the discrepancy, tolerance, selected value and alternate before resolving it.

`ws.undo(document_id, expected_version=4)` applies an inverse edit. At draft 5, use 5 for the expected version of `ws.seal_revision`. Supplying 3 because it appears in the previous workbook gives `forecast.version_conflict`. Reload and check the draft before another edit. On `forecast.seal_blocked`, inspect `ws.evaluate(document_id).findings` for blocking errors. Selecting an unchanged authority leaves the counter alone.

A restored display is weaker evidence than restored content. The decimal entries `110.005` and `110.0050` have equal value but different stored representations. Even a note, a rule choice or a different accepted occurrence can distinguish two revisions with identical visible amounts.

## 4. What else does a filtered workbook contain?

Take the seal at version 3. Suppose the author selected only the annual corporate amount for `base` using these options from `stratbox.sdk.forecasting`.

```python
options = ForecastExportOptions(
    indicator_ids=("corporate",),
    scenario_ids=("base",),
    periods=(parse_period("2027"),),
    decimals=2,
    include_derived=False,
    include_facts=False,
    include_note=False,
)
```

**One visible amount can still disclose the unrounded entry and a difference in the other scenario.** Inspect the whole workbook before sharing it.

| Sheet | Evidence in this example |
| --- | --- |
| Forecast | D2 shows 110.01. The export rounds 110.005 to two places, with a half rounded away from zero. |
| Calculation trace | The entry for `corporate / base / 2027` gives origin `entered`, the closing rule, the Q4 input and alternate 111.009. The alternate survives the exclusion of derived cells. |
| Checks | Find `forecast.discrepancy` for the same coordinate. Its difference is −1.004. The check for `corporate / high / 2027` also remains, with difference 5. The missing March, June and September details generate informational findings for each scenario. |
| Basis | The saved draft version is 3. The four fact fields remain even with historical cells excluded. |
| Note | Absent here. When enabled, this sheet takes the document's note blocks, including text that can refer to unselected scenarios. |

Here the difference equals entered minus derived. Add it to the derived alternate to recover **111.009 − 1.004 = 110.005**. If the derived amount had been selected instead, the alternate would be the entered amount. Check the origin before using the difference. A rounded cell alone cannot recover the earlier digits.

Empty indicator and scenario tuples select all of each. An empty period tuple takes the default set of periods, which can include blank columns. A blank can also result from filtering a value by origin. Match the trace and the stored evaluation before interpreting it. If the audience may see only the selected cells, withhold this workbook until every sheet and the information recoverable from them have been checked for that audience.

## 5. Did the export finish?

Direct `ws.export(revision_id, destination, options=options)` reads the named revision. `ws.export_draft(document_id, destination, expected_version=5, options=options)` checks the current draft counter for that request and marks the result as a draft. The export requires a local `.xlsx` path and the Excel rendering dependency, including `openpyxl`.

On success, inspect the returned destination, revision ID or draft version and `receipt`. Compare `receipt.identity` with `receipt.observed_identity`. To verify a later copy compare its size and SHA-256 with that evidence.

- `stored` records a successful write and read-back. With the default create-only request, `already_present` can mean the same bytes were already there.
- A different existing file can give `effect.conflict`. Preserve it and verify the intended edition and path. An authorized separate copy can use another destination.
- A lost reply, `effect.outcome_unknown` or `effect.read_back_unavailable` leaves the effect unsettled. Inspect what is actually at the destination before retrying. If the expected bytes cannot be established, leave the original write unconfirmed.

Explicit `overwrite=True` allows replacement followed by verification. It does not check that the destination still contains the edition you saw earlier. Matching a file at one inspection cannot establish what someone opened later.
