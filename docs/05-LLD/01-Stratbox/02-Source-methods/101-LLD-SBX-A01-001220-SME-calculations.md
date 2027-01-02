# LLD-SBX-A01-001220 · Admissible SME calculations

**A calculated class total needs evidence about two absent fields.** This proposed [register calculation](../../../02-What/01-Stratbox/01-Statistical-objects/12-Register-subtotals-changes-and-shares.md#1-choose-a-reported-or-calculated-result) distinguishes a published observation, an arithmetic check and a [separately qualified subtotal](../../../03-How/01-Stratbox/04-Integration-and-calculation/21-Calculating-and-disclosing-register-measures.md). It preserves the source exactly as received.

[Direct dependencies](102-SME-calculations-dependencies.md#lld-sbx-a01-001220) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000070#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000070m02) · [R03](#lld-sbx-a01-001220r03). Tests original absence separately from projection and applies the required controls.
- Contributes [ARC-SBX-A01-000070#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000070m01) · [R02](#lld-sbx-a01-001220r02). Qualifies the actual published parent roles before addition.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R02](#lld-sbx-a01-001220r02). Determines whether the terms are disjoint, exhaustive and on the same perimeter.
- Contributes [ARC-SBX-A01-000040#M04](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m04) · [R04](#lld-sbx-a01-001220r04). Traces the reach of a source correction through retained checks.

## Contents

1. Decide which origin can answer.
2. Select a formula.
3. Prove eligibility before addition.
4. Preserve and revise the result.

## 1. Decide the requested origin

### LLD-SBX-A01-001220#I01

**FIXED.** The register comparison owner decides whether the requested sum is eligible. A subtotal cannot stand in for an original position in an equality that requires the published amount. Calculation, release and permission to infer a protected fact are separate decisions.

### LLD-SBX-A01-001220#R01

Freeze the [actual profile](99-LLD-SBX-A01-001210-Register-profiles.md#lld-sbx-a01-001210r01), source occurrence, edition, native date, level, geographic identity and perimeter, class and size definitions, unit, intended member and authorized use. For a reported-only request require a verified source position. Keep a gap where absent. For a verification request attach the exact control result to the original observation. A failure remains a conflict. Never replace the reported number with the value expected by a check.

**BOUNDED_OPEN.** Where authorized, request a specific calculation or a reported result first with calculation permitted if absent. For the latter use an eligible reported value when present. A conflict, protection mark, unread field or withheld use cannot be converted into absence. Decline an unsupported formula.

## 2. Establish the exact operand list

### LLD-SBX-A01-001220#R02

Resolve one formula per calculated output. The order below fixes the parent roles in its evidence. Every input counts once.

| Target | Ordered reported roles | Operation |
| --- | --- | --- |
| M02 | M04, M05, M06 | All legal sizes |
| M03 | M07, M08, M09 | All entrepreneur sizes |
| M10 | M04, M07 | Micro across the two classes |
| M11 | M05, M08 | Small across the two classes |
| M12 | M06, M09 | Medium across the two classes |

Match the [actual reported tokens](97-LLD-SBX-A01-001200-SME-controls.md#lld-sbx-a01-001200r03) to the frozen basis. Require one usable count per role from exactly the same occurrence and edition. Establish disjoint and exhaustive membership for the target. Block a duplicate, mixed correction, unqualified size, disputed scope or concealed operand. There is no formula here for M01, subtraction of a child or summation of regional rows to obtain a country total.

## 3. Prove admissibility

### LLD-SBX-A01-001220#R03

For either class total require an actual regional R4 reading, successful [Q4 on the seven reported fields](97-LLD-SBX-A01-001200-SME-controls.md#lld-sbx-a01-001200r04) and evidence that **both** class subtotal roles were structurally absent from that source scope. Require the authoritative field scope and complete original key evidence before projection. An incomplete inspection, an alias of either subtotal, a present null, an unread key or a field removed in projection defeats the omission claim for both sums. Prevent disclosure by deduction through an independent audience check.

For M10 through M12 require the two size roles and all controls of the [actual selection](97-LLD-SBX-A01-001200-SME-controls.md#lld-sbx-a01-001200r02). In a standard selection this includes the two relevant class checks. For R4 require Q4. Include any explicitly commissioned additional checks. Do not apply the class omission condition to a size pair. An unrelated missing term blocks the sum only when it defeats an applicable requirement. Thus a missing M09 can leave the M04 and M07 numbers intact while preventing Q4 and the R4 micro sum.

## 4. Produce a separate answer

### LLD-SBX-A01-001220#R04

Add in exact integer subjects with no intermediate rounding. Allow width for the sum before testing any output limit. A class calculation needs three parents and a size calculation two, in addition to shared control and omission evidence. Bound review of the original key population and controls independently. An unfinished prerequisite leaves the relevant sum open.

Return one RD result per member with role, formula edition, ordered parent values and occurrences, qualifications, control evidence, omission evidence where required, unit, date and geographic scope. Separate reported and calculated results visibly. Decline a demand for one homogeneous table that would disguise their origins. On changed eligibility or inputs revisit [every dependent use](../05-Selective-recomputation/05-LLD-SBX-A01-000060-Correction-impact.md#lld-sbx-a01-000060r02), even if the arithmetic is unchanged. Preserve earlier records and any independent outputs still justified.

### LLD-SBX-A01-001220#V01

With legal sizes 6, 3, 1 and entrepreneur sizes 5, 4, 1 and a reported M01 of 20, a fully supported R4 omission yields 10, 10, 11, 7 and 2 in formula order. Restore only M03 as a null key in the original. Both class calculations lose their omission evidence. The three size pairs can still be assessed on Q4 if otherwise permitted.

### LLD-SBX-A01-001220#V02

Change the legal sizes to 6, 4, 0. Both class sums stay ten. The size results become 11, 8 and 1. Recheck all results relying on the changed Q4 evidence even where their own pair is unchanged. A narrow R3 on a different occurrence cannot repair the earlier scope.
