# Wave V load criteria: required scopes and observed limits

Date: 2026-12-02. Function: independent qualification review, not a cost acceptance or release decision. Frozen implementation/test commit: `b5e30a546d859b2d826262b4eae76e8694906ef3`; source SHA-256: `4024ffc43a429948dcdb53ae812923d8a008a8a9950a17cfb643743bb2b35333`.

The literal load criteria permit an optional managed build for PL-B03 and an explicitly qualified negative result beyond admitted limits for PL-B05. They do not turn parallel binding alone into independent source refresh, or establish a large bounded delivery projection from a ten-member reconciliation example. PL-B14 specifies no large edition count; its actual finite package can qualify the stated minimum while larger histories remain outside that result.

The [English requirement map](requirement-definitions.json) preserves the exact criterion cells and source-specification hash. This review reads the [reproduction plan](benchmark-reproduction.md) and frozen `scripts/benchmark_product_lifecycle.py`, SHA-256 `013f4717e98bc08ada73e586320a1b98c3d49d82348193d5630bc0a04ad5bd61`. The reproduction plan is an execution plan, not proof that its prepared captures passed. Its scope table already discloses most limitations below.

## 1. Recommended scope decisions

| Criterion | Literal required boundary | Recommended qualification treatment |
| --- | --- | --- |
| PL-B03 | “Formation, render XLSX, retention and optional managed build; journal fact bounded, full proof available.” Both 15,000 and 100,000 observations are named. | Required finite scope passed: the native 15k full route and independent 100k one-shot prefix both establish exact numerical readback and bounded facts; the latter also verifies all four exact accepted payloads. The optional 100k managed attempt remains refused in its original report. |
| PL-B05 | “within admitted limits”; “typed refusal when budget exhausted”; “linear or bounded non-quadratic metadata growth.” | The source-bound membership derivation passes 423 checks over thirteen measured workers and two warmups. It qualifies completed 1/10/100 scopes, the exact 1,000-member evidence-budget and 10k declaration-cap negatives, and finite comparable prefix growth. The native attempted-positive refusal statuses and absent suffixes remain unchanged. |
| PL-B07 | “Parallel independent work, reused physical acquisitions, exact member coverage.” Named shapes: 58/93/197. | The separate acquired-source finite capture passes all three sizes, with one physical acquisition per fresh profile, exact independent processing, full member readbacks and measured peak four under explicit four-lane scheduling. Recommend passed for this declared controlled scope. Original binding-only results and two failed Work-authoring attempts remain separate. |
| PL-B09 | “10,000 fanout / depth up to 1,000 impact within existing budget”; “Bounded incomplete/continuation, exact scope and no false full traversal.” | Passed for the observed canonical structural scope: the fanout explicitly refuses complete traversal without a cursor, while the depth fully traverses through eight bounded continuation pages as well as a full query. Neither outcome is promoted into publisher science or persistent-profile latency. |
| PL-B12 | “Large delivery plan with partial/unknown member effects”; “Durable pending state, exact reconciliation, bounded result/diagnostic projection.” | Passed for the observed 100-member supplement: mixed effects, durable reopen, exact same-effect reconciliation, full member/marker hashes, zero-copy replay and bounded result/diagnostic projections. Its 416 checks pass under unchanged defaults. The original 180-second timeout remains incomplete; the fresh 600-second observation completes in 246.663 seconds. |
| PL-B14 | “Recovery package with editions/history/pending deliveries”; “Export/verify/restore time, bounded package size/closure, exact consistency and source version.” | The captured one-edition/one-transition/one-pending-intent package can pass this finite minimum. The criterion supplies no 100/1,000-edition recovery requirement. Report its exact size, phase times, bounds and consistency; keep larger-history and native scientific-package performance unmeasured. |

These are scope recommendations. They do not waive a cost flag, classify an unavailable scientific input as available or mark a native failed/refused attempt completed.

## 2. PL-B03: the required prefix survives an optional managed refusal

The table clause explicitly says **optional managed build**. The domain requirement for the KEP2-shaped route likewise calls for retained XLSX and optional managed publication, with numerical/missing-state preservation and compact journal facts. Therefore a managed qualification/proof-budget refusal after successful retention is not by itself a failure of the required 100k one-shot prefix. It remains a real refusal of the additional attempted managed scope.

The frozen scale case calls `Fixture.build()` before entering its delivery branch. It performs accepted content, View, XLSX render and artifact retention, then assemble/qualify/seal. Full XLSX numerical readback occurs only after successful seal/publication/delivery. Consequently, a managed refusal can leave a retained prefix without the full readback assertion. The original scale report must not be relabeled as if that later assertion ran.

