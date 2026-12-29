# RESE-012. Quality, testing and release readiness in Stratbox

**29 December 2026 · Research · Statistical qualification, consumer contracts, revision history, publication and recovery · Examined main commit `d5c7d7690b09e20a74acaa7d4568b2ad74aa711e`**

**Recommendation for review.** Qualify a specific use of a result. State the expected population and answer before running the producer, exercise the first consumer that needs the promised property, then change one fact that should reverse its decision. Add a cold reader, an independent recipient or a recovery trial when the promise extends that far. Keep separate decisions for accepting a code change, distributing a library and replacing a statistical release. The evidence below supports bounded uses. It leaves several stronger claims open.

**Observed locally.** A tenfold error survived an integration test across calculation routes. A national book lost half its required cells under a fixed two-series request while reporting complete coverage of the remaining series. Two forecasts with the same January cutoff reproduced 110 and 132. An unchanged notification status accompanied either one or two calls to the channel. The experiments distinguish native behavior, diagnostic interventions, a public workbook check and proposed acceptance rules. They make no change to the library or its release policy.

## Contents

1. **The decision a test must support** — Specify the user, obligation and evidence required for a stronger claim.
2. **What the catalogue and verification reports measure** — Compare discovery, executable bindings, reviewed cases and the limits of assertion reports.
3. **Which failures share a cause** — Reconcile overlapping observations, isolate the first failing check and identify assertions that never ran.
4. **From an investment headline to a quarterly cell** — Test scale, calendar, coverage notes, revision identity and two register dates.
5. **How a valid worksheet loses its consumer** — Check native origin, physical storage, typed reopening and a full published workbook.
6. **When several calculations agree on the wrong answer** — Test an office density multiplier and the evidence behind a reconstructed zero.
7. **What a forecast knew at the cutoff** — Distinguish history, recalculation and replay using equal and unequal revisions.
8. **Which four books belong together** — Specify completeness independently, recompute hidden inputs and substitute one member.
9. **How a receiver determines the next action** — Stop a writer, lose a reply, restore partial state and count effects.
10. **How to select tests for a change** — Compare alternatives, replay past changes, segment the corpus and define separate release decisions.
11. **Conclusions for later synthesis** — Identify the scope, counterexample, user consequence and destination of each finding.
12. **External evidence** — Locate the independent methodological claims used in the analysis.

## 1. The decision a test must support

### 1.1 A small claim can have a small test

An analyst who supplies two comparable cumulative flows needs the two amounts, their units, interval bounds, common population, method and evidence references. A direct calculation and a check against subtraction in base units suffice for that question. A promise that a colleague can quote the result next month adds a different obligation. The colleague must be able to recover the selected revisions and distinguish them from a correction. A promise of delivery adds a recipient, an agreed level of acknowledgement and the history of the attempt.

A useful test record states **who will do what with which result, under which conditions, and what observation would make that use unsafe**. Fix the intended set of obligations before counting successes. For each required coordinate record the observed value or gap, the comparison basis, the first unmet condition and the dependent claims left untested. Keep exceptions explicit, dated and scoped. This can be a short assertion next to a fixture. A distributed release needs retained evidence available to the next reader.

| Code | Claim | Smallest useful positive witness | Counterexample that distinguishes the next claim |
|---|---|---|---|
| R1 | Discoverable | Exact target, role, binding and applicable inputs can be located | A method resolves yet rejects its producer's native table |
| R2 | Executable on a specimen | Run the method on a named input. Check value, units, status and source coordinate | A tiny table fits the traversal budget. The published one exceeds it |
| R3 | Consumable | The actual next action accepts valid evidence and rejects a minimally wrong case for the intended reason | A direct alignment function bypasses preparation |
| R4 | Supported on stated material | Independently read a pinned edition or set of editions. Compare all promised coordinates and statuses | One successful edition says little about an older layout or a definition break |
| R5 | Recoverable | A clean reader recovers the requested scope with only the allowed retained inputs | A CSV is readable but the typed projection fails |
| R6 | Suitable for release | An independent expected set, numerical controls, approved omissions and complete member binding agree | A self-consistent book and its own digest come from a different calculation |
| R7 | Operable on a named host | A second process can decide what is visible, which action remains and what can be repeated after interruption | A restored queue has forgotten the previous attempt |

These claims form a set of obligations. A point query may need R2 and R4 while having no delivery obligation. R7 on a test receiver confers no authority over R4. In particular, a passing negative test can support a refusal under R3 while leaving the positive route open.

### 1.2 Preserve the first difference and the downstream cost

For each case retain the requested use, input and revision, profile, expected predicate, observed stage, actual diagnostic, assertion outcome and evidence available after close. Distinguish **passed**, **contradicted**, **blocked upstream**, **skipped for missing material**, **outside declared scope** and **unexamined**. A refusal can be the expected result. A test that asked for a specific refusal but caught an earlier exception has yet to reach its predicate.

For comparing runs, count executions by exact test node and configuration. Count repeated failure mechanisms only after matching the contract, failing predicate and a discriminating control. Count affected user obligations from a separate request list. One fixture can fail twice in succession. Fifteen test nodes can expose one disagreement. A single incorrect denominator can affect every period in a release.

The statistical side of this rule is coherence across frequencies, geographies and changed populations [S1]. On the engineering side the question is what defect a check detects. Even empirical comparisons of test coverage and fault detection depend on suite size and subject programs [S2]. The local interventions below measure the difference directly for particular Stratbox claims.

## 2. What the catalogue and verification reports measure

### 2.1 Three denominators answer three questions

The public action catalogue contains **111 commands, 69 operations, nine scenarios and three cascades**. The domain inventory contains 98 series and 11 feeds, 21 domain calculations and 12 domain products. One cross-domain calculation and two neutral products are registered separately. Of the 98 series, 97 declare alignment and 42 declare standardisation. The following counts are from `catalog_snapshot()`, `load_domains()` and two independently generated reports at the examined commit.

| Code | Domain | Series / feeds | Series with alignment / standardisation | Domain readiness rows | Series cells in the release matrix | Strongest relevant local evidence and limit |
|---|---|---:|---:|---:|---:|---|
| CBR | Bank of Russia | 65 / 1 | 65 / 40 | 915 | 786 | Published issuance cells and controlled worksheet consumers. Typed reopening and managed alignment have separate blockers |
| FNS | Registers | 2 / 0 | 2 / 2 | 25 | 19 | Two retained register groups reproduce dates and values. The shared-work comparison fails at request construction |
| MIN | Fiscal publications | 13 / 0 | 13 / 0 | 109 | 65 | Controlled interval, stock, document and unit checks. The reviewed historical set was absent |
| FRG | Survey matrices | 14 / 1 | 14 / 0 | 157 | 70 | Exact caller bindings worked on 14 controlled matrices. Fifteen inferred-route cases stopped. The real edition manifest was absent |
| ROS | Population and economic statistics | 4 / 5 | 3 / 0 | 67 | 25 | Controlled population, temporal and national projection checks. A mapping test stopped on issue identity. The matrix excludes two economic series |
| DOM | Archive index | 0 / 1 | — | 4 | 0 | One synthetic index with 953 entries reduced to one current day |
| JPM | Research index | 0 / 1 | — | 4 | 0 | Offline adapter fixtures in the index suite. Live template and connectivity open |
| MED | Forecast index | 0 / 1 | — | 4 | 0 | Synthetic day advance and lost notification reply with persistent state |
| MOX | Exchange releases | 0 / 1 | — | 5 | 0 | Offline discovery, Markdown readback, correction, export and restart. No numerical records promised |

**The first denominator is a method occurrence.** Run `python scripts/qualification_wave_vi_readiness.py --output-dir "$out/view"` from the repository root with a fresh temporary output directory. With resolution enabled and no supplied evidence the report returned `passed`, source unchanged, **1,290 implemented rows**, all 1,290 controlled verifications `not_run`. This status measures successful generation. The rows include 1,117 series record commands plus 62 publication occurrences on series, 50 feed commands, 43 calculation and 18 product bindings.

**The second denominator is an obligation in a defined review perimeter.** Run the following separately from the ordinary test profile. The second invocation deliberately requests stronger evidence.

```bash
out=$(mktemp -d)
export PYTHONPATH="$PWD/src:$PWD:$PWD/tests" PYTHONDONTWRITEBYTECODE=1
case_id=tests/actions_target/test_capability_evidence.py::test_before_after_scope_and_public_bindings
python -m pytest -q -p no:cacheprovider "$case_id"
STRATBOX_RELEASE_STRICT=1 STRATBOX_RELEASE_MATRIX="$out/matrix.json" \
  python -m pytest -q -p no:cacheprovider --tb=short "$case_id"
```

With `STRATBOX_RELEASE_EVIDENCE` unset, the ordinary test passed. The strict check failed as designed. Of **1,164** cells, **1,153** needed edition evidence, **five** needed a provider and **six** were classified as failed. The five cover two deposit-document entrances and three transcription operations. The six come from two unqualified formula profiles, `cbr.forms.f134.model` and `cbr.forms.f803.model`, each counted for standalone, combined and restart use. These are preassigned dispositions. No six new numerical failures occurred in that check.

The cells comprise 965 series, 61 feed, 63 calculation, 39 product, 24 scenario, nine cascade and three transcription obligations. The scope includes 96 series, eight feeds, 21 calculations including density, 13 products including neutral products, eight scenarios and three cascades. `release_expectations.EXCLUDED` removes two economic series, three feeds, a calculation, a product and a scenario. In particular the matrix cannot certify the economic series used in the investment exercise. The new monitoring feeds contribute five cells, including two for collection and rendering of the exchange release.

**The third denominator is a concrete assertion for a promised use.** A reference to a file is only a way to find possible checks. In the matrix 566 cells refer to the worksheet-edition test file, 146 to the survey file and 96 to the catalogue census. A file's presence says nothing about which edition, consumer and negative control ran. Conversely an independently verified cell can be useful while a broader matrix is open. None of the local diagnostics was entered as a reviewed release attestation.

### 2.2 The most important missing records are at the joins

`domains/readiness._records` enumerates domain-owned groups and publication occurrences. The implementation and subject of an assertion matter when interpreting an empty result. In a default `StrategyBox`, `box.sources.readiness(target, limit=1)` returned a row and cursor for `frg.express.issuance` and `moex.trading_results`. Reusing the cursor with `resolve_methods=True` raised a query mismatch. The same calls on `regional.stationary_offices_per_100k` and `regional_mart` returned zero rows and no cursor, although the neutral records exist. The release matrix separately includes the neutral targets. An empty binding page leaves the consumer question open.

