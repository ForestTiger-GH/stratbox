# Checking a Moscow Exchange trading report after interruption

**Check the issue in the saved jobs before starting another collection.** A failed listing can coexist with a saved report. A complete listing can leave documents unfinished. If you need to establish whether a file was present before investigation, use the idle reader first. Opening a writer or calling the publication audit can restore a missing file.

This current guide covers `moex.trading_results` in Stratbox `26.1229.1437` at revision `9340d34e`. Use the original local profile, catalogue and managed data space within your permissions. It covers Russian-language monthly trading summaries across exchange markets. The output is a checked Markdown document. It supplies no accepted numerical series.

## Contents

1. Locate a job and check the file without repairing it.
2. Interpret the listing and the document allowance.
3. Identify the report and resume a suspended save.
4. Distinguish a correction from a repeat or a historical import.
5. Check every requested month.
6. Reconcile a separate export.

## 1. Was the file there?

Keep the received report and the original request, including the mode and window. With the original `LocalProfile` already open as `profile`, read the jobs. Use the actual news ID from the earlier result in place of the illustrative `n301`.

```python
api = profile.box.publications
feed = "moex.trading_results"
issue = "n301"
head = api.details(feed)
job = head.get("jobs", {}).get(issue)
print(head.get("sequence"), head.get("coverage"))
if job is not None:
    print(job["period"], job["publication_date"], job["status"])
```

Record the feed sequence and job generation. A missing job leaves the issue unconfirmed in this profile. For `writing`, see section 3. An earlier path can remain attached to a job in review. Use the following comparison only for a saved job and an idle data space. Set `root` to the original managed data root, separate from the profile's journal.

```python
from stratbox.sdk import DataSpace

if job is None or job["status"] != "saved":
    raise ValueError("A saved release receipt is required.")
with DataSpace.read_only(root, snapshot=profile.box.snapshot) as reader:
    if reader.space_id != job["space_id"]:
        raise ValueError("Different data space.")
    ref = reader.member(job["key"])
    if (ref.role != "readables" or ref.relative_path != job["path"]
            or ref.metadata.get("target") != feed
            or ref.metadata.get("issue") != issue
            or ref.metadata.get("format") != "md"
            or ref.sha256 != job["digest"]):
        raise ValueError("The saved job and member disagree.")
    current = reader.store.is_current(ref)
    state = reader.store.probe(ref)
    print(current, state)
if api.details(feed).get("sequence") != head.get("sequence"):
    raise ValueError("Compare the newer feed state separately.")
```

The exact key lookup checks the original edition receipt. A busy space, incomplete recovery or inconsistent receipt can prevent inspection. Keep the error and the lock in place. Do not initialize a replacement space to explain an earlier result.

| Current key? | Probe result | What the check supports |
| --- | --- | --- |
| Yes | `ready` | The current visible file matched. The retained object may still need a separate check. |
| Yes | `restorable` | The visible file was missing and the retained object matched. |
| Yes | `conflict` | The visible file failed verification. Preserve it for review. |
| No | `ready` | The historical object was available. Another key can own the visible name. |
| Either | `missing` | The probe found no usable copy for this reference. |

A successful read can use a retained copy. To establish visible presence, keep the currentness and probe results. A matching feed sequence alone cannot freeze files on disk. Keep the time of inspection.

## 2. Did the collector finish?

For an earlier `api.collect(...)` result compare `pages`, `complete` and `releases`. The top-level flag comes from the last page decision. The defaults allow five listing pages and three documents. Each limit accepts an integer from 1 to 50. Only `window_pending` calls for the next page within this pass.

| Result | What to check |
| --- | --- |
| `window_pending` | Keep the continuation. A page can contain ordinary news without a monthly report. |
| `window_complete` | Establish which boundary was reached. Inspect all relevant jobs separately. |
| `coverage_incomplete` | Check for unstable pagination, missing overlap or an end without an initial qualifying release. Preserve any work already recorded. |
| `unavailable` | Preserve the failure. The collector can still finish previously admitted work. |
| `superseded` | Reopen the current state before relying on an earlier decision. |

On the first regular pass the first qualifying page supplies at most one candidate, chosen by publication date and time. The listing anchor comes from the top of the starting page. It can be unrelated news. On later passes the collector seeks that ID and continues through its day until it sees an earlier date or reaches the end. Seeing an older date without the anchor leaves a gap. A repeated page proof, a repeated first ID or a first day later than the previous bottom day can invalidate continuation.

The document list covers attempted jobs in this pass. Compare it with `api.details(feed)["jobs"]` when jobs exist. Writing jobs come first, then pending work and retries. Within a priority the earlier last-attempt value comes first, with more recent publication dates first for a tie. A refresh also considers review and saved jobs, except a conflicting card. A limit of one cannot be taken as an instruction to fetch one particular ID.

## 3. Can the save resume?

Check the publisher ID, reporting month and publication day separately. A summary for December can appear in January. This reader requires publication in the following calendar month. It checks the canonical ID, headline, date and time, a total for the named month and amount evidence for at least two market categories. A December report can also contain an annual summary. An annual heading alone is insufficient.