The separately authorized Work helper `qualify_xlsx_required_prefix.py` follows the ordinary acceptance → View → XLSX render → artifact commit route under unchanged defaults. It checks retained/represented byte identity, physical readback, the exact sheet/header, all 100,000 rows and all 400,000 selected cells, and zero product edition/slot/transition/intent/outcome records. Its single-sample scope is explicit. It does not invoke managed build, publish or delivery. The same source/build freeze and original benchmark harness must bind its result.

For a passed required B03 binding, inspect the completed native 15k result and supplemental 100k result, including `storage.largest_fact_bytes`, configured journal limits, retained proof/payload availability and exact numerical comparison. Nonzero object-byte counters alone are not a full-proof integrity check. Existing domain tests separately preserve reviewed KEP2 missing/status semantics; a controlled count-shape benchmark does not establish a new publisher universe. One sample at each heavy size establishes the observed size/success/bounded-cost result, not a latency percentile or universal growth law.

The completed [independent 100k report](verification/xlsx-required-prefix-100000.json), SHA-256 `c62855fb12e5c48ddd6376faa129774b9e3dd67c98b9cbd9bb633eff1c0239a6`, passes with unchanged source/build/defaults: 130.543 seconds, peak RSS 434,913,280 bytes, a 2,178,391-byte XLSX and exact readback of all 100,000 rows/400,000 cells. It reads and fingerprints all four exact accepted payloads, totaling 23,918,204 decoded bytes; the largest canonical fact is 1,619 bytes against the unchanged 16,384-byte bound. All five product-row counts are zero. The full-payload query budget is the existing 512 MiB journal value-read ceiling, separately disclosed from the unchanged managed 4 MiB proof limit. The native 15k full managed/delivery route also passes, with 60,000 exact cells and a 1,628-byte largest fact. The two results therefore satisfy the literal required prefix. The original optional 100k managed attempt still ends in an unknown evidence-budget assessment followed by `product.candidate_unqualified`, and remains refused.

## 3. PL-B05: legitimate negative qualification is not positive completion

The specification adds an explicit paragraph after the load table: when 10k members cannot be admitted under default proof/plan-object caps, retain the native failed/refused attempted-positive result, record negative qualification and zero partial state, and do not silently substitute enlarged limits. This is stronger than an inference from the word “bounded.”

The frozen fixture records `ProductLimits()` before constructing the finite contract. Its 10k attempt exceeds the unchanged `max_members=1000` declaration limit. The exception classifier recognizes the exact typed contract refusal together with the recorded numerical limit. It then records all five managed-row counters and explicitly checks zero managed partial state. Requirements are constructed before content acceptance, so this particular refusal does not require pretending earlier source work was rolled back.

A legitimate reviewed negative binding must verify the actual native requested size, recorded default profile, typed error, explicit declared-limit explanation, unchanged source/harness and zero edition/slot/transition/delivery-intent/delivery-outcome counters. A random failure, timeout, malformed contract or unrelated unknown qualification is not that evidence. The literal native case outcome stays unchanged, and the original case-derived report should remain incomplete for its attempted-positive scope.

### 3.1 Observed 1,000 and 10,000 limits

The row's “within admitted limits” qualifier applies alongside its explicit “typed refusal when budget exhausted” criterion. It does not promise that a contract at the maximum member count fits every independent proof/read budget. Therefore the actual 1,000-member evidence-budget refusal is also a legitimate negative qualification of the exhausted resource boundary. The 10k paragraph makes the corresponding declaration-cap interpretation explicit. Neither interpretation changes a raw attempted-positive status to completed.

This review read the original [100-member worker](verification/product-scale.samples/managed-members-100.current.measured.0.json), [1,000-member worker](verification/product-scale.samples/managed-members-1000.current.measured.0.json) and [10,000-member worker](verification/product-scale.samples/managed-members-10000.current.measured.0.json). Their source-before/source-after hashes equal the final `4024ffc4…` freeze, their build and b5e30a54 commit are exact, and their recorded operating configurations match the small completed cases.

| Requested members | Native observed boundary | Required interpretation |
| --- | --- | --- |
| 1 and 10 | Five measured completed workers each, plus separate warmups; assembly, qualification, seal and publication succeeded. | Positive managed qualification for these controlled scopes. |
| 100 | One completed worker, including all 100 bindings, assembly, qualification, seal and publication. | Positive managed qualification at this observed size; one sample is not a latency distribution. |
| 1,000 | All 1,000 bindings and assembly succeeded. `command.product.qualify` then failed with `evidence.page_limit`; the native worker is `bounded_refusal` under unchanged 4 MiB proof / 10k scan limits. No seal or publication call ran. | Scoped negative qualification of the recorded evidence budget. All five product-row dimensions are zero; accepted prefix facts and retained objects remain real. The raw report lacks the exact rejected sub-read/body-size context, so no such measurement is inferred. |
| 10,000 | `product.contract_invalid` at declaration admission, with recorded `max_members=1000`, zero Action calls and explicit `zero_managed_partial_state=true`. | Scoped negative qualification of the default member bound. No content/assembly/qualification work occurred; do not describe it as a 10k managed build. |

