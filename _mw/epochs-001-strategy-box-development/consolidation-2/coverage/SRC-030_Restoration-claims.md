# Which SORS claims depend on the date, model or proof used?

Work 12 on SYN-001 M with V. Read with synthesis/SYN-029, whose numbered sections give the reconciled answers, worked objections and direct controls. This record identifies the historical statements to be tested. A criterion, report of a run, mathematical implication and assertion in a test each carry different weight. No official books, actual execution or present acceptance are inferred from the text.

## What was read?

S is `8dd5bc5f7c5713098bc08dd3e28b17742758e59e`. Resolve G024 and G025 through sources/SRC-001. Of the 19 G024 files in tree `fcadb35b50e81a028317413e42915b87612148a4`, the complete assigned directory is `docs_old/1.0/cbr_sors_restoration/`, tree `52d496f355fd441617a2f82136ffaf1eb2783823`. Of the 268 G025 files in tree `f0d0a89e5d6dc914ceba867a3d578e0e54fc0877`, X is the single assigned file under `docs_old/2.0/science/data-and-knowledge/`. All are mode 100644. The short letters apply only to this pair of records. Four digits refer to SB-SRC rows in the earlier G009 census. The counts are inclusive lines / bytes.

| Key | Prior row or group | File | Size | Git blob | SHA-256 |
| --- | --- | --- | --- | --- | --- |
| A | 0066 | `acceptance.md` | 29 / 4245 | `6ea78d94e9b609118e45e1cf435c805146e7c6d0` | `808f423d48e3f18d37ceb94ac9db27a3c373efc39e6a0bd14fb07202b2cd54a3` |
| B | 0067 | `architecture.md` | 154 / 6325 | `f5b25c8da93d358cb9ab5caa649490d39428944a` | `7b05b6c68c246e83226f3ee111b84230338ab97ff8bacb43a4c09090aca0fa95` |
| C | 0068 | `crosswalk.md` | 23 / 1670 | `58ec165aa27659513fe1a6388daee739fddc32ae` | `f69d05c45504a1c67b49830ecc1b7c7de0ab3142a3f4aa9ed8ab4afb7f583ff9` |
| D | 0069 | `diagnostics.md` | 15 / 1659 | `1b02853dddb81049b71508424806bb342d52f2b1` | `6e946a4395c3c4a01e6c2f5579467fb78c7ca62ff0e966dafac73239ad91d7bf` |
| E | 0070 | `execution_modes.md` | 12 / 1183 | `4859ed950201d071f19634de73d4f193baf3569a` | `8cbaed20f052cc0cc75a0f246a0417dc1cd20c6c6000159ca6bb903440d32a33` |
| F | 0071 | `implementation_report_2026-08-05.md` | 101 / 6607 | `780ccc90a9cb2dcc25fedb3d5ccf789ee6397dd2` | `0996c1f6946e664efdc1de705c6d57b3ce6edbb295db9d4a4d2d990caee70ff9` |
| H | 0072 | `implementation_report_2026-08-06.md` | 108 / 7155 | `99a84c156b1053bc98436517338660c604d69563` | `9cf9fbc05618314fa7c3dc69e8ab3300fbd021e41bc749c0f31093f916aeffb2` |
| J | 0073 | `implementation_report_2026-08-07.md` | 210 / 11435 | `497bb940abdb6c9b26f0ee956518fcf7a66c12fa` | `ca54ad82f737bb4b9c5307a3822fc8e83d605b9a0fb5ed21ad4bebadcabcab9b` |
| M | 0074 | `methodology.md` | 120 / 11782 | `2174e3771c07274c5451a72ba93c1214fc9dbbfa` | `7aebf6b1c2a7a516850a7f189a1992ce0d58cdd703c124132bcb94844433fb8c` |
| P | 0075 | `pivot_and_export.md` | 25 / 694 | `8c39f91341ccb9b6985bee45ee30dc54c5a1d070` | `94b247ec1464d60de69df4bc0b604d2db8f6ba0165006ad4519c6f4fd3f74abc` |
| R | 0076 | `result_grids.md` | 49 / 1748 | `954a7ce07b1bcd16d73c3e6c4f3a79dc6643cc5a` | `7cd7aff63d8465ce9baf3da9953a76f0f640a5d3b4183b59568c5c6eb82c344d` |
| S | 0077 | `source_contracts.md` | 17 / 1235 | `5fe5dd389c39b18ed63d3b24cc2fcfc124084fa2` | `ce70738b334f42ff721245c7a57eea7d511eea60121fd595dc978846152e48c9` |
| X | G025 | `sors-evidence-surfaces-crosswalk-and-audit.md` | 140 / 25084 | `9c4fdc331633bf36ee250a1ae4855b31d932914f` | `8c4d0b8155ef8fc876aa031211da00052579a23bc5e3bd093beac1dd5aea6ad1` |

