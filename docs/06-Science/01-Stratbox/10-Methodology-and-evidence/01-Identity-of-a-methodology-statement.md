# Identity of a methodology statement

**Two uses belong to one statement when the same clarification should reach both.** Equal wording today is weaker evidence. A regional table and a national summary can quote the same sentence for different reasons. The distinction becomes visible when one author clarifies a term.

Consider a collection of short explanations that an analyst can edit, a colleague can search and a workbook can print. The examples below test what an identifier, a list and a correct display can establish. The names and file format are illustrative.

## Contents

1. Decide whether two measures share a statement.
2. Keep the text readable as the collection grows.
3. Detect two errors that cancel on screen.
4. Work out what a reduced copy can still explain.
5. Establish the effect of an edit on an earlier publication.

## 1. One date and two populations

Two tables report amounts per resident. Both say “Residents at the start of the year.” Both take their count at the opening of 1 January. The first includes temporary residents, the second excludes them.

An author expands the sentence to “Residents at the start of the year, including temporary residents.” The first table improves. The same change makes the second table wrong. Giving each use an independent copy avoids that error but leaves two places to correct the shared time convention.

A third possibility is to recognise three statements.

| Statement | First table | Second table |
| --- | --- | --- |
| Measure the population at the opening of 1 January. | Applies | Applies |
| Include temporary residents. | Applies | |
| Exclude temporary residents. | | Applies |

This works if both counts really follow the same time convention. It also makes an important check possible. Each table needs one time rule and exactly one of the two incompatible population rules. Assigning all three sentences to both tables gives the reader a contradiction even though every line is legitimate somewhere.

Keep the whole sentence together when a qualification changes how the rest must be read. For example, “Exclude temporary residents except those in registered accommodation” cannot safely be shortened by hiding the exception. A shorter display needs an accurate summary or an explicit indication that the condition is incomplete.

## 2. A small, readable collection

When only one measure owns an explanation, writing it beside that measure can make errors easy to notice. When several measures use it independently, a reference can let a writer maintain the wording once. For comparison, here is a grouped alternative named `methodology-population.toml`. The six-digit text keys belong to this example alone.

```toml
000041 = "Measure the population at the opening of 1 January."
000042 = "Include temporary residents."
000043 = "Exclude temporary residents."
```

The left side identifies the statement throughout the collection. A reader can inspect or search the right side without opening a workbook. The first table uses 41 and 42, the second 41 and 43, abbreviated here for reading. The association belongs with the decision that selects a measure or treatment. The file alone cannot tell which table needs it.

Moving statement 42 to another topic file leaves both uses of 41 intact. The move is safe for the first table if the destination is included, exactly one definition of 42 survives and the first table still refers to it. Copying instead of moving can introduce two definitions even if their text agrees. A reader who keeps just the last occurrence can hide the mistake. Check entries before collapsing them by key, both within and across files.

A grouped collection costs more to discover than one complete file. An independently specified scope tells the reader which files should be present. A spelling mistake in a filename can otherwise exclude a new topic before any content is checked. A derived sorted list of keys makes losses and additions easy to inspect. Regenerating that list from an already reduced collection and comparing it with the same collection proves little about the loss.

Other representations can carry the same pairs. The consequential tests are whether a human can find the words, whether a repeated key remains detectable and whether the reader actually receives text. For example, a bare number in a field intended for a sentence can be syntactically valid and still be unusable here. Escape sequences can preserve characters while frustrating a literal search. Search can tolerate differences in spelling. Combining the meanings of “include” and “exclude” would destroy the distinction being sought.

## 3. A perfect screen with two wrong references

Suppose four distinct explanations each have one intended use. The reference for the opening date is D, for population P, for currency C and for rounding R. Consider a faulty copy.

| Intended place | Reference actually used | Words now stored under that reference |
| --- | --- | --- |
| Opening date | P | Opening date |
| Population | D | Population |
| Currency | C | Currency |
| Rounding | R | Rounding |

The first two references are exchanged. Their definitions are exchanged as well. A check of all four displays succeeds. A notebook that retained D from before the change now receives a population statement where it needs a date.

There are 4 × 3 × 2 × 1 = 24 ways to assign four distinct sentences to four keys. Independently there are 24 ways to assign those keys to the four uses, requiring each once. Of the 576 pairs, exactly 24 give the intended display. Each assignment of words has precisely one inverse assignment of uses. Only one pair preserves both original relations.

If two distinct statements happen to use identical words, each assignment now has two ways to reproduce the visible wording. Counting the two authored statements separately gives 48 successful displays. A later clarification of one of them can expose the difference. These counts describe the space of possible assignments under the stated restrictions. They say nothing about how often editors make these errors.

Check the text of each statement against the intended meaning and each use against the decision that needs it. A correct rendering is a useful third check.

## 4. An explanation sent with a smaller copy

Suppose a colleague is entitled to both tables and all three statements in section 2. A selected copy contains 41 and 42, with a matching list. The first table is covered. For the second, the date is supported and the population rule is missing. A list containing the number 43 cannot reconstruct its words.

If the colleague receives only the first table, the smaller set may be exactly right. Work from the authorised questions, including conditions on unavailable values. Compare the definitions shared by the two copies and identify the missing ones required by those questions. Sending just the missing definitions can complete the copy. Adding them again after a later full transfer risks duplicates. Reopen what the colleague actually received and repeat the check.

A retained but currently unused statement differs from an unresolved reference. A decision with no promised explanation differs from both. A live collection with no earlier inventory gives weaker evidence of historical completeness. If two authors independently choose the same next key, inspect the combined collection and the intended uses on each side before resolving the collision.

## 5. The earlier publication

Correcting a spelling error can change the next rendering without changing any input, formula or answer. Correcting a description that wrongly said “include” can require an amendment to a published interpretation even if every calculation already excluded temporary residents. Changing the population actually counted calls for review of the affected numbers.

For a new reading, current guidance may be useful. For the question “What did the March issue say?” use the March representation or enough retained information to recover its exact wording and placement. A current list cannot supply missing history. A retired key silently assigned to another meaning can make the old question appear resolved.

A preserved issue establishes what the publication contained. Whether a particular person saw it, agreed with it or received a correction requires separate evidence.

## Related reading

- [The calculation behind an analyst's statement](../01-Economic-measurement/05-Evidence-for-an-analyst-defined-indicator.md)
- [Which treatment supplied a result](02-Evidence-for-the-selected-treatment.md)
- [Where the statement appeared](03-Methodology-in-a-delivered-workbook.md)
