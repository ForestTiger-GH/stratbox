# Which draft did the author actually change?

Work 06 under DEC-256 and coverage/SRC-268 at 08aeaa0732e2414be1341c42ce5e5c0c64b46260. Use the C, G, D and V numbered paths there. C changes below also apply to the matching G and D modules. The comparisons assume normal calls in the public workspace with a functioning ordinary local SQLite store, intact data, trusted inputs, no competing write unless specified and a returned result unless interruption is the variable. They reconstruct the implementation. No edit, GUI action, program call, notebook or database operation was executed. Installed support, user behavior and actual files remain unknown.

## 1. Can the version choose the draft?

C4.31–41,176–221 and C10.20–26,59–76 separate document identity from indicator, scenario and period. C9.48–102 puts the expected draft version, cell edits, optional note, source errors and possible rules on the patch. A successful preview can carry the evaluated candidate with its own document. The patch alone has no originating document ID or old value predicate. C14.43–64 loads the document named by the caller again and assesses the supplied patch against it. C12.67–92 saves the document selected by this second call. The write condition covers that document's identifier and counter.

Take two different local documents A and B in the lending preset of C5.10–51 with the same base scenario, dates 2027–2029, no facts, default rules and version 1. A has a corporate 2028 entry of 110. B has 180. Each was made by one edit after creation. Prepare an accepted change of the A entry to 115. The initial visible difference is +5. A direct caller using B's identifier with the extracted patch can replace 180 by 115, a difference of −65. C9.105–150 tests the version, key, period and cutoff, then the actual existing entry, not the original preview's before amount. The rule findings in this incomplete example can remain blocking for seal. They do not prevent the save. A remains at 110 and version 1. B advances to version 2. Selecting B already at 2 or missing the indicator prevents this example. A valid review of A cannot be presented as agreement to that B change. The behavior of an expressly reusable edit and authorization of a reviewed instance are different propositions.

V83.159–184 captures the loaded document identifier once for the clipboard action, uses it for the preview and passes it again on acceptance through V72.43–50. The text field does not replace that captured value. V83.94–104,121–133 permits a failed open to leave an earlier view active. V84.8–27 lists neither scenario nor document on the change line. The SDK contrast is therefore material to direct callers. It does not show that the normal panel sends a proposal for a successfully opened document to another loaded document.

## 2. Which characters and which coordinates?

Follow C9.22–44, C4.23–28 and V83.32–41. A leading sign and decimal convention matter. Under the comma-decimal convention, 1,234 is one and 234 thousandths. Under the point-decimal convention it is 1,234 whole units. Both pass the format check. A grouping mark must delimit groups of three digits in the applicable integer form. The comma-decimal route permits ordinary space, no-break space or narrow no-break space for grouping. A typographic minus is normalized. Exponential notation is outside these clipboard patterns. A percent suffix shifts the decimal exponent by two places. C9.175–184 and V72.32–38 separately restrict that syntax to unit 1. Parsing a number in isolation does not establish a suitable binding. An exponent change from 115 to 115.0 gives unequal decimal tuples even at equal magnitude. C9.126–137 and C10.66,75–76,89 preserve this distinction. An equivalent value with an identical tuple is skipped.

C9.153–237 uses tab-separated fields and strict CSV quoting. Rectangles use supplied destination sequences. V83.169–175 uses the active indicator suffix and the actual displayed periods. Headings use a corner field, one or more periods, then a label and values. C3.50–60 trims periods and accepts either case of the quarter marker. Equal parsed periods are duplicates. Indicator lookup strips the label and gives exact ID priority over case-folded title. It does not case-fold an ID for that first comparison. A second occurrence resolving to the same indicator is a duplicate, even if it uses the title instead. A title matching several candidates is classified as a duplicate unless an exact ID won. Unrecognized nonempty headings are errors.

