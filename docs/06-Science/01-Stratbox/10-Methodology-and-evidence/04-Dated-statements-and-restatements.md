# Dated statements and restatements

**A month at the start of a filename helps a reader find the history of a definition. The rule applied to the particular result determines which explanation belongs beside it.** A later issue can restate an earlier period under a new rule and present a recent period on the old basis.

Here we compare two ways to keep short explanations readable and test what each can establish. The filenames, identifiers, dates and populations form an illustrative collection. A number used in this example has meaning only within that collection.

## Contents

1. Locate a statement by month, identifier and subject.
2. Recover the treatment of four results from two observation months.
3. Distinguish a changed population from a wording correction.
4. Check a quarterly explanation against the operands actually used.
5. Reopen an earlier answer after moving or editing the text.

## 1. A date for browsing

Take one collection with a single editable home for each statement. In this example the first seven characters give the month the formulation entered use in the collection. A six-digit text identifier follows. A short English subject lets a colleague recognise the topic. The file contains just the reader's sentence.

| Filename | Complete text |
| --- | --- |
| `2025-01-000009-Offices-included-in-count.txt` | Count permanent offices open on the observation date. |
| `2026-07-000107-Offices-included-in-count.txt` | Count permanent and staffed mobile offices open on the observation date. |
| `2025-01-000101-R2-model-fit.txt` | For this least-squares fit with a constant and positive total variation, R² measures the fraction of sample variation explained. |
| `2026-06-000108-Reference-number-000101.txt` | The reference on a printed form identifies the questionnaire. |

Fixed-width year and month sort in chronological order within a topic. Sorting two introductions from the same month next compares their keys. The larger key need not be the later rule. The introduction month can differ from a publisher's effective date, the month being measured and the month a recipient got a correction.

Searching for `000101` finds two names. Reading the six digits between the month separator and the next hyphen selects only the third file. Retain leading zeros when passing the key through a spreadsheet. An ASCII search for R2 can find the filename even if a literal text search misses R² in the sentence. Both are useful ways to find a candidate. The selected treatment still needs evidence.

A single grouped text file is another way to keep the pairs. It takes one open to read six adjacent definitions instead of six individual opens in a simple viewer. Giving the whole file a date loses the individual introduction months unless they are supplied elsewhere. One file per definition permits direct browsing and small edits. There is a cost when every file must be opened. For 2,400 definitions in 120 groups, an extra millisecond per serial open would add 2.28 seconds to read the individual collection. This is a sensitivity calculation. Caching, concurrent access and first-use behaviour can change the comparison.

## 2. Four uses of the same subject

Suppose ten permanent offices and two staffed mobile offices are open throughout June and July 2026. A new basis begins in July. In August a reviewer requests two comparisons.

| Observation | Issue | Purpose | Count | Applicable key |
| --- | --- | --- | ---: | --- |
| June | June | Original, permanent only | 10 | `000009` |
| July | July | Original, both kinds | 12 | `000107` |
| June | August | Restate June on the wider basis | 12 | `000107` |
| July | August | Compare July on the earlier basis | 10 | `000009` |

The original figures rise by 20%. Hold either population fixed and the change is zero. Comparing the two August rows in observation order suggests a fall of one sixth. The offices never moved. Each of the four counts is right for its own purpose.

Choosing the most recent definition for everything gets the first and fourth rows wrong. Choosing by observation month gets both August rows wrong. Choosing by issue month still gets the last row wrong. A rule that sees only the issue month must assign the same answer to the last two rows. Their required keys differ.

The period of a compact records table can be stated once in its filename. If one definition governs that entire table, its association can also be retained once. A comparison that combines editions needs the association at each distinct use. Repeating administrative text in every row would add volume without identifying the right rule.

## 3. When even the figures coincide

Change the example so there are no mobile offices in either month. The resulting four counts all read ten. Recover the bases of the first two issues from their original instructions. Suppose the two August requests have been lost. There are four possible ordered pairs of choices for those two uses. A surviving list saying each rule was used once leaves two. Recovering the intended basis for either one settles the other under that additional condition.

A changed scope deserves separate identification even when every current number survives. A spelling correction can keep its identifier and introduction month. Correcting a sentence that falsely described the old computation requires checking affected releases. A new definition of the population requires a fresh comparability assessment. A sentence about how many offices a particular bank operates additionally requires evidence about ownership.

## 4. A sum and a difference that both give 160

Consider loan disbursements in millions. Let the cumulative amounts from the beginning of the year be 100, 140, 190 and 260 at the ends of March, April, May and June. Assume a common population and revision basis, complete intervals, exact additive values and the same annual reset.

A monthly calculation gives 40, 50 and 70 for the second quarter. Their sum is 160. In a separate calculation the cumulative June amount less the cumulative March amount also gives 160. Cancellation of the two intermediate observations explains the equality.

Now lose the April cumulative amount, with no independent April or May flow. The first two monthly differences are unavailable. The quarter can still be established by the endpoints under the stated assumptions. The explanation “We added the three monthly disbursements” would misdescribe that calculation. Conversely, revising March to 130 without establishing what prefix June includes leaves the subtraction unresolved. Selecting the expected sentence cannot settle that question.

For a monthly sum the requirement covers every applicable month, three in a quarter or twelve in a calendar year. A reported zero contributes zero. A missing required month can explain a blank. The same condition says nothing about a closing loan balance. The measure and the path that produced the answer both matter.

## 5. The earlier answer

Keep three comparisons separate when checking a copy.

1. **Membership.** Check the proposed and delivered identifiers against an independently known collection or required subset. A list regenerated from survivors can omit the same file. Two collections can both use `000009` for unrelated subjects.
2. **Content and location.** Compare exact words and, for chronological discovery, expected names. Moving a file from a July name to a June name leaves the identifier and text intact while changing the browsing result. A dated attachment elsewhere can resemble a definition without belonging to the collection.
3. **Application.** Compare the intended treatment and actual destination. A current glossary can serve today's reading. A claim about what an earlier issue said needs that issue's wording or a reliable reconstruction of it.

An unavailable optional explanation can leave a well-supported count usable. A missing qualification that determines the population can defeat a comparison. Restoring a missing text file can repair the first loss. It cannot recover which of the two August requests the analyst received.

## Related reading

- [One explanation shared by several measures](01-Identity-of-a-methodology-statement.md)
- [Evidence for a selected treatment](02-Evidence-for-the-selected-treatment.md)
- [An institutional share from territorial data](../03-Comparability-and-geography/05-Institutional-shares-from-territorial-counts.md)
- [A quarterly difference and its opening amount](../01-Economic-measurement/01-Quarterly-flows-from-cumulative-amounts.md)