Use the existing projections for their respective purposes. Add a reviewed relation between an exact producer output, the first consumer, the requested use and the evidence of consumption. Store this relation once per distinct condition such as selection profile, carrier, scale or material size that changes admission. Project it into the relevant report. A separate universal status flag would hide the distinction.

### 2.3 What a matching assertion report can prove

I used the unmodified domain JUnit report and `scripts.qualification_wave_vi_readiness.controlled_evidence`. Generate the report with `python -m pytest -q --junitxml="$out/domain.xml" tests/domains_target`. Use `qualification_inventory.source_digest` for both source fields, `catalog_snapshot().identity`, the relative JUnit path and its SHA-256. For each trial set one reviewed binding to `frg.express.issuance` and `command.table.interpret`, supply a distinct nonempty scope, an execution outcome and the exact nodes read by `qualification_wave_ii_traceability.junit_cases`. Project using `readiness_rows`. These were disposable diagnostic inputs, including a deliberately false mapping.

| ID | Input to the report reader | Controlled assertion / execution | Interpretation |
|---|---|---|---|
| V1 | First invalid-layout case in `test_captioned_matrices` with declared refusal | passed / refused | The test checks a non-success. It alone cannot establish that the intended interpreter guard ran |
| V2 | First positive issuance case in the same file | failed / not_run | The underlying action did run and fail. The projection drops execution detail for a failed assertion |
| V3 | Real-edition comparison alone, then together with V1 | skipped / not_run in both | A pass cannot substitute for the skipped node |
| V4 | V1 and an absent node | not_run / not_run | The named set is incomplete |
| V5 | Deliberately assign the first passing fiscal period-label node to this matrix binding | passed / succeeded | Matching report bytes and a reviewed flag do not establish the semantic connection. Publisher verification remained `not_run` in all five rows |

Changing just the stored binding identity or catalogue identity raised a mismatch. A trailing newline added to the JUnit file invalidated its recorded digest. Constructing publisher evidence without material identities also failed. These are effective integrity checks. The caller still owns the reviewed correspondence. A trace of the actual consumer, required operand identities, expected outcome and first refusal would expose V5 and distinguish V1 from an unrelated earlier failure. For critical uses review that trace independently of the test name. Keep the raw assertion and observed execution beside any simplified report.

`test_capability_evidence._attest` already requires distinct native, negative and oracle digests, a linked trace, consumption, separate process identifiers, no restart downloads and equal declared phase results for a positive attestation. That contract is useful for repeatable release cells. A reviewer still has to verify what the oracle measures and which phases actually ran. A method that should only refuse an input needs a separate negative claim.

## 3. Which failures share a cause

### 3.1 Count the execution, the failed predicate and the affected use separately

**Local comparison.** On Linux with CPython 3.12.16 and pytest 9.2.0, five complete target directories and five focused selections gave **3,227 distinct nodes, 3,171 passes, 36 failed assertions or test bodies, three setup errors and 17 skips**. Count by the pair of JUnit class and parameterised test name, excluding 49 repeat passes. Section 10 gives the selectors. This deliberately includes previously troublesome cases. The proportion passing is unsuitable as an estimate for the whole library. Mutations, separate strict mode, historical runs, partial sweeps and diagnostic reruns are outside this count.

For comparison, earlier experimental profiles I–IV (001–004) used `ba5fe951`, V (005) used `10de3f15` and VI (006) used `f226b244`. Their source and test trees matched at `28e98c2d` and `f29479d2` respectively. Profile selection still differed. Their failure / setup counts were 19/0, 6/0, 12/5, 24/0, 2/0 and 10/3. Each included the **same invalid register comparison**. New monitoring work in the examined revision changed the catalogue and its checks. The table pairs earlier observations with fresh results by mechanism. Counts in the third column refer only to the 39 local failures and setup errors.

| ID | Earlier profiles | Local nodes | First distinction on the examined revision | Consequence and discriminating regression |
|---|---|---:|---|---|
| X1 | I–VI | 1 | Reused normalised register goals permit records, originals and external reads under an external-only parent. `goals.read_outside_policy` occurs in request construction | Correct protection. Reset per-goal `read_from=None` for the comparison and retain this negative. The earlier control gave equal facts with three versus two index, asset and extraction calls. Current sibling handoff tests passed |
| X2 | I combined, II–IV also components | 3 | Native bank worksheet fails `source.qualified_use_required` before managed alignment. Missing dataset and partial combined result are downstream symptoms | Verify the two component entrances separately and the joint cold request. See B. A share can remain useful |
| X3 | II–IV | 1 | At zero requested examples, currency reconciliation returns `{"unevaluated": []}` against `{}` after the four residual classifications and unevaluated count checks | Decide the empty-report schema. Assert that separately from currency residuals and preservation of reported numbers |
| X4 | I, IV | 15 | Fourteen economic-period entrances and one weekly case reach the same qualification predicate on inferred rules | Controlled inference is weaker than identified use. Verify explicit authority and a weekly cold reader separately |
| X5 | I, III | 2 | Anchored retention supplies an undeclared parameter. The public symptom is missing outputs or an absent group | Repair and test the caller and declaration together, including refusal before write. See 3.3 |
| X6 | II, III | 1 | Calculated forms survive original-free readback. Workbook rendering then loses coherent outputs. The earlier inner trace identified `qualification.authority_required` | Trace the accepted use at the renderer. Preserve the refusal on unrelated evidence and verify the resulting workbook. Later ports remain untested |
| X7 | III | 1 | Four technical files can be reused offline yet verified inventory reports zero ready for the requested form | Compare feed, series and asset selection before diagnosing data loss. All four physical probes were ready. Changing only the verified selector from `cbr.reporting_forms.f101` to `cbr.reporting_forms.publications` with `asset_id="form-0409101"` returned 4/4. The former filters out the feed target before probing |
| X8 | IV | 1 | Month bounds, raw token, scale and dash succeed before full snapshot equality fails | The earlier inverse recovered the missing measurement heading from annotations. Specify which layer must restore it and compare both rows |
| X9 | IV | 1 | Numeric token, merge, formula and replay succeed. Transcription requests `material` from a physical input | Supply the contracted carrier, keep the wrong-carrier negative, then test transcription precision |
| X10 | III, IV | 1 | A population mapping request names an issue missing from the material. `source.issue_conflict` precedes code comparison | Retain that rejection. The earlier matched 2025 issue restored the eleven-character territorial code. Rerun with matching metadata and leading zeros |
| X11 | IV, V | 1 | Solved content disagrees with its stored identity when bindings are added | Revalidate internal context before projection. A short negative can pass for the same wrong reason. See 6.2 |
| X12 | VI | 6 | Product fixtures assert asset `main` where the request expects `statistics`, `annex3_monthly` or `movement_workbook`. Decoding stops at `source.context_conflict` | Preserve the conflict test. Earlier asset-only correction cleared five cases. The sixth still needed a complete SME specimen |
| X13 | III setup, VI | 1 + 3 setup | The mixed cascade stops at `product.candidate_unqualified`. Three commit and reliance fixtures already have partial assessment with `fns.sme.geography_alias_differs` | Use `complete_sme()` for positive preconditions and a partial control for refusal. Replacing only `SourceHTTP.data` with that response in a fresh run let all four current cases pass. Setup failure alone had left commit and reliance assertions unreached |
| X14 | VI | 1 | The synthetic reconstruction operation replaces inputs with `bundle` while keeping incompatible port declarations. `definition.invalid_transition` occurs before product execution | Rebuild declarations together and repeat baseline and cold product entry. The latter was outside this selection. This is separate from X11 |

Two older count mismatches no longer reproduced. The old expectations were 12 product placements and 106/64/7/2 actions against 14 and 108/66/9/3 observed then. The current placement and catalogue checks passed at 14 and 111/69/9/3. A changed count warrants a membership comparison. Updating the integer alone would say little about the added consumer.

**What can be deduplicated.** In X4 and X5, 17 failed cases reduce to **two independently demonstrated contract disagreements**. The first is a qualification policy, the second is a parameter mismatch. In a fixed list of four positive promises for these two groups, automatic interpretation on all 14 bindings, weekly original-free reuse, managed anchored reopening and named review retaining just the rendition all remain unconfirmed on the unchanged routes. A successful alternative with caller authority discharges a different promise. The fourteen table rows are triage groups. Some have a common earlier cause, others contain successive checks. Treating them as an exact defect count would exceed the evidence.

### 3.2 A qualified refusal can look like a broken parser

For X4 run `test_captioned_matrices` while observing and delegating `SourceRequirement._matches`. The 15 failures shared the rejection of a self-describing matrix under a requirement for identified use. For each `(source, filename)` in `SUPPLIER_NAMES`, give the name an XLSX suffix and obtain the issue text and format from `recognize`. Construct `Material` with that source and metadata fields `issue_id`, `filename` and `format`. For each of the 14 positive series capture the `TableRules` returned by `domains.frank_rg.statistics.resolve` on the controlled workbook. Call `operation.series.extract_workbook` again on the same material from `report(source)`, changing only `parameters={"table_rules": captured}`. All 14 then used `caller_supplied_exact_material_rules` and recovered 25.125 at 10⁶, 30 April 2026 and the dash convention.

A single unit change to points reached `frg.table_geometry_unsupported` on inference and `frg.table_rules_material_conflict` under the old explicit rules. A negative test accepting any error would conflate the two. The supplied rules came from the same resolver, so this experiment isolates the authority distinction. It provides no independent evidence that the inferred rule is scientifically right. Either expose inference with a declared limitation or require a separately reviewed material binding. Do not silently promote one to the other.

### 3.3 A stable operation name did not preserve the neighbouring caller

For X5 trace `core.execution.runner.invocation.prepare_parameters` on `command.readables.open`. The declared input parameter is `use`. The failing managed call supplies `source_id`. The first trace stops at `parameter.unknown`. The current direct reviewer-refusal test still passes. Recreate the following controlled substitutions in disposable copies of the examined source, starting each test process afresh. Use `PYTHONPATH="$copy/src:$PWD" python -m pytest -c /dev/null -p no:cacheprovider tests/integration/space/test_anchored_readables.py` and verify the imported source directory.

| ID | Substitution relative to the current source | Four tests | Earliest result |
|---|---|---|---|
| T1 | None | 2 pass, 2 fail | The managed caller and declaration disagree |
| T2 | Restore only `actions/commands/readables/open.py` from `21f2b746`, before change `cb7431ad` | 2 pass, 2 fail | Earlier catalogue validation now rejects the newer caller's `use` |
| T3 | Also restore `actions/operations/readables/retain.py` and `core/commands/publications.py` from that parent | 3 pass, 1 fail | Managed routes work. Reviewer refusal no longer raises as required |
| T4 | Start from T1, declare `parameter_contracts(("use", "source_id"))` only | 4 pass | Managed reopening and the refusal both work on these cases |