Read all 863 + 140 lines. Each partition below runs from line 1 through the recorded last line, including headings, examples, formatting and intervening blanks with the adjacent proposition. References to individual lines within groups locate finer claims. Section numbers following the groups refer to SYN-029.

### Which editions can be joined?

- `f1a4a696f1545c69d126e3b926d287e9de23f0b0` under `docs/cbr_sors_restoration/` has M unchanged but the August 7 report has blob `e688d87e1f3ce360f040b4b0d3aa836f64deaef1`. Lines 1–38, 40–70, 72–109 and 144–177 describe **0.7.0**. Its corporate-only July example has 16,450 rows including history, 1,119 tokens, six localizations but zero positive inherited region/class facts. The reported public call has 24,058 provisional facts and zero accepted with solver unavailable. At `822455d518b4257702380904b9b6f52789199ea1` the directory difference is confined to A, B and J. J now describes **0.8.0** under the same date and name. The old edition is a control for the apparent disagreement between M and B, outside the 13 assigned items.
- The latter directory tree recurs under `docs_old/cbr_sors_restoration/` at `8459dc58922b7e8df853cf1d9e8131fa9e132580` and `563156da0f9a42b5f925eb2a5f38d3642fb757bc`. The latter also has X under `docs/science/data-and-knowledge/`. At preparation `3f458c0fddcf8269cece1d6a762af69eb79da862` and S both match the table at their assigned paths. Path changes supply no replication. Dates of reported work, observations, edits and availability remain separate.
- Compare G009 at S, tree `63a7e1b179008cacff6fa955fb2fedb7c9213402`, `sources/CENSUS.csv` blob `8a411751a2bd004ef785a079047fdea4db8e476b`. The twelve exact matches at the 8459dc58 cut carry prior full-read status with accounting outstanding there. The later G009 reading records under `coverage/` containing SORS and the corresponding `units/` entries give earlier transformations. A/B map to the nine entries in `SORS-ACCEPTANCE-ARCHITECTURE-09.jsonl`, C/D/E/P/R/S to the eight in `SORS-LEGACY-TECHNICAL-NOTES-08.jsonl`, F/H/J to the twelve in `SORS-AUGUST-REPORTS-12.jsonl` and M to SB-MAT-LEGACY-FRG-SORS-02–05 in `FRG-SORS-LEGACY-ORIGINALS-09.jsonl`. X compresses these same claims. Preserve X's additions and objections separately from corroboration.
- Use the actual terminal lines above where `SORS-LEGACY-SIX-WHOLE-READS-2026-10-12.md` line 5 counts one extra line apiece. Keep F46–65 and M118–120 explicitly even where prior semantic ranges leave them implicit. The earlier specialist comparison in coverage/SRC-005 samples S3–16, A5–13 and J39 for stock versus flow. Its use cannot settle the rest of these claims. The current program comparisons use the cut at `d8a2c871309197de153a4582cf56a107bb75f3f9`, SYN-001 blob `e57115b430adb5c614450596b2a54b083c672a69` and sources/SRC-005 blob `d636dd67d2607852cc26e3140b5d41bc942df8ad`.

