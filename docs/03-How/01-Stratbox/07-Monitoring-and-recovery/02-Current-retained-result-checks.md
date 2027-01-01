# Current checks before reusing a saved result

A second collection can find the same workbook and build the ZIP again. A missing return report can also conceal a successful delivery. **Check the specific output you need before repeating the collection.** If the question is whether a named file was written, start at [the delivery check](#6-did-the-named-file-reach-its-destination).

This guide covers the standard local Python SDK in Stratbox 26.1229.1437. It describes the inspected implementation and uses illustrative outcomes. The examples assume the original profile, compatible code and providers, one writer and access to the relevant files. They establish no facts about a live source or a particular installation.

## Contents

1. Locate a result in the original profile.
2. Explain why two lookups disagree about retention.
3. Ask whether the output meets today's request.
4. Interpret the answer before preparing more work.
5. Explain a change caused by the read allowance.
6. Verify a named delivery after losing its reply.

## 1. Find the original result

Use the original open `LocalProfile` as `profile` and take `box = profile.box`. If it was closed, first identify the original profile directory, artifact root and any separate dataset root. Reopen with the same configuration. A new empty profile can have a perfectly valid journal of its own.

| What survived | First check |
| --- | --- |
| An accepted use from a successful output | Use `ref = result.accepted_use("dataset")` for a dataset port while the result is available, or obtain the exact saved reference. Verify the stream, accepted value ID and value identity together. |
| A run ID | [Locate the run in the journal](../05-Execution-and-evidence/03-Current-execution-observations.md#when-only-the-run-id-remains). Identify the intended action and output. For an acceptance group, check `box.evidence.acceptance(fact).entries` and follow any `next_cursor` with `cursor=`. Match `producer_action_id`, `output_name` and `accepted_use_ref`. |
| A source, issue and asset | Read the matching history below. A source may supply several outputs and several versions. |
| The effect ID for a named copy | Go directly to section 6. The archive itself can have a different storage receipt. |

The journal and evidence store record accepted uses. A separate local index makes them searchable by source. Effects record attempts to change storage. Files and dataset snapshots hold the material. Keeping just the index cannot recover the other three.

### Why is the file present but the reference refused?

A local file store can outlive the session that approved the write. In `universal_storage_flow.py`, the file under `objects` is named by its byte digest. The example uses an ordinary `StrategyBox` with that file store. Its effect records live in memory. A fresh box pointing to the same directory has no record of the earlier confirmation.

If you still have the original open box and the immutable `reference` returned by `command.artifact.commit`, inspect `box.session.lookup_effect(reference.effect_id)` using that original service. Check the effect status, provider, scope, location and byte identity against the returned reference. A missing effect leaves confirmation unresolved. A different scope can fail even before the file is opened.

`command.material.read` with that reference requires the matching confirmed effect and checks the actual bytes. A bare path changes the question to what can be read now. Even an exact byte match cannot recreate the original confirmation. With assertions disabled the example can print the first reference without checking the value returned by the second command. Look for its actual outcome and exact byte comparison.

For a persistent profile [identify the original writer and effect history](03-Current-local-profile-recovery.md#6-which-directory-can-i-use-after-an-interruption). If the receipt survives but the bytes have disappeared, [distinguish a lost reply from a lost file](04-Current-file-repair.md#1-identify-the-original-file-operation) before any new write.

### What survives a local source example?

The direct file examples use a local store in one open service. Look for each accepted stage separately. Failure to print the last line can follow an earlier commit. Treat the controls in §1 for a persistent profile as conditional on actually having one.

| Example | What to identify before repeating it |
| --- | --- |
| `fns_portable_route.py` | For SME data, JSON up to 4,000,000 bytes. For the legal register, XLSX, XLS, ZIP or RAR up to 30,000,000 bytes. The issue also supplies the as-of date. Distinguish the committed original, the encoded dataset after alignment and the rendered regional product. |
| `minfin_portable_route.py` | XLS or XLSX up to 30,000,000 bytes and a compatible declared series. The issue describes the publication. Get economic dates from the workbook. The dataset retention operation encodes and saves it. Check the fund or budget view selected for the series. |
| `rosstat_kep2_offline.py` | Original workbook, physical model, extracted observations, monthly view and rendered XLSX can have five distinct commitments. The example reads back the middle three. A count of physical sheets cannot verify monthly values. |
| `rosstat_originals_offline.py` | An invented source, temporary local directory and in-memory notification receiver illustrate separate events. The digest and count in the display cannot restore the temporary file after normal exit or provide a durable receipt. |

The register and budget examples read back the retained dataset before preparing their views. Check unresolved mappings, gaps and coverage for the requested period. A final product reference alone gives no named delivery. For a table read directly from a file, [check the selected tab and values](../02-Collection-and-decoding/04-Current-spreadsheet-examples.md#1-select-the-intended-tab).

### Which KEP2 rows survived the monthly sheet?

In the `run_kep2_task` example in Stratbox `26.1229.1437`, supply a publication issue and exactly one original or decoded workbook with its original material. A relative destination holds the original, the encoded observations and the monthly workbook. The optional long CSV comes from the full dataset. Keep these references separate from a named delivery and from the three intermediate read-backs of the offline example above.

Compare `dataset_identity`, `assessment`, `frequencies` and `measures` to the retained observations. The `Rosstat` sheet takes monthly rows for eleven indicators in three blocks, absolute values, year-on-year indices and previous-period indices. The annual and quarterly rows, when present, belong in the wider dataset. Inspect the measurement interval and native base before comparing numbers. A January interval ending 31 January can display 1 February. A reported zero remains a value. A dash with no number remains a separate status.

### Read a source history

Supply the original `source_id`, `issue_id` and `asset_id`. A key component of `None` for issue or asset leaves that part open. An empty string requests an exact empty value. For example, an undated main asset can have issue `""` and asset `"main"`.

```python
from stratbox.shared.data.processing import SourceStateKey

box = profile.box
key = SourceStateKey(source_id, issue_id, asset_id)
minimum = box.session.journal.checkpoint().tail
box.state.advance(max_pages=8, page_limit=256)
page = box.state.read(
    (key,), view="history", minimum_applied_through=minimum,
    limit=100, max_bytes=1024**2,
)
print(page.coverage_reason, page.checkpoint.applied_through)
for item in page.results:
    print(item.stage, item.output_name, item.accepted_use_ref)
```

Advancing updates the local index and acknowledges processed journal pages. It does not collect another workbook. The call is bounded. Compare the returned page with the minimum you captured. If seven facts were applied, the minimum was seven and the observed tail is now nine, the page can satisfy the original request. A request through nine still needs two more positions.

A projection transaction can finish before its journal acknowledgement. On reopening, an older registered position can be replayed and checked. An acknowledgement **ahead** of applied state or a projection older than the retained journal prefix can prevent opening. Preserve the related stores together for recovery. Resetting one cursor by hand can conceal a gap.

### Why does the last page still say incomplete?

A source query counts matching links and observations. Two links for the same result and one observation take three positions. At a limit of one, the same result can appear on two pages. Count results by exact accepted use and links by their own IDs. With a stage, basis, producer or accepted-ID filter, this source query omits the observation stream.

If `page.next_cursor` is present, repeat the same query with `cursor=page.next_cursor`. Keep the previous pages. A final page with a starting cursor answers only the remainder. Changing the query can invalidate the cursor. Advancing the applied position or changing the generation can expire it. Restart the read from the beginning in that case. Use `coverage_reason` to distinguish a short page, an index still behind, missing history and retired history. A complete current view can coexist with lost history.

A read can also raise a capacity error if even the first position and its summary cannot fit.

## 2. Why do the retention flags differ?

Consider one accepted dataset, its encoded representation and the later immutable storage of that encoding. All three groups have reached the same local index. Use the exact dataset reference as `ref`. Check this example with a stable index and one matching summary.

```python
original = box.state.result(ref)
lookup = box.state.read(
    (), view="history", accepted_ids=(ref.accepted_value_id,),
)
matches = [row for row in lookup.results if row.accepted_use_ref == ref]
if original is not None and len(matches) == 1:
    linked = matches[0]
    print(original.persistent, linked.persistent, linked.restore_via)
```

The empty key tuple here accompanies an explicit accepted ID. Check that the reference belongs to this stream. With neither keys nor IDs this call would not list every source.

| Answer | What the lookup examined |
| --- | --- |
| `original.persistent == False` | The summary recorded when the dataset was accepted. It could have no attached storage reference at the time. |
| `linked.persistent == True` | The page can follow the later links from the dataset through the encoding to the actual storage reference. |
| `linked.restore_via == "command.value.decode"` | In this example the retained encoding must be read and decoded to recover the dataset. A dataset snapshot has a different route, `command.dataset.query`. |

A relation has to select the exact accepted use. Another dataset with equal rows cannot borrow it. A page lookup can stop at the first qualifying reference. It can also fail if it needs to examine more than 128 representation links for that result. Inspect `box.state.links(ref)` for the source uses, including their roles. The linked summary alone says nothing about whether the bytes can still be read.

Use `box.evidence.accepted(ref)` for the record of acceptance. If a durable canonical payload was retained and is available, `box.evidence.value(ref)` can recover its value within the read limit. External storage is a separate route.

For a detached export, [identify what came with the bytes](08-Current-portable-values.md#3-what-did-the-sender-keep) and compare the restored value with the intended one.

For the encoded dataset above, inspect the linked reference, read it with `command.material.read` as the `location`, then pass the returned `material` to `command.value.decode` as `representation`. Check both outcomes and keep the producer open for the dependent call. Look for the decoded `value`. A missing external file can leave the accepted record intact.

## 3. Does this output meet the new request?

If the question is which accepted calculation replaces this one, [check the exact result and its alternatives](../05-Execution-and-evidence/10-Current-result-replacement.md#4-what-replaces-this-particular-result).

Compute the desired work from the actual inputs. For example, take the dataset you want to validate and the selected series target. Use the intended settings and parameters. The direct command helper prepares work for comparison. An operation with intermediate values needs the corresponding concrete command inputs.

```python
from datetime import datetime, timezone
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.processing import ProcessingGoal, ProcessingRequirement

desired = box.processing_basis(
    "command.observations.validate",
    inputs={"dataset": dataset}, target=selected_series_target,
)
goal = ProcessingGoal(key, (
    ProcessingRequirement("observations", fingerprint(desired),
                          output_name="dataset"),
))
with box.assess_processing(
    goal, state=page, evaluation_time=datetime.now(timezone.utc),
) as result:
    if result.outcome == "succeeded":
        answer = result.output("assessment")
        print(answer.checkpoint, answer.no_work)
        for decision in answer.decisions:
            print(decision.output_name, decision.action, decision.status,
                  decision.reasons, decision.accepted_use)
    else:
        print(result.outcome, result.diagnostic_codes)
```

This example asks about the dataset port of a validation command. It accepts the default pinned currentness check, requires persistence and leaves partial results disallowed. Add the specific qualifications, scope or expectation identity when they are part of the task. The command comparison covers named input content and context, the bound action, method, settings and parameters, and the build. It cannot certify the economic definition of a series.

Use the output's data stage. For example, packing is a rendering action whose `material` output has stage `archive`. The two outputs `csv` and `evidence` from physical DBF export both have stage `representation`. Give each its own requirement. The receipt from named materialization has stage `delivery`. Within one goal the 1–100 requirements share a source. Each may narrow the issue or asset. Changing just the basis of an otherwise identical requirement does not make a second distinct request.

### Which evidence does the call use?

The local service checks the supplied page's stream, takes its own position in the evidence store and tries to advance the index through that position. This attempt allows eight pages of 1,000 positions. It requests a fresh history for the effective keys, even when the supplied page showed a narrow filtered result. Caller labels for confirmed effects, availability, coverage, qualifications and currentness give way to the service's own checks. A successful assessment can therefore disagree with the initial page.

Choose an aware evaluation time. An optional `observation_cutoff` may limit source observations through an earlier instant. If you omit the candidate, the service chooses the latest matching observation up to the cutoff and breaks time ties by the highest observation ID. A cutoff on observations leaves the service's evidence position separate. It cannot recreate all information known at a past date.

The helper supplies possible command routes from the selected catalogue. A direct `command.processing.assess` invocation uses the same evidence check but defaults to no routes when they are omitted. On a miss the two calls can therefore propose different next steps.

## 4. What does the decision authorize?

Read `result.outcome` first. If the call succeeded, read every decision. **`no_work` is true only for a nonempty set consisting entirely of fulfilled reuse decisions.** It says nothing about an output omitted from the goal. The following checks are in decision order for the standard source assessment. Input errors or failed evidence reads can stop the call before it returns any decision.

| Answer | What to check next |
| --- | --- |
| `reconcile` for `required_effect_uncertain` | Identify the unresolved effects. This can take priority over an incomplete page. A retained or delivery request, or one naming a destination, includes all remaining unknown effect IDs in the policy. |
| `blocked` or `index_catch_up` with status `incomplete` | Read the reason. Missing or retired history can block. A short page may call for a smaller selection or sufficient read capacity. Advancing again alone cannot recover retired history. |
| `observe` | Check the selected observation and its age limit. For a non-pinned requirement with a 60-second limit, exactly 60 seconds passes the age check. A missing observation or one aged 61 seconds can trigger this answer. |
| `resolve_conflict` | Compare contrary qualification or currentness evidence and the exact identities of proved candidates. Distinct proved values conflict even if the labels match. |
| `reuse` | Check the accepted use, entrance and restoration method. Several proved uses of one value can qualify. The first by accepted value ID wins among them. This ordering gives no preference to the newest acceptance. |
| `reconcile` or `verify` for a retained candidate | Inspect its effect list or availability. An incomplete effect list and a read that lacked sufficient allowance call for different checks. |
| `qualify`, `revalidate` or a request for further work | Check missing proof, permitted producers and available inputs. A known missing external body can lead to alternative work. The reason and the proposed command matter. |

For ordinary reuse, check the selected key, stage, basis, output, applicable material, selection and destination. A proved candidate can win while another is still uncertain. A conflicting candidate can prevent that reuse. Forcing a stage skips the reuse comparison for that stage. An omitted work basis cannot establish that the earlier rules match.

Keep the requested standard of proof. For example, with a closed expectation and one known missing member, a verified partial evaluation can support a request explicitly allowing partial coverage. A strict request still fails that test. Open membership or a revoked qualification can defeat even partial reuse. Setting `currentness="not_required"` removes a time check while leaving required qualification checks in place. It changes the question.

### Is there an executable next step?

For a template change, an earlier qualified view can be a starting point for rendering. For a new destination, an existing representation can support just materialization. Check the actual command, `action_id`, `prerequisites` and `entrance`. A compatible stage somewhere on the route does not fill every required input.

Use `box.prepare_processing(answer, requests)` only for an assessment with appropriate bindings. The mapping keys are zero-based decision positions. For a fulfilled source decision omit its request. It contributes the exact accepted reference. Supply inputs and a result port for each remaining executable step. A path with several commands requires a tuple of step bindings in `steps`, in order, at most twelve commands. A blocked, incomplete, conflicting or unbound decision cannot be turned into permission to write by filling this mapping. Inspect the prepared plan before choosing to run it.

## 5. Why did the larger read allowance leave a file unverified?

The default assessment allowance is 4 MiB. The history page has to fit. A one-byte request can produce an incomplete assessment before any accepted use is selected. After page admission the service subtracts the encoded page size and charges for records and proofs as it proceeds. The encodings used to admit and charge a page can differ for non-ASCII text.

For an ordinary immutable file of size s the local check needs **s + 1** bytes of allowance. It reserves a byte to detect excess data. A successful scan of exactly s bytes charges s. A file too large even to begin this check consumes zero file bytes and leaves availability unknown. An existing 4 MiB archive can already exceed what the default check can establish.

For a concrete example suppose there are just two qualifying candidates, A and B, for distinct required ports. Each has one external immutable reference. The bodies are present and unchanged. All other checks pass, the summaries fit and no other proof or payload reads compete. Assume A comes first in the history, irrespective of how the requirements were entered. A is 1,000,000 bytes and B is 1,500,000 bytes.

Let R be the amount **remaining after the page and A's record**. A can use half of R rounded down. Checking B's record and its proofs costs another 20,000 bytes. B can use everything then left. These example charges illustrate the calculation. The `max_bytes` argument also has to cover the earlier charges. The result does not report R.

| R in bytes | Allowance for A | Allowance for B | Decision for A | Decision for B |
| ---: | ---: | ---: | --- | --- |
| 2,000,001 | 1,000,000 | 1,980,001 | verify | reuse |
| 2,000,002 | 1,000,001 | 980,002 | reuse | verify |
| 2,520,000 | 1,260,000 | 1,500,000 | reuse | verify |
| 2,520,001 | 1,260,000 | 1,500,001 | reuse | reuse |

In the first row A needs one more byte, so B gets all but its own record cost. In the second row A can be read and consumes one million bytes. B now lacks the required allowance. At the third row B has exactly its length but still needs the extra byte. Only the last row satisfies both requests.

Check what actually changed between assessments. A second candidate, a new observation, an additional payload or qualification check, a changed provider scope or an expired page can all invalidate this calculation. A denial of access can also leave availability unknown. If you assess a narrower question, preserve every obligation of the original request when interpreting the separate answers.

### Why was the archive built again?

Consider the SDK example that collects an ordered set of rolling workbooks and packages them in one ZIP. In that example, the comparison includes the ordered members and archive names. The lookup uses the first selected source and asks about archive material. An unchanged first workbook says little about a change to the second. The example tries to retain the archive again whenever `no_work` is false, even for an unresolved verification. It then requests the named copy in both cases. A later state check can stop the example before it returns a report. Look for an existing delivery before repeating that work.

For `collect_once`, [match the numbered workbooks to the reported observations](../06-Edition-and-delivery/06-Current-selected-archives.md#5-recover-the-result-of-a-rolling-collection). For `archive_original_sources`, [check each inner ZIP](../06-Edition-and-delivery/06-Current-selected-archives.md#4-look-inside-a-collection-of-originals) against the independent request.

## 6. Did the named file reach its destination?

For Stratbox 26.1229.1437 use the original open local profile and the exact **delivery effect ID**. This might be the `delivery_effect_id` in a saved collection report. The optional `delivery_id` parameter, the run ID and the two effects for retaining the archive and writing the named file have different roles. When omitted, the delivery parameter defaults to the run ID. A new run can therefore request a different effect for the same path.

Start with a lookup. It makes no new copy.

```python
box = profile.box
receipt = box.session.lookup_effect(delivery_effect_id)
if receipt is not None:
    print(receipt.kind, receipt.status, receipt.resource)
```

If you have the run ID but lack the effect ID, [inspect its journal pages](../05-Execution-and-evidence/03-Current-execution-observations.md#4-how-far-back-should-i-read) for `effect.settled`, `effect.unknown` and `effect.rejected`. Inspect `fact.data.get("effect_id")` where present and check the matching receipt. A missing event cannot rule out a write.

If no receipt is available, check the original profile, recorded run and effect identity. A matching filename alone cannot identify the writer. With a receipt, check `kind == "storage.write"`, the destination, provider scope, operation, policy and expected content identity in the saved intent. A rejected request and an uncertain result require different responses. A confirmed receipt can outlive the named file.

### Resolve an uncertain copy

Use the following only for the matching, unresolved named copy with authority to reconcile it. **Reconciliation can update the effect record.** It checks the original intent and the surviving evidence. It does not submit a replacement.

```python
if receipt is not None and receipt.status == "unknown":
    with box.invoke(
        "command.artifact.reconcile", inputs={"effect": receipt},
    ) as check:
        if check.outcome == "succeeded":
            observation = check.output("assessment")
            print(observation.complete, observation.findings)
        else:
            print(check.outcome, check.diagnostic_codes)
    current = box.session.lookup_effect(delivery_effect_id)
    if current is not None:
        print(current.status)
```

| Original policy | What a matching file can establish |
| --- | --- |
| `create_only` | A verified file in the correct scope can satisfy the requested condition even if those bytes already existed. This cannot identify who first created it. Different existing bytes cause a conflict on the create path. |
| `replace_if_matches` | A replacement requires the expected previous identity and a revision check. For an uncertain conditional replacement the new bytes alone cannot prove that transition. Check the provider's evidence for the exact operation, intent and receipt. |

The local provider records the conditional transition separately after changing the file. An interruption between the two can leave the expected bytes without enough evidence to settle the write. A successful reconciliation call can report an indeterminate assessment with `storage.postcondition_unresolved`. If it fails, retain the diagnostics. In either case avoid treating a missing confirmation as permission to overwrite. The `retry_missing` option is rejected on this route.

For a confirmed named copy, compare today's destination and content with the intended result separately. On the original local profile use `profile.providers["filestore"].inspect_file(destination).identity` for an authorized inspection of that exact path. Check the provider scope and compare with the intended byte identity. A missing, changed or unreadable file leaves a present-day question even with a confirmed historical receipt.

For a selected ZIP, also compare its actual members with the requested list. No storage check here establishes that a person received or opened the file.

If the name is missing and a source survives, [make a separately authorised copy](04-Current-file-repair.md#5-make-a-new-copy-under-an-ordinary-name). Keep the earlier receipt.

## Related reading

- [Verify a CSV and its preservation evidence](../02-Collection-and-decoding/01-Current-DBF-conversions.md#4-check-one-csv-and-its-companion).
- [Inspect an action's work counts](../05-Execution-and-evidence/01-Current-work-accounting.md#2-read-one-action).
- [Read the retained journal](../05-Execution-and-evidence/03-Current-execution-observations.md#4-how-far-back-should-i-read).
- [Identify the writer after an interrupted profile transfer](03-Current-local-profile-recovery.md#6-which-directory-can-i-use-after-an-interruption).
- [Inspect an edition delivery by ID](../06-Edition-and-delivery/02-Current-product-delivery.md#1-what-was-recorded).