The 1,000-member attempt took 122.669 seconds, with peak RSS 162,697,216 bytes and live profile size 92,633,903 bytes. It retained 1,009 accepted uses and 36,353,254 proof-object bytes from completed work, while edition, slot, transition, delivery-intent and delivery-outcome counts remained zero. Thus “zero managed partial state” does not mean an empty database or rollback of earlier accepted source/candidate work. The 10k refusal took 4.141 seconds; it has zero accepted uses, zero proof objects and zero managed rows, with ordinary initialized profile storage still present.

### 3.2 Comparable prefix growth and endpoint limits

The same binding and assembly phases completed at 1/10/100/1,000 members. This review checked all five measured small workers and both larger workers; the following phase counters match every applicable sample and their configurations are identical.

| Actual common-prefix counter | 1 | 10 | 100 | 1,000 |
| --- | ---: | ---: | ---: | ---: |
| Binding accepted commits | 1 | 10 | 100 | 1,000 |
| Binding prepared values | 3 | 30 | 300 | 3,000 |
| Binding journal-record encodes | 7 | 70 | 700 | 7,000 |
| Binding SQLite statements | 465 | 4,650 | 46,500 | 465,000 |
| Assembly SQLite statements | 527 | 1,040 | 6,170 | 57,470 |
| Assembly semantic-fingerprint calls | 370 | 1,585 | 13,735 | 135,235 |

These observed counters are affine at the four tested sizes: binding commits N, values 3N, record encodes 7N and SQLite statements 465N; assembly SQLite statements 57N+470 and fingerprints 135N+235. Counts are actual instrumented calls, not substitutes for byte sizes or isolated runtime attribution. They establish the comparable completed-prefix growth and do not claim a completed 1,000-member qualification/seal suffix.

| Terminal canonical metadata | 1, completed | 10, completed | 100, completed | 1,000, refused after assembly |
| --- | ---: | ---: | ---: | ---: |
| Accepted uses | 14 | 23 | 113 | 1,009 |
| Dependency edges | 23 | 77 | 617 | 6,010 |
| Basis uses | 58 | 274 | 2,434 | 18,023 |
| Canonical records | 66 | 129 | 759 | 7,043 |
| Objects | 141 | 260 | 1,363 | 12,153 |
| Logical canonical record bytes | 55,607 | 107,756 | 629,576 | 5,839,508 |
| Proof-object bytes | 283,683 | 707,636–707,816 | 4,280,721 | 36,353,254 |
| Logical ledger page bytes | 475,136 | 872,448–888,832 | 4,816,896 | 38,330,368 |

For the completed 1/10/100 pipelines, accepted uses, edges, basis uses and canonical records follow N+13, 6N+17, 24N+34 and 7N+59 respectively. The 1,000-member snapshot has fewer suffix phases and is explicitly labeled. Its values document real bounded prefix storage; they must not be presented as storage for an unobserved completed 1,000-member edition. Logical ledger pages, proof objects and physical database/WAL remain separate accounting dimensions. These finite observations support a bounded, non-quadratic metadata conclusion for the observed routes, not an asymptotic guarantee for arbitrary contracts or publisher data.

Recommended B05 disposition: preserve positive scopes at 1/10/100, record the two exact negative boundaries, and bind the actual common-prefix/terminal metadata analysis in a separate reviewed source-bound decision. The criterion can pass on that combined finite positive/negative scope once the derived record verifies the native hashes and all stated checks. The original 1,000/10,000 case reports remain `bounded_refusal`; no cost acceptance follows. This reasoning does not apply to the different 1,000/4,000 **source-use** timeouts in B04, which lack surviving worker metrics and canonical state and remain incomplete.

That derived gate is now observed: [product-membership-scope.json](verification/product-membership-scope.json), SHA-256 `35348efe9216e91fcd9463c52ab6242cc591d9594b3463ce97bfd9426dfd5458`, passes 423 checks using [derive_membership_scope.py](derive_membership_scope.py). It binds fifteen original worker artifacts (thirteen measured and two warmups), exact per-case/matrix hashes, frozen source/build/harness identities, the full reviewed requirement map, identical operating configurations and unchanged product limits. It checks every relevant call outcome, the absent 1,000-member seal/publication suffix, all zero managed counters for both negatives, and all common-prefix formulas above. Its `status=passed` applies only to the explicitly reviewed combined positive/negative scope; the original case-derived 1,000/10,000 attempted-positive reports remain incomplete. Q61/I22 may use this finite fact-size/normalized-growth scope alongside their separate projection and root-integrity witnesses.

