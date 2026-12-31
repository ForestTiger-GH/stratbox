# Identifying series across report formats

**A chart can preserve every value and reverse the conclusion.** An analyst sees a solid line ending at 160 million and a dashed line ending at 150 million. The caption says “Actual and plan”. If the solid line shows the actual amount, the result is 10 million above plan. If it shows the plan, the result is 10 million below.

Suppose a workbook, a briefing and a printed copy use different subsets of the same series. Can a reader follow a series from one chart to the next? The answer depends on which distinctions remain visible, which key the reader has and which comparisons the report promises.

## Contents

1. Check what identifies each line.
2. Test whether two strokes work throughout the report.
3. Choose where to put names when space is limited.
4. Add a four-series overview and a second reading condition.
5. Check what the recipient can actually conclude.

## 1. Which line is the actual amount?

Consider a quarterly comparison of new lending. Keep the date, currency, population and measurement basis fixed. The following invented amounts are exact. Both forecasts were made before the outcome was known.

| Role | Meaning | Amount in millions |
| --- | --- | ---: |
| A | Actual outcome | 160 |
| P | Plan | 150 |
| B | Forecast under the base assumptions | 170 |
| S | Forecast under the stress assumptions | 130 |

A workbook plots A first and P second. Its key assigns the solid stroke to A and the dashed stroke to P. A writer preparing a slide sorts the series by increasing amount and gives the first one the solid stroke again. The old key now gives the wrong answer. If the key disappears during copying, the two visible strokes by themselves leave both signs possible for a reader who lacks the table.

Compare the name and role of each series with the **actual line it describes**. A correct new key on the slide would settle the local comparison. A promise that a series keeps its stroke throughout the report would still be broken.

For the next examples assume each panel compares a known pair. Its own correct key travels with it. Two different visible marks let the reader associate each line with its role. When the marks coincide, assume position, color and prior knowledge cannot settle the association. Names attached legibly to the lines themselves can settle it. These are assumptions about available evidence, including what survives copying.

## 2. Can two strokes work throughout the report?

Require a series to keep its stroke. Start with three panels.

| Comparison | One possible assignment | Consequence |
| --- | --- | --- |
| A with P | A solid, P dashed | The first panel works. |
| P with B | P dashed, B solid | The second panel works. |
| A with B | Both solid | The third panel needs another distinction. |

Starting with A dashed reverses every stroke and leaves the same failure. **Any two of these panels admit a common choice. All three together do not.** Checking a report two panels at a time misses the conflict.

### A test for a larger report

Make one point for each series. Link two points if a panel must distinguish them by stroke alone. Leave out a panel where direct names settle the association. If another panel still needs the same distinction, keep the link.

1. Choose a starting series and assign it one stroke. Give every neighbor the opposite stroke.
2. Continue from each newly assigned series. If a link joins two series that have already received the same stroke, stop and retain the two routes that led to the conflict.
3. When no further series is reachable, start again in another connected group. Include an isolated series as a group of one.

Each step along a link reverses the stroke. A closed route of odd length would require its starting stroke to reverse on returning to itself. Conversely, a conflict in step 2 gives just such a route. Follow the first path out, take the conflicting link, then return along the other path. The paths to the equal strokes have the same parity of length. Adding one link makes the total odd. If no conflict appears, the assignment itself proves feasibility.

Within a connected group, choosing the first stroke determines every other stroke. If any strokes are prescribed in advance, try the two orientations of that group. All prescriptions must agree with the same orientation. On the chain A–P–B, fixing A solid and B dashed is impossible even without a closed route.

With no conflicts and no fixed strokes, each of g groups permits two independent orientations, giving **2ᵍ** assignments. If the report followed the rule, a reliable named example fixing one stroke in each group selects a single assignment. Without such evidence, finding a possible assignment cannot tell a reader which one the writer used.

## 3. Where are direct names worth the space?

Now compare every pair of the four series, one panel per pair. Suppose the layout permits direct names for both lines in a panel at the following costs. The costs represent extra space, in invented units. Charges add across panels. There is no separate charge for the choice of stroke.

| Panel | AP | AB | AS | PB | PS | BS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Cost of naming both lines | 1 | 3 | 4 | 4 | 3 | 8 |

For any assignment, pay for every pair on the same side of the solid/dashed division. That is necessary because the marks coincide. It is sufficient because every other pair has a usable key. Additional names would increase the cost.

Interchanging solid and dashed preserves cost. Put A on the solid side. Each of the other three series can be on either side. The eight rows exhaust the choices.

| Solid series | Dashed series | Panels needing names | Cost |
| --- | --- | --- | ---: |
| A | P, B, S | PB, PS, BS | 15 |
| A, P | B, S | AP, BS | 9 |
| A, B | P, S | AB, PS | **6** |
| A, S | P, B | AS, PB | 8 |
| A, P, B | S | AP, AB, PB | 8 |
| A, P, S | B | AP, AS, PS | 8 |
| A, B, S | P | AB, AS, BS | 15 |
| A, P, B, S | None | All six | 23 |

