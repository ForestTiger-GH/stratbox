# Which quantity did the reference retain?

Work 12 on SYN-001 E with M. A source refreshed through one scenario can yield an aligned table, a retained copy of the input to alignment and a product based on the aligned table. Following the first reference can recover a perfectly valid number in the wrong representation. The distinction survives an exact round trip.

Use SRC-056 for all 94 lines of the six G025 guides. Read their respective earlier uses at `b025dff8ae7a52fdb0671c906aed64da38385fcd`, especially SYN-002, 008, 009, 036, 038, 049, 051 and 055. Direct paths start in src/stratbox/ at S except tests and examples. These are static predicates, written expectations and independently calculated cases. There is no execution verdict.

## 1. What was sent to storage?

UF01–02, CP01–04, SC01–03 and LS02. At sdk/client.py 40–58 source listing selects a page of at most 200, by default without feeds. The existence of one entry in that list settles neither the applicable publication nor the ability to interpret it. The linked examples/source_route.py at `39380804a4ac96987df7286991da20940c437794` and S has one blob `c5b2d1a56122d010443cf8d696b393994ed4dda1`. Lines 17–38 demonstrate the caller declaring a series, issue and media type, supplying bytes and printing outcome and dataset identity. A successful response is a condition in that example. The example by itself proves no observation date, economic scope or durable copy.

Compare actions/scenarios/series/refresh.py 13–77 with _recipe.py 7–63 in the same folder. The supplied dataset branch validates. The following alternatives take tables, physical evidence or supplied material. With no such input the source check can supply direct evidence on the fixed route or lead to acquisition, mapped extraction and a merge. The order of these branches describes recipe construction. It cannot authorize every input combination or imply a fresh source check after a caller supplied data. A view can be sufficient for a different action while being outside this scenario's input vocabulary.

Let D be the dataset entering the optional alignment branch and A its output if selected. Assume the settings are supported and the caller explicitly requests the relevant effects. Read the names as outputs of the recipe.

| Requested | Dataset returned | Effect inputs | Meaning of the short reference |
| --- | --- | --- | --- |
| Align and produce a product | A | Product from A | Neither retention nor ingestion reference. A product reference has its own output. |
| Align and retain | A | Encode D and retain its representation | Retained representation of D |
| Align and ingest | A | Snapshot of D | Dataset snapshot of D |
| Align, retain, ingest and produce a product | A | Both operations on D, product from A | Retained representation of D. The two other references remain separately named. |

In this table supplying a general destination also activates retention. The ingestion-only example assumes no general destination and can have its own dataset destination. Without alignment the product also uses D. D itself can already contain earlier interpretation. It is not necessarily the original publication. Lines 34–37 preserve the pre-alignment binding. Lines 44–63 assign outputs and required completions. A required completion can fail. The graph does not guarantee simultaneous publication of these three effects.

Across the four binary choices of alignment, effective retention, ingestion and product, six of sixteen combinations select alignment and expose the short reference. Choose one of three nonempty combinations of retention and ingestion and either presence of a product. In all six the reference points to the earlier stage. A further six expose the reference without this stage change. Four have no such reference. This counts graph alternatives with supported settings, not reachable configurations of every domain. With D equal to 438 in millions and A equal to 0.438 in billions, applying the visible label to D silently increases the amount a thousandfold. A known exact transformation and the right definitions can recover A from D. The bare reference alone cannot supply that rule.

## 2. Can a number be used?

SC01–03 and EP01–03. Under shared/data, materials/carriers.py 15–97 and materials/attribution.py 13–72 distinguish material, a durable locator, a staged value and an assertion. `physical.py` 45–79 can retain original material alongside a workbook or token map. The map can be empty. A missing read qualification cannot be reconstructed just from an extension. In datasets/models.py 15–65 typed source uses, assessment, history and semantics can contribute to dataset identity. Some fields allow empty defaults. A dataset object alone cannot establish that the intended archive member or release was identified. See SYN-055 §§1–3 for the additional market, currency and period interpretations in a real reader.

**A complete list on each axis is weak evidence.** For two territories and three required dates let each of six positions be either present or absent. To see every date choose first territory alone, second alone or both for each column. Of the 27 possibilities two lack a territory. Among the remaining 25 only one has all six cells. Six have three cells, twelve have four and six have five. I enumerated all 64 masks and also all 512 for three by three. In the latter 265 have both axes complete and only one fills the grid. A separately specified applicability mask can change the conclusion. Two territories each assigned exactly one date can jointly owe two cells.

`shared/data/assessment.py` 44–137 and 175–201 distinguish axes from joint expectations and the assessment's own completeness. In tests/integration/standard_routes/test_partial_coverage_reuse.py 17–39 and 61–96, the closed example expects one missing member with a positive check of the evaluation and no positive assertion of full coverage. Permitting partial coverage can avoid new work. Revoking the supporting qualification defeats reuse even when the old partial result survives. With an open expectation, allowing partial results fails to establish reuse in either mode. This is a prospective distinction between obligations and knowledge of their population.