Only the named files were varied. The experiment leaves the rest of the current code fixed. The result supports testing both sides of any changed parameter contract, even under an unchanged public name. It leaves a design choice between removing a redundant argument and validating both identities for consistency. Admission of both names alone does not test conflicting values.

## 4. From an investment headline to a quarterly cell

### 4.1 G needs both a quantity check and a decision about coverage

**Independent expectation.** Two synthetic reports give Q1 of 100 thousand RUB and H1 of 260 thousand RUB. The subtraction is licensed only if both start on 1 January, the periods are complete, the first is contained in the second, and the definitions, population and measurement basis agree. At a common scope Q2 equals 160,000 RUB. If H1 includes a newly added population contributing 40 thousand, a continuation of the old population could instead be 120 thousand for Q2, assuming no other revisions. The two published numbers alone cannot distinguish the cases. Keep both headlines available when the quarter must be withheld.

**Reproduction.** The following direct call supplies the complete synthetic row recipe. Use `Decimal` throughout. Evaluate once per change, keep the full input identity and verify that `restore_tree(canonical_tree(result)) == result` for successful results, using the canonical and portable codecs in `shared.data.codecs`.

```python
from datetime import date
from decimal import Decimal as D
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.datasets.calculations import calculate_flow
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.observations import PeriodRef

def headline(month, amount, ref):
    return dict(metric="investment", measure_kind="flow", frequency="quarterly",
                unit="RUB", scale=D(1000), basis="ytd", value=D(amount),
                period=PeriodRef("interval", start=date(2026, 1, 1),
                                 end=date(2026, month, 31 if month == 3 else 30)),
                subject="RU", subject_namespace="iso3166-1", dimensions={},
                perimeter="firms-A", footnote="firms-A",
                definition_identity="investment", methodology_identity="survey",
                reference_identity="geo", value_status="reported",
                coverage_status="complete", evidence_ref=ref)

a, b = headline(3, 100, "a"), headline(6, 260, "b")
def quarter(rows):
    source = SourceDataset("fixture.investment", rows, assessment=Assessment("complete"))
    return calculate_flow({"observations": source}, {"semantic_profile": "scientific"}, {})["dataset"]

q = quarter((a, b)).rows[-1]
assert q["period"] == ("2026-04-01", "2026-06-30")
assert q["value"] * q["scale"] == 160000
assert (q["preceding_cumulative_evidence_ref"], q["cumulative_evidence_ref"]) == ("a", "b")
```

| ID | Change from the two-row baseline | Expected relation | Observed first distinction |
|---|---|---|---|
| G01 | None, then reverse input order | Same quantity, dates and operand order | Both returned 160 thousand with references a and b. Input and output identities changed in the reversed case |
| G02 | Express both in millions as 0.1 and 0.26 | Same 160,000 RUB | 0.16 million, complete |
| G03 | Express only H1 in millions | Normalise first or decline mixed operands | Direct mixed call raised `calculation.preceding_ytd_required`. `harmonisation.evaluate.convert` from 10⁶ to 10³ gave 260. Substitution then yielded 160 |
| G04 | Change both scale labels to millions while keeping 100 and 260 | Original headings contradict the new labels | Complete 160 **million** with applicability pass. Addition back to Q1 still reproduces H1. The source-unit anchor catches the error |
| G05 | Change only H1 evidence reference to c, then separately change H1 to 270 | A new basis even for the same answer, then a different amount | New result identity with a and c at 160. The numerical correction gave 170 |
| G06 | Change H1 perimeter to firms-B | Withhold subtraction | No comparable predecessor. The same code as mixed scale needs different advice |
| G07 | Change only the footnote to firms-B | Review the population change | Complete 160. The identity changed but the free text did not control applicability |
| G08 | End H1 on 29 June | Withhold the full quarter without a coverage rule | Complete 160 labelled through 30 June |
| G09 | Start H1 on 1 February, then independently change its reference identity | Refuse incomparable operands | Both raised `calculation.semantic_mismatch` |

These are 13 direct calls including the normalised rerun. Nine succeeded and survived the codec round trip. Four refused. `calculate_flow` groups by grain and uses the end month to construct the output interval. Changing the perimeter can split the group. A free-text note needs an upstream interpretation, and the day at the end of the source interval needs a separate calendar predicate. The generic calculator can legitimately trust an already verified population. The open design question is which source owner attests that verification before a product relies on it.

### 4.2 A downstream check can accept a correctly shaped wrong number

To isolate rendering, I supplied independently calculated interval rows to the existing `investment.absolute` national layout. This is a **test adapter**. The layout expects reported absolute intervals. No native connection from a newly authored YTD series to this product was assumed. A production adapter must preserve the derived status, original editions and operand references. Labelling a derived amount as publisher-reported would misstate its origin.

Use `_item` in `test_economic_marts` with issue August 2026, two quarterly investment rows for January–March and April–June, then set the CSV scale explicitly. Call `national.render` through 30 November 2026. Read the actual stored numbers from the third worksheet XML and locate the March and June columns by date with a separate workbook reader.

| ID | Inputs in the adapter | National quarterly cells AD8 and AE8 in billions of RUB | Decision |
|---|---|---|---|
| W1 | 100, 160 at 10³ | 0.0001 and 0.00016 | Matches 100,000 and 160,000 base units |
| W2 | 0.1, 0.16 at 10⁶ | 0.0001 and 0.00016 | Same workbook digest as W1 |
| W3 | 100, 160 at 10⁶ | 0.1 and 0.16 | Accepted. Both values are 1,000 times too large for the original headings |
| W4 | H1 from January through June supplied as the second quarter | Refused by `national._observation` | Invalid interval |
| W5 | Scale 100 | Refused as an unqualified scale | A legal scale still needs independent justification, as W3 shows |

The integer number format on AE8 has no decimal places. Both 0.00016 and 0.16 can display as zero. A screenshot or a comparison of rendered labels would miss both the nonzero quantity and the scale error.

For a separate cascade, pin W1 as `quarter.csv` with availability 10 September 2026. Add just the national row from D1 in section 8 as `reg.csv`. Use the same November horizon and an as-of date of 23 December 2026. Run `pin_records` and `build_marts` twice with compression off and on. Both produced the same snapshot prefix `4d23ef8300a1` and identical four workbook digests. Both preserved the two checked cells. The national and regional audits still reported **3,667 and 947,331 missing positions** respectively. Equivalence of this storage optimisation is established on a sparse fixture. Neither run constitutes a replacement edition.

### 4.3 A reference change can invalidate an otherwise identical selection

For A, take `_legal()` and `_sme()` in `tests/domains_target/fns/test_harmonisation.py`. In process one call `encode_group(t, PROFILES[id], t.coverage.scope)` for R2 and R3. Retain the native groups with descriptors. In a fresh interpreter use `verify_group` and `evaluate` without original publications. The legal observation retained 1 December 2026 and 243. The SME observation retained 10 November 2026 and 13,169, independently checked as 14,930 − 1,598 − 163. Both aligned to 1 December and `reporting_date` with `next_month_start` labelled 30 November. The month label alone cannot reconstruct either source decision.

Compare `evaluate(already_aligned)` with `evaluate(native)` in each of the following local doubles for both registers.

| ID | Intervention | Reused versus fresh decision |
|---|---|---|
| A1 | Set `domains.fns.methods.alignment._reference()` to return `"f" * 64` | Both paths agreed. Native values and additions stayed equal. The full identity and receipts for territory and comparability changed |
| A2 | Also have `shared.reference.geography._regional_match.resolve_region` return an object with `row_id=None` | Both paths now withheld the territory and returned comparable false |
| A3 | Change only that resolver result under the original reference and rule identity | Reuse kept the original identity and comparable true. Fresh evaluation returned false on both registers |

A3 models an unannounced interpretation change. It does not show stale reads after a normal reference-file update. The implementation hashes reference material and `harmonisation.evaluate.apply` can reuse matching property receipts. Qualify changes to both the asset and the resolver. A cold comparison of the affected territory, comparability and dependent panel is cheaper and more informative than reacquiring the unchanged publication.

## 5. How a valid worksheet loses its consumer

### 5.1 B separates a valid native table from a usable alignment

Use `tests/integration/standard_routes/test_cbr_worksheet_goals.py`, its `workbook`, `_run` and portable ZIP helpers for `cbr.corporate_lending.corp_debt_subj`. The ruble principal and arrears are 1,250.5 and 125.05. The manual ratio is 0.1. Import the two retained native groups into an empty offline space and read only records. The two reopened tables equalled the original native tables. The direct evaluator returned 1.2505 at the reporting scale and 30 June for the 1 July observation. The combined managed request still returned partial. The share survived. The aligned dataset was absent.

To isolate the boundary, prepare `operation.observations.align` with the corporate target and each dataset below. Run the prepared action when admitted. Generate a second legitimate debt table with `workbook(1251.5)` for the foreign edition. Change only the named field on the first table. Check `domains.cbr.methods.records.workbooks.verify` independently before preparation.

| ID | Input | Domain check / number of typed uses | First real consumer |
|---|---|---|---|
| B1 | Unchanged native debt | Accepted / 0 | Preparation refused with `source.qualified_use_required` |
| B2 | Origin becomes the other table's prefixed origin | Identity mismatch / 0 | Same preparation refusal |
| B3 | Replace the sheet metadata with the arrears sheet | Role mismatch / 0 | Same preparation refusal |
| B4 | Origin becomes its own bare edition, then the foreign bare edition | Identity mismatch / 1 in each case | Both prepared. Both failed in execution with `internal.error` followed by missing coherent outputs. Neither returned accepted data |
| B5 | Verified derived share | Accepted as derived / 0 | Refused by the identified-native entrance. A separate policy must authorize derived use |

The native writer and verifier agree on `sha256:` followed by the edition. `StatisticalTable.source_uses` requires a bare lowercase digest and excludes derived tables. `SourceRequirement.validate` therefore cannot tell B1 from B2 using the available typed evidence. Changing the spelling alone reverses the wrong decision and loses the domain proof.

**Diagnostic intervention.** For this fixture only, return no use for a derived table. Otherwise recover the native basis with `harmonisation.evaluate.basis`, verify it, and on success emit one identified use with series, issue, `semantic_identity=t.identity` for the verified native basis t and its edition as evidence reference. A double covering just the native input advanced the failure to output acceptance. Applying the same verified-basis rule to aligned output as well made execution and the joint request succeed. All four wrong variants in B2–B4 were refused. This isolates both checks. A general fix must also preserve the real material, asset and occurrence bindings for each family and keep derived eligibility separate. The two component cases in the boundary tests never reached their indicator and local qualification assertions on the unchanged route.