With six units of space, name the lines in **AB and PS**. The cheapest individual panel, AP, has no place in that solution. Spending one unit there first leaves five, which cannot complete the job. The minimum over assignments that already need AP is eight. Adding AP to an assignment that had no need for it costs at least seven in total.

For n series, fixing the first stroke still leaves up to 2ⁿ⁻¹ choices to compare. For a proposed set of named panels, the simpler test in §2 checks the remaining links directly. If a fixed form prohibits naming a particular pair, its members must keep different strokes. Dropping that panel to save space would change the report.

## 4. What changes with an overview and two copies?

Add a page showing all four series together. Its key must identify them without direct names. Each series has a stroke, solid or dashed, and a point shape, circle or square. Both features survive on the overview. **All four combinations must now be used.**

Each pair panel goes into two further copies. In one, only the strokes remain distinguishable. In the other, only the shapes do. Both copies need to work independently. Adding the two direct names once at the source fixes the pair in both copies for the same cost as before.

A pair can dispense with names only if its two marks differ in **both** features. Solid circle and dashed square qualify. Solid circle and dashed circle fail in the shape-only copy. Each mark has exactly one partner differing in both features, so the four marks form two disjoint pairs. There are just three choices of which series to pair up this way.

| Pairs needing no names | Cost saved out of 23 | Cost still required |
| --- | ---: | ---: |
| AP and BS | 1 + 8 = 9 | **14** |
| AB and PS | 3 + 3 = 6 | 17 |
| AS and PB | 4 + 4 = 8 | 15 |

For the first row assign A solid circle, P dashed square, B solid square and S dashed circle. Check AP and BS in each copy. Name AB, AS, PB and PS. The minimum is **14**, even though each copy viewed in isolation suggests a cheaper solution if the overview is forgotten.

### Which condition raised the cost?

Remove only the overview. Give A and B the same solid circle and P and S the same dashed square. Each copy now needs names only for AB and PS. Six units suffice. The stroke-only copy already requires six, so the second copy by itself did not increase the minimum.

Alternatively, keep the overview and suppose a third feature with two distinguishable values is permitted and reliable. Each pair copy now loses at most one of three features. Write 0 and 1 for the two choices of each feature.

| Series | Stroke | Shape | Third feature |
| --- | ---: | ---: | ---: |
| A | 0 | 0 | 0 |
| P | 0 | 1 | 1 |
| B | 1 | 0 | 1 |
| S | 1 | 1 | 0 |

For example, the third feature might distinguish filled markers from hollow ones. Every pair differs in exactly two columns. Remove any one column and each pair still differs somewhere. No direct names are needed under these new assumptions. If only one column survives, two series share each remaining mark. The guarantee has ended. An extra feature may also have its own cost or be unavailable in the required form.

## 5. What can the recipient conclude?

Check one real comparison in the final copy at its intended size.

1. **Recover the terms.** Identify the issue, observation period, units, forecast dates and assumptions. A plan and a forecast can have the same value and different meanings.
2. **Follow each name.** Match the key, direct names or a permitted companion table to the plotted series after any sorting. Confirm that the visible strokes, markers and labels remain distinct where needed. A label available only on pointing can disappear from a printout.
3. **Check the scope of the convention.** A correct local key can identify a pair. A global key mapping a single stroke to one of four roles cannot do that job on its own. If a panel has lost its key, obtain the matching source or report the ambiguity.
4. **Inspect the actual copy.** A substituted font can clip a name, a line can obscure another at a crossing, and the two points can coincide. A requested style, a common template or an unchanged document author field cannot establish that the reader received the required distinction.

With the verified table in §1 the actual amount exceeded plan by 10 million and fell short of the base forecast by 10 million. A cropped comparison containing 160 and 150 with no way to assign the roles establishes an absolute gap of 10 million. It leaves the sign of actual less plan open. If even the scale is lost, the amount of the gap also needs confirmation.

## Related reading

- [Reconcile a workbook and a briefing](06-Reconciling-a-workbook-and-a-briefing.md) when the correct series appear to disagree after rounding.
- [Check what a reduced chart preserves](../../04-Desktop/01-Analytical-interaction/07-What-a-reduced-chart-preserves.md) when the drawing omits observations.
- [Check a missing report style](../../04-Desktop/01-Analytical-interaction/03-Restored-choices-and-effective-settings.md#5-competing-defaults-and-a-missing-profile) before interpreting a replacement.
- [Verify a delivered statistical edition](01-Verifying-a-delivered-edition.md) before treating copies as parts of the same issue.