**Pairwise arithmetic.** Under shared/data/datasets/calculations.py 18–39, 186–234 and 348–395 actual operands still matter after matching. A scientific profile requires pass or conditional applicability here. A numerator of 5 and a denominator of 10 are insufficient without the declared grain. The branch without a relation requires agreement of units and scales. A relation can instead supply scale conversion and an output unit. A repeated denominator can be ambiguous. A missing one differs from a matched zero, which can return an undefined ratio. A demand for matched sets adds the reverse population check. A right-only observation need not fail the looser lookup.

For changes the default pairing by adjacent surviving rows and a required calendar lag differ across gaps. An absolute change from −2 to 3 is 5. The percentage branch can classify the sign change and leave the percentage undefined. A previous zero is a different reason. A fixed accumulated window may also be required. No pairing by row order can assign the missing accumulation basis of an event count.

## 3. What did a period conversion establish?

PC01–06 and EP02. Compare actions/operations/calculations/timeseries/aggregate.py, actions/commands/timeseries/aggregate.py 10–22, core/commands/timeseries.py 27–31, shared/data/period_conversion.py 20–119 and shared/time/aggregation.py 28–106. The common calendar normalizes the source label and checks actual period ends, finite decimals, integers excluding booleans, duplicates, frequency and measure kinds. The caller still owes homogeneity and comparable revisions. Source frequency must be at least as fine as the target.

| Rule | Sufficient calendar input under the rule | Check that remains |
| --- | --- | --- |
| Sum | Every constituent flow. Months 1 through 12 valued by month number give quarters 6, 15, 24 and 33. The second uses April 30, May 31 and June 30. | No overlap. Removing May defeats 15. A recorded May zero gives 10. |
| End | Final stock, point measurement or point rate. March alone can support a March close. | February cannot replace an absent March. |
| Direct | Native frequency, one end. The unit and measure must be declared. This direct rule imposes no narrower list of measure kinds. | A December monthly value is still monthly. |
| Ratio | Same source and target frequency with rate, ratio or index. | The calendar test alone cannot recover the comparison base. |
| Year to date | Annual target, final cumulative flow, index or ratio. | A December monthly change cannot supply a full-year comparison. |
| Difference | Cumulative flow at the end and at the preceding close, except a window starting in January uses the end alone. | A change of basis or incompatible revision defeats subtraction. |

Two labels for March 2020 such as the month string and its exact end conflict even when their amounts agree. With only January and February and no explicit bounds there may be no closed quarter, giving insufficient history. Extending the upper bound through March allows a missing operand to be shown. An earlier operand can lie outside the visible output. The code preserves findings, qualifications, lineage and source uses. It computes a new assessment over target ends. No change of frequency repairs an upstream incomplete assessment.

Under actions/products/regional_mart/periods, derived.py 27–60 and inputs/finance_rules.py around 43 use the shared function directly. This agreement is dependent. A significant contrast with SYN-051 §2 is the local precision rule in aggregation.py 67–77. For multiple terms it measures the largest adjusted exponent minus the smallest exponent, refuses a span above 100,000 and sets precision to at least 28 or the span plus four. For the three signed inputs of SYN-051 the span is 16. With normal exponent limits, all six orders at 28 digits give one. Fixing precision at 16 in a separate forecast can lose a unit. The number of dates alone cannot account for this difference. The precision argument is limited to accepted spans and permitted arithmetic conditions.

## 4. Can a later reader recover it?

SC03–04 and LS01–03. The registry at `shared/data/codecs/registry.py` 12–24 and 55–109 checks admitted type and schema, rejects the session-local staged reference on resolution and permits controlled addition of definitions with conflicts checked. This is a vocabulary supplied to the reader. A portable body cannot oblige that reader to admit another class. A nominally identical dataset can still require an additional supported representation.

In tests/core_target/test_value_codec.py 83–117 the expected restored workbook evidence retains formula, lexical precision and source identity, with a different value fingerprint from that of the source. Changing units or typed source use can change identity. The assertions in `tests/unit/base/test_dataset_snapshots.py` 33–54 and 64–133 distinguish decimal scale, changed content, destination scope, a missing snapshot and an unconfirmed effect with one invocation. The declarations at `actions/operations/processing/dataset/retain.py` 9–28 and `actions/commands/artifact/commit.py` 13–39 instead compose encoding and a storage write. They expose a reference to material. A verified storage operation is narrower than a future successful load or a fresh semantic judgment.

Keep the command catalogue, closure over individual domain codecs, the history and operational guarantees of each provider and actual downstream recovery open. Reopen for changes to recipe branches, role binding, calendars, representation, permitted use, reader vocabulary or effect guarantees. Return selected effects to O and H, interpretation to M, file and route compatibility to B. The analyst's question about exactly which value is on hand returns to Work 10.