**Useful partial behavior.** The unchanged sibling-damage case passed. The transient control also read a restricted arrears period and a separate currency triple with `retain=()`, leaving an empty store. A usable debt result is still valuable when the arrears sheet fails. The ratio requires both. An edit that broadens admission must retain this isolation, test a forbidden original write, check the selected role after cold transfer and repeat the foreign-edition cases. Fixing only the outer missing-port diagnostic would leave the valid request blocked.

### 5.2 The size limit counts identities, including scalar leaves

The physical reader emits a tuple of ordinary rows. On the typed route `actions/operations/records/interpretation/open.py` also schedules reconstruction and validation. Before `command.records.reconstruct` can consume the rows, `actions.model.contracts.canonical_input_refs` traverses generic containers looking for references. It tracks distinct object identities. The default ceiling is **10,000 visited objects including the root**. The first refusal reports `value.input_metadata_limit`, dimension `nodes`, current 10,001. The outer caller sees `acceptance.coherent_outputs_missing` after the reconstruction obligation fails.

Use the `rows` contract of `actions.commands.records.reconstruct.DEFINITION`. Count a value once by identity, recurse into mapping values and list or tuple children and count terminal values too. Keep the whole input alive. An independent traversal and the actual scanner gave these results in this interpreter.

| ID | Input | Count before truncation by the scanner | Observed |
|---|---|---:|---|
| L1 | `tuple(range(10000, 19999))`, then extend the stop to 20000 | 10,000 / 10,001 | Pass / refuse |
| L2 | Tuple of 5,000 separately constructed one-element tuples, sharing one string, then distinct `str(i)` leaves | 5,002 / 10,001 | Pass / refuse at identical row count |
| L3 | Two verified native debt rows | 82 | Physical and typed reopen both succeeded |
| L4 | Prefixes of 249 and 250 rows from L5 | 9,962 / 10,002 | Direct scanner pass / refuse. These prefixes have no independent full-group qualification |
| L5 | 310 verified native debt rows | 12,402 | Physical success. Typed route stopped at 10,001 |

For L3 and L5, open the controlled workbook with openpyxl. On the ruble debt sheet set rows 2, 3 and 4 starting at column B to `date(2010+i//12, 1+i%12, 1)`, `1250+i` and `33+i` for one or 155 columns. Use `_run` with just the debt role, save the reference key and dataset identity, close the space and start a fresh interpreter. Compare `space.open_records(ref)` with the same call adding `profile="cbr.sheet.native", selection="full", purpose="regional"`. Setting selection to `"none"` produced `records.profile_mismatch` in both sizes, an earlier correct refusal. Trace and re-raise the inner scanner exception before inspecting the final action failure.

In a temporary diagnostic wrapper I supplied `max_nodes=12402` only for that 310-row input at the two scanner calls. The same saved group then reopened with the original key and typed identity. This local control isolates the limiting dimension. It gives no universal threshold in rows. A preferable design keeps a bounded reference structure and gives a verified data-only row carrier its own explicit row, byte and schema checks. A guard for oversized reference structures must remain in the regression suite.

### 5.3 Independent readback on a published corporate issuance workbook

**Material.** The public Bank of Russia regional corporate new-loan workbook `01_04_D_New_loans_subj.xlsx` [S4] used here has 175,674 bytes and SHA-256 `3e02e731d79ff2a7615b2c8cd1469658232560dc87a53b5642950f36ae0da5d9`. This identifies the precise rolling content. It covers January 2019 through October 2026. A later file at the same publisher location may differ. The measurements concern this material, with no inference about the historical time at which a particular reader received it.

**Independent oracle.** Use only ZIP, XML and decimal arithmetic for the source side. Resolve sheet relationships from the workbook, concatenate shared string runs, reject formulas in the inspected range, read the million-RUB legend at A1 and require the 94 monthly captions on row 2 in order. Extract B3 through CQ98 on each of the three sheets. There are 96 × 94 = 9,024 numeric cells per sheet. Index by sheet and address before any aggregation. Count zeros separately and do not sum overlapping territorial levels.

| ID | Source check, in millions of RUB | Result | What it can disprove |
|---|---|---|---|
| P1 | Total minus ruble minus foreign-currency and precious-metals component at each matching address | 7,965 zero, 555 at −1, 504 at +1 | Requiring exact equality would flag 1,059 published triples. A residual of one is compatible with independent rounding. Its cause is unproved |
| P2 | National B3 and CQ3 | 3,202,534 − 3,018,158 − 184,375 = 1 and 7,975,516 − 7,566,268 − 409,247 = 1 | Replacing a reported total with the component sum changes both observations |
| P3 | In a detached map multiply the three entries at C3 by 1,000 while retaining the legend | The original 3,504,045 = 3,327,407 + 176,638 still balances after multiplication. All 9,024 residuals stay identical | Even full component reconciliation misses a common coefficient error. A comparison to the independently read original catches it |

For the application side use `_source` and `_records` from `test_regional_worksheet_parity` for `cbr.corporate_lending.corp_new_loans_subj`, supplying the exact filename and bytes to a clean offline space. Request all three declared roles and retain records only. In each CSV split the evidence reference into material, sheet and cell. Require the exact non-repeating address set, original source sheet in dimensions, monthly start and end, flow kind, reported status, RUB, 10⁶ scale and decimal equality. Test physical and typed reopening after close as in section 5.2.

**Observed.** Three record references and zero retained originals. All **27,072** address and value comparisons passed. The total and ruble sheets each contained one reported zero. The foreign-currency and precious-metals sheet contained 4,670. In a separate negative control I changed both the value and raw token of the three CSV C3 entries in memory, serialised the affected tables again and compared the parsed results. Counts and residuals survived. Exactly three source comparisons failed. This tests the independence of the arithmetic control before sealing. It does not claim that a stored digest failed to detect a changed file.

**Cold reader.** Remove the staged original after close. Use one fresh process on the offline space and another on a complete copy of the closed space. The three CSV hashes agreed. The ruble member was 11,360,962 bytes with SHA-256 `522356277f8f227624a92d05ba389b924045986a629c269031c6700475aa684d`. Physical opening returned 9,024 rows and evidence. Check the descriptor fingerprint against the receipt's group identity. For that descriptor and the reopened rows call `statistical_csv.reconstruct(rows, descriptor, workbooks.PROFILE, "full", purpose="regional")`, then `workbooks.verify`. The source identity matched and the loss list was empty.

Managed typed opening of the same role stopped at 10,001 with path `input.8796.member.17.4.0` and missing assessment, dataset and losses outside. The independent count was **396,993**. Prefixes of 227 and 228 rows had 9,989 and 10,033 objects, respectively. Even a direct scanner limit of 100,000 stopped at 100,001. These numbers belong to the actual in-memory representation. The transition differs from L4. Testing only a toy file, only the decoder, or only CSV equality would have certified the wrong consumer claim. Typed reopening of the other two full roles remains unmeasured.

## 6. When several calculations agree on the wrong answer

### 6.1 C measures the independence of the checks

**Expectation external to the calculation.** Three stationary office categories each contribute ten offices in one territory on 1 January 2024. The controlled population is 501. Per 100,000 residents the exact ratio is `3,000,000 / 501`, or approximately 5,988.023952095808. Use `Fraction(3000000, 501)`, convert the returned decimal to a fraction and compare with absolute tolerance 10⁻⁷⁰ for this in-memory calculation. A workbook rounded for display needs its own precision rule.

Use `test_qualified_regional_density_both_routes_and_immutable_derivations` in `test_universe_transitions`. Compare the direct records calculation, calculation over the integrated snapshot, retained derived records after `open_records` and `universe.derive(strict=True)` followed by a slice. Compare the four parent IDs in the integrated calculation and derived slice as well as the value and perimeter. Then run that test and `tests/unit/shared/qualifications/test_office_comparison.py` on separate source copies. Check the imported module path before each run. In `shared/data/datasets/comparison.py` make only the changes specified below, preserving method identifiers and the public unit.

| ID | Isolated change | First check that noticed | What would have escaped |
|---|---|---|---|
| C1 | Unchanged | All 19 tests passed. All four value readouts agreed with the independent fraction. The two checked parent sets each had four entries | Equality on the same perimeter gives no assurance on a changed mapping |
| C2 | Change only `DENSITY_SIGNATURE` multiplier from 100000 to 10000 | The two calculated values agreed. Strict derivation hit `universe.derived_value_mismatch` in `verified_density_terms` | A route comparison before the strict reader would miss the error |
| C3 | Also change the recalculation factor and stored multiplier in `verified_density_terms` to 10000 | All routes now agreed at 598.8023952095808… and the integration test passed. Eight of the 18 unit checks failed. The first expected 20 for 30 offices and 150,000 people and got 2 | Shared production and verification constants defeat route equality, retained identity and a consistency check together |
| C4 | Change only the `cbr.published_territory` link perimeter from `u.edition(settings["mappings"][0])` to `other` in the direct mapping and the model built from it | Both paths produced failed assessment, zero rows and three missing office roles for the requested coordinate | A matching territory label alone would admit a false join |
| C5 | Use the derived result in place of its original input under the same derivation with `u.derive(derived, dataset)` | `universe.parent_changed` | A valid result cannot inherit eligibility as one of its own parents |

C1–C3 used 39 test executions of 19 distinct node IDs, including the single integration rerun for C2. C2 and C3 are deliberate faults. They establish no factor defect in the unmodified calculation. They show why removing the inexpensive hand-calculated cases after obtaining integration coverage would weaken the suite. Conversely, hand arithmetic alone misses parent substitution and the admission behavior of C4 and C5.

A new ratio also needs a zero denominator, a missing denominator, duplicate matches, incompatible reference editions, role reversal, scaling of just one operand and an independently named output unit. Test the dimensional rule separately. In `test_relation_signatures`, 100 thousand RUB over 20 people means 5,000 RUB per person. Missing definition information can leave a provisional answer incomplete. The scientific profile must withhold it. Neither this arithmetic nor C1 establishes that arbitrary office and population perimeters are comparable.

### 6.2 A solved reconstruction and a saved table have different failure modes

For the solved case, use `tests/cbr_sors_restoration/test_derived_records.py`, `small_complete_bundle` and `SorsRunConfig` with the fixture issue. Check the initial bundle context, execute the model methods, validate outer content and assemble observations. There were six rows with values 100 and five unavailable. Comparing every grid in the initial and returned bundles isolated a change in `observation_bindings_grid` from shape (0, 0) to (10, 4). The binding grid participates in the retained fingerprint. The nested context check failed after construction despite successful outer validation.

