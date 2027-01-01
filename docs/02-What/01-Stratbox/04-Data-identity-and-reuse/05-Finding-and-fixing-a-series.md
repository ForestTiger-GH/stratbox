# Finding and fixing a series

A search for loans issued can lead to amounts, contract counts or an outstanding balance. A user can keep the search, choose one economic series or cite an exact value. Those three choices must remain distinguishable when the catalogue changes.

**Target definition FS-1.** These proposed Stratbox obligations cover Russian and English discovery, explicit selection and reuse by analysts and authorized applications. Fixing a series means recording which series is meant. It leaves the choice of a particular issue open unless the user also fixes that occurrence.

## Contents

1. Find candidates from different starting points.
2. Resolve a measure and its supported variants.
3. Check dates beyond the visible interval.
4. Save the right object for a future visit.
5. Apply visibility and handover limits.

## 1. What a search returns

**FS-01 · Discovery.** An analyst can look for permitted material by a Russian or English term, a known identifier, publisher, topic, geography, frequency or period. Distinguish a collection, an indicator definition, a concrete series, an observation and a product that displays it. A result must explain enough of the match to tell whether it came from an exact code, title, translation, synonym or related concept. A mere notice can lead to a monitored collection with no supported series yet.

An English description and its recognized Russian equivalent must lead to the same selectable economic definition under the same catalogue, filters and access. Their ordering and permitted neighboring results can differ. A local abbreviation used for both mortgages and all housing loans must expose that ambiguity. A translated title cannot remove a material difference in perimeter.

**FS-02 · Honest search boundary.** State the effective catalogue edition or coverage boundary, applied filters, search extent and any material truncation. Distinguish an exhausted search of the stated visible set from an interrupted search, an unsupported filter and an unavailable source. Showing five matches does not establish that only five exist. A failed search of visible material cannot establish absence outside it.

## 2. Which series the user chose

**FS-03 · Economic identity.** Before treating a candidate as selected for analysis, settle every distinction that can change the answer. Identify the source, definition in force, measure, entity or population, geography, economic period, frequency, origin, quantity kind, unit, dimensions, adjustment and variant. Make defaults and any unresolved choices apparent. A caller may use an unambiguous exact designation under a known definition. Ranking, popularity or a single visible suggestion cannot silently choose between materially different meanings.

| Candidate for company lending in region A | Why it can appear | Eligible for a request for published unadjusted amounts newly issued in Q2? |
| --- | --- | --- |
| New loan contracts, count | Same transactions and population | No. Counting contracts cannot supply a monetary amount. |
| Outstanding loans on 30 June | Same subject and endpoint | No. A stock is a different quantity. |
| New loans, national amount | Same flow and unit | No. The territory is different. |
| Regional issuance, seasonally adjusted | Same measure before adjustment | No. The variant changed. |
| Published regional issuance, required population and currency | Matches the intended series | A candidate for use once period, issue, access and evidence qualify. |

**FS-04 · Authorized derivation.** If the exact published series is unavailable, the user can distinguish a proposed calculation, estimate, proxy or alternative source from the requested publication. A substitution needs an applicable method and permission under the requested terms. Return its actual identity and limits. A question requiring an official quarterly amount cannot be answered silently with the sum of three monthly figures.

## 3. What the displayed period leaves out

**FS-05 · Period support.** Distinguish advertised history, observed issues, presently retrievable material, permitted observations and intervals suitable for the chosen method. Identify gaps and qualifying evidence for each requested series. The display interval and the interval required to answer may differ. The user must be able to limit access to additional inputs and see the analytical consequence of that limit.

For an April–June result, an eligible direct quarter, three disjoint months and two calendar-year cumulative closes are different routes. The cumulative method needs the March close even though March is outside the chart. With June 260 and March 100 on a confirmed common basis, [QI-03](../01-Statistical-objects/01-Quarterly-increment.md#2-calendar-and-quantity) permits the nominal difference of 160. Filtering the display to Q2 must not silently discard the March operand. A prohibition on reading March rules out that route unless the necessary authorized evidence is already supplied and its use allowed. The monthly route needs its own complete selection.

## 4. What to save

**FS-06 · Persistence of the choice.** The analyst can retain the following three objects under applicable custody terms. Identify which one was saved and what must be resolved again. A personal preference does not become an amendment to a shared catalogue.

| Saved object | What remains fixed | What may change on return |
| --- | --- | --- |
| Search | The question, terms, filters and requested scope | Current visible candidates, rank, translation and coverage |
| Favourite series | Explicit source and economic definition including the selected variant | Available issues under that definition |
| Citation | The occurrence and exact quoted assertion under [IS-06](04-Issue-selection-and-historical-use.md#4-a-correction-that-changes-the-sign) | Permission, underlying availability and suitability for a new use |

**FS-07 · Catalogue replacement.** If a code moves, show whether its former identity and applicable dates still correspond. A confirmed equivalent rename may preserve a favourite with its prior designation recoverable. A split, merge or changed scope requires a new decision wherever the earlier meaning cannot be recovered. An unresolved favourite must not jump to the highest-ranked replacement. A saved search can find the new entries. The old citation must remain identifiable on its own evidence.

## 5. What another person can see

**FS-08 · Disclosure and handover.** Apply the current audience's rights to candidates, suggestions, counts, saved items, values, evidence and explanations, including what can be inferred by combining them. A recipient can be allowed to see a definition and denied its values. Avoid revealing hidden series through differences in hints, counts or diagnostic detail. State any resulting limit at a safe level.

A colleague opening a selection needs the [usable context of an extract under CR-07](02-Compact-records-and-detached-extracts.md#5-what-follows-the-extract) or an independently permitted route to the same evidence. The sender's search rights do not travel with a link. An application must also respect [EA-04](../../03-Engine/01-Execution-profiles/01-Application-work-and-host-authority.md#2-when-application-work-begins). A compact remote display remains subject to [MR-03 and MR-06](../../05-Mobile/01-Remote-capabilities/01-Remote-inspection-and-decision-limits.md).
