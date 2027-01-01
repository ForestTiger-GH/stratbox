# Matching statistical operands

**Define the relation before looking for matching rows.** A balance at the June close and a population at the start of the year can support a benchmark per resident. They cannot establish a simultaneous measurement.

**Target Stratbox procedure.** Apply to comparisons, ratios, calculations and controls that use several observations. Test the join on [source records](02-Preparing-compact-records.md) or an [integrated edition](../04-Integration-and-calculation/07-Admitting-a-Universe-edition.md) under the same analytical terms.

## Contents

1. Set the expected membership and roles.
2. Resolve dates and information boundaries.
3. Check how many observations can contribute.
4. Distinguish sharing from allocation.
5. Preserve missing positions and recover the evidence.

## 1. Which members should be paired?

**A1 · Define the target.** Under [YC-01](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/21-Matching-observations-across-sources.md#1-which-roles-need-counterparts) derive the expected output positions independently of the observed matches. Identify every role at each position. Give each a measure, quantity kind, unit, population, geography, classification, source edition and acceptable temporal relation. Name any controls and allowed substitutions. A blank category cannot be treated as an explicit total.

Under [YC-02](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/21-Matching-observations-across-sources.md#1-which-roles-need-counterparts) choose continuing members, all present at either date, the current population or a named fixed set. With A and B originally, B and C later, the continuing set is B and the union is A, B and C. Establish whether A exited and C entered or whether either is simply unobserved. Recheck [dated territorial correspondence](03-Resolving-territories-and-reporting-rows.md) after a split even if B's code survives.

## 2. Which observation is eligible in time?

**A2 · Apply the time rule first.** For [YC-03](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/21-Matching-observations-across-sources.md#2-can-native-dates-differ) specify common instant, identical interval, exact lag, fixed annual benchmark or an eligible earlier observation. Preserve both native dates and direction. For a last-known reading fix the maximum acceptable age, boundary inclusion and tie treatment. Reject future candidates before comparing distances. Among remaining eligible candidates choose the latest under the rule. Resolve competing versions at the same time separately.

For a 30 June close with earlier observations allowed up to three calendar days inclusive, 27 June qualifies on age. A 1 July observation is closer but lies on the wrong side. With only 26 June available the age requirement fails. A January benchmark requires a different stated rule.

Under [YC-04](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/21-Matching-observations-across-sources.md#2-can-native-dates-differ) check [availability at the decision boundary](../01-Discovery-and-preparation/15-Selecting-an-issue-at-a-cutoff.md) for every issue, revision and necessary rule independently of the measurement date. A June figure first available on 12 July cannot enter an 11 July decision. If the task permits mixing issues, establish which ones and on what authority. Describe a later reconstruction under its own terms.

## 3. How many matches are allowed?

**A3 · Check multiplicity before arithmetic.** For [YC-05](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/21-Matching-observations-across-sources.md#3-what-can-one-observation-support) compare the required number and identity of counterparts in each role with the actual candidates. Distinguish duplicates of one observation, corroboration from another source, rival values and required separate members. Resolve uncertainty before aggregation. If two amounts of 60 and 40 each join to two copies of a common denominator, summing the repeated numerators gives 200. Establish the intended denominator and the two distinct numerator contributions before reporting 100.

## 4. Can one value serve several rows?

**A4 · Name the use of shared evidence.** For [YC-06](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/21-Matching-observations-across-sources.md#3-what-can-one-observation-support) a national reference can accompany each region for comparison. Give it one national contribution. To allocate a common amount instead, specify the effective date, recipient population, disjoint or overlapping coverage, weights, residual rule and treatment of rounding.

An amount of 100 split with approved weights 0.6 and 0.3 gives 60 and 30 with a residual of 10. Identify the residual or hold a required full allocation. Scaling the weights to exhaust 100 changes the question. Equal division requires separate justification. Confirm the conservation rule after rounding at the agreed precision.

## 5. What can another reader verify?

**A5 · Account for every role.** Under [YC-07](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/21-Matching-observations-across-sources.md#4-what-happens-to-unmatched-positions) preserve missing, excluded, disputed, withheld and newly introduced positions. Withhold a result or explanation that reveals a restricted counterpart. A continuing-member answer can survive a gap that defeats entry and exit analysis.

For [YC-08](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/21-Matching-observations-across-sources.md#4-what-happens-to-unmatched-positions) keep each contribution associated with its output position, operand role, occurrence, source coordinate, qualification and permitted use. Verify that correspondence after reordering or a [change of reader](../04-Integration-and-calculation/08-Reading-one-Universe-edition-across-engines.md). Swap the sources of two equal amounts and inspect the resulting evidence. An unchanged number of links or matching file list cannot validate the swapped readings. After interruption restore the fixed selection and completed checks or identify which pairs require inspection again.

**FIXED.** The chosen time relation, membership rule and multiplicity govern the join. A later observation may never win a backward-looking match merely by being nearer.

**BOUNDED_OPEN.** The analyst can preselect candidates or resolve them during the comparison where allowed. Test both on duplicate keys, an ineligible later issue and a boundary at exactly three days. Require the same qualified pairs and explicit remainder.
