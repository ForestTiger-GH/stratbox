# Which selection did the failed check use?

## 1. Scope and evidence

Work 05 then 06. SYN-150 §5 raises a concrete problem for the first and fifth inquiries in DEC-104 and 105. The analyst has a live temporary plan, finds an operation under the same name elsewhere, and needs to interpret a refusal without submitting a job. Compare the manifest reader, overlay, intent, prepared graph, report and description. Test the competing account that the failure proves a changed operation. Exclude general catalogue construction, deployed hosts, replay and provider availability.

Read Stratbox at 2a6391ff027ef0db1d11ad91a3b1a479df09a489. In src/stratbox let A mean actions and S mean sdk. Compare both text and blob against 8dd5bc5f for the following 21 files. All agree. These comparisons preserve the guide's stated revision. They do not establish an installed build.

- A/catalog/{definitions,assembly,domains,validation}.py, A/model/{definitions,immutable}.py, A/preparation/{intent,verification}.py, A/plan/{models,seal}.py, A/operations/{_manifest,calculations/timeseries/aggregate}.py.
- S/{bootstrap,client,readiness,machine}.py, shared/build.py, shared/errors/{__init__,exceptions,failures}.py and core/observability/diagnostics/__init__.py.

## 2. Where a repeat first matters

Use S/bootstrap 7–9, A/catalog/definitions 8–46 and S/client 332–354,375–406. A repeated ID in the concatenated standard declarations fails before forming the mapping. In an extension the merge compares against the value present so far, including earlier additions in the same call. The same definition twice survives that comparison. For two declarations differing only in the operation summary, A/model/definitions 17–41,93–94,126–135 makes that field material to comparison. Either order of the pair fails. An unrelated error or invalid domain can prevent assembly for separate reasons. A supplied mapping that already lost a duplicate offers no way for the catalogue to detect the original pair.

S/client 136–162,269–301 and A/catalog/assembly 40–77 make selection relative to a base. With separate valid extensions of that base, changing the same previously absent name in one cannot replace the entry in the other. Compare the unchanged operation in A/operations/calculations/timeseries/aggregate 7–14 with the additional receive operation in synthesis/EVD-025. An extra entry changes the catalogue payload even though the aggregate definition has unchanged fields. Compare the stored definitions directly and the two identities separately. A/model/immutable 73–101,112–129 encodes typed values as well as comparable fields. The merge compares values directly. Do not equate every possible Python comparison with identity comparison or either one with the economic meaning of a result.

S/machine 318–330,425–439 projects the name, definition fingerprint and catalogue identity subject to truncation. S/client 517–523 can register the supplied snapshot as part of a description. Direct comparison of already held definitions avoids both the byte cut and an extra registration. S/client 284–330 allows an existing identity at capacity and rejects an additional one. A plan or intent retained by its original open box can hold a non-base selection. Closing clears the two registries at 612–617. An independently held handle can survive. No persistence guarantee follows.

## 3. From retained request to reported evidence

A/preparation/intent 87–105,130–151 includes the selection in the request identity and distinguishes a missing or foreign selection from input or request drift. S/client 356–419 takes the bound selection for an existing intent and rejects new arguments. For a plan, compare A/plan/models 382–400, seal 61–92, S/client 257–277,364–373,427–436,551–562 and S/machine 542–559. The standard build identity uses version, eligible package paths and contents, with reference checks in shared/build 7–40. An explicit build argument or profile changes this provenance. Do not fill the earlier build label into a new constructor as a substitute for evidence.

Follow an ordinary valid prepared plan P from temporary catalogue T. Let U differ from T and let B be a new box's standard base, distinct from both. Use open boxes, sufficient capacity and no extra plan arguments. S/readiness 27–61,125–135,229–270 has two very different reporting paths.

| Existing evidence and inquiry | Result before any execution |
| --- | --- |
| Original box knows T. Ask for the plan description | Verify the plan against its build and T. A complete view can show pending admission. |
| New box knows B only. Ask for the description | Lookup by plan fails with plan.catalog_mismatch. There is no snapshot parameter here. |
| Same new box. Preflight without explicit selection | Lookup fails before assignment to selected. The error branch can identify B, with absent plan and build identities. |
| Preflight explicitly selects U even if T is known | Assignment succeeds first. Reject the disagreement and report U with the same two identities absent. No test of the underlying operation was needed. |
| Open a reader with T as the base while holding the actual handle | Lookup can succeed again. Build, seal and validation still apply. The plan view is separate from checking command bindings. |
| Matching T and build, valid seal, unexpected bound command | During assessment A/preparation/verification 357–390 checks the command against the resolved definition and the actual scope. A discrepancy can give the same mismatch code after catalogue selection. This is a guard analysis, with no claim that normal preparation generates the discrepancy. |

Inspect shared/errors/exceptions 10–16,40–41, failures 33–36 and core/observability/diagnostics/__init__ 9–40,60–109. These typed failures are caught as value errors in the preflight wrapper. The normalized primary occurrence supplies the preparation check code. A later blocked assessment can retain the plan identity. Even an ordinary preflight can inspect imports. S/client 485–511 leads to execution on success and is excluded from diagnosis.

The two absent identities do not mean the caller had no plan. The newly displayed catalogue need never have prepared that plan. The converse also fails. Seeing T in a failure report leaves the binding and build checks open. Preserve the receipt inquiry independently in a possible prior write. Reopen for changed activation, registration, identity inputs, capacity, diagnostic routing or a requirement to reproduce an actual execution.
