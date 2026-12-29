# Evidence scope and source reconciliation

## 1. What the starting inventory establishes

The preparation snapshot is `ForestTiger-GH/stratbox@3f458c0fddcf8269cece1d6a762af69eb79da862`, tree `785b541ed6cf7b25cee88cc03b762efbf943d3ad`. It precedes the program and routing edits. It contains 5,661 tracked files, including `docs/.gitkeep`. The three CSV projections in [source accounting](sources/) record locations and identity comparisons only. No claim has earned semantic coverage, currentness or acceptance by inclusion. Use current governing instructions at execution.

| Input | Meaning and reconstruction |
| --- | --- |
| `SRC-001_Source-partitions.csv` | Forty disjoint paths. For a tree, expand every descendant blob. For a file, take that blob. The primary snapshot identity is repository, cut and path with the recorded Git object. Verify the union against the complete recursive tree, file counts and byte totals. A path outside the partitions is a delta. |
| `SRC-002_Prior-locator-check.csv` | Join each source ID to the earlier census in `../consolidation/sources/CENSUS.csv` at the preparation snapshot, blob `8a411751a2bd004ef785a079047fdea4db8e476b`. Compare only within the same repository at the cuts below. This projection preserves the old keys. |
| `SRC-003_Research-files.csv` | Direct lookup for the 97 research files. Decode the UTF-8 percent-encoded path once relative to `../research/`. The intake key is permanent for this representation. `prior_same_path_id` signals a locator match only. Never renumber these keys when new studies arrive. |

Rebuild from the bound Git trees with a complete recursive read, descending subtrees if a response is truncated. Compare sorted paths and blob IDs, including small administrative files. In a checkout, `git ls-tree -r -l -z <revision>` gives the leaf population. Git mode, path, byte count and identity matter separately. The source partitions and research lookup use ascending path order at preparation. Preserve these files as the initial cut. Keep later additions and dispositions in segmented service records with exact predecessors. No new index is an independent source of truth.

### Comparison with the earlier census

All 566 old path and blob pairs resolved against their own four historical Git trees during preparation. The 351 Stratbox records comprise 338 at `8459dc58922b7e8df853cf1d9e8131fa9e132580` and 13 at `388e3d61ec01350d3b7d35ea4a97a21db0b36f97`. The 198 Windows records use `959e9c4ce1441124af5111c1e025041714e04d3b`. The 17 external platform records use `a4d87c643e620e54e04083d4d0b8d867513e7065`. All original material-unit fields remained `unaccounted`. Retain the useful prior extractions and review limits. Redetermine each material disposition for this program.

| Repository compared at preparation | EXACT | CHANGED | UNIQUE_BYTES | MANY_BYTES | UNLOCATED |
| --- | ---: | ---: | ---: | ---: | ---: |
| stratbox at the preparation cut | 55 | 51 | 38 | 6 | 201 |
| stratbox-windows at `4348d8f3e23bd2c2787feda81d4edade282a8b6a` | 158 | 37 | 0 | 0 | 3 |
| AppDock at `dc8dabac7c7a0abd0e5c16331e78a9bb4a0b1c1d` | 8 | 5 | 2 | 0 | 2 |

Compare the original path first. `EXACT` retains the same bytes there. `CHANGED` supplies the replacement blob at that path. Otherwise search by the old blob across the same comparison tree. `UNIQUE_BYTES` supplies one candidate path, `MANY_BYTES` requires disambiguation and `UNLOCATED` lacks a path or byte match on that cut. The byte-match count includes the original path only if its blob is unchanged. Decode candidate paths once. Compare edited or moved content, history, purpose and consumers before joining lineage. Missing current paths may preserve valuable knowledge in history. A matching blob alone cannot prove the same role.

Four previously registered files in the first two research branches require comparison with earlier text. Resolve `SB-SRC-0015`, `SB-SRC-0023`, `SB-SRC-0025` and `SB-SRC-0041` through the old census. Neither 05 nor 06 belonged to that census. Never add 566 to the current file count. Some entries overlap and some belong to external implementations. Do not recover the lost original questionnaire. Qualify its surviving representation and distinguish separately confirmed direction.

## 2. Required search across the project