The conversion checks that it can read back the supported Markdown body. An unsupported table, ambiguous structure or failed comparison can leave `needs_review` without a new document. The checks establish a recognized representation. They do not prove the financial arithmetic.

| Job state or reason | Recovery decision |
| --- | --- |
| `pending` or `retry` | Keep the admitted ID and compare the latest failure with the available scope. A subsequent collection can make another request. |
| `writing` | Preserve the plan, source digest and intended content digest. On resumption the collector first looks for a matching confirmed member for the feed and issue. |
| `changed_during_recovery` | The new readable content conflicts with the earlier plan. Preserve both identities for review. |
| `period_already_present` | A different ID already has a digest for the month. Establish the relationship before treating either as a replacement. |
| `conflicting_card` | The publication day, period or title differs for a known ID. A refresh cannot settle this conflict automatically. |
| `saved` | Compare the member, generation and digest. Then check the notice and export separately. |

Suppose the member was captured but the profile missed the final confirmation. The next collection can fail to retrieve the listing. It can still verify the matching member and finish the earlier plan without fetching the article again. The profile can therefore show `unavailable` while the document is `saved`. The search for that issue stops at the newest matching feed and issue entry. An older copy with the desired digest cannot bypass a newer different one.

## 4. Did the release warrant a notice?

Only resume collection with authority for publisher access and changes to the profile and data space. Use one writer. A space opened in `offline` mode can accept documents while the profile makes publisher requests. Pass the original open space as `space` or choose the original `data_root`, never both. Omitting both selects the profile's default publication location.

| Save decision | Meaning |
| --- | --- |
| `release_initial` | Quiet first acceptance or a changed save in a silent historical pass. |
| `release_unchanged` | Same verified Markdown digest as the previous save for that ID. A changed page shell can have this result. |
| `release_saved` | New report recorded with a notice fact. |
| `release_corrected` | Different verified content for a previously saved ID, recorded with a correction fact. |

Compare the accepted predecessor each time. A return from B to A after A changed to B is another change. The same date can carry a correction. The current headline can still name a later issue. The source digest on a new check and the original source digest of a reused member can differ even when the report bytes match.

A regular `api.collect(feed, space=space)` can resume eligible work. Use `refresh=True` only when authorized to recheck existing documents as well. A bounded historical request uses `mode="backfill"`, inclusive `period_from` and `period_to` in `YYYY-MM` and `notify=False`. It filters by reporting month and has one separate continuation. Changing the window can restart the historical scan.

**The two modes share jobs.** A historical pass can finish a pending regular report for the requested period silently. A later regular check can then find it already saved. A regular pass can also take a historical job left unfinished and affect the live summary. Record the mode of the call that actually finished the job. Inspect outstanding work before switching modes. Keep any disputed entitlement to a notice open.

Collection alone does not dispatch the queue. A combined `api.run()` can dispatch older work even after a listing failure. [Check the subscription and delivery outcome](01-Current-publication-notices.md) before considering another attempt.

## 5. Are all requested months accounted for?

When authorized to use the writer, `api.audit(feed, space=space)` checks the jobs and returns `documents` and `missing_periods`. Use the managed writer for this call. The idle reader in section 1 supports a different set of operations. Opening a writer can complete interrupted storage work. During verification a missing visible file can be recreated from retained bytes, or a historical copy can be made. Preserve any required evidence of earlier absence first.

Inspect `space_conflict` for space or path disagreement, `projection_conflict` for a visible digest mismatch and `check_failed` for a failed check. An earlier verification failure can prevent the more specific comparison. Keep pending, writing and review jobs separate.

**The gap list checks only the interior of the surviving saved months.** Suppose the requested interval is January through March.

| Months still classified as saved | `missing_periods` | Outstanding against the request |
| --- | --- | --- |
| January and March | February | February |
| February | Empty | January and March |
| None | Empty | All three |

Build the requested calendar independently. Compare each month against the saved rows and review competing IDs within a month. Check the listing boundary separately. Neither a short gap list nor the number of files proves coverage.

## 6. Which separate copies were made?

With permission to create local files, `api.export_readables(feed, space=space, data_root=other_root, issues=["n301"])` uses the original open profile and managed space. Choose a separate root outside the managed tree that also does not contain it. Use a news ID from the original job. Omitting `issues` considers all jobs.

The export checks for unknown IDs before processing. It sorts distinct IDs and skips known jobs whose status is not `saved`. It requires the current checked Markdown member. The separate name uses the **publication year and day**. A December 2025 report published on 6 January 2026 with illustrative ID `n301` has this separate path.

`readables/russia/surveys/moex-exchange/trading-results/2026/2026-01-06_n301.md`

Use the managed receipt for the original path. It can have a different name. A new copy requires local hard-link support. The returned status can be `created` or `existing` for matching bytes. A competing HTML name or different Markdown bytes can block the export. Preserve the conflicting file.

If a later copy fails, earlier copies can already exist even when no receipt list came back. Compare each requested ID with the job state and actual destination size and digest. Keep skipped jobs, conflicting files and confirmed copies separate. A local copy provides no evidence of delivery to a recipient.