## What would the historical criteria have tested?

A1–4 sets the status of A5–29. One line per numbered condition. X57–62 calls the following regrouping complete. The paired X rows are an interpretation, including adverse readings, of these same 25 intentions. Compare the individual obligations before relying on X's labels.

| Lines in A and X | Criteria and limiting case | Use |
| --- | --- | --- |
| A5–7 / X63 | 1–3. Disjoint 85 × 88 bases, three distinct scope identities, corporate targets and grid only. Disjointness concerns atoms within a cube. The three portfolios overlap by construction. | §§1, 3 |
| A8–9 / X64 | 4–5. Keep each source's original interval through numerical processing and long derivations. The final target can be much less precise. | §2 |
| A10–13 / X65 | 6–9. Close interval, zero, inheritance and dominance rules. Same metric and scope, disjoint exhaustive children, no cross-scope token merge, ordinary bucket feedback versus a latent point. Equal integers fail as identity evidence. | §§2–4 |
| A14–17 / X66 | 10–13. Explicit overdue dominance is consistent with component arithmetic. Scope dominance needs both closure and LP. Endpoint assumptions follow premises. Global feasibility gates acceptance even after local success. | §§1, 3–4, 8 |
| A18–20 / X67 | 14–16. Include linear metrics, minimize maximum then total source distortion inside the original intervals, require a single bucket throughout the optimum. A witness alone is insufficient. | §§4–5 |
| A21–24 / X68 | 17–20. Relax the maximum objective, retain source constraints, price whole-model L1 against its relaxed optimum, protect possible zero by default, require a common witness for preferences and selections. Test which alternatives are actually searched. | §§5–6 |
| A25–27 / X69 | 21–23. Repeat deterministic closure after promotions. Final value follows the ledger, bounds retain a separate use, conditional mapping remains distinguishable. | §§4, 7–8 |
| A28–29 / X70 | 24–25. Repeatability and the July corporate six through auxiliary constraints without weak selection are separate challenges. A rerun of an arbitrary solution could be perfectly repeatable. | §§3, 9 |

## Which assumptions create the target?

Here and below S followed by line numbers denotes the source contract. Bare S denotes the pinned repository revision.

