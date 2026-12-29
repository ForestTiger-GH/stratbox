# Disclosure across separate views

A reader opens a regional summary on a phone. Hours later a notice supplies an amount after charges. Neither view includes a row count. The reader can recover the count exactly if the two views concern the same extract and use a known charge per row.

The same calculation can explain a discrepancy to an authorized analyst and disclose a restricted fact to another audience. The following invented amounts show how to distinguish those cases. They provide no evidence that a specific device delivered, displayed or retained a message.

## Contents

1. Recover a count from a stored amount and a later notice.
2. Identify which facts remain hidden even after combining the views.
3. Change the extract while keeping the displayed amounts fixed.
4. Calculate the remaining uncertainty after rounding.
5. Judge a proposed disclosure in light of earlier access.

## 1. The count implicit in the difference

Assume a single extract. Each accepted row contributes signed quantity times price to the gross amount. A return has negative quantity. The charged amount subtracts five units once for every accepted row, including a return. There are no other deductions or rounding in the first example.

For North, the stored gross is 300. The later amount is 290. Subtraction gives ten units of charges. Division by five gives **two accepted rows**.

Either view alone can leave the question open. With unrestricted positive amounts one row of 300 and two of 150 give the same gross. One row of 295 and two of 150 give the same charged amount. The ambiguity disappears when the reader can join gross and charged amounts to the same population. A count of accepted rows need not equal a count of persons, transactions or items sold.

## 2. What the count cannot recover

Consider these four possible histories. Within each, the unit price is 150 in North and 90 in East. Each number in a quantity column represents one accepted row.

| History | North quantities | East quantities | Gross North, East | Charged North, East | Charged total |
| --- | --- | --- | --- | --- | --- |
| A | 3, −1 | 2 | 300, 180 | 290, 175 | 465 |
| B | 2 | 2 | 300, 180 | 295, 175 | 470 |
| C | 2 | 3, −1 | 300, 180 | 295, 170 | 465 |
| D | 4, −2 | 2 | 300, 180 | 290, 175 | 465 |

A summary showing 480 before charges and 465 after them reveals three rows in total. Both A and C fit. They allocate the charges differently. Attributing the entire difference to one region would miss that distinction. With the regional pair as well, the reader can separate A from C. The reader still cannot separate A from D. The quantity returned in North could be one or two. Even the identity of a particular sale is outside this evidence.

The total alone can be appropriate when the reader needs only the combined cost and may know the combined count. A regional explanation demands more. Sending only the total after charges can still disclose the regional answer if the earlier view and another permitted region already determine the missing amount by subtraction.

## 3. A changed extract

Hold the two visible North amounts at 300 and 290. One possible history keeps the original two rows. Another starts with gross 300, then replaces the extract with one row of 295 before the second calculation. The notice still says 290. The new count is one. A common title, period and arrival sequence have failed to identify a common population.

More generally, subtracting the new charged amount from the old gross gives the new charge **plus the change from new gross back to old gross**. A difference divisible by five can occur even when the populations differ. Conversely a difference that cannot equal a whole number of charges challenges at least one premise. It cannot say which assumption failed. Check the extract, acceptance rule, charge basis, units, precision and applicable period.

An explicit distinction between editions can prevent a mistaken explanation. It can also help a reader match another retained view to the right notice. A label that improves accuracy can increase the precision of a disclosure.

## 4. How much does rounding conceal?

Start a wider example. Allow arbitrary positive whole currency amounts across possible extracts. Within each extract use the same rows for the two amounts. Keep the charge at five. Each display rounds separately to the nearest ten with ties upwards.

A displayed 300 comes from a gross of 295 through 304. Displayed 290 after charges comes from 285 through 294. The true difference ranges from 1 to 19. Its only possible positive multiples of five are 5, 10 and 15.

| Count | Possible gross | Example gross and charged amount | Number of distinct amount pairs |
| --- | --- | --- | --- |
| 1 | 295 through 299 | 299 and 294 | 5 |
| 2 | 295 through 304 | 300 and 290 | 10 |
| 3 | 300 through 304 | 301 and 286 | 5 |

For each row, shift the charged range up by five times the count and intersect with the gross range. Each surviving gross fixes one charged amount. The counts in the last column describe pairs of amounts. There can be many underlying extracts for a pair. The table gives no probability of a particular count.

**Now give the reader one more fact.** Suppose North has a fixed price of 150 and integral signed quantities. Gross must be a multiple of 150. Only 300 remains. One row gives 295 after charges, which rounds up to 300. Two give 290 and three give 285, both displayed as 290. Quantities (3, −1) and (1, 2, −1) provide the respective witnesses. An independent limit of at most two rows now reveals the exact count again. In the wider example the same limit still allows one or two.

For positive real amounts the rounding intervals would instead be [295, 305) and [285, 295). Differences are strictly between 0 and 20. The same three row counts survive before the extra restrictions, while the finite counts of pairs no longer apply. A different tie rule requires a fresh endpoint check.

## 5. Who could see both?

For a disclosure decision identify the recipient, purpose, exact views, side information that can reasonably be combined and the facts that may be learned. Include a local copy obtained earlier, a notification preview on a locked screen, an exported table and a second device where applicable. These are possible paths. A record of dispatch alone establishes neither display nor comprehension.

Consider three distinct situations.

- **The analyst may know the count.** The paired figures support a useful check when both refer to the same extract. If either is rounded, convey the remaining uncertainty.
- **The recipient may know the charged total but not a regional count.** Check the proposed release together with earlier totals, regional figures and bounds. An alert saying only that an update is available can leave the actual amounts for a separately authorized view. Even the existence or timing of the update can matter.
- **The audience or earlier exposure is uncertain.** A more limited message may still be useful. Suppressing one field cannot guarantee concealment if other permitted combinations already determine it. A decision about the stronger disclosure needs evidence about those combinations.

Removing a cached copy can reduce future access. It cannot establish that the earlier reader forgot the amount or that no other copy exists. A changed grant governs subsequent access according to its scope. It cannot resolve the history of earlier exposure. Review the inference again after a change of charge rule, precision, recipient knowledge, device access or publication scope.

## Related reading

[Delayed notices and current permission](01-Delayed-notices-and-current-permission.md) · [Resuming a decision](02-Resuming-a-decision.md) · [Identification from rounded values](../../01-Stratbox/04-Inference-and-reconstruction/01-Identification-from-rounded-values.md)
