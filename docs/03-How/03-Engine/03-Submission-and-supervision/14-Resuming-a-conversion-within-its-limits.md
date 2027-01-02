# Resuming a conversion within its limits

**The first table is readable. After decoding another member, the application reaches its exact work limit.** Check whether the required end has been established and whether any further work can fit before offering to resume.

**Target Engine procedure.** Account for an accepted conversion across nested material, retries, partial output, interrupted delivery and a change of worker. The numerical ceiling here is an example of a particular order.

## Contents

1. Identify the units and who pays for each operation.
2. Charge nested work as it occurs.
3. Determine whether the job is complete at the limit.
4. Resolve the usable selection and surviving effects.
5. Reconstruct the remaining allowance before restart.

## 1. Which quantity is limited?

**A1 · Establish the account.** Under [AV-01](../../../02-What/03-Engine/03-Case-and-job-outcomes/16-An-interrupted-conversion.md#1-which-allowance-applies) identify the job, owner, accounting period, source edition, included members and work, treatment of nested material, attempted work and retries. Separate downloaded bytes, cumulative decoded content, depth, member count, peak live storage, elapsed time and size delivered. Apply each binding limit, including any shared across several jobs. A small final file is insufficient evidence of a cheap conversion.

## 2. What has the worker consumed?

**A2 · Include the intermediate container.** For [AV-02](../../../02-What/03-Engine/03-Case-and-job-outcomes/16-An-interrupted-conversion.md#1-which-allowance-applies) allow up to 12 MiB of cumulative decoded member content in one job. Each MiB is 1,048,576 bytes. Include intermediate members and repeated decoding.

| Step | Charge | Cumulative | Remaining |
| --- | ---: | ---: | ---: |
| Decode first table | 3 MiB | 3 MiB | 9 MiB |
| Decode second member, itself a container | 4 MiB | 7 MiB | 5 MiB |
| Decode its contained table | 5 MiB | 12 MiB | 0 |

Releasing the container may free storage. The four MiB already decoded remain charged. Before parallel work, limit the combined commitments as well as each worker's next step. Do not promise the same five remaining MiB to two concurrent decoders.

## 3. Is the last byte also the required end?

**A3 · Bound the next step.** Under [AV-03](../../../02-What/03-Engine/03-Case-and-job-outcomes/16-An-interrupted-conversion.md#2-what-happens-at-the-limit) the inclusive ceiling permits 12,582,912 bytes. Accept completion there only when the actual decoder and source evidence establish the required end and completeness within every limit. An additional decoded byte would exceed the ceiling. If the only available way to establish completion demands that byte, report incomplete evidence without decoding it. A declared length alone can be wrong.

For [AV-04](../../../02-What/03-Engine/03-Case-and-job-outcomes/16-An-interrupted-conversion.md#2-what-happens-at-the-limit) a restart decoding the first table again would raise the charge to 15 MiB. Keep spent work with this job. An eligible verified copy can avoid a repeated decode if the intended operation actually uses it directly. Verify identity, current access, storage and time before relying on that alternative.

## 4. May the analyst use the first table?

**A4 · Test the requested membership.** Under [AV-05](../../../02-What/03-Engine/03-Case-and-job-outcomes/16-An-interrupted-conversion.md#3-is-the-early-table-usable) if the request asks for the only member with a given name, an uninspected tail could contain a second occurrence. Withhold the uniqueness claim. If a separate request permits the first identified occurrence and all required context is complete, the verified first table may remain useful on that narrower basis. Account for any missing companion and the unexamined remainder.

For [AV-06](../../../02-What/03-Engine/03-Case-and-job-outcomes/16-An-interrupted-conversion.md#3-is-the-early-table-usable) distinguish partial inventory, verified retained table, provisional output, final placement and actual recipient access. Record surviving copies and cleanup still owed. If the first table was already transferred, keep that effect in the outcome even if the collection failed. A local cleanup cannot remove a recipient's copy.

## 5. What can another worker resume?

**A5 · Recover the whole obligation.** For [AV-07](../../../02-What/03-Engine/03-Case-and-job-outcomes/16-An-interrupted-conversion.md#4-who-can-resume) establish the same source, member occurrence, progress and remaining authoritative account across [prior attempts](02-Dispatching-and-rescheduling-work.md), concurrent work and commitments. Missing records can leave no safe allowance for further decoding. An authorized change of terms or genuinely new order must identify its relationship to the first and respect continuing shared restrictions.

For [AV-08](../../../02-What/03-Engine/03-Case-and-job-outcomes/16-An-interrupted-conversion.md#4-who-can-resume) reconcile the [original placement](../../06-Plugins/03-Replacement-and-cleanup/01-Settling-an-uncertain-effect.md) before issuing another copy. If the analyst left, preserve the obligations under the accepted terms, identify who can decide and retain any missed commitment. Report complete and incomplete members, unavailable evidence, remaining time and the next eligible action. Later success cannot turn an earlier late result into an on-time one.

**FIXED.** Work already charged survives restart. Reaching an inclusive limit proves no more than the work and end evidence actually established there.

**BOUNDED_OPEN.** The requester may require a complete set or an independently usable member under named conditions. Vary only the evidence of the final boundary and the presence of a later duplicate name.