| Lines | Claim extracted and scope | Use |
| --- | --- | --- |
| S1–4 | Observation identity includes input digest, sheet position, date, geography, classifier, measure, currency, value and interval. A file digest alone omits economic identity. | §1 |
| S5–16 | One date, expected sheets and categories, uniqueness, sign, rounded currency balance, overdue limit, regional/district/national and inter-source totals, Arkhangelsk and Tyumen atomization. Checklist only. | §§1–2 |
| S17 | History 01_05_D remains evidence, linked in principle to the same quantities without duplicate LP rows. Compare actual binding eligibility. | §1 |
| B1–19 | Stock inputs through a bundle to scope-specific component and metric quantities, aggregates, exact additive and order relations. | §1 |
| B20–48 | Partitions, persistent interval state, ledger and local tokens precede sparse compilation, global feasibility, strict and strong bounds, relaxed competition and protected choice. Reclose after promotions before corporate output. This is a proposed order, including a named helper path. | §§3–6, 8 |
| B49–70 | Nest corresponding components, transfer information only through dominance, keep tokens separate and auxiliary quantities out of user pivots. | §§1, 3 |
| B71–85 | The ledger supplies the number. Complete partitions support both latent additivity and token localization. Printed 6 and 5 can coexist with 10. Explicit matching child plus zero siblings precede localization. An inherited 6 limits the amount to a bucket. | §§2–3, 8 |
| B86–104 | Overdue in each currency and total, portfolio subsets and like-support aggregates justify different inequalities. Upper bounds move to the child and lower bounds to the parent. Compile atomic scope inequalities. | §§1, 3–4 |
| B105–112 | Fixed source precision and variable target uncertainty coexist. A larger joint model retains a restricted objective catalogue. Its per-solve cost remains open. | §§2, 4, 9 |
| B113–123 | Minimize the maximum absolute deviation from source representatives, then total deviation within tolerance of that maximum. The first minimum is data-dependent. | §5 |
| B124–139 | Price each imposed bucket against free L1, keep every source interval hard, optional additional maximum cap, decisive saving plus global budget for preferred. | §§5–6 |
| B140–154 | Default weak zero guard coexists with stronger zero proofs. Five grades from strict through source-preserving and optimal to preferred and selected constrain descendants. | §§6, 8 |
| M1–8 | Latent amount and integer in millions answer distinct questions. Unit six allows a half-open interval. | §2 |
| M9–23 | One 85 × 88 × 4 decomposition, performing and overdue by ruble and FX, six linear outputs. Four named corporate books and optional history. Earlier scope than J. | §1 |
| M24–42 | Exact sums, residual upper and lower bounds, nonnegativity and endpoint reachability. Hidden national totals add across regions even where rounded representations disagree. | §§2, 4 |
| M43–52 | [0, 0.31] prints zero. Localize one positive token by known matching children and zero siblings, intersect supports to a singleton, exclude debt/performing substitution. The sufficiency claim needs an additional premise. | §§2–3 |
| M53–58 | Bucket versus point feedback, no extra latent pass for redundant bounds, emergency limit blocks solver handoff. Compare the stricter stopping condition at S. | §4 |
| M59–69 | Endpoint grades 0–3 combine controlled choice in one grade. Sums and residuals inherit the maximum premise grade. Read old numbers only under this definition. | §8 |
| M70–75 | Require initial and renewed global feasibility. A publication-induced conflict has its own proposed status. | §4 |
| M76–85 | Bound both directions on the current system for metrics or components. Dynamic rows transmit constraints on sums after updates. | §4 |
| M86–107 | Two-stage distortion followed by renewed min/max across the entire optimum. The proposed redistribution of residuals supplies a criterion, with no error-frequency evidence. | §5 |
| M108–113 | Earlier enabled selection requires both widths, 3 million and 1% of the chosen bucket. Shared L1 witness, connected groups, bounded batches on one face, no earlier batch as premise, renewed closure and feasibility. | §6 |
| M114–117 | Retry the strongest search after any new fact. No-change round terminates. The named round-limit exception excludes incomplete success. A stronger algorithm may still depend on weak input. | §§4, 8 |
| M118–120 | Separate legacy classification after primary closure. Do not feed its assumptions back as official evidence. | §7 |

## What did a reader or caller expect to see?