| Change to the input | Consequence under C9.105–150,160–237 |
| --- | --- |
| Supply values against 2028 then 2027 | Headings address those periods in that order. Rectangle mode uses its supplied positions. |
| Supply 2028-Q1 and 2028-q1 | The second header is a duplicate even with no data under it. A candidate change in the first column can coexist with rejection. |
| Two headings, one data field | The absent trailing field supplies no edit or skipped count. |
| Two headings, first data field followed by a blank second field | The explicit blank adds one skip. A prior value remains. |
| Two headings and a third empty data field | The extra field still makes the row too wide. The whole row is rejected before counting its blanks. |
| A blank row in heading mode | An empty label and all blank data produce an empty value list. The line can advance later reported row positions without adding cell skips. |
| Zero, a blank and explicit removal | Zero is a supplied amount. A blank token within bounds is skipped. A direct clearance can remove an entry. |

The initial corner text does not select a scenario. V83.162–168 chooses it separately. The heading route can reach a corporate month hidden by the years view. V85.51–76 gives a different source for display and editing. An equivalent preview count can thus conceal a changed scenario, missing field or interpretation.

## 3. What did application establish?

At C9.105–150 an expected-version conflict takes precedence on entry. Errors can coexist with proposed changes. C9.185–187 preserves source errors in the patch. A valid candidate separately has evaluation findings. The reported skipped count for pasted data includes blank tokens and unchanged edits. Only the latter kind is recoverable from the edits alone. C14.55–64 rechecks the supplied patch, requires applicability and evaluation and then saves. V84.24–29 additionally requires a change for its Apply button. A no-change typed patch can reach C12.81–86 and return the same version on a matching payload. It creates no history row then. A changed note alone is sufficient to advance the version by the separate note route, even with no changed cell.

C7.25–52,79–153 and C8.24–25 retain separate eligibility for seal. C14.97–103 refuses a conflicting counter or blocking calculation. A permitted positive entry with the rest of the required positions still blank illustrates an applicable change and an ineligible seal. In C12.30–38,76–92 the changed draft update is guarded on ID and expected counter and belongs to the same write transaction as its history entry. Two distinct changing patches to that same counter cannot both advance it under ordinary operation. An unchanged request can return before a later changing one. A stale patch against a different version still fails. V72.43–54 returns a fresh read after applying or undoing. A later error or intervening writer can separate what the user sees from the change that committed. Investigate the stored document, counter and entries before sending anything again.

## 4. What two undo requests do

C14.66–74 requires a positive current counter. It takes the prior version of that document and builds a new change on the union of current and prior entry keys, with the previous note and rules. C9.126–150 and C12.76–92 give a changed result the next version. The next undo uses the immediate predecessor of that new version. It need not retrieve an earlier step in the forward edit history.

| Operation | Draft counter | Corporate 2028 | Note |
| --- | ---: | ---: | --- |
| Create | 0 | absent | empty |
| Enter the balance | 1 | 110 | empty |
| Replace it and add a paragraph in one patch | 2 | 115 | N |
| Undo against 2 | 3 | 110 | empty |
| Undo against 3 | 4 | 115 | N |

Here both reversals change content. The second restores the content of version 2, not the initial empty draft. A stale retry against 2 at version 3 conflicts. A direct attempt at zero conflicts, while V83.195–199 does not request undo at zero. V82.22–56 and V83.221–229 preserve existing block IDs, omit whitespace-only blocks on acceptance and give new blocks new identifiers. C4.111–121,189–195 and C10.59–68 distinguish retyping a paragraph as a new block from recovering its old identity. No promise of a general multi-level undo or modification of an earlier seal follows.

## 5. Contrasts and return

C15.68–91 asserts duplicate rejection, reverse heading order, a skip, version conflict and one reversal. Lines 93–119 assert a single winner among two changing patches to one version. V93.10–32 asserts an effective 13 with retained manual 12.5 and the note gone at version 5, followed by a stale clearance conflict. None of those assertions demonstrates what happens on two consecutive reversals, a different draft with the same version or absence versus an extra blank field. The independent reading above supplies those conditional answers. No reported trial newly counted.

Retain the export, fact and prior single-edit results in DEC-153,155. The actual choice to send the same proposal, restore a second time or diagnose a skipped value requires additional reader guidance. Route the two distinct roles through synthesis and placement. Preserve unbound proposals as a counterexample to inference of approval. Reopen for changed identity, number semantics, coordinates, evaluation, commit, undo or client routing. No claim about outside callers, live concurrency or cross-device authority.