Both the full six rows and a copy omitting the last row stopped in `records.project` at `validate_bundle_context` with `sors.content_identity_mismatch` and zero retained records. A broad exception assertion on the five-row input can pass **before the missing-row condition is evaluated**. Require a valid full positive through cold readback first. Then change just the requested row and demand a diagnostic that distinguishes incomplete projection from broken content identity. Keep scope explicit for this small solver fixture.

### 6.3 A fresh fingerprint can preserve an impossible interval

A second experiment isolates the record contract from the solver failure. Use the six tables from `_tables()` in the same file. Change the first `debt.rub` row, recompute `evidence_ref = fingerprint((edition, row_without_evidence_ref))` except in the stale control, and call `records.validate_records(table, "debt_rub")` followed by the internal `sdk.analytical.sors._publish`. In a separate interpreter open each offline space with `create=False` and call `sors.reopen` for 1 June 2026. Compare the entire returned tables to the expected rows. This tests an internal writer with deliberately constructed inputs. It does not show that the solver generates such contradictions.

| ID | Single proposition changed | Observed | Independent eligibility rule |
|---|---|---|---|
| U1 | Original published zero, interval [0, 0.5), no exact point | Reopened with proof and observation references. Exact-zero flag false | At a unit step, 0 and 0.4 both fit the interval. The published zero cannot identify the original point |
| U2 | Set the upper bound to zero, still open | Reopened unchanged | [0, 0) is empty. Reject even with equal numeric endpoints |
| U3 | Close the upper endpoint at 0.5 | Reopened unchanged | Establish the tie rule before claiming a unique displayed bucket. The point 0.5 now belongs to the interval |
| U4 | Remove proof IDs, then separately remove source observation IDs | Both reopened unchanged | A claim of independent explanation needs reachable support or an explicitly allowed alternative proof |
| U5 | Claim an exact point 0.8 with exact precision, retaining published zero and the original interval | Reopened unchanged | 0.8 lies outside the feasible interval under either tie rule. Block use as a certified exact point |
| U6 | Lower bound 0.51, then separately close the upper endpoint without updating its fingerprint | Both refused before writing | Correct controls for ordering and identity. Neither tests feasibility of a coherent replacement |

**Measured.** Six of eight inputs wrote and reopened, with 12 references and ten table parents in each successful case. `domains/cbr/calculations/sors/records._check_cell` checks ordering, types, zero flags and row fingerprint. Add checks for nonempty support, endpoint attainment, membership of any asserted point, consistency of precision and value, and resolvable proof requirements for the requested use. For a linked result also validate shared constraints. If two unrounded values must sum to 10 and each lies in [4, 6], both separate maxima are possible, but (6, 6) is infeasible. A joint claim needs a joint witness. This last example is a mathematical control, separate from the executed solver case.

## 7. What a forecast knew at the cutoff

### 7.1 E crosses two decisions that both accept a date

A 2025 balance of 100 was published on 8 January 2026. A replacement of 120 appeared on 20 February. With a fixed 10% growth assumption, the independent expectations are 110 as published by 15 January and 132 under the February revision. A second series of 50 should always yield 55. The economic period, publication date, local receipt and forecast cutoff are four different coordinates.

Use `source()` and `scientific_domain(positive_validator=True)` from `test_lifecycle_science`. Set the two rows to annual 2025, corporate and retail, numeric RUB and the stated ISO `available_on` dates. For an explicit revision pair use issue 2025 with `bind_publication_revision`, separate occurrence IDs, dated `RevisionChronology` in order 1 and 2, a common local observation time of 1 March 2026 UTC and consecutive cuts on one stream. This constructs a retrospective **as-published** experiment. It makes no claim that the local system possessed these inputs in January.

Invoke `command.observations.resolve_revisions` with `RevisionPolicy(mode="as_published_at", publication_cutoff=cut)`. Feed the accepted dataset use and the same evidence owner to `ForecastWorkspace.load_facts` with an annual selection `FactSelection(name, parse_period("2025"), "RUB", {"metric": name})` for each metric and the separately specified forecast cutoff. Build `lending_forecast` for 2026 with one base scenario and `entered_growth=frozenset({"corporate","retail"})`, patch both entered growth cells to `Decimal(".10")`, call `seal_revision` with `expected_version=1` and reopen the SQLite workspace. Check the reopened values, the 2026 column on rows 2 and 4 of the exported Forecast tab and the cutoff on Basis.

| ID | Selection cutoff / forecast cutoff | Observed | Decision |
|---|---|---|---|
| E1 | 15 Jan / 15 Jan | 100 → 110 | Correct as-published example |
| E2 | 20 Feb / 20 Feb | 120 → 132 | Correct revised calculation |
| E3 | 20 Feb / 15 Jan | 120 → 132, January cutoff exported | The first selector answered its own question. The second boundary did not enforce equality or eligibility for the earlier question |
| E4 | Replace 120 by 100. Compare January selection with February selection for the January forecast | Both 110. Different selected dataset and observation identities | Even a perfect value match cannot detect later information |
| E5 | Unknown publication date on the newer candidate, January selection | `history.publication_time_unproven` before fact loading | Correct refusal to assert historical eligibility |

### 7.2 A positive validation claim is weaker than a historical selection

In eight separate calls use `command.observations.validate` on single datasets instead of resolving a pair. The seven accepted cases each carried one validation claim. January 8 and February 20 versions at 100 both produced 110 under a 15 January cutoff. A base of 120 dated January 15, January 16, February 20 or lacking `available_on` produced 132 under that cutoff. February 20 with a February 20 cutoff also produced 132. A cutoff of 30 December 2025 failed with `forecast.facts_invalid`. Across both groups 12 of 14 trials sealed, reopened and exported. The two refusals occurred at different stages.

`forecasting/facts.py` checks period eligibility and dataset identity and records a row fingerprint. A date carried by a row does not by itself bind a publisher information policy to the forecast. Reproducing the arithmetic faithfully can therefore preserve the wrong selection for a historical question. Under a caller-selected scenario the later fact may be intentional. The product decision is whether a historical label requires independently established eligibility or an explicit manual assertion, with visible limitations.

| ID | User request | Minimum retained basis | Action on correction |
|---|---|---|---|
| H1 | Reproduce an old forecast | Exact accepted selections, model, assumptions, basis, sealed result and their identities | Read the prior selection. Preserve its limitations even when identical arithmetic is possible today |
| H2 | Reconstruct what was published by a date | Eligible publication histories, cutoff rule, source order and coverage of the candidate set | Reject an unresolved late or undated replacement. Check selected occurrence and cutoff again at fact intake |
| H3 | Reconstruct what an executor actually knew | H2 where applicable plus authoritative local receipt, availability and decision history | A late acquisition of an old publication cannot establish prior possession |
| H4 | Recalculate with revised data | Explicit new selection, reason, changed operands and original result link | Create a separate result and show both. Do not silently rewrite H1 |

The smallest regression is E3 followed by E4. Retain the successful E2 call to prevent an overcorrection that makes legitimate revision work impossible. A cutoff check on the output number alone cannot implement H2 or H3.

## 8. Which four books belong together

### 8.1 Define the expected population before looking at the layout

**D, synthetic.** The fixed question is whether the country totals for two legal-entity series appear in the three regional books and at all three frequencies in the national book. Select `fns.1yur.all.not_ceased` and `fns.1yur.all.ceased_bankruptcy_liquidation`. At 31 December 2019 require six national positions, including any explicitly reported zeros. Establish the corresponding six regional country cells independently. This deliberately small acceptance set leaves the rest of the product incomplete.

Create `reg0.csv` in a clean records directory, UTF-8, LF including the last line. The header in order is `region_code,region_name,le_not_ceased__all,le_bankruptcy_proceedings__all,le_ceased_bankruptcy_liquidation__all,le_not_ceased__commercial`. Take the country and Belgorod Oblast labels from `test_economic_marts`. Write a country row with empty code and the four fields `700,,0,401`, then code 31 with `20,,1,12`. The country is a separate observation. Adding 20 to 700 would count part of the country twice.

Use `sdk.economic_marts.pin_records` with relative path, target `fns.1yur`, schema `regional-archive.v1`, issue 1 January 2020, available 2 January, through `2019-12`, as of 1 March 2020. Remove the loose CSV after pinning. Compare `build_marts(snapshot)` with `build_marts(snapshot, scenario="macro")`. Decode both audits and inspect worksheets 2–4 in the national XLSX ZIP. For D5–D6 add `reg1.csv` with the second pair of country values, issue and availability on 1 and 2 February and horizon `2020-01`. Keep the remaining fields fixed.

| ID | Country input | National coverage under emitted layout | Against predeclared requirement | Other observation |
|---|---|---|---|---|
| D1 | 700 and 0 | Complete, 6/6 | 6/6 | E8 and E9 contain 700 and 0 three times. Regional audit has 22,305 gaps |
| D2 | Clear only the 0 | Complete, 3/3 | **3/6** | Entire second row disappears. Regional gaps rise to 22,308 |
| D3 | 710 and 0 | Complete, 6/6 | 6/6 for the new selection | E8 changes at all frequencies. It would be wrong for D1 |
| D4 | Reverse just the two CSV rows of D1 | Complete, 6/6 | 6/6 | Snapshot changes. All four workbook byte strings are identical |
| D5 | 700 and 2, then 750 and 0 | Complete, 8/8 | 8/8 | January adds two monthly cells. Monthly F9 is zero |
| D6 | 700 and 2, then 750 and blank | Incomplete, 7/8 | 7/8 | F9 absent, earlier history keeps the series visible. Quarter and year retain the December basis |

The entire standalone national result equalled the cascade national result in **all six** variants. Both use the same projection. In `country.project` a key with no usable latest observation drops out before the runtime layout is counted. This is useful for a union of available series. The same choice cannot decide completeness for a stable publication. D2 has no previous country observation for that key. D6 shows why a test with history alone misses this boundary.

For exploration, present the included union, exclusions and last dates. For replacement, compare a pre-approved set of series, regions, dates and frequencies to observed positions **before** filtering. Record exceptions as exact coordinates or scoped rules with reason, authority and expiry. A zero fulfils the observation requirement. A blank needs a reason. Announcing retirement of a series changes the expected set and should appear in the edition difference. A defensible change from 6 to 3 needs such a decision.

### 8.2 A matching local digest and an independent edition decision