| Lines | Historical use and limitation | Use |
| --- | --- | --- |
| E1–8 | First closure always. None retains feasibility, targets uses explicit scope, priority limits unresolved finite narrow candidates with a metric preference, all removes the cap. Search omissions leave uncertainty. | §4 |
| E9–12 | Optional internal components support cascades without replacing six outputs. Selection policy governs the weak stage and leaves step and numerical tolerance alone. | §§4–6 |
| R1–24 | Main grid keyed by region, class and metric. Current accepted value, publication and latent statuses, method, tier and strength, bounds, observation/partition/fact/proof keys, primary and acceptance flags. Field names alone cannot prove resolution. | §8 |
| R25–36 | Restored is the primary-flag subset. Ledger retains superseded records. Four internal components carry endpoint evidence and publication facts. Compare X36's stronger claim. | §8 |
| R37–49 | Disjoint partitions, tokens, inheritance, promotions, passes, rounds, surface-specific target bounds, rounding profiles, selection attempts, solver runs and conflicts answer distinct audit questions. | §§4–8 |
| P1–4 | Primary pivot derives from the regional grid. The phrase covering all official methods leaves the force of a selected value ambiguous. | §8 |
| P5–25 | Optional workbook sheets for restored facts, ledger, current components, partitions, inheritance, promotions, passes, rounds, bounds, profiles, attempts, derivations, constraints, runs and conflicts. Names and flags are edition-specific. | §8 |
| D1–9 | Diagnose feasibility and conflicts first, then closure stop, ledger method and supersession, token root, anchors, partition and singleton support. Parent plus zeros is insufficient. | §§3–4, 8 |
| D10–15 | Then surface bounds, distortion, batch decisions, solver status, cost and iterations. A stronger independent proof can replace a weak one. Dependence alone cannot lower a tier. | §§5–6, 8 |
| C1–8 | Legacy atoms, membership and edges are conditional. June 1 incompatibility of core and broad with some money totals is a report tied to those assumptions. | §7 |
| C9–19 | Prospective inclusion requires all relations compiled, conflict-free closure, global feasibility, versioned profile and no soft benchmark flows in proof. Additional local horizons were a possibility. | §7 |
| C20–23 | The named research operation keeps scenario conflicts available separately from strict results. | §7 |

## What do the three dated reports actually attest?

All dates in this section are in 2026. August dates identify the reports. June and July dates identify the balances described. All counts, timings, changes, diagnoses and checks in this table are attributed to the respective report. No common executable, input digest or environment for the three trials is established.

