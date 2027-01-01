# Which calculation survives a change of forecast authority?

Work 05 and 06 under DEC-390 at 70b6e978d89d3cba780bc14f67139f9800b9320a. For the author or reviewer using the Python workspace, separate the entry, available operand, chosen result, comparison and permission to seal. Follow sources/SRC-049. Read P1559–1571,1651,1920 and T300–302 in full. Compared all nineteen bodies including P1577 at 40137c4b, eb397d1b and 9340d34e. All unchanged. SRC-340 covers storage and clients. Use coverage/SRC-007,020–021,050,054,087, the two current Forecast guides and the commitments in SYN-321. Static only.

## 1. Which number did the rule see?

P1559 introduces the family. P1560.16–77 uses P2037.24–116 onward for canonical starts, ends and finer periods. Shift preserves frequency. A complete partition sorts by calendar position, rejects a gap, overlap, crossing or equally coarse operand. A close needs only the matching final finer end. P1566.18–121,128–244 requires finite decimal entries with at most 1,024 digits and absolute exponent at most 2,048. Cell identity uses indicator, scenario and period. The document validates entered, required and output periods against a nonempty declared set, and protects their ends through the fact cutoff. An input may come from an earlier period outside that set.

P1564.19–93, P1651.32–35. Positive base-unit scaling on a single matching accepted dataset row uses precision 3,072 then the historical value bounds. Check explicit endpoints even with a matching label. An endpoint label or no label needs both endpoints. String filters act before ambiguity, unit, status and scale checks. Reported, derived and reconstructed values can all qualify. The stored observation identity describes the row. Preserve the earlier selection, release and as-of limitations in Forecast How 02/01 §2. T302.19–65 expects 100 and 50 million normalized units, rejects the preceding cutoff, uses both scenarios without the original live reader and expects retail outcomes of 53.75 and 57.5 million.

P1561.22–103,105–150,153–237. Exact decimal digit tuples distinguish entries. Missing text skips, an explicit empty edit clears. Invalid supplied fields can accompany candidate changes but exclude application. Valid draft changes may carry blocking calculation findings. Changing rules needs a different version if unequal. Numeric equality of decimal tolerances can obscure a representational difference. An unchanged-version save still compares the payload at P1565.76–86. See T302.68–90 and Forecast How 01/01 §§1–5. Keep the same document, basis and counter. No new clipboard or workbook importer inferred.

## 2. Nine admissible operations

P1566.124–173 and P1569.13–116. Same scenario throughout. A single calculation per output, separate validation rules, unique rule IDs. Check the calendar before unit checks. The conditions below are material discriminators. They cannot establish semantic suitability of an economic definition on their own.

| Operation | Inputs and ordering | Failure or limit |
| --- | --- | --- |
| close | Same stock at a finer period ending on the target day | A March close alone cannot close a year |
| sum | Same flow, complete partition, add from zero in input order | At 16 significant digits a small addend before cancellation can vanish |
| weighted_average | Same average with paired matching-period weights in one weight unit, complete partition | A negative weight fails. A zero total cannot define the division. |
| compound | Same growth, complete partition, multiply one plus each fraction in chronological order then subtract one | A missing period invalidates the rule even if it would have zero growth |
| ratio | Two same-period amounts with quotient unit or unit 1 when equal | Zero denominator fails |
| growth | Same series in adjacent periods, current over prior less one | Equal frequency, previous period required |
| growth_yoy | Same formula with lags 12, 4 or 1 at monthly, quarterly or annual frequency | A neighboring month is insufficient |
| level | Same level one step earlier times one plus a dimensionless growth | The growth must be for the current period |
| fx_total | Local plus foreign times local per foreign, same period | Distinct units. A matching quote label cannot prove a suitable fixing date. |

T300.20–39 distinguishes a missing last observation from a missing last rule operand. Lines 42–66 expect 0.4641 compound growth and 140/6 average, reject the wrong quote and zero total weight. Lines 69–79 preserve both 100 and 105 after selection, with a signed difference of −5. Lines 82–91 compare an independent quotient alongside a cycle. These four tests do not test every allowed method and authority combination.

## 3. What can still be displayed?

P1562.17–76,121–153. Initial state contains entries and historical cells replicated across scenarios. Reuse requires equality of document ID, indicators, scenarios, rules, facts and required cells. Propagate entry tuple changes through dependent outputs. Recalculate affected keys. Schedule calculation rules except those with entered authority, then inspect entered-authority and validation rules. After independent work, every outstanding order-dependent calculation receives a cycle error. A dependent of a cycle may therefore carry the code without being a cycle member. Arithmetic uses precision 16–1,024, default 50, ties to even, exponent limits −4,096 to 4,096. A missing required output gets an error even if the rule itself only supplied information.

P1562.79–118 and P1571.9–25. Invalid calendar or unit, or entered authority without the entry, gives an error. Missing inputs give an error for derived authority or a required rule except where an existing entry explicitly governs. Otherwise give information. An arithmetic failure depends instead on blocking. In these early exits an existing entry can survive, without evidence of a completed calculation. A downstream rule can use it. A validation rule can report a missing primary after calculating its comparison, and never installs a replacement.

For an available pair compare the current value less calculated, allowing the greater of the absolute allowance and the absolute calculated value times the relative factor. Exact agreement has no discrepancy. A nonzero difference inside the inclusive limit gives information, outside gives an error only for a blocking unresolved comparison and a warning otherwise. A successful calculation with both alternatives keeps the current value unless derived governs. Selecting authority under P1651.76–90 changes only the calculation. Check the independent validation. The rule ID on the cell cannot list those separate checks.

P1567.10–51. Each scenario requires both annual levels. Without entered growth the annual corporate close can come through Q4 from December. With entered corporate growth, the level rule uses the previous year and growth. The Q4 comparison becomes a validation. An entry 108, prior 100, growth 0.10 and December 111 can therefore show two discrepancies on one key. Under derived authority the level comparison is −2 and the independent closing difference is −1. Under entered authority the latter becomes −3. The second keeps blocking. Absent intervening detail is a different condition. Use the same three amounts to test any stronger reading of the selection.

The 33 distinct literal forecast codes from P1559–1571 and P1651 match P1920.4–41 both ways. Category assignment does not determine the severity of a given finding. Reopen for changed numerical bounds, input selection, graph ordering, preset, validation, serialization or display.