Run `publish_marts` on D1 into a fresh edition under `wiki`. The default correctly refused incomplete regional coverage and left the destination absent. For the following isolated checks explicitly allow partial output. Freeze the four expected filenames and SHA-256 values **outside the object being tested** before making any changes. Use a new destination each time.

| ID | Candidate offered for D1 | Observed publication | Independent result |
|---|---|---|---|
| M1 | Unchanged D1 | Four paths | All four digests and all 12 values match |
| M2 | D1 regional result and complete D3 national result object | Refused, mismatched regional evidence | Cross-role binding is effective |
| M3 | Replace only the national workbook map with D3's | Refused, changed workbook | The local digest check is effective |
| M4 | Also replace only the `workbooks` map inside the decoded national audit with D3's map. Encode the JSON with sorted keys, retaining the D1 snapshot and regional evidence | Four paths | **One of four** digests differs. **Three of twelve** values differ. The region books say 700, the national book says 710 |

In a second interpreter open the published files with openpyxl in read-only mode. Check dates on row 6, column C in both corresponding sheets of each regional book and column E on the national frequency sheets. Compare the regional C7 cells and national E8/E9 to the two numbers in the original specification. M4 is a deliberately reassembled input at a partial-publication boundary. The stock build did not generate this mix. If only a trusted, intact build object can enter that boundary, its internal checks offer useful protection. For independent acceptance after handoff, fix the member map, selected inputs, rule identities, scope exceptions and control values at a separately trusted decision point. A receiver must be able to obtain that decision independently of the files.

**Presentation control.** In a copy of the M1 national book change the colour token `FF104D42` to `FF114D42` inside `xl/styles.xml` only. Verify ZIP member contents. The B6 fill and file digest changed. All 79 populated tuples of sheet, coordinate, value, type and number format remained equal. This warrants a new file identity and a visual check. The measurements support reusing the calculation if its inputs and rules remain bound. They do not prove that hiding a row, changing a number format or altering a formula is harmless.

### 8.3 Recompute the hidden months as well as reading the cells

Use the `ledger` fixture of `test_country_projection` and its `FLOW` key for a synthetic loan flow. The independent specification is 12 million each month from January through November 2019 and zero in December. Sum in millions before converting to billions. December, Q4 and the year must read **0, 0.024 and 0.132**. The first eleven months are outside this book's visible monthly range.

For each trial decompress `observations.jsonl.gz`, change only the indicated rows for that key, encode one JSON object per line, gzip again and substitute that evidence entry. Invoke `country.project`, `national.render`, read column E at the reported layout row and run `test_regional_only_union_and_calendar` against the modified fixture. This enters the inner projection directly, bypassing outer file checks. It asks which numerical property the consumer and the assertion establish.

| ID | Change | First detection | Surviving claim |
|---|---|---|---|
| N1 | Remove one Q4 input reference | Projection refused incomplete lineage | Membership is checked |
| N2 | Change only the Q4 value from 24 to 24,000 | Projection rendered 24 billion. The fixed-value assertion failed | Linked inputs alone do not prove the sum |
| N3 | Multiply nonzero monthly values by 1,000 only | Projection and existing test passed. Independent sums are now 24,000 and 132,000 million against stored 24 and 132 | All three visible values still meet the original expectation. The explanation is false |
| N4 | Apply the factor to those months and both aggregates | Recomputed sums agree. The fixed Q4 assertion failed. Displayed numeric cells are 0, 24 and 132 | Only an external scale or value anchor can distinguish the coherent change from a legitimate new quantity |

For an additive flow require the unique months, expected coverage, matching population and units, and a recomputed sum. For a stock require the correct endpoint. For a ratio return to the eligible numerator and denominator. Summing every numeric row would introduce its own defect. Keep independent anchors at the source, transformation and delivered-cell boundaries. Their blind spots differ.

## 9. How a receiver determines the next action

### 9.1 Visibility after interruption

**F, local process failure.** Freeze M1's four expected digests before starting a writer. For each trial fork a child on Linux and publish D1 with explicit partial permission to a new directory. Wrap `Path.write_bytes` and `Path.rename` in the child, delegate the actual operation except for the first pre-write stop, and call `os._exit` at the named boundary. The parent waits for that exact exit, reads the final directory independently, counts staged XLSX files, then tries the same publication to the same destination.

| ID | Last step in child | Recipient observation after exit | Repetition |
|---|---|---|---|
| F1 | Before first XLSX write, exit 51 | No destination. Empty temporary edition directory | New attempt succeeded with four matching hashes |
| F2 | After second XLSX write, exit 52 | No destination. Two staged books | New attempt succeeded. The two abandoned files remained outside the destination |
| F3 | After the real directory rename, before returning, exit 53 | All four files visible and equal to the expected edition | Repetition refused an existing destination. The four hashes stayed unchanged |

The recipient should inspect only the designated edition. A recursive search for spreadsheets could include abandoned files. After an uncertain reply, verify that edition first. If identical, record the observed level and continue with the pending obligation. If different, preserve it and stop for conflict review. If absent, determine whether another writer can still commit before retrying. These are endpoint observations after process exit on one local filesystem. They do not measure simultaneous reader behaviour, durable media flush, power failure, shared mounts or replacement of an existing directory.

### 9.2 A stored file, an accepted result and a sent notice are different observations

**Combined receiver control.** In an independent test harness copy the four M1 files to a clean recipient once. Fork a receiver to check the exact name and hash map, dates and 12 cells from section 8.2, persist the observed map, then exit 47 before acknowledging. On two passes through the sender, consult the saved receipt and recheck the recipient before writing. There were four member writes in total. The same reader rejected M4 against the frozen map. Run the normal notification interruption in 9.3 after acceptance, then read the four members again. All still matched. This links the two local experiments by sequence. The notice is a synthetic publication event. The harness supplies the decision to keep delivery and notification separate. It does not assert a built-in transaction connecting these APIs.

**Native transfer control.** In `test_transfer_restart.test_recover_after_recipient_commit` the recipient writes the bytes and intent and the sender process exits 47 before returning. Add an April original to the source before recovery and remove expired staging. Reopen the stored plan with the original attempt and call `resume_transfer` twice. All three parameterisations passed.

| ID | Original offer | First ordinal queried | New writes on first / second resume | Evidence level |
|---|---|---:|---|---|
| F4 | Single original | 0 | None / none | Stored |
| F5 | Three separate originals, exit after ordinal 1 | 1 | Ordinal 2 only / none | Stored |
| F6 | ZIP of the original set | 0 | None / none | Stored |

The new April member stayed outside all original plans. Lookup validates the recipient's saved intent and the length and digest of observed bytes. The native test checks the stored level on small originals. The independent book reader adds meaning for a different payload. Proof of the stronger claim on a real transport requires both observations for the same edition.

### 9.3 Losing one piece of history changes the retry decision

Start with `Site`, `Channel` and `opened` from `test_publication_monitor`. Subscribe to `MED` on route `daily` before watching day 1. Advance to day 4, watch again and call `dispatch(deliver=False)`. Expect one pending event. In a channel subclass add the intent ID to a set held by the test receiver before delegating delivery. The fixture records the call and raises an I/O error to simulate a lost reply. Implement lookup as a counter plus either an I/O error, a confirmed response for a recorded ID, or unknown. Keep this recipient alive across profile close and reopen. Renew the same subscription and dispatch with lookup down, then twice with lookup restored.

Run once normally. On a separate disposable closed root, withhold only the directory containing `effects.sqlite` while preserving the pending queue. This deliberately simulates an unsupported partial restoration. Each cell below gives cumulative **delivery calls / lookups / pending events**. Both cases kept exactly one distinct recipient ID.

| ID | History | Lost reply | Reopened, lookup down | Lookup available | Repeat |
|---|---|---|---|---|---|
| F7 | Intact | 1 / 0 / 1 | 1 / 1 / 1 | 1 / 2 / 0 | 1 / 2 / 0 |
| F8 | Previous effect state absent | 1 / 0 / 1 | **2 / 0 / 1** | 2 / 1 / 0 | 2 / 1 / 0 |

In both cases the compact status still said `date_advanced` for 4 February 2020. In F7 the saved unknown outcome led to lookup. In F8 the queue survived but the previous effect was absent. The dispatch path attempted delivery again. The observable fact is **two invocations with one ID**. An idempotent recipient might expose only one notice. A recipient that acts on every call could expose two. A latest-status entry proves neither outcome.

**Supported recovery control.** Export a recovery package with the intent pending. Withhold `notifications/dispatch.sqlite` from that copy and call `restore_recovery_package` into an absent destination. It raised `FileNotFoundError` and produced no final `recovery.json`. All 13 selected recovery-review cases passed, including retention of a post-cut pending intent, recovery of an acknowledgement without replay, lookup for an uncertain delivery and refusal to transfer after loss of a required post-cut queue despite an effect receipt. A refused partial package and F8 concern different entry paths.

### 9.4 Keep status small and reconciliation exact

The six publication-monitor tests passed. A synthetic index of 953 items yielded one current date without retaining archive rows in the monitored state. A concurrent exercise with 32 duplicate submissions recorded one date advance. In the document control an exception in `publication_documents._finish` after capture left one readable. A second collection with index status 503 finished the saved document with only one document fetch overall. The audit said saved while the current source status said unavailable. One can quote the retained edition while qualifying knowledge of source freshness.

Keep the visible family status concise. Retain the attempt, exact member set, destination, observed level, unresolved intent, recipient evidence and acknowledgement separately for as long as reconciliation can be required. On an uncertain restart look up the prior action before issuing another. Where lookup is impossible, require a receiver guarantee for that ID or a deliberate decision to bear the duplicate risk. The distinction between intended effect and number of requests is also explicit for HTTP [S3]. It supplies no delivery guarantee for an arbitrary channel.

| ID | Evidence after restart | Next safe action under the proposed policy |
|---|---|---|
| F9 | Qualified edition visible, notification uncertain | Leave the edition intact. Resolve only the notification and record its acknowledgement |
| F10 | Stored bytes confirmed, recipient acceptance required but missing | Ask for acceptance against the same immutable member map. Do not recalculate with newer inputs |
| F11 | Queue present, continuity of effect history unproved | Withhold automatic replay. Reconcile from recipient evidence or a coordinated recovery point |
| F12 | Complete delivery and notification, newer source available | Preserve the prior receipt. Start a distinct revision decision if requested |

## 10. How to select tests for a change

### 10.1 Reproduce the local profile and keep missing evidence visible