| Lines | Reported change, observation or negative result | Use |
| --- | --- | --- |
| F1–9 | August 5, 0.5.0. The retired bridge optimized a factorized minimum-reclassification profile then imposed an objective cap. It answered a narrower question. | §7 |
| F10–21 | Explicit region × legacy atom × allowed new class × component flows serve both classifications. Shared columns conserve money without a fallback objective. | §7 |
| F22–35 | Core residuals give forestry 02, other mining 08, other construction 43, other machinery 26 or 27, other transport equipment 30, exclude 51 from other transport/communications and keep 58 with pulp/paper/publishing/printing. Technical unallocated mass can widen bounds. | §7 |
| F36–45 | Compile flows with legacy, national, district and strict component constraints. Close residuals and prove feasibility before uncapped extrema and scenario envelope. Fill only a point or determined bucket. | §7 |
| F46–65 | Crosswalk config, result and operation replace their bridge counterparts and package with an explicit compatibility break. Bounds, facts, scenarios, mapping, relations, variables and constraints accompany pivot/XLSX, wide ranges blank. Historical interface only. | §§7–8 |
| F66–85 | Claimed tests cover resource version/completeness, corrected destinations including 58, no universal economic fallback, residual cascade, 100/90 split, wide, provisional and unavailable cases, orchestration, one-sided tightening and unresolved scenarios. Real performance was opt-in. Books and production solver absent. | §§7, 9 |
| F86–91 | Optimal, infeasible and closure-infeasible resolve scenarios. Timeouts and missing solver block robust acceptance. Track mapping, scenario identities, coverage, supporting relations and every permissible allocation of the published settlements mass. | §7 |
| F92–101 | 64 passes, five skips, package built and imported with mapping 2026.3, legacy bridge absent. Separate SciPy synthetic check gives 90 and 10. Solver distribution unavailable there for Python 3.13, production dependency retained. Missing dbfread affects general smoke/import. | §§7, 9 |
| H1–16 | August 6, 0.6.1, rules sors-rkvs-2026.5. Investigate one regional class component through successively linked equations and require uniqueness. | §4 |
| H17–31 | 29,920 targets, persistent graph, affected closure, one sparse LP, local to connected horizons, outer approximation, coordinate uniqueness, bucket distinction, ledger, priority cascade, global gate. Mapping stays separate. | §§4, 7–8 |
| H32–44 | Initial columns used semantic bounds despite prior conversion. 135 forbidden touches. Apply inward point tolerance on initial, refreshed, publication and mapping bounds because one floating-point step can be too small. | §2 |
| H45–54 | Negative residual clipped to zero activates the sign constraint. June 1 gives 29,918 components locally permitting zero, two positive Moscow lower bounds and 11,274 publication zeros preserved. | §2 |
| H55–63 | Persistent connected session, refreshed columns, local simplex/global IPM, retry incomplete directions only and audit algorithm, session and basis/state reuse. Historical cost strategy. | §§4, 9 |
| H64–67 | Row deletion with retained variables is invoked to transfer local uniqueness globally. Need consistent projections, assumptions and nonempty global set. | §4 |
| H68–85 | Five June books including cross-check, 16,450 observations, 85 regions, 88 classes, 76,118 quantities, 46,198 sums, seven initial passes, 29,920 active variables, 1,318 official constraints and 409,200 nonzeros. | §§1, 9 |
| H86–102 | Optimal feasibility, zero open-end touches, 11,274 component facts at publication precision and no positive points in the checked set. Moscow 64 overdue FX lower bound moves from 44,950.5 to 45,219 million. Hard, degenerate maximizations remain. | §§2, 4, 9 |
| H103–108 | 57 domain passes including compiler, endpoints, retry and reuse regressions. Production highspy is distinguished from external SciPy–HiGHS low-level checking of the real sparse instance. | §9 |
| J1–13 | August 7, 0.8.0. Extend 0.7 with narrow ambiguous choices, overdue monotonicity and auxiliary segments. Preserve source precision. | §§1, 5–6 |
| J14–27 | Three nested 85 × 88 × 4 cubes. Scope in all identities, tokens local, dominance only across scopes, corporate-only targets, main and component views. | §§1, 3 |
| J28–42 | Six auxiliary books cover national totals, activity, SME district sections, regional SME and entrepreneur margins. Exclude the volume sheet. July 1 gives 18,266 observations, 55 of 55 checks passed. | §§1, 9 |
| J43–61 | Upper down and lower up for overdue, scope nesting and comparable aggregates. Atomic nesting also has hard rows. | §§1, 3–4 |
| J62–82 | Two separate inherited sixes in Udmurtia class 47 overdue FX. SME lower and corporate regional upper produce corporate closure six before choice. Former corporate range about [0, 6.5). | §3 |
| J83–101 | July 89,760 atomic variables, 228,098 quantities, 451,371 relations, 3,962 partitions, 198,178 compiled rows, 1,571,680 nonzeros and 74,800 corporate expressions. | §§1, 9 |
| J102–115 | Tens of thousands of facts motivated indexed feedback. Approximate seconds for loading, quantity graph, publication graph, first closure, seeded follow-up are 3.1, 11.8, 2.8, 11.7 and order one. Unstable sandbox. | §9 |
| J116–128 | Hard half-step and date-specific maximum optimum followed by capped total optimum. | §5 |
| J129–144 | Preserve source intervals through accumulated uncertainty. Compare each temporary corporate bucket's total cost against relaxed L1, optional maximum degradation cap absent by default. | §§5–6 |
| J145–154 | Default excludes targets with a possible zero from weak selection. Lists inheritance among routes to zero. Contrast M49's positive seed with indirect zero consequences. | §§3, 6 |
| J155–174 | Optimal, preferred and selected grades include descendants. Distinguish both L1 optima, strong maximum and actual maximum at the relaxed witness via absolute deviations. | §§5, 8 |
| J175–183 | Indexed array updates and direct current-record counts replace repeated scalar frame updates and sorting. Persistent topology permits seeded passes. Claimed preservation of mathematics requires a separate equivalence check. | §§4, 9 |
| J184–194 | 70 passes and one skip in scope. Full suite 94 passes, seven skips and one missing dbfread failure elsewhere. Integrity passed, import check partial for same reason, July fixture opt-in. | §9 |
| J195–210 | Regressions for dominance, identities/tokens, accumulated range, zero guard, preference, actual residuals, preferred ledger and inheritance. Optional highspy 1.11 to below 2 absent. Structural and deterministic claims survive separately from a complete production solve. | §§3–6, 8–9 |