| Starting groups | Scope and first questions |
| --- | --- |
| G001–G008, G027 | Entry rules, packaging, dependencies, public examples, ignore and automation boundaries. Cross-check stated support against actual contents. Read workflow definitions without dispatching them. |
| G009 | Former consolidation. Read source and unit records, decisions, open questions, gates, reconciliations, coverage, checks and older checkpoint where relevant. Identify claims assumed by old checks and unresolved evidence. Do not resume its procedure. |
| G010, G019–G021 | Refactoring and three release evidence families. Account for all 16 and 2,077 files respectively. Compare scope, decision, test populations, exceptions, measured costs, traceability, raw evidence and residual issues. Reopen underlying records where summaries omit conditions. |
| G011–G014 | Notes, original studies, early cross-topic work and additional topics. Revisit UI, analytical and machine clients, extensions, behavior, human authority, concurrency, observability and deployment as well as data. |
| G015–G018 | Operation and processing research, later studies, navigation and earlier research brief. At preparation 05 and 06 contain 24 and 12 studies respectively plus their READMEs. Reconcile results from different commits and experiments. Check actual arrivals including any forecast series beyond RESE-012. Check for RESE-013 through RESE-015 and later results on every intake delta. A brief, filename or reserved number cannot stand for a result. An outstanding study does not stop independent work. |
| G023–G025 | Prepared destination, 19 earlier files and 268 files from the previous publication. Recover scientific arguments, operational knowledge, decisions and limits from all roles including previous current guides, changes, qualification bundles, LDD and LCD. Resolve broken historical routes at their original revisions. Treat code sketches as design evidence only. |
| G029–G039 | All production owners, package-level guides, contract exports, domain definitions, resource files, catalogs and examples embedded in source. Determine real decisions, constraints and contradictions. Check domains by publisher and operation, including monitoring-only routes. |
| G022, G026, G028, G040 | Benchmarks, scripts, checks, notebooks, examples, tests, fixtures and expected outputs. Find usable instructions, counterexamples and requirements absent from formal studies. Inspect without executing repository code. |

The expected population includes other available Stratbox knowledge discovered in history, moved or removed files, release notes, unresolved decisions and substantive issue or change discussions where accessible and relevant. Resolve old paths at their original Git revisions, including the layout before archiving at `563156da0f9a42b5f925eb2a5f38d3642fb757bc`. Follow references to missing premises and inspect material changes, reversals and superseded designs. Bind additional inputs with the reason and exact revision. Do not count regenerated copies of the same evidence as independent. Report the boundary of any unexamined external material.

Use the current Windows repository for Windows implementation claims. Compare its code, manifest, client documentation and tests with the actual public platform contract only where the boundary matters. Recheck admissions for separate products at their owners. No external project internals or restricted sources enter the publication. Historical claims do not grant present authority.

## 3. From files to meaning

1. At entry compare the full tree against the intake and the last confirmed delta. Classify live control changes and program outputs separately from evidence. Avoid treating the program's own commits as an endless stream of research. Inspect unexpected edits in either write area. At subject completion and final review check for additions, changes, moves and withdrawals. Carry late arrivals explicitly and reopen only the affected scope. At final audit bind an exact cutoff and report any later unresolved input.
2. Associate every file, including every added file, with one primary identity and a reasoned treatment. Keep Topic, Result, underlying evidence, translation, derived representation, duplicate and predecessor distinct. Keep one current record for each decision about a source. Query it in both directions. Use exact partition and rule plus named exceptions for homogeneous evidence only if the population can be regenerated exactly and unique outcomes remain visible.
3. Read all substantive research and explanatory documents in full. Read long materials in verified ranges. Inspect tables, examples, diagrams, qualifications, changes and negative results. Reconstruct claims from the relevant code, data definitions, formulas, tests and consumers. Inspect the distribution and exceptions in machine evidence, including compressed and bundled records when safely readable. Never run archived code. A directory label, file extension, earlier summary or sample cannot exclude an entire population. Record any unreadable material and its impact.
4. Maintain separate dimensions for membership, read extent, extracted meaning, reconciliation, placement and verification. Every material unit needs an exact source and span or structured selector, scope, force, underlying support, conflicting or dependent claims, reasoned disposition, publication owner and verification route. Preserve conditions, alternatives, exceptions, uncertainty and counterexamples. Group related claims only when their disposition and scope genuinely coincide.
5. Keep, qualify, merge, split, replace, reject, defer or exclude with grounds. Retain a protected unknown in generic terms only. For each important publication claim walk back to a public observation, derivation, verified owner decision or explicitly proposed choice. Trace each input forward to its final use or justified residue. Separate scientific source use from the Git location index. Never use an earlier synthesis as the sole authority where original grounds exist.
6. In `coverage/` keep bounded records by theme and stable input range. A useful record identifies the exact input range, decision under test, received meaning, destination by stable ID or plain locator, check, status and next open boundary. For example, a test of the latest available vintage must identify which clock was used and a later revision that would change eligibility. An unchanged number does not settle that question.

The inventory is a starting point for a new analysis. Only completed reader and preservation tests can establish successful transfer.
