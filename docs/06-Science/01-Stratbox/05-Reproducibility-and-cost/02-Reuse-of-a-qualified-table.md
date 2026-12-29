# Reuse of a qualified table

An analyst asks for one reporting date from a table that already carries mapped territories and an assessment of comparability. A colleague gets the same date from the original observations without opening a geographic reference. **Both answers can be right while only one carries a current assessment of the whole table.** The difference lies in which assertions the reader keeps.

A qualified table here means one whose individual interpretations and limits are accompanied by a basis for their use. A record of a successful read is one piece of that basis. A past read alone cannot establish the meaning or continued availability of the content.

## Contents

1. Compare a date lookup with retention of a wider interpretation.
2. Follow one result through repeated evaluation.
3. Separate a declaration, a read and an interpretation.
4. Test for changes outside the former matches.
5. Decide how much of a previous finding survives.

## 1. The answer being reused

Suppose a register reports one stock on the first day of a month. A calendar rule assigns it to the previous month end. A separate rule aligns each territory to a comparison boundary. A third check admits a comparison only for stocks on compatible dates and populations, with the necessary controls and no unresolved choice between revisions.

For the date alone it can suffice to establish the original reporting day, its meaning, the applicable calendar rule and the identity and validity of the selected record. For a comparison, a date can be valid while the territory remains disputed. For a finding about the entire table, even a correct comparison on every displayed row leaves the expected membership to establish.

A person who quotes a dated historical assessment and a person who relies on it today can have different needs. Reconstructing the earlier judgment uses the evidence then in force. Renewing it on a later edition requires grounds for carrying the relevant conclusions across the change.

## 2. A narrower request after enrichment

Consider a procedure that always evaluates the union of the newly requested properties and those it will continue to assert. For each property it checks the original observations, selection, coverage, definition, method, supporting editions and earlier results on which the property depends. If these agree it can keep the earlier answer. Otherwise it reevaluates that property on the original basis.

| Input and request | Grounds revisited | Possible answer |
| --- | --- | --- |
| Original row, date only | Original day and date rule, with row validity | Calendar assignment without a geographic lookup |
| Row carrying the assigned date, date again | Same original day and rule | Same assignment without shifting an already shifted day |
| Date followed by full comparison | Date plus territory, stock status, controls and other prerequisites | The date remains. A comparison can fail. |
| Fully assessed table, date only, with all assertions retained | Earlier properties as well as the date | A new territorial assessment can be needed even to return this enriched table. |

Change the observation from a stock to the number of closures in a period, retaining a valid reporting day. The date may still resolve. The stock comparison fails for that row. A table containing a comparison column can therefore have a negative finding, and an assessment over the scope can be partial. A separate projection promising only the date can avoid this additional work if its own inputs are still established.

The same distinction matters on reopening. Saving the original table and successfully recalculating the additions tests one recovery route. Reading an already enriched table with its supporting evidence, possibly when the originals are unavailable, tests a stronger and different route. A format restricted to original rows cannot demonstrate the second.

## 3. What did a receipt establish?

Imagine an edition comprising a data table, a description and a field layout. A declaration gives the role, location, length and content digest of each. A receipt records a successful check of the selected table against this declaration. Suppose the receipt identifies the full normalized declaration, and a fresh use checks that identity and reads the selected table again. A separate test checks every required file.

| Single change after the earlier receipt | Selected table under the previous receipt | Complete check against today's declaration |
| --- | --- | --- |
| Rearrange insignificant spaces ignored by normalization | Can pass | Can pass |
| Replace the layout and update its declared digest and length | Fails the declaration comparison even with equal data bytes | Can pass with the new files |
| Damage the required layout while keeping the declaration fixed | Can pass | Fails |
| Retain every byte but read a comma-separated heading as one semicolon-separated field | Can pass the byte checks | Can pass the byte checks |

For the last row, a heading such as `property,value` contains no semicolon. Splitting at semicolons yields one field even if the expected record has two. A second attempt that merely ignores malformed lines leaves the same problem. A calculation that uses the main table alone may never encounter this error. A declaration can require an entry for a role and still make reading its body optional for some uses.

Agreement with supplied digests establishes consistency with those expectations under the chosen checks. Origin and effective date need their own grounds. A description consulted twice may return the same previously loaded digest. Counting two consultations as two physical reads would overstate the measured cost. Conversely a fresh read of a file need not mean its contents influenced the result.

## 4. An absence that mattered

Two observations carry names North and Harbour and amounts 100 and 60. A selection sums the rows resolving uniquely to district N. North resolves to N. Harbour has no match. The selected subtotal is 100 with one unresolved row. The total for all members of N is still uncertain.

Change only the display label of a distant district whose fields have no part in this match. The edition can change without altering either selection or amount. Now instead add Harbour as another name for N. The earlier successful match remains exactly as it was. The new subtotal is 160. Comparing just the previous matches would wrongly retain 100. Giving Harbour two competing matches would leave the classification open again under the uniqueness rule.

A smaller proof of equivalence therefore needs to cover both included and excluded candidates. It may also need the treatment of ambiguity, ties, name normalization, territorial extent, omitted observations and the time when a relation applies. Equal row identifiers without equal boundaries do not settle membership.

## 5. How far can reuse extend?

Checking the complete edition can be attractive when it is small, when all members are required or when discovering a hidden dependency costs more than repeating the calculation. It can discard useful work after a harmless edit. Narrower checks save effort only when the evidence isolating the affected set is trustworthy and affordable. The expense includes keeping that evidence current when selection rules change.

For a total of 160 calculated from four independently qualified stocks, a corrected table retaining those four stocks may preserve the sum. If a fifth observation supported the breakdown, a full replacement omitting it leaves only the previous edition's breakdown established. A saved receipt on that edition cannot supply the missing observation in the replacement. If the use requires a wholly verified edition, even the smaller calculation needs that additional qualification before it can be offered for this use.

## Related articles

- [Equivalent work and reuse](01-Equivalent-work-and-reuse.md) compares cost at equal service.
- [Controls in signed aggregates](../07-Data-roles-and-transformations/03-Controls-in-signed-aggregates.md) recovers the missing fifth observation's role.
- [Conditions for a shared read](../08-Goals-and-result-evidence/02-Conditions-for-a-shared-read.md) checks whether one input can serve several consumers.
