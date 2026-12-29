# Dates and zeros in a compact view

A phone shows the latest day and a zero in whole billions. An analyst wants to tell a colleague that a particular flow was zero on that day. **That flow can be positive or even absent from the day's data.** A complete and accurate summary can leave all three answers possible.

The examples concern information recoverable from a compact view while disconnected. They use explicit selection and rounding rules. They describe the consequences of those rules without assuming a specific mobile client.

## Contents

1. Locate the observation that supplied the date.
2. Count the amounts that can appear as zero.
3. Recover the eight possible histories of two rows.
4. Change the summary rule or the visible population.
5. Separate a saved observation from a current answer.

## 1. Which row supplied the date?

Suppose a sheet displays the latest period end of any populated row. The monthly sheet reaches November. A revenue row ends in October, wages in July and retail in August. Another row supplies November. The sheet date is correct. It says nothing about whether retail has a November observation.

Even a date calculated for retail across several frequencies can mislead. Suppose its latest monthly, quarterly and annual ends are August, June and the preceding December respectively. August is the latest of the three. It cannot stand for an August quarter close or a completed year. The observation period also differs from the day of publication and the time when the device obtained a copy.

Consider two possible tables with the same three sheet dates. One has 40 indicators, of which 37 have monthly values, 40 quarterly and 30 annual. This gives 107 populated combinations out of 120. An expanded selection with 118 indicators could have 114, 115 and 103 respectively, or 332 out of 354. Keep the latest observation on each sheet and add only earlier observations. All three dates survive the change in membership. Agreement on dates alone cannot identify the selection.

## 2. A zero introduced by presentation

Restrict the example to nonnegative money amounts in billions. Round to the nearest whole billion with halves rounded upward. An exact zero and every positive value strictly below 0.5 appear as zero. In particular 438 million becomes 0.438 billion before rounding. Exactly 0.5 appears as one. A different tie rule can change that last answer.

For a concrete scale comparison take these input counts. The last column follows by addition under the stated convention.

| Frequency | Monetary entries | Exact zeros | Strictly between zero and half a billion | Displayed zeros |
| --- | ---: | ---: | ---: | ---: |
| Monthly | 527,283 | 79,511 | 70,794 | 150,305 |
| Quarterly | 177,728 | 25,954 | 21,546 | 47,500 |
| Annual | 44,411 | 6,091 | 5,172 | 11,263 |
| Total | 749,422 | 111,556 | 97,512 | 209,068 |

Suppose 77 of the entries are exactly half a billion. They are already in the population and outside the two columns added to obtain displayed zeros. Rounding them to the even integer would add 77 to the last total. These are counts of entries under a display convention. They give no estimate of the chance that the analyst's row is missing, that the phone uses this convention or that a user will misread the view.

One decimal place distinguishes 0.438 from zero, showing 0.4. Any positive amount below 0.05 still collapses to zero. A confirmed statement that the underlying amount is positive can settle the sign with fewer digits. It may also disclose something that a viewer is not entitled to know.

## 3. Eight histories behind one dated zero

Let A be the row the reader wants and B another eligible row. On day D each row independently admits four states, absence, exactly zero, 0.438 billion or 1.2 billion. There are no later observations. Show D when at least one row has an amount that day. Display the **largest rounded amount among those present on D**. With both rows absent, the view might retain an earlier date.

Of the sixteen ordered pairs, either occurrence of 1.2 rules out a displayed zero. Of the remaining nine pairs, joint absence fails the date test. The other eight all give D and zero.

| Actual A on D | Compatible B on D | Pairs |
| --- | --- | ---: |
| Absent | Zero or 0.438 | 2 |
| Zero | Absent, zero or 0.438 | 3 |
| 0.438 | Absent, zero or 0.438 | 3 |

If a separate observation establishes that both rows are present, four pairs remain. A is zero in two of them. A report that A is missing in two of eight possible histories concerns distinguishability. It does not assign probability to those histories.

## 4. A changed reduction or grant

Keep the rows and round the sum once instead. The pair of 0.438s now yields 0.876 and displays one. Seven of the original eight histories remain. Adding the two already rounded values would retain all eight. If joint absence is silently filled with two zeros, it adds a case only if the date rule also treats that day as populated. A genuine zero established by a definition, such as a known empty set of eligible events with complete observation, has separate support from an assumed zero inserted for a missing return.

Now let only A be visible. If the date and amount are recomputed over that one permitted row, D establishes A's presence and the displayed zero still allows both zero and 0.438. A date carried over from a larger population cannot establish even presence. Showing which other row supplied it can disclose a protected fact. The scope of the summary and the authority to reveal detail both matter.

## 5. The disconnected reader

The strongest statement following from the original two-row summary is that at least one permitted amount was present on D and every amount included for that day rounded to zero. An exact quotation for A requires a row-specific date and the underlying amount or an equally decisive qualification. If that evidence is unavailable, the individual claim stays open.

An authorized saved detail can settle the earlier observation. A subsequent correction to 1.2 or a change in permission can affect what may be said now. If the device has received neither event, the same saved bytes fit both the unchanged and the changed history. An additional decimal place cannot establish freshness or current authority. For the effects of comparing this summary with another view, see [Disclosure across separate views](03-Disclosure-across-separate-views.md).
