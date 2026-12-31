# Coverage by advisers and sources

A manager has six opinions on a forecast. Three colleagues checked three questions using three families of evidence. The manager knows who examined each question, which sources were used on it and which sources each colleague consulted. **Even those three complete summaries can leave the manager unable to tell whether the review is complete.**

Suppose the terms call for one opinion on each question. The three selected opinions must come from **different people using different source families**. The manager needs to know whether such a selection exists before deciding what else to ask for. This is one possible rule for obtaining advice. Completing the checks leaves the decision itself with the manager.

## Contents

1. Read the three summaries.
2. Recover the two possible histories and the one fact that separates them.
3. Change the adviser on the last question.
4. Find the smallest number of opinions that can hide the difference.
5. Establish what the manager can conclude.

## 1. Six opinions about one forecast

The author expects a closing loan balance of 115 million. Colleagues A, B and C examine the starting balance, a historical growth rate used for comparison and a qualification in the forecast note. X and Y are two bodies of historical evidence suitable for either numerical question. Z contains the instructions governing the qualification.

Assume that every opinion concerns one question, comes from one identifiable adviser and uses one known source family. All are eligible, from the same round and available on time. An adviser can examine several questions. A family can be consulted several times. Only the **chosen three** must satisfy the two restrictions. A second delivery of the same opinion adds nothing.

Two summaries are printed side by side. The two lists in a row have been sorted separately.

| Question | Advisers who answered | Source families used |
| --- | --- | --- |
| 1. Starting balance | A, B | X, Y |
| 2. Earlier growth rate | A, B, C | X, Y, Y |
| 3. Qualification in the note | B | Z |

The third summary lists all opinions by adviser and source.

| Adviser | X | Y | Z |
| --- | ---: | ---: | ---: |
| A | 1 | 1 | 0 |
| B | 1 | 1 | 1 |
| C | 0 | 1 | 0 |

All counts are exact. For example, B used X once, but the third summary does not say on which question. Allocating A, C, B to questions 1, 2, 3 looks promising. Allocating X, Y, Z also looks promising. Did A actually use X on question 1?

## 2. Which opinion would settle the matter?

Write AX for an opinion given by A using X. Question 3 has only BZ. C worked on question 2 alone and used Y. Remove these two known opinions temporarily. On each remaining question A and B have one opinion each, and X and Y were each used once. Both advisers must switch families between questions 1 and 2 because each used X once and Y once.

There are only two ways to put all six opinions back together.

| Question | History I | History II |
| --- | --- | --- |
| 1 | **AX**, BY | AY, BX |
| 2 | AY, BX, **CY** | AX, BY, CY |
| 3 | **BZ** | BZ |

In History I the highlighted selection meets both conditions. In History II, start at question 3 again. B is required there. C must cover question 2 since that is C's only question and three people are needed. Their opinions use Z and Y. This leaves **A using X on question 1**. The only AX in History II concerns question 2.

Thus one precise inquiry suffices. **Which family did A use for the starting balance?** X establishes that a selection exists. Y rules one out. Asking whether A ever used X gives the same answer in both histories.

This deduction depends on knowing that all six opinions are accounted for. If another eligible opinion is missing from the summaries, adding AX on question 1 to History II would supply exactly what was missing. If the records tell us only that an adviser used a source at least once, the argument using exact counts needs to be checked afresh.

## 3. A substitute for the last question

Suppose the appointment on question 3 changes. B's opinion on the note is retired. A supplies a fresh eligible opinion, still using Z. All other opinions remain as before.

C must still cover question 2 using Y. Now the manager needs **B using X on question 1**. History I fails and History II passes. The same change of adviser reverses both verdicts. A change to the name displayed on B's original reply would establish no such examination by A.

Two other substitutions illustrate the cost of the missing information.

- If C takes over question 3, only A and B remain for the numerical checks. On those two questions, choosing different people always repeats the same source family. Neither history works.
- If a fourth adviser D examines the note using Z, both histories work. Choose C using Y for the rate and whoever used X for the starting balance.

Bringing in a fourth adviser may take time and require further disclosure. If the issue is whether the existing checks suffice, it may be enough to ask the custodian for the one link in section 2 or for an authorized finding on the selection.

## 4. Could five opinions hide the same disagreement?

**Six is the minimum for three questions.** More generally, for n questions with n at least three, the smallest population in which the three exact summaries can hide opposite answers is **n + 3**. The rule still requires one opinion per question with no adviser or source family used twice in the selection.

Represent each opinion by its three labels, for example 1AX. Suppose one history permits a selection and the other does not. Cross out identical triples in pairs across the histories, matching repeated occurrences one for one. The two remainders still agree on every pair count. They have no whole triple in common.

Choose a successful selection in the first history. At least one of its opinions must be in the remainder. Otherwise the entire selection would be available in the second history.

**If two or more selected opinions remain**, each requires three separate records in the opposite remainder. For 1AX the pairs 1A, 1X and AX must all reappear. A record supplying two of them would be 1AX itself. And a record cannot supply a pair for each of two selected opinions. The pairs would have a label in common, whereas the two opinions differ on all three labels.

If k selected opinions remain, the second history therefore contains at least 3k remaining records and at least n − k crossed out. That gives n + 2k, at least n + 4 in this case.

**If just one selected opinion remains**, call it 1AX. The other remainder needs at least three records. Could exactly three work?

- One would supply 1A, one 1X and one AX. Each of the labels 1, A and X would appear twice and each of their pairs once.
- The first remainder would have the same counts. Its 1AX already uses all three pairs. Its other two records must supply one more occurrence of each of the three labels.
- Each of those two records can supply at most one label without repeating a pair. Three labels cannot fit.

At least four records must remain, in addition to the n − 1 selected opinions among the crossed-out records. That makes at least n + 3.

The two histories in section 2 attain the bound. For each additional question add the same single opinion to both histories, with a new adviser and a new family used nowhere else. Those opinions are forced and leave the original choice unchanged. The bound concerns how much information can be lost in summaries. It sets no target for how many opinions to request.

## 5. What can the manager conclude?

A manager who receives the missing link in History I can identify an eligible selection. To establish that the deciding person actually considered those opinions, the manager needs evidence of their use. They could even be three objections. Whether the decision may proceed depends on the review terms.

The definition of a source family matters. Suppose X and Y are two extracts that both rely on the same outdated list of accounts. If the purpose is to guard against that list, the numerical opinions all depend on the same family. Neither history then supplies two separate origins for those checks. Even two genuinely different origins can share a method or an assumption that leads to the same error.

If the terms allow repeated use of a family, the original assignment of A, C and B works in both histories. If each adviser always uses a single known family, identifying the adviser for each opinion already identifies the family. Before requesting more detail, establish which distinction can change the decision and who may see the evidence.

## Related reading

[Required advice before a decision](04-Required-advice-before-a-decision.md) · [A shared mistake among voters](03-Quorum-and-decision-thresholds.md#41-could-every-yes-depend-on-the-same-mistake) · [A candidate shared by two obligations](../../01-Stratbox/06-Release-and-receipt-evidence/03-Coverage-with-substitute-and-supplementary-rows.md#4-a-candidate-shared-by-two-obligations)
