# Which mapping, which scenario and which result?

Work 09,05–06 under DEC-371 on the same cut and ordinals as coverage/SRC-317. Let C be S/domains/russia/cbr/calculations/sors, X its crosswalk directory and W be S/domains/russia/cbr/products/corporate_lending/sors. This is a recipient's comparison of four packaged resources to the current calculation, What CW-1 and a workbook. It does not evaluate a loan portfolio.

## 1. Recover both maps

X/mapping.py 23–74 reads the manifest, legacy atoms, node membership and class edges in that order. Within capture each name has a cached read and use. For each file feed its base name in UTF-8, unsigned eight-byte big-endian size and raw bytes to the same SHA-256 stream. Independent reconstruction gives 12,041 bytes with framing and f336e203ca882cfd0621f8e835b035393ca483e63bf6aa1ec0c591e0ce735038. A caller can compare an expected identity. Deriving it from the resources in use only labels them. The digest covers both alternatives and excludes the classifier.

Use X/mapping.py 76–237, X/problem.py 110–210 and C/registries/okved2.py 55–96. In the packaged semicolon table the 3,043 rows give 21 empty codes, 3,022 distinct nonempty codes and 88 two-digit class codes. Compare with the class population of the actual retained source. Expand each range inclusively over valid codes, deduplicate within a specification and reject invalid individual codes or empty results. Require unique parts, known memberships and one specification per part per scenario. Check full part and class coverage, presence of technical use and restriction of economic parts. Distinguish the actual full reach of the technical part from a mere presence check.

| Scenario | Economic pairs | Classes with several economic origins | Largest economic multiplicity | Technical pairs | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| core | 89 | 1 | 2 | 88 | 177 |
| broad | 117 | 26 | 3 | 88 | 205 |

Compare each printed CW-02 part in atom file order to the independent expansion, key by part and exact class code. Both differences are empty for each set. Broad adds 28 and drops zero. For CW-03 take Total then the first appearance of each named node. Check meaning against both columns of headings, left then right. Compare memberships by heading and part. There are 42 explicit pairs across 25 headings plus all 25 parts in the constructed total. All 67 agree in both directions. The 25 outgoing and 88 incoming relation groups per scenario have scoped identifiers. They count kinds of conservation rows in the map, not all instantiated equations. Class 05 has fuel mining and technical use in core. Broad adds other mining. No positive flow follows from that permission.

G040 60.14–91 test_mapping.py checks core properties, identity mismatch, the remainder, technical use and scoped relations. Its expected identity comes from the same material. G040 56.213–249 test_crosswalk_operations.py uses a replacement feasibility session, core, four named resources and unresolved values without a benchmark. Neither supplies observations of the recipient's installation or both actual solutions.

## 2. Establish what completed

C/contracts.py 148–175 and X/stages.py 123–161. A newly constructed config defaults to disabled. The direct input stage on a full optimal strict result with retained source bundle, validated contents and no supplied config selects feasibility with core. A prior model supplies its config unless overridden. Explicit disabled fails here. Check nonempty unique known names, single policy cardinality, mapping identity and source lineage. The envelope policy can have just one member. X/stages.py 78–95,164–278 retains closure conflicts and limits and requires an acceptable status to advance. X/analysis.py 39–63,200–588,808–913 distinguishes feasibility, target selection, attempts and completion. The run label derives from strict model and configuration. It cannot order retries.

All optimal scenarios give OPTIMAL. A feasible set with the rest proved infeasible, including by closure, gives OPTIMAL_WITH_REJECTED_SCENARIOS. A feasible case with unresolved alternatives gives PARTIAL. With none feasible distinguish INFEASIBLE, SOLVER_UNAVAILABLE and INCOMPLETE. The latter four statuses cannot certify a completed workflow here. An optimal feasibility comparison still need not have completed all target solves. A successful side can improve a bound while another stays at the earlier certified limit. Keep diagnostics for selection, completion and time and solver records with scenario, target, direction and attempt. The short lower and upper solve labels alone omit distinctions in the attempt records.

## 3. Read the bound and trace its owner

X/analysis.py 591–769,770–913. Group feasible rows by region, class and metric within one result. Combine smallest lower and largest upper. Any attained end within point tolerance of the respective extreme counts. The resulting row lists contributing scenarios. Coverage also depends on the disposition of the others. Certification requires coverage and certified component bounds. At 628–630 the first feasible grid supplies the row template. The aggregate is_lp_certified at 742–745 is recomputed. The two lp_lower_certified and lp_upper_certified fields survive from that template. Assigning them to the two outer limits can attribute a proof to the wrong scenario.

C/strict/certification.py 27–71 and C/publication/rounding.py 34–78. Distinguish two attained ends within point tolerance, a single publication bucket and an interval requiring more than one print. Keep endpoint tolerance separate from rounding tolerance. An existing primary fact can coincide with an identified range without generating a new accepted fact. Preserve the earlier row. Only a final accepted conditional result fills a gap.

W/contracts.py 35–66 and W/pack.py 14–27,58–81,115–190. The default regional view and facts project available columns. Separate strict, conditional, audit and strict summary views. Neither the selection of individual extra views nor the default supplies the full diagnostics. Keep native configuration and diagnostics. Trace the exact optional bounds, mapping and solve views in the recipient guide. Preserve the distinct records use in How 08/02.