The locally assembled source, tests and scripts matched the Git trees at the examined commit (respectively `84fdab42`, `235ad252` and `97dbff5a`). Short package paths in this study start at `src/stratbox`. Experiments used isolated local roots, CPython 3.12.16 on Linux, pytest 9.2.0, pandas 2.2.3, SciPy 1.17.0, highspy 1.16.1, openpyxl 3.1.5 and XlsxWriter 3.3.5. Inputs are synthetic unless identified as published. Network and receiver behaviour came from local fixtures. There was no live service qualification.

An initial `python -m pytest -q --collect-only` with `src` on the import path produced 6,254 IDs and **12 module collection errors**. Two test directories expose a top-level `fns` package. Imports such as `fns.test_calculated_records` failed after the other package was selected. Collecting `tests/integration/space/fns` separately added 69 distinct IDs. With plugin autoload disabled and the paths below, a single importlib-mode collection gave 5,295 IDs and 67 module errors, including unresolved local helpers. Under the same settings, use the default import mode and two fresh processes with `python -m pytest -q -p no:cacheprovider --collect-only`. First collect with `--ignore tests/integration/space/fns`, then collect only that directory. The runs completed without collection errors and gave disjoint sets of 6,254 and 69, exactly the same union of **6,323** IDs. Collection inventories executable candidates. It confers no pass on an unexecuted node.

| ID | Inventory in this environment | Counted local execution |
|---|---|---|
| J1 | Architecture 117, actions 369, domains 417, core 2,075, SDK 107 | All five directories. 3,068 passed, 15 failed, two skipped |
| J2 | Integration 1,520 | Selected joins, actual consumers, publication, restart, corpus and product claims below |
| J3 | Unit 1,562, reconstruction 108, forecasting eight | Selected unit and reconstruction cases and all eight forecasting cases |
| J4 | Performance 20 | Nine checks of graph visits and bounded history. No inference about absolute latency |
| J5 | Smoke 16, extension surface four | Outside the counted profile. Source tests leave delivery-environment checks open |

Use the following Bash commands at the examined checkout with the ordinary profile and no external corpus variables. Each invocation writes outside the tree. Some groups are expected to return a failure. Continue to the others and inspect the XML including setup errors. A failure to generate a report is itself a missing result.

```bash
out=$(mktemp -d)
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export PYTHONPATH="$PWD/src:$PWD:$PWD/tests"
python scripts/check_release_integrity.py
python scripts/check_internal_imports.py
python scripts/check_readme_links.py
run_selection() {
    group=$1
    shift
    python -m pytest -q -p no:cacheprovider --tb=short -rsfE \
        --junitxml="$out/$group.xml" "$@"
}
for group in architecture actions domains core sdk
do
    run_selection "$group" "tests/${group}_target"
done
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
space=tests/integration/space
routes=tests/integration/standard_routes
run_selection limits tests/performance/test_{graph_dependency_cost,observability_bounds}.py
run_selection operations "$routes/test_publication_monitor.py" "$space/test_transfer_restart.py"
run_selection joins "$space/test_anchored_readables.py" \
    "$space/fns/test_goal_matrix.py::test_separate_and_joined_execution_have_identical_facts_and_less_work" \
    "$space/test_dbf_reuse.py::test_import_requires_report_and_exact_pairs_then_works_offline" \
    "$space/test_banking_forms_reuse.py::test_save_calculated_records_and_render_again_without_carriers" \
    "$routes"/test_cbr_worksheet_{boundaries,goals}.py \
    "$space/test_population_records.py::test_mapping_evidence_is_separate_and_preserves_terson_text" \
    tests/cbr_sors_restoration/test_derived_records.py \
    tests/unit/cbr_statistics/test_{alignment_semantics,workbook_replay}.py \
    tests/unit/shared/qualifications/test_relation_signatures.py tests/forecasting
run_selection corpus "$space/test_population_corpus.py" tests/integration/cbr_sors_restoration \
    "$routes"/test_cbr_{worksheet_editions,survey_goals}.py \
    "$space/test_regional_worksheet_parity.py::test_regional_publisher_parity" \
    "$routes/test_country_projection.py" "$space/fns/test_goal_matrix.py" \
    -k 'not separate_and_joined_execution_have_identical_facts_and_less_work'
run_selection products "$routes"/test_product_{domains,mixed_cascade,commit_boundaries,reliance}.py \
    -k 'fns.sme.regional or minfin or cbr.sors or sme_partial or nwf_overview or two_formats_of_one_balance or mixed_cascade or science_invalidated or competent_negative'
```

This recipe removes repeat selections. In order after J1 the additional counts were 9, 9, 80, 33 and 11. The joins contributed 13 failures, the corpus selection 15 skips and the deliberately narrow product selection eight failures and three setup errors. The three scripts reported no failures. Wider integration, product and unit sweeps were stopped after the selected comparisons. Partial output, including further failure markers, is excluded. No conclusion about a clean full suite follows. Durations recorded during concurrent work are unsuitable for comparing performance.

**Seventeen material-dependent skips.** One survey-matrix edition manifest, one fiscal comparison requiring nine budget histories and two fund releases, eight population checks including seven 2012–2018 bulletins, two monthly reconstruction snapshots and two worksheet comparisons for June and July 2026, one bank edition test, one survey comparison covering thirteen families and one regional parity corpus were unavailable or unconfigured. Section 5.3 adds one precise workbook observation outside these suites. It cannot satisfy a multi-edition contract. Retain the skip reason with the use whose evidence is missing.

### 10.2 Compare strategies on the same obligations

Start from the promised result and write down which defect each additional test can still find. A hand calculation costs one fixture and a few independent operations. A cold read adds a retained representation, a new process and explicit inputs it may no longer use. A second reader adds another implementation or a simpler source interpretation and a separate basis of trust. Spend these costs where a claim crosses that boundary.

| ID | Strategy under the same request | What it distinguishes here | When it is enough and what it misses |
|---|---|---|---|
| Q1 | Check counts and successful completion | Cheap discovery of a missing command, empty sheet or failed traversal | Useful for wiring. G04, D2 and E4 defeat quantity, denominator and vintage claims |
| Q2 | Compare to a frozen artifact or snapshot | Catches M3 against a trusted expected digest and catches presentation changes | Appropriate for exact replay. D4 changes source identity without changing workbook bytes. A style change can be legitimate. A new valid revision needs an explanation |
| Q3 | Execute two routes and compare results | Detects divergent preparation, cache use, storage and calendar paths | Good for equivalence on that input. C3 and N3 show shared arithmetic and shared inputs. Both macro routes agree even in D2 |
| Q4 | Independent expected facts plus paired positive and near-miss at the next consumer | Detects C3's factor, G07's note, X5's parameter mismatch, E3's cutoff and D2's vanished row | Preferred for a changed claim. A small successful reader misses L5. It cannot speak for untested layouts or hosts |
| Q5 | Add representative full materials, cold reader and interrupted recipient | Exposes L5, M4 and F8. Costs material curation, clean state, extra processes and retained evidence | Necessary for a release with those promises. Adds little to a private arithmetic question with supplied operands |
| Q6 | Run the entire existing suite on each edit | Broad regression search including unrelated interactions when collection and inputs are sound | Useful before a wide change and as a check on selection quality. It cannot manufacture a missing archive or make a common oracle independent |

**Selection rule.** From each changed rule, carrier, external dependency or expectation, follow its affected outputs to every distinct first consumer contract and the releases that rely on them. Use one representative per genuinely identical contract and a second one where size, scope, profile or host changes the branch. For every intended refusal also run its nearest valid positive and assert the first reason. For every accepted result inject a change that should invalidate it. If all checks stay green, explain the preserved equivalence as in W2 or add a check for the escaped defect as in N3. Expand to the full relevant suites when ownership or dependency information is incomplete, when registries or common codecs change, or when wider runs repeatedly find omissions. On a small, fast suite the maintenance cost of a selector can exceed its saving.

### 10.3 Backcheck four predictions against change boundaries

The predictions below use the changed responsibility as input. The comparison uses file changes at the stated commits and the executed controls on the examined revision. This is a retrospective check of relevance. Only the anchored example in section 3.3 swaps historical code, so these rows do not date the introduction of a defect.

| ID | Future change and predicted minimum | Historical check and local discriminator | Failure lost by narrowing further |
|---|---|---|---|
| K1 | New source sheet. Check catalogue identity, worksheet role, period and token against raw XML, missing sibling, explicit original policy, managed alignment, full-size cold group and single- versus multi-goal outputs | `68761f10` touched seven implementation files spanning planning, alignment and storage without a coupled test change. B1–B5, L3–L5 and P1–P3 distinguish these boundaries | A parser-only sample misses a correct native table refused by its next consumer and a size-dependent restart failure |
| K2 | New ratio. Check dimensions, a hand fraction, zero and missing denominator, scope, direct and integrated routes, retained derivation and a changed common multiplier | `19cddc6e` coupled shared comparison work with office, snapshot and integrated tests. C2 failed only at the stronger derivation. C3 needed the simple fixed-value cases | Integrated parity alone can accept a common tenfold error |
| K3 | New inclusion rule. Freeze the expected matrix before projection. Test D1–D6 and N1–N4, compare the standalone book, all four members, visible dates, missing positions and approved exceptions | `267f7745` included country projection, economic marts and census tests. The monthly perturbation survived the existing projection test. The independent sum caught it | Dynamic completeness can improve when an obligation disappears. A correct-looking value can have false support |
| K4 | New delivery mechanism. Test fixed membership, permissions, storage level, partial set, receipt lookup, independent readback, duplicate notice, coordinated recovery and actual host failure windows | `aa61d6bf` included a goal-delivery test change. The latest monitoring work also exercises source rollback and restart. F1–F8 distinguish a committed file from a confirmed effect | A successful client return misses an interrupted writer. A saved status misses a lost journal and repeated call |

The stable-name experiment T1–T4 adds one cheap rule to all four selections. Compare the effective arguments, role identities and output obligations at the first consumer even if the operation name and catalogue count are unchanged. Keep known negative obligations when doing so. T3 restored two routes at the cost of the rejection guarantee.

### 10.4 Segment by cost and by the claim that could be lost