## 4. PL-B07: original binding capture and qualified refresh supplement

The frozen fixture adds an ordinary `MapCall` of `command.product.bind`, `window=4`, with 58/93/197 independent role keys. It counts attempts and observed active bindings, preserves each exact selected content/representation occurrence and executes independent composition afterward. Inspect the actual `observed_peak_active_bindings`; a declared window alone does not prove concurrent execution.

The scientific content is created once as a literal controlled `SourceDataset` and accepted by `command.observations.validate`. One View, renderer invocation and physical retention precede the map. Every mapped task then binds that same accepted content and representation. There is no request/fetch/intake/interpretation branch or measured acquisition-reuse boundary. The fixture honestly labels its scope as independent binding with shared formation/retention.

It therefore supports count-shaped binding/composition cost and coverage, but not the complete literal **finite refresh shape / reused physical acquisitions** requirement. Existing functional source-refresh tests may support the mechanism; they do not supply native refresh cost at these three measured sizes. Closing this scope needs a separate qualification-only probe using an actual controlled acquisition and ordinary independent processing/selection/render/retain branches, with bounded parallelism, exact expected keys and measured physical reuse. No real publisher certification is required for this synthetic shape, and no existing failed or incomplete scale outcome should be rewritten.

That separate scope is now executed and passed in [refresh-shapes-finite.json](verification/refresh-shapes-finite.json), SHA-256 `57b53a2438b9c941e081ca9e7280a6c3a648ea3b3e68de0558e328147ed5e289`. Section 8 records its ordinary finite graph, exact checks, resources and earlier retained failures. The new witness qualifies actual acquisition/processing at the three requested sizes; it does not retroactively expand the earlier binding-only native fixture or establish unrestricted dynamic-map field projection.

## 5. PL-B12: large mixed delivery, durable reconciliation and bounded projection

The final core capture has one warmup and five completed measured `delivery-lost-ack-10` samples. Their source and harness hashes match the final freeze and every referenced raw sample hash verifies. The representative sample executes ten actual copies, injects a lost acknowledgement after a real conditional write, records an unknown aggregate and protected pending root, reconciles the exact unknown member, then confirms the aggregate and reads back all destinations. Its reconciliation instrumentation shows one 245-byte read and no second staged write for that member. The initial operation's native diagnostic remains `internal.error` in this controlled injected-loss fixture; it is not rewritten into a different observed code.

The fixture does not establish a delivery near an explicitly chosen large admitted envelope. Its final `reads` concern product metadata/history/availability; the `manifest_view_truncated` flag belongs to that product manifest, not a bounded projection of the large delivery result or diagnostic set. The benchmark stores a small diagnostic-code tuple and does not drive an independent delivery/diagnostic byte/item limit.

The completed ten-member mechanics remain positive evidence for that smaller scope. The larger criterion is now exercised by a separately declared 100-member local probe with explicit query/projection limits. The requirement has no prescribed member count; the qualification applies to this actual finite envelope and supplies no production SLA or unmeasured 10,000-member delivery claim.

The first [100-member native report](verification/large-delivery.json), SHA-256 `ec1b45098b61e5797d812f591450682891928a515644025e791e2426225f8ce4`, supplies a real partial scope under the unchanged limits. It retains 211 true checks, 100 initial physical copies, 99 confirmed members and one unknown member, a protected pending root, a deferred marker, bounded projections and a completed durable reopen. The 180-second envelope interrupts the subsequent reopened-delivery read. Its `finally` assertion proves unchanged canonical state across that interrupted read; it does not prove a returned record or its equality. Exact reconciliation and final destination readback remain unexecuted in that attempt. Its original `outcome=timed_out` and `status=incomplete` remain byte-for-byte unchanged. The separate successful observation below completes the missing scope without relabeling the earlier capture; the startup authoring attempt is also retained.

### 5.1 Completed 100-member supplement

The [600-second-envelope native summary](verification/large-delivery-600s.json), SHA-256 `2bd610d22ee79c5b5e083d060cd4c59ca1146ff8de7cf587259ddd4b5982ed23`, and its exact [raw worker](verification/large-delivery-600s.sample.json), SHA-256 `1a0eead4cd9276376030538d21f0d58ab4b53a40928e7791b511621c72a138a6`, pass all 416 checks. Source, build, helper, default operating profile and product/delivery limits remain unchanged. The one fresh observation completes in 246.663 seconds with peak RSS 124,985,344 bytes; the capture does not reach its declared deadline.

