# Interpreting pasted amounts

An analyst copies the text `0,438` from a table. The preview shows the intended amount of 438 million. **The agreement can survive two mistakes at once.** Interpreting the comma as a grouping mark multiplies the coefficient by a thousand. Treating billions as millions divides the scale by the same factor.

The following examples separate the identity of the copied cell, the meaning of its text and the change proposed at the destination. They describe possible transfer rules for a desktop workflow. They do not assume any particular application has observed the original selection.

## Contents

1. Recover the source after rows move.
2. Interpret a token under two number conventions.
3. Identify the evidence that breaks the tie.
4. Distinguish a valid edit from a valid group of edits.
5. Check what the preview can settle after a change.

## 1. The source of a pasted number

Consider a national table with six fixed rows at the top. Three group headings and ten earlier measures precede retail turnover. Counting from one, retail therefore falls at row 20. Column B holds a label. E is the first column that can contain an amount. The period comes from the heading of the selected column.

A revised layout inserts three measures above retail. The existing transport group moves to rows 19 through 21, with a year-on-year freight index at 20. Retail has moved to 23. Both E20 and E23 might contain ordinary decimal numbers. Reading B20 now identifies an index, even if an old selection still says E20 and the contents happen to agree.

To compare the two editions, start with the row definition and the comparison period. Find the new occurrence, verify its unit and identify its date column afresh. An unchanged column letter is weak evidence when the first date in the table has moved. A freight index of 100 and an amount of 100 million cannot be reconciled by changing the display scale.

For the rest of the example assume the source really is the intended flow and the period, scenario and destination are known. That disposes of a location error. It leaves the number itself to interpret.

## 2. Two readings of one token

Take the text as one field, for example in a tab-separated rectangle. In one grammar a comma separates the fractional part from the integer part. In another a comma introduces a group of three integer digits and the leading group may be a single zero. Both accept the text. Suppose the amount is expressed in either millions or billions of the same base unit.

| Reading of the comma | Coefficient | Scale | Amount in base units |
| --- | ---: | --- | ---: |
| Decimal | 0.438 | Million | 438,000 |
| Decimal | 0.438 | Billion | 438,000,000 |
| Grouping | 438 | Million | 438,000,000 |
| Grouping | 438 | Billion | 438,000,000,000 |

The same token and normalized amount determine a pair of possible histories. If the task is simply to add the identified contribution in base units, either middle row gives the same answer. If the task is to reproduce the author's quotation or check how the rest of the column was transcribed, those histories make different predictions.

Consider the adjacent token `1,2`. The decimal reading accepts it. The grouping grammar requires three digits after the comma and rejects it. A common formatting convention across both cells can then favor the decimal reading. This inference fails if the input mixes formats or if the second field is itself erroneous. A grammar excluding leading zero groups would reject the grouping interpretation of the original token directly.

## 3. What breaks the tie?

A trustworthy underlying decimal value independent of the displayed text resolves the coefficient. A reliable unit heading tied to this row and edition resolves the scale. With one of those facts and a separately known base amount, the other can be inferred in this example. A number produced by the very conversion under examination is circular evidence for the source unit.

A destination labeled “millions” alone says how an accepted amount will be understood there. It cannot say whether the source is already in millions. A pasted text field can carry fewer facts than a selected cell. A rendered zero copied from a cell containing 0.438 billion loses information before parsing even begins. A successful parse of that zero has no power to recover the fraction.

A useful comparison puts the source quotation and scale alongside the parsed number and proposed destination amount. Check separately for loss of the sign, percent mark and rounding digits. For instance, a convention that scales percentages into fractions turns `4%` into 0.04. A plain 4 accepted as a dimensionless coefficient would differ a hundredfold. An amount in currency units needs separate grounds even to admit the percent interpretation.

## 4. A plausible edit inside an invalid paste

Consider two possible mappings of a rectangle. A positional mapping consumes the current ordered list of indicators and periods. A heading-based mapping resolves each title or identifier and each period. The first is vulnerable to reordering. The second can uncover duplicate periods and ambiguous titles, provided it actually tests for them. A repeated title can mean different things in two scenarios.

Take one editable forecast cell, a blank and a second cell within a protected interval of facts. Under a rule that skips blanks and rejects changes to facts, the first edit can be intelligible, the blank can have no effect and the last can invalidate the whole proposal. A list showing one plausible replacement can therefore accompany an error and no usable candidate. Under a different rule a blank could explicitly clear an entry. Reviewing only the nonblank changes would miss that effect.

A preview of an admissible set still proves neither the intended source scale nor that the candidate was saved. The rule defining which edits take effect together determines whether any individual change can stand after a failure.

## 5. A changed destination

Suppose the source interpretation is settled and the preview shows a replacement from 430 to 438 million. Another author then changes the original to 435 million. The proposed ending amount still looks right. The increment has changed from eight to three. If the intention was to add eight, the proposed result would now be 443.

Re-establish the edition being edited, the operation intended, the cells affected and the effective result before using an old preview as evidence. A confirmation of the resulting amount alone cannot recover that distinction. For the separate question of which position a later action would affect, see [Selection and the scope of a preview](01-Selection-and-preview-scope.md).