| ID | Trigger | Evidence to run or refresh | If deferred |
|---|---|---|---|
| P0 | Each local edit | Integrity and ownership checks, changed validators, small exact examples, wrong-input controls, registration and collection where applicable | The change has no bounded local regression result |
| P1 | Affected input, output, policy or adjacent component | K1–K4 as applicable, cold and warm execution, isolated partial result, downstream calculator or renderer. Compare diagnostic stage and permitted writes | Restrict claims to the tested component |
| P2 | Publisher layout, scale, unit, reference, parser, method, calendar or coverage revision | Pinned current and historical material on each side of a break, a corrected issue, equal-value replacement, a missing issue and the largest relevant edition | Historical compatibility, correction handling or scale remains open |
| P3 | Traversal, sharing, I/O, paging, scheduling, storage or dependency change | Count work and memory at the small, transition and full sizes. Measure cold and warm separately with the same assertions, retention, losses and recovery eligibility | Neither improved resource use nor equivalence at scale is established |
| P4 | Library candidate | Clean source and distributed form, dependencies, imports, reference assets, public entry points, applicable full suites, examples and supported client profiles with exact provenance | A development result cannot certify a distributed library |
| P5 | Every statistical delivery | Compare actual selected revisions, evidence and issue times, expected coordinates, approved omissions, control amounts, previous release differences, member map and independent readback | Keep the prior accepted edition designated. An explicitly limited preview may still be useful |
| P6 | New host, storage, receiver, restart or recovery policy | Repeat F on the real execution boundary including concurrency, permissions, failed lookup, state continuity and retention horizon. Retest after a material change | Local observations transfer only as test requirements |

**Archive policy proposed for P2.** Store immutable input identities, publisher edition and availability, known coverage and breaks, expected coordinates with exact units or justified tolerance, the reason for each negative, the independent extraction method and its reviewer. Group by layout and semantics as well as time. Keep boundary editions permanently in the regression selection while they remain supported. Rotate interior examples and periodically run the full admitted archive. A new rolling file gets a new identity. Review differences against the old baseline before changing expected outputs. An unreviewed download can help diagnose a failure but cannot author its own answer.

**Performance controls for P3.** A scan shared across goals must leave the same eligible roles, cancellations, isolated failures and forbidden writes as separate requests. An optimised history pass must preserve completeness, revision choice, tamper detection and the ability to resume if that was promised. Use G01–G09, A1–A3, B and L before timing and again after cold reopening. Pair baseline and candidate in alternating fresh processes on the same material. Record wall time, peak resident memory, scratch bytes, physical reads, retained bytes, retries and distribution across repetitions. Compare at the same concurrency. W1 under two compression choices supports byte equality on one fixture. That result alone selects no faster algorithm.

**Host controls for P6.** A local reader can establish member identity and values without determining who controls current selection after a disconnect. Ask the destination owner to show one conditional transition from the prior edition, reject a competing stale writer, preserve access to both sets, recover a pending intent, and verify an acknowledgement against one destination and level. Re-read the destination after a deliberate later modification. An earlier stored receipt remains evidence about an earlier action. Current availability is a separate observation.

### 10.5 Make three decisions independently

| ID | Decision owner and evidence | Disposition when evidence is insufficient |
|---|---|---|
| DEV | Component maintainer. The changed contract and its first consumers pass their positive and negative checks. Explain every change in expected values, counts or refusal stage. Match prior failures by actual predicate | Fix an implementation that accepts a forbidden input or refuses an eligible one. Repair inconsistent fixtures separately. A correct guard stays in place. Escalate an ambiguous policy to its owner |
| LIB | Library maintainer. Identify the exact artifact, supported profiles, clean import path, dependencies and retained-data contracts. Cover all advertised routes with the relevant P0–P4 evidence. Check examples against the artifact a user will receive | Withhold the unsupported claim or the candidate that requires it. Missing material and skipped checks remain explicit. A narrowed scope must be decided, named and communicated |
| PUB | Statistical owner and receiver. Fix purpose, vintage, expected set, independent amounts, exceptions, edition membership, previous designation and delivery level. Verify the exact candidate and switch the current designation only on agreement | Keep the old edition current for that use. Allow bounded exploration when safe, with omissions visible. A later correction creates a linked candidate. A lost notice requires settlement of that notice |

`scripts/local_release_check.py` distinguishes a smoke result from its full clean qualification and checks installed artifacts, reference access and examples. The source checks here did not exercise that distribution process. The strict statistical matrix also remains open. Neither a full library release nor a production statistical replacement follows from this work.

**Example for the next analyst.** For G, retain the two headlines, the original scale and note, both source dates, the approved population mapping and the exact operand references with the 160 result. A month later replay the selected pair. A correction to H1 of 270 creates 170 on the same basis. A changed population leaves the original 160 explainable and stops the new subtraction until comparability is established. To replace the four books, rebuild only dependent values where the dependencies are proven, check the unchanged members against their identities, and review the complete candidate as a set. Record any correction to the decision itself as well as any changed number. A single analyst can stop after the qualified subtraction. A recipient needs the edition decision and any unfinished delivery obligations too.

### 10.6 Decide the smallest next experiment for each promised use

| ID | Capability and scope | Independent basis | Executed evidence | Remaining limitation | Smallest stronger check |
|---|---|---|---|---|---|
| A | Compare two register dates after original-free retention | Source dates, November label and manual counts | Both recovered. Reference and resolver interventions separated reuse decisions | Unannounced rule drift can preserve old eligibility | Pin a changed territorial mapping and compare affected areas from a clean reader and a warm reader |
| B | Qualify a corporate worksheet for regional alignment | Edition and native role, manual share and source XML | Correct share, failed alignment. The issued-loan sheet passed physical checks | A valid input fails under the managed policy. Full typed read also stops | Require unchanged B1 positive, all B2–B5 negatives under their intended policies and full typed readback of all three real roles |
| C | Reproduce an office density | Fraction and four contributors | C1 agreed, C3 survived route parity, C4 withheld the mismatch | Synthetic denominator and geography | Reconcile one published territory and one historical perimeter change across all routes |
| U | Explain a reconstructed rounded amount | Independent interval membership and joint feasibility | Empty interval and impossible exact value survived a constructed internal write | Solved path stops before projection. Real snapshots skipped | Repair the internal identity boundary, then require a full positive, one-row deletion and feasible witness on a reviewed snapshot |
| D | Replace four consistent books for a fixed audience | Preselected cells, monthly addition and independent expected member map | D2, M4 and N3 expose three different missing checks | Regional material is partial and mixed inputs are interventions | Use one fully admitted edition, one corrected country value and one stale concurrent publisher |
| E | Reconstruct the January forecast | Publication chronology and manual growth | 110 and 132 verified after reopen. E3 and E4 separate selection from the displayed cutoff | Local January possession unproved | Bind a fact intake to the requested cutoff and a dated receipt, then repeat with equal amounts |
| F | Settle an interrupted release and a lost notice | Recipient bytes, independent readback, durable receipt and separate invocation counts | Local commits, resumptions, queue recovery and a repeated effect attempt observed | No external storage, transport or real recipient qualification | Run F2, F3, F5, F7 and F8 on each promised host with a second authorized reader |
| G | Publish a quarter derived from cumulative headlines | Unit legend, scope, complete calendar and base-unit subtraction | Direct scenarios and a separate rendering adapter reproduced 160,000 RUB | Free text and incomplete end date can survive. No native new-series integration | Carry the two qualified headlines with their evidence through the real derived-to-product entrance and refuse G07 and G08 |

## 11. Conclusions for later synthesis

| ID | Conclusion | Conditions | Evidence and counterexample | Consequence for the user | Destination for review |
|---|---|---|---|---|---|
| S01 | Qualify the exact use at the next consumer | A registered output is promised to another action | A valid debt table opened yet alignment refused it. A passing fiscal assertion could be assigned to an unrelated binding | The user can distinguish a readable table from one fit for a calculation | Current HOW, Target WHAT |
| S02 | Compare quantities against an independent source and contract | Units, dates and populations must survive transformation | 260 − 100 gives 160 thousand on a common basis. A changed coverage note and a coordinated scale error survived numerical checks | The analyst can quote the two headlines while withholding an unsupported quarter | Science, Target WHAT |
| S03 | Qualify calculation and recovery at the promised size | A typed result must survive close | 27,072 source comparisons agreed. A 9,024-row physical group reconstructed directly but exceeded the managed reference limit | The reader knows which representation is usable offline | Current HOW, Target HOW |
| S04 | Keep simple numerical controls beside cross-route tests | Routes share code or evidence | A common factor change survived integrated comparison. An empty interval survived a fresh fingerprint | Users can distinguish a consistent computation from an independently supported number or range | Science, verification |
| S05 | Bind a historical claim to eligible revisions | Publication cutoff or actual knowledge matters | January yielded 110. A February selection under a January label yielded 132. Equal revisions hid the same selection issue | A corrected forecast can coexist with the original explanation | Science, Target WHAT |
| S06 | Freeze expected positions and a separately trusted edition decision | A fixed product may replace its predecessor | One blank changed 6/6 to 3/3. Replacing a workbook and its local digest admitted three inconsistent cells | A smaller or mixed result cannot silently displace the accepted release under the proposed rule | Target WHAT, Architecture |
| S07 | Separate compact status, unresolved effects and recipient acceptance | A process or reply can be lost | Four books survived a lost acknowledgement. Withheld effect history doubled calls under one unchanged status | A successor knows when to look up, finish, decline or wait | Current HOW, Target HOW |
| S08 | Scale verification to the cost of the promise | Development, distribution and statistical replacement have different users | One parameter declaration restored two managed paths. A missing archive still prevents a historical claim | Bounded work can proceed while broader readiness remains explicit | Architecture, verification |

## 12. External evidence

| ID | Source | Exact use and limit |
|---|---|---|
| S1 | [European Statistical System, Quality Assurance Framework, indicators 14.1 and 14.2](https://ec.europa.eu/eurostat/documents/64157/4392716/ESS-QAF-V2.0-final.pdf#page=52) | Coherence checks should address frequency and geographic aggregates. Changes in definitions and target populations should be identifiable. These principles motivate G and D. The particular thresholds and examples here are local |
| S2 | [Laura Inozemtseva and Reid Holmes, Coverage Is Not Strongly Correlated with Test Suite Effectiveness, ICSE 2014](https://www.cs.ubc.ca/~rtholmes/papers/icse_2014_inozemtseva.pdf) | In five large Java systems the association between measured coverage and mutation detection was low to moderate after controlling for suite size. This motivates asking what the Stratbox checks can detect. It gives no quantitative estimate for this Python code |
| S3 | [RFC 9110, section 9.2.2, Idempotent Methods](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2) | HTTP distinguishes the intended effect of repeated requests from the number of attempts and restricts automatic retry of non-idempotent operations under uncertainty. F uses this distinction as an analogy. The receiver tests supply the local evidence |
| S4 | [Bank of Russia, regional corporate new loans, rolling workbook](https://www.cbr.ru/vfs/statistics/BankSector/Loans_to_corporations/01_04_D_New_loans_subj.xlsx) | Publisher location for the series in section 5.3. The cell values, date range and residuals were measured from the exact archived bytes identified there. The rolling address alone cannot identify that edition |