The initial delivery performs all 100 real member copies. A controlled lost acknowledgement leaves exactly 99 confirmed and one unknown member, preserving the pending root and deferring the marker. Durable reopen returns the same pending delivery. Exact reconciliation resolves the original unknown effect, and aggregation confirms all 100 independently expected members before marker completion. All final coverage counts are exact: required/observed/satisfied 100, with zero missing, conflicted, unexpected, unobserved or unsatisfied alternatives.

| Native observation | Result |
| --- | --- |
| Initial large delivery | 149.226 s |
| Durable reopen | 1.674 s |
| Exact member reconciliation | 0.530 s |
| Exact aggregation | 15.728 s |
| Exact replay | 29.778 s; zero added physical copies |
| Physical copies across the complete sample | 100 member destinations, once each, plus one deferred marker |
| Full member readback | All 100 hashes match; 24,500 member bytes |
| Full marker readback | 98,022 bytes; exact hash and binding verified |
| Canonical delivery-page read | 605,248 bytes; two scanned records |

Intent, unknown-receipt and confirmed-receipt projections each traverse all 100 members in fifteen pages, with at most seven members and an 8,192-byte ceiling per page. The actual result and diagnostic projections have independent bounds; a 128-byte diagnostic projection explicitly reports truncation. Tiny-bound refusals and read-only canonical-state checks remain present in the native evidence. Thus the supplement directly establishes the bounded delivery/result/diagnostic scope that the earlier ten-member performance case did not measure.

Recommended B12 disposition: **passed for this exact 100-member local delivery/reconciliation/projection scope**. The fixture shares one exact eight-row CSV representation across 100 independently declared member keys and destinations. It establishes neither 100 distinct scientific datasets nor a real network/disk outage. There is one fresh observation, without latency/throughput distribution, production SLA or cost acceptance. The original 180-second timeout remains an incomplete observation of its own shorter envelope.

## 6. PL-B14: the finite recovery clause is observed

The final [product core report](verification/product-core.json), SHA-256 `0531c3e7c32dd9d24c24730ecd45d4bb652a3b6060da767305d56358a8d4f8b5`, contains one warmup and five completed measured `recovery-pending-delivery` samples. This review verified their original raw hashes and exact unchanged source/harness bindings. Every measured restored profile contains one edition, one slot, one publication transition, one pending delivery intent and zero delivery outcomes.

The fixture exports the real profile, validates the recovery package, closes the original writable profile and performs fenced restore. It asserts the exact publication token, the still-pending delivery without a receipt and the absence of an invented destination write. Canonical verification also checks product/effect/dependency consistency under the selected recovery limits. The finite one-transition history is real; it is not a large correction/supersession history.

| Measured recovery item | Median | Observed range |
| --- | ---: | ---: |
| Export | 762.755 ms | 733.992–793.449 ms |
| Verification | 368.057 ms | 324.195–403.971 ms |
| Restore | 1,749.777 ms | 1,695.826–1,848.560 ms |
| Recovery package size | 1,178,191 bytes | 1,178,191–1,182,287 bytes |

The default `RecoveryLimits` are finite: 1,000,000 files, 64 GiB aggregate and per-file bounds, 256 MiB index and 4 MiB manifest bounds. The measured package is about 1.18 MB. This positive case exercises actual closure verification within those bounds, not boundary exhaustion. A larger/history-heavy recovery package, native SORS performance, corruption limits and suffix workloads have their own criteria/evidence. They are not required to manufacture a 1,000-edition lower bound for this specific B14 row.

Recommended decision: **passed for this exact finite recovery measurement**, with the stated scope limits and separate cost review. It does not authorize release or accept a flagged recovery cost.

## 7. Native evidence and decision handling

- Keep original `product-core.json`, `product-scale.json` and all raw worker outcomes unchanged. A valid capture may contain a refused workload.
- Case evidence can show completion for one case even when another case makes its parent matrix incomplete. Capture-integrity status establishes hashes/source/counts, not completion of every intended workload.
- Bind current raw workers directly to the selected freeze source hash and build identity, in addition to the matrix's variant declaration. Work helper review identified and corrected that explicit binding before use.
- Negative B05 qualification and the independent B03 required-prefix result require separate reviewed scope bindings. They do not turn their original attempted-positive cases into completed cases.
- Preserve the 27 new and five inherited paired-comparison flags, plus the separately observed core one-shot ledger entry, until an explicit owner decision. The combined 33 entries contain overlapping storage observations; they are not 33 independent causal regressions. This review grants no scientific or cost waiver.

## 8. Supplemental B07: actual acquisition and bounded independent branches

