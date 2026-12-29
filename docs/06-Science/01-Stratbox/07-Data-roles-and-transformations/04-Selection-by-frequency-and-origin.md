# Selection by frequency and origin

An analyst asks for reported figures from indicators available at three frequencies. A colleague asks for indicators with reports at all three frequencies. **The second request loses 996 reported monthly figures in the example below.** Every input, date and calculation is identical. The questions differ in when a calculation is allowed to establish availability.

Use the 78 carried indicators in [National coverage across catalogues](../06-Release-and-receipt-evidence/04-National-coverage-across-catalogues.md). Keep the national selection fixed. No revision is chosen anew. Count each numeric cell once at its own frequency. The word *reported* refers to the source classification of the value. It makes no claim of independence between measurements.

## Contents

1. Distinguish the four states of a frequency.
2. Recover the groups of numbers affected by each filter.
3. Compare eligibility of an indicator with eligibility of a cell.
4. Calculate the loss from reversing the two operations.
5. Establish when the order is immaterial.

## 1. Four states at each frequency

A monthly, quarterly or annual role can have no corresponding sheet, an existing sheet with no number, one or more reported numbers, or one or more calculated numbers. This model assumes a single origin for the populated part of each indicator at each frequency. If the origin changes within that group, classify individual cells before testing the predicate.

A **zero count** of observations means that there are no numeric cells in that role. A **reported value of zero** counts as one observation. Keeping this distinction prevents the loss of an entire series when the only reported amount is zero.

A statement that all three frequencies are available can mean that three tables exist, that each has a number, or that each has a report. Even the last condition could hold with a single observation in each table, possibly for different years. Coverage through a given date needs a separate calendar check.

## 2. A reconstruction by origin

Read the triples below in monthly, quarterly, annual order. Each entry counts cells per indicator. A dash means no corresponding sheet. An empty annual sheet contributes zero cells. Separate groups with the same counts wherever their origins differ.

| Group | Indicators | Reported per indicator | Calculated per indicator |
| --- | ---: | --- | --- |
| Lending and funding with three reported frequencies | 43 | 83, 28, 7 | 0, 0, 0 |
| Lending flows with calculated longer intervals | 12 | 83, 0, 0 | 0, 28, 7 |
| Calculated lending series | 9 | 0, 0, 0 | 83, 28, 7 |
| Continuous legal counts | 2 | 84, 28, 7 | 0, 0, 0 |
| Later legal count | 1 | 71, 23, 5 | 0, 0, 0 |
| Monthly industrial comparisons | 2 | 81, —, — | 0, —, — |
| Annual industrial comparison | 1 | —, —, 7 | —, —, 0 |
| Project agreements | 2 | 73, 24, 6 | 0, 0, 0 |
| Project debt | 1 | 25, 8, 2 | 0, 0, 0 |
| Accounts | 1 | 68, 23, 6 | 0, 0, 0 |
| Accounts with a balance | 1 | 10, 3, 0 | 0, 0, 0 |
| Balances | 1 | 72, 24, 6 | 0, 0, 0 |
| Released accounts, number and amount | 2 | 4, 0, 0 | 0, 1, 0 |

Multiply each triple by the indicator count. Reported figures sum to 5,295 monthly, 1,389 quarterly and 353 annual. Calculations add 747, 590 and 147 respectively. Together they give 6,042 monthly, 1,979 quarterly and 500 annual cells.

Fourteen indicators have both origins. The twelve flow indicators contribute 12 × (28 + 7) = 420 calculations. The last two contribute one each. Nine others have only calculations, giving 9 × 118 = 1,062. The remaining 55 have only reports. These categories allow a check on the total of 1,484 calculations without using the frequency sums.

## 3. Count indicators first or count individual reports

For each initial requirement below form a set of indicators. Count all numbers on them. Then keep the indicators with at least one reported cell somewhere, count all their numbers and finally retain only their reports.

| Initial requirement | Indicators | All numbers | Indicators with a report | All their numbers | Reports only |
| --- | ---: | ---: | ---: | ---: | ---: |
| Any populated role | 78 | 8,521 | 69 | 7,459 | 7,037 |
| Populated monthly role | 77 | 8,514 | 68 | 7,452 | 7,030 |
| Three existing sheets | 75 | 8,352 | 66 | 7,290 | 6,868 |
| Three populated roles | 72 | 8,329 | 63 | 7,267 | 6,847 |

In the first row the difference between 7,459 and 7,037 is exactly the 422 calculations on mixed indicators. Carrying these cells can be appropriate for reproducing a product with its derivations. Quoting each of them as a reported observation would change its origin.

The requirements happen to narrow the selection successively in this example. The monthly requirement removes the seven annual observations of one indicator. Three existing sheets also remove the two groups of 81 monthly reports. Requiring all roles populated loses another thirteen numbers from accounts with a balance and five from each of the two released-account series. Two of these 23 numbers were calculated. In a different catalogue an indicator with three sheets but an empty monthly role could pass the third requirement and fail the second.

## 4. A difference of 996 monthly cells

**Availability first.** Start with the 72 indicators populated at all frequencies. Keep their reported cells. Nine indicators contribute none. Of the 63 remaining, twelve retain only their 83 reported months. This gives 5,115 monthly reports. One way to recover the number is to start at 5,295 and remove 162, ten, four and four. Add 1,386 quarterly and 346 annual reports for 6,847 in total.

**Reporting first.** Remove calculated cells before testing whether every frequency is populated. The twelve flow indicators lose all their quarterly and annual cells. They fail the new requirement even though their monthly reports are unchanged. Only 51 indicators qualify. The 5,115 monthly reports fall to 4,119. The quarterly and annual report counts stay at 1,386 and 346. The total is 5,851.

The loss is 12 × 83 = 996 cells across indicators. It does not represent 996 distinct calendar months. An analyst seeking monthly evidence on series that support a derived quarterly analysis may want the first population. Someone comparing three sets of reports needs the second. Neither total establishes that the same months are present across indicators or that a quarter was computed from complete eligible inputs.

## 5. The condition for agreement

Use the four states in §1. The three roles admit 4³ = 64 patterns. Of those, eight have all roles populated because each role then has two possible origins. One pattern has only calculations and returns no reports under either order. One has three reported roles and returns the same reports under both orders. The other six mix origins. Each supplies a reported cell after testing availability first and supplies none after testing reporting first.

The remaining 56 patterns lack a populated frequency even before removing calculations. Both procedures discard them. Thus the results as sets of reported cells coincide exactly when there is no fully populated indicator with some reported evidence and at least one entirely calculated frequency. For that statement each cell must have a unique indicator identity. Deduplicating values across indicators could hide a difference.

With mixed origins inside a frequency, ask for each indicator whether every role has any number and whether every role has at least one report. A role containing both can pass both tests. The eight-pattern count then ceases to apply. Keep the two predicates explicit when the population is rebuilt after a correction.