## Which propositions does the later article add or change?

| Lines | Relationship and disposition | Use |
| --- | --- | --- |
| X1–4 | Scientific positioning and reference to an implementation account. Its use of “current” belongs to its own edition. | §9 |
| X5–12 | Restates S, adds the duplicate and geography challenges. Duplicating an identical hard row leaves its feasible set unchanged. Different definitions, inconsistent values or repeated objective weights matter separately. | §§1, 5 |
| X13–20 | E and M with limited-search and presentation warnings. A feasible chosen number can look official after its tier disappears. | §§4, 6, 8 |
| X21–28 | C with explicit limits on generalizing June, local edges and soft proportional bridges. | §7 |
| X29–36 | Main accepted representative versus primary subset claimed to require source-preserving or better support. Test this extra restriction against R27 and actual selection paths. | §8 |
| X37–44 | Ledger history, components, localization, search and conflict records answer different questions. Extra workbook sheets can be omitted only within what the reader is promised. | §8 |
| X45–50 | D's diagnostic sequence and independent supersession. Proof after conditioning on a choice is a countercase. | §8 |
| X51–56 | Limits to rounded statistics. Calls for exact sources, period coverage, mode, conflict, profile and endpoint checks with installed solver. Self-containment claim concerns reader use, leaving evidence trace separate. | §9 |
| X57–70 | Scope and mapping to A detailed above. X57–62 introduces the eight groups, X63–70 assigns one row per group. | §§1–9 |
| X71–78 | Qualified trial status, provenance at release, nested atomic scopes, assumed cost advantage and split between sums and inheritance. Distinguish a valid localization rule under added assumptions from entailment. | §§1–3, 9 |
| X79–85 | Strong face, global relaxed budget, alternative bucket objection and independent replacement. Specify which set contains the alternative. Independent completeness review expressly outstanding. | §§5–6, 8 |
| X86–95 | Lines 86–91 qualify the report table. Lines 92, 93 and 94 summarize F, H and J respectively. Compare each report's own scope and unsupported backend extrapolation. | §9 |
| X96–101 | H's 135 touches and sign repair plus explicit challenge to inward conversion in both directions. Zero reachability is local to the active restrictions. | §2 |
| X102–107 | Adds nonempty global set, projection preservation, failed converse and timeout limits to H's local proof. | §4 |
| X108–123 | H and J size comparison, line 122 timings. Observations, types of relations and classes of constraints change together. Ratios fail as speed measures. | §§1, 9 |
| X124–131 | Recasts July as a falsifiable case. Distinguishes unit, packaging, synthetic, source and production evidence, general failure and sector-specific limitation. Requires execution evidence beyond the cited implementation. | §§3, 9 |
| X132–135 | Four versus five tiers. M's combined tier 3 loses a distinction. Its contents cannot be decoded by a later enum alone. | §8 |
| X136–140 | Two emergency limits, bucket versus point feedback and historical joint batches with both M thresholds. Preserve the shared-witness question across changed selection regimes. | §§2, 4, 6 |

The audit unit is a claim under its actual conditions. Reading X36 backwards reaches R27, whose flag carries no grade threshold. Following M110 forwards reaches a different competition in B136 and J141, then §6's narrower candidate population. Following J67–79 reaches a conditional mathematical claim, a test of part of the path and an outstanding real-data question. These comparisons depend on the exact editions. Reopen the affected groups for a changed text, source identity, model assumption or execution receipt. Other G024 and G025 files, the rest of G009 and independent verification remain outside this partition.