The requested stronger shape is feasible using supported existing Actions and a Work-only graph overlay. The input can remain small: one controlled M2 workbook with 197 distinct monthly dates and one value per date. This is a declared synthetic source-shaped fixture, not a publisher completeness or historical-truth claim. Use 58, 93 and 197 independently declared date members in separate fresh profiles; the same 197-date source can support each subset.

### 8.1 Exact supported route

1. Open a default `LocalProfile` with the standard domain catalog, a counted local `FixtureHTTP` transport and the normal filestore. The frozen product benchmark's `Fixture` constructor uses an empty domain catalog, so reuse its measurement/storage/phase helpers rather than that constructor. Do not edit the frozen helper.
2. Before any result exists, declare the exact selected date keys, their `ObservationQuery(periods=(date,))` values, CSV profile and output destinations. Construct the independent finite expectation from those keys. The expected set must not be derived from successful branch outcomes.
3. Use the already supported graph in `tests.product_domain_fixtures.extract`: `command.request.prepare` → `command.material.fetch` → `command.material.inspect` → `command.material.identify` → `operation.series.extract_workbook`, with target `cbr.monetary_statistics.monetary_agg`. It carries the actual request/evidence/inspection edges together through domain decoding, interpretation and validation. Count the real local transport exchange; a literal `SourceDataset` is not substituted for acquisition.
4. Verify the acquired/validated source has the declared dates and exact controlled values, and retain its exact accepted reference. The domain parser normalizes the date columns to ISO `period` values; the query uses that actual supported representation. Preserve its native assessment and source evidence without strengthening them.
5. Add a Work-only Operation with two steps: `command.observations.select` on the exact accepted source and concrete date query, followed by `operation.product.member` on that selection. The latter runs ordinary View preparation, CSV rendering, physical retention and exact logical binding. Wrap the Operation in an ordinary Scenario with required completion. No custom execution or scientific handler is introduced.
6. Invoke N concrete Scenario calls through a finite Work-only Cascade. Each call receives separately resolved query/key/destination inputs. Branch i depends on branch i−4, forming four ordinary scheduling lanes under the unchanged four-worker engine. These dependencies are an explicit part of the measured fixture shape; the witness makes no unrestricted Map claim. Each branch selects a distinct nonempty date/value and creates a distinct content/representation occurrence from the one exact acquired source.
7. Collect every required member with `CollectCall`, and compare its exact key, selected date/value, retained byte identity and accepted ancestry with the independent declaration. Evaluate the independently authored finite coverage. The probe does not request managed assembly/seal/publication; those are not necessary to establish the actual acquisition and independent processing shape.

The normal source graph is also exercised by the domain product tests. The generic observation selector and product-member operation are current public Actions. The final finite graph passes catalog and plan preparation at all three sizes: 291/466/986 tasks and 523/838/1,774 scopes, respectively. That preparation uses an empty unaccepted input solely to check authoring; it grants no scientific authority. The native run obtains its real accepted input through the acquisition path above. Earlier failed Work authoring attempts remain separate artifacts below.

### 8.2 Required observations and acceptance conditions

| Observation | Required check |
| --- | --- |
| Physical acquisition reuse | One actual local exchange and one acquired byte identity per fresh sample; the count remains unchanged throughout all member branches. Every selected member's accepted ancestry reaches that same acquired source occurrence. |
| Independent work | Exactly N nonempty selection results with distinct selected date/value identities; actual branch View/render/retain/bind work, not only N renamed roles for one representation. |
| Parallel execution | Record actual active ordinary-command/branch work and its peak under the default four-worker engine and four finite scheduling lanes. A declared bound alone does not qualify parallelism. Do not insert artificial sleeps to manufacture overlap. |
| Exact coverage | N independently expected keys, N successful member outcomes, no duplicate/unexpected key and no omitted required branch. Inspect each retained representation against its selected row. |
| Resource scope | Record unchanged execution/product/journal limits, phases, physical HTTP/file calls, logical rows/proof bytes, physical database/WAL, RSS and native outcomes. Keep Python allocation fields null if tracing is disabled. |
| Durable provenance | Record exact accepted source and member references and the catalog overlay identity. No direct journal append, synthetic qualification claim or inherited authority from equal bytes is permitted. |
| Honest stopping | A plan, proof, object or runtime bound produces an explicit refusal/incomplete result. Do not increase limits inside the same capture. An optional later managed failure does not erase the actual refresh prefix, and it does not become a positive managed result. |

The 197-member route expands to approximately 985 ordinary selection/view/render/retain/bind command executions, plus the single acquisition/interpretation chain and finite graph wrappers. This fits beneath the declared 10,000-node default numerically, but exact plan-byte, accepted-value, proof and storage admission still need actual evaluation. The single shared source avoids acquiring 197 duplicate workbooks; separate scientific selections and representations remain real work.

