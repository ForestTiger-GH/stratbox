# Failures hidden by an earlier stop

Five notebook attempts stop before they can check a register. Three reports identify a missing capability. Two identify an inconsistent catalogue. **Correcting the first problem could let three attempts finish or leave all five unable to read the data.** The reports alone are compatible with both outcomes.

The example below is a controlled comparison of possible explanations. It concerns a process that stops at its first failed check. A process that collects every available diagnostic gives different evidence. The counts describe possible outcomes under stated assumptions, without assigning likelihoods.

## Contents

1. Recover which checks were reached.
2. Count the outcomes a single repair could expose.
3. Test the assumption that everyone uses the same catalogue.
4. Distinguish stale evidence from a changed procedure.
5. Check what a successful offline repeat demonstrates.

## 1. Which checks did the reader reach?

Each attempt needs three things in order. The session must supply the required software. The catalogue must identify an admissible reading procedure for the request. That procedure must accept the selected material. In this example these are the only requirements for completing the check. No transfer or external change is involved.

| Attempt | Session ready | Catalogue accepted | Material accepted |
| --- | --- | --- | --- |
| First, second and third | No | Unobserved | Unobserved |
| Fourth and fifth | Yes | No | Unobserved |

Two catalogue failures in two examinations are observed. Treating the first three as successful catalogue examinations would miscount them. Applying the same failure to all three requires evidence that they would encounter the same problem. A sixth document with no saved output would leave open even whether somebody tried to run it.

Failure before the last check gives no information here about the presence of a withheld entry, the validity of the numbers or whether the publisher supplied a complete register. A usable saved copy can exist throughout.

## 2. What changes if the software becomes available?

First assume that, for the fixed inputs of each attempt, every later check has a definite yes or no answer even if it was never reached. Assume that making the session ready leaves those answers unchanged. Allow all combinations across attempts.

Three catalogue answers are hidden. The eight possible lists of answers contain zero, one, two or three additional failures in respectively one, three, three and one ways. Across all five attempts, two to five catalogue failures are therefore possible if every attempt reaches that check.

There are also five hidden material answers. Together the eight missing answers give 256 combinations. The last two attempts still stop at the catalogue. For each of the first three there are four possibilities for the two later answers. Only one, yes and yes, gives completion. The other three leave a failure. The two unseen material answers for the last two attempts give a common factor of four.

| Attempts completing after the first repair | Count of assignments | Reason |
| ---: | ---: | --- |
| 0 | 108 | Three failing alternatives for each of three attempts, times four |
| 1 | 108 | Choose one to complete, then three failing alternatives for each of the other two, times four |
| 2 | 36 | Choose one to fail, with three alternatives, times four |
| 3 | 4 | All six answers for the first three must be yes, times four |

One assignment has all three catalogues and materials ready behind the early stop. Change only the second attempt's unseen material answer to no. The original reports stay identical. After repair only two attempts finish. Checking the second material separately can distinguish those explanations if the test uses the same method, inputs and permissions.

The number 108 is a count of complete assignments, including answers that remain hidden. It is not a forecast of the proportion of repairs that will fail. If the repair also replaces the software that interprets the material, the fixed-answer comparison no longer applies.

## 3. What if the second check really is shared?

Suppose instead that the catalogue is always examined as a whole before the requested table is selected. Every attempt would examine the identical revision with the same settings, authority and deterministic rules. One failure now determines that check for the other attempts too.

The three missing catalogue outcomes are fixed. The five material outcomes can still vary in 32 ways. **No attempt finishes after fixing only the first check.** Two failures were observed at the catalogue. Three more are predicted under the common conditions.

An identical catalogue file can also support a different arrangement. Each request may examine only the entries it needs. An inconsistency in a rule for a separate workbook could then leave the register accessible. To tell these explanations apart, find out which entries the check actually traversed, which revision it loaded and whether any earlier check prevented it from getting there. Counting the number of entries containing a suspect rule would answer a different question.

## 4. How can two references agree and both be stale?

An author records a procedure with its default options left implicit. A later preparation step writes the same defaults into the final declaration. Consider three optional selectors that earlier users could already supply. The effective choices available to those users can remain identical.

Suppose two references were copied from the original declaration, and the check identifies declarations by their exact fields. Those two references still agree with each other. Both can now fail against the final declaration. The useful comparison starts with the actual declaration the reader will use, then reconstructs its identity under the agreed rule.

A policy based on equivalent behaviour could accept both forms if the defaults, permitted overrides, applicable inputs and effects are genuinely equivalent. Test a changed default or an override that used to be rejected. Either can defeat that argument. Matching behaviour on one request does not settle it for the rest. Conversely a failed comparison of exact fields cannot by itself show that any economic figure changed.

## 5. What was saved before the offline trial?

An analyst makes a panel from a legal-entity table and a business register. The calculation uses both in memory. The ordinary run saves just the register with its evidence and a panel containing selected figures. The panel omits the detailed legal-entity inputs needed to repeat its checks. Assume the recipient has permission to use everything delivered and no other copies or network access.

| Recipient's task | Ordinary preparation | Preparation that also saved the qualified legal-entity input |
| --- | --- | --- |
| Inspect the existing panel | Possible with a suitable reader | Possible with a suitable reader |
| Repeat a register subtotal check | Possible if all the supporting counts travelled | Same condition |
| Recompute both contributions from the qualified tables | Missing the legal-entity basis | Possible if both inputs, their controls and the correct procedures remain available |
| Recover exactly what would have happened in a skipped earlier check | Unresolved | Still unresolved without evidence of the earlier conditions |

A successful trial after saving the extra table establishes a useful alternative. To test ordinary handover, start again with exactly the material the ordinary run left behind. A second view in an existing session may depend on a loaded reader, a temporary file or a prior selection. A new session removes some of those dependencies and may also lose a capability.

Record the first observed stop, which later checks were skipped and the change made before the next attempt. Keep this information with the trial evidence. It need not appear in each row of the register.

## Related reading

- [Reproducing a forwarded calculation](03-Reproducing-a-forwarded-calculation.md) separates the received file from the request and software actually used.
- [Reopening selected tables](04-Reopening-selected-tables.md) examines available alternatives when a required input is missing or blocked.
- [Errors that preserve register totals](../04-Inference-and-reconstruction/06-Errors-that-preserve-register-totals.md) tests what even a completed set of arithmetic checks can miss.
