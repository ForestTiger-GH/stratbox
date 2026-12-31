# Recovering release decisions

**Three intact editions can leave six possible answers to a catalogue query.** An analyst needs the last edition accepted for a calculation. The operator investigating an interruption also needs the latest candidate, which may have failed a completeness check. The same files can survive several different choices.

Consider a single authority choosing among prepared editions of one statistical issue for one use. The example isolates a question about evidence. It applies to a local collection or a shared service whenever preparation can finish before the choice takes effect.

## Contents

1. Compare two stops with exactly the same files.
2. Recover the possible answers for one issue.
3. Add evidence one fact at a time.
4. Count the answers for any number of eligible editions.
5. Decide how much of the past a reader needs.

## 1. Two stops with the same files

A writer saves the data and a description listing the members, their identities, the issue and the results of the checks. The authority then registers a choice. Only after that does it send a notice.

Stop the writer just before registration. In a second history stop it just after registration but before the notice. Lose the register in both. The data, descriptions, checks, preparation times and absence of a notice agree. A reader can index every surviving file correctly and still give the wrong answer about registration.

Registering every file found would create a choice in the first history. Ignoring every file without a notice would erase the choice in the second. Neither inference becomes reliable by comparing the data again.

## 2. Three editions of the June table

All three descriptions survive. Editions A and C contain both required tables and pass the checks. A gives a difference of **+10 million** and C gives **−20 million** for the same comparison. B has only one table. Its description accurately lists everything prepared for B. It cannot supply the comparison.

The authority starts with both names empty. Apply these rules.

- A successful registration makes that edition the latest **candidate**.
- A successful registration of an eligible edition also makes it the **accepted edition** for the calculation. An ineligible candidate leaves that name unchanged.
- All preparation finishes before the first registration. Any subset can be registered in any order, each edition at most once. There are no withdrawals or changes to eligibility. Failed attempts change neither name.

Write AB for registration of A followed by B. The table lists every possible history of successful registrations. A dash means that the name is empty.

| Candidate | Accepted edition | Histories | Difference available from the selection |
| --- | --- | --- | --- |
| — | — | No registrations | None |
| A | A | A, BA, CA, BCA, CBA | +10 million |
| B | — | B | None |
| B | A | AB, CAB | +10 million |
| B | C | CB, ACB | −20 million |
| C | C | C, AC, BC, ABC, BAC | −20 million |

There is one empty history, three with one registration, six with two and six with three. The sixteen histories give six distinct pairs. Their counts say nothing about how likely a given answer is.

## 3. What did the extra evidence settle?

A trusted record says B was the last successful registration. Five histories remain. The calculation might have no accepted edition, a positive difference or a negative one. A new search for the latest file by preparation time cannot choose among them.

A second record establishes that all three registrations succeeded. Now only CAB and ACB remain. In CAB the last complete choice was A. In ACB it was C. Knowing **which of A and C was registered later** now settles the sign. An order of proposed registrations alone would leave open which of them took effect.

For a dispute about the earlier choice, reverse the experiment. Suppose a reliable current record says B and A. Both AB and CAB produce it. The analyst knows which amount to use under the stated rule. The operator still cannot say whether C ever became the accepted edition.

## 4. How many different answers can survive?

Let there be k eligible and m ineligible prepared editions under the same rules.

- With no registrations there is one pair.
- Each eligible last candidate gives one pair, since it must also be accepted.
- Each ineligible last candidate can accompany any of the k eligible names or an empty name. Register that eligible edition first, if any, then the ineligible one. This constructs every such pair.

The number is **1 + k + m(k + 1) = (k + 1)(m + 1)**. With two eligible editions and one ineligible the result is six. With three eligible editions it falls to four. Every nonempty answer then has matching names. Requiring a fixed order of registration can remove possibilities. A withdrawal that clears a name can introduce new ones.

## 5. Which record would be enough?

| Reader's question | Evidence that can settle it |
| --- | --- |
| What survived? | An independently readable inventory, its binding to the issue and a check of the actual members. |
| Which edition was selected at a given point? | The authority's record of the accepted name for that exact scope and point, including an explicit empty result where applicable. |
| Which candidate was recorded alongside it? | Both names for the same point. Combining two different observations can invent a pair. |
| Was C ever accepted? | One authoritative acceptance of C proves yes. To conclude no from a history, establish that it covers the whole relevant interval and all ways to accept C. |

For a current answer, establish that no later relevant change is missing. A summary sufficient for today's read can cost less to retain than every earlier decision. If disputes about earlier choices matter, a known starting state and a complete ordered sequence of the relevant changes can answer more.

A description can itself carry a decision when its authoritative appearance constitutes registration. Recovery then also needs the ordering facts that determine the answer, a complete account of applicable changes and a way to distinguish drafts. The counterexample in section 1 relies on a separate, later decision.

Finally suppose the register survives and says B and C, but a member of C is missing. The choice is known. The calculation may have to wait. Substituting A would reverse the sign. Any new selection, release to another person or disposal of the surviving copies needs its own authority.

## Related reading

- [Required transfers and completion markers](../../01-Stratbox/06-Release-and-receipt-evidence/05-Required-transfers-and-completion-markers.md) distinguishes a complete delivery from the later use of its contents.
- [Consistent snapshots and replay](04-Consistent-snapshots-and-replay.md) examines two facts read at different points.
- [Conditional changes and past decisions](03-Conditional-changes-and-past-decisions.md) tests a restored history and a disputed earlier act.
- [Recovery after loss of a store](../../06-Plugins/02-Provider-guarantees-and-limits/04-Recovery-after-loss-of-a-store.md) asks which surviving copies can actually supply the selected edition.