### 8.3 Scheduling estimate and remaining gaps

Use one fresh measured worker per shape, no warmup, with the same explicit 600-second worker envelope as the frozen scale matrix. This is a structural/size qualification, not a repeated latency comparison. The original **2–8 minute** planning estimate for all three shapes was based on small managed phases; it was not a measured result or success promise. The final three worker end-to-end measurements sum to 640.798 seconds, excluding parent coordination overhead. Section 8.6 replaces the estimate with actual observations. Keep native partial reports on timeout.

Before a quiet execution slot, bind the Work probe hash and the frozen implementation/build/harness identities, resolve the selected catalog and finite graph, and preserve the original binding-only benchmark separately. After execution, the release coordinator must review actual concurrency, reuse, exact coverage and resource outcomes. Any unsuccessful larger scope remains incomplete. Neither this plan nor a successful synthetic result supplies real 197-DBF acquisition, publisher-wide source coverage or cost acceptance.

### 8.4 Native probe and reproduction command

The qualification-only helper [qualify_refresh_shapes_finite.py](qualify_refresh_shapes_finite.py), SHA-256 `08b80abc5eb64533947faa541bdefc8be5b7bd9d6df20e1666c35c6175c56cc1`, uses the supported finite route above without changing frozen source, tests, scripts or examples. The [preparation report](verification/refresh-shapes-finite-preparation.json) records the successful authoring gate. The fresh serial native attempt has completed in the coordinator's exclusive slot: all three workers and the parent report pass capture integrity, measurement validity and the declared required scope. Each source-before/source-after hash equals the final `4024ffc4…` freeze; the build, original frozen harness, supplemental helper and selected freeze bytes remain unchanged.

From the repository root, using the selected dependency-complete interpreter:

```bash
python _mw/epochs-001-strategy-box-development/work/release-0-33/wave-v/qualify_refresh_shapes_finite.py \
  --repository . \
  --freeze _mw/epochs-001-strategy-box-development/work/release-0-33/wave-v/verification/source-freeze.json \
  --output _mw/epochs-001-strategy-box-development/work/release-0-33/wave-v/verification/refresh-shapes-finite.json
```

The parent launches three serial fresh workers and preserves each raw report, command, return code and bounded terminal output. Each has a 600-second deadline and 30-second settlement grace. If termination leaves no worker report, the native record explicitly contains only parent-level termination accounting; it asserts no worker metrics, source-after value or zero partial state.

For each completed worker, the exact implementation source, commit, build and frozen benchmark/helper hashes bind the original source freeze, including its lossless full evidence. Source/build/harness and the Work probe are checked before and after the sample. The report separates `capture_integrity_status`, `measurement_status` and required-scope `status`. A truthful captured refusal can have valid capture integrity while its measurement and required scope remain incomplete.

Actual delegate overlap is measured for selection, View, render, physical retention and member binding. The declared window is four; passing requires a measured peak from two through four, no active calls after the run, and exactly N calls at every branch stage. A peak of zero or one remains unqualified for parallelism; a peak above four fails the bounded-work condition. No artificial delay or barrier is inserted.

Full readback has an explicit per-value 4 MiB and aggregate 64 MiB ceiling. Every selected accepted body, exact representation and retained CSV is checked, alongside the exact common source dependency and all independently declared date/value cells. These are query bounds only; they do not enlarge the default operating profile or managed product proof limits. The probe requests no managed edition, publication or delivery and asserts zero rows in all five corresponding dimensions.

### 8.5 Preserved earlier authoring failures

The original [helper](qualify_refresh_shapes.py), SHA-256 `55e234468e2942cb1cea0b33edf757c5b6aacf435d3412543a2ffbcda43f1b47`, and [native parent report](verification/product-refresh-shapes.json) remain unchanged. All three workers fail catalog admission with `graph.invalid_kind`: direct command composition was incorrectly placed inside Scenario. No source-acquisition or refresh phase ran in that attempt.

The second [helper](qualify_refresh_shapes_corrected.py), SHA-256 `45413e7d0906a1b8f353b1eb2e51a84c4c29e9d6c27a64a4510f8ca384111894`, and [native parent report](verification/refresh-shapes.json) also remain unchanged. Its Operation/Scenario layering passes catalog admission and its actual controlled acquisition succeeds. Preparation of the dynamic member map then fails because the Work graph tries to project `query` from `TemplateInput` before instantiation. The actual branch-stage counters remain empty with peak zero. The finite third graph avoids that unsupported mapped projection through concrete branch inputs; it does not change the compiler or claim that the earlier failed paths now pass.

### 8.6 Final native finite-refresh observations

| Members | End-to-end | Peak RSS, bytes | Calls in each of five branch stages | Peak active delegates | Decoded full-readback bytes |
| --- | ---: | ---: | ---: | ---: | ---: |
| 58 | 95.021 s | 168,919,040 | 58 | 4 | 4,221,925 |
| 93 | 156.662 s | 225,984,512 | 93 | 4 | 6,613,230 |
| 197 | 389.115 s | 559,697,920 | 197 | 4 | 13,719,703 |

Every case performs exactly one real controlled HTTP exchange, both before and after the branch work. Expected, required, observed and satisfied members equal N; missing, conflicted, unexpected, unobserved and unsatisfied-alternative counts are zero. Selection, View, render, physical retention and exact binding each execute N times. All active delegate counts return to zero. Each selected accepted body has the expected one date/value and a direct exact dependency on the common acquired source; each retained CSV matches its exact accepted representation and every selected cell. All five edition/slot/transition/delivery-intent/delivery-outcome counts remain zero because the witness requests no managed publication.

| Members | Canonical records | Logical record bytes | Logical ledger page bytes | Physical ledger DB bytes | Live WAL bytes | Proof-object bytes | Total live profile bytes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 58 | 1,727 | 1,839,776 | 8,765,440 | 8,638,464 | 4,544,392 | 15,026,386 | 29,156,165 |
| 93 | 2,742 | 2,924,251 | 13,869,056 | 13,656,064 | 4,507,312 | 23,973,720 | 43,397,374 |
| 197 | 5,758 | 6,146,692 | 28,925,952 | 28,762,112 | 4,569,112 | 50,581,861 | 86,125,151 |

The largest canonical fact is 1,642 bytes in each case. Logical rows/record bytes, logical database pages, physical database/WAL, proof objects and total profile storage are different accounting views; they must not be summed as independent costs. RSS is the native worker peak, not the retained-value budget or a production memory SLA. One fresh sample per size, no warmup and no allocation tracing are recorded. The 600-second worker envelope and 30-second settlement grace are unchanged; no deadline is reached in this final attempt.

Recommended B07 disposition: **passed for the exact controlled finite refresh shape**, with the literal source/build/harness and helper identity bound through `supplemental_harness.path` and `supplemental_harness.sha256` in the parent report. This confirms finite branch work with explicit i−4 scheduling dependencies, not unrestricted map-field projection, a live publisher request, 197 real DBF files, full source completeness, a repeated latency distribution or cost acceptance. The earlier helper failures remain truthful historical outcomes.

## 9. PL-B09: explicit bounded refusal and complete continuation are separate observations

Both final source-bound native probes pass the literal B09 criterion. The [fanout report](verification/impact-fanout-10000.json), SHA-256 `3e0c21429ab8c406f34e02dbc8321003f0da79af5f5ae0aebd5697bba7b760a5`, observes 10,000 of 10,001 expected nodes, `complete=false`, `outcome=bounded_refusal` and `reason=continuation_limit`. It supplies no cursor. The exact proof/result volume is 3,898,329 bytes; total probe time is 35.842518 seconds and peak RSS is 175,380 KiB. This qualifies the deliberate bounded negative, not complete fanout traversal.

The [depth report](verification/impact-depth-1000.json), SHA-256 `3a6f7dc6a0315dfad32ab0071e085469d7b91d84d0a6edc9c2fbab4195e1e9ec`, observes all 1,001 expected nodes in a full query (408,609 proof/result bytes). A separate query at a 128-node page limit completes through eight pages, with 489,361 aggregate proof/result bytes. The harness asserts no duplicate or out-of-scope reference and exact completion. Total probe time is 4.614203 seconds, peak RSS 59,328 KiB. The literal criterion explicitly requires bounded incomplete/continuation and no false full traversal; the fanout negative and depth continuation satisfy distinct parts of that requirement.

Both reports record source digest `4024ffc43a429948dcdb53ae812923d8a008a8a9950a17cfb643743bb2b35333`, the frozen 0.33.0 implementation identity and benchmark script SHA-256 `6e503de9ea39fd6dfa2a79a758d30d471e4712ef559059ee272c0224dac6442e`. They use a qualified SDK seed/change with claimless trusted-writer graph nodes and explicitly disabled source-state projection. The existing frozen structural harness declares finite MemoryJournal limits and a 64 MiB impact query-byte bound; it is separate from a default persistent LocalProfile. One fresh sample, zero warmups and disabled allocation tracing are explicit. The times include graph setup. No publisher science, real external effect, persistent operating-profile latency, product-endpoint SLA or cost acceptance follows.
