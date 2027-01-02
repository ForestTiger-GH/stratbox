# LLD-SBX-A01-000560 · Assigning a value to a reporting close

**A shared December heading can hold a closing stock, one month's flow and the end of a much longer interval.** Use this proposed [period decision](../../../02-What/01-Stratbox/01-Statistical-objects/19-Period-measures-at-a-common-close.md#1-identify-the-time-and-the-measure) when [assigning a qualified value](../../../03-How/01-Stratbox/04-Integration-and-calculation/27-Assigning-measures-to-a-common-close.md) to a book. Retain the native interval even after placement.

[Direct dependencies](30-Common-period-treatment-dependencies.md#lld-sbx-a01-000560) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000200#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000200m01) · [R01](#lld-sbx-a01-000560r01). Assigns the book end once from the actual source date under the approved calendar.
- Decides [ARC-SBX-A01-000110#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m01) · [R02](#lld-sbx-a01-000560r02). Applies the economic operation required by this observation and interval.
- Contributes [ARC-SBX-A01-000070#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000070m02) · [R01](#lld-sbx-a01-000560r01). Maps regular register issues by their distinct effective dates.
- Contributes [ARC-SBX-A01-000090#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000090m02) · [R01](#lld-sbx-a01-000560r01). Preserves the reported stock and real January date for a December population position.
- Contributes [ARC-SBX-A01-000060#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000060m03) · [R02](#lld-sbx-a01-000560r02). Qualifies each independent survey flow under its actual interval definition.
- Contributes [ARC-SBX-A01-000080#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000080m02) · [R03](#lld-sbx-a01-000560r03). Establishes reset and sign on a fiscal interval.

## Contents

1. Place an occurrence exactly once.
2. Select the applicable period rule.
3. Compute with declared precision.
4. Reconsider a changed contributor.

## 1. Place the observation

### LLD-SBX-A01-000560#I01

**FIXED.** The book calendar assigns the close. The source interpreter qualifies the input. The comparison owner establishes what arithmetic the measure permits. A date printed on an axis cannot select that arithmetic.

### LLD-SBX-A01-000560#R01

For each [axis position](27-LLD-SBX-A01-000550-Economic-order.md#lld-sbx-a01-000550r02) fix the definition, frequency, close, territory and perimeter, population, actual time support, unit and original scale, denomination role, comparator, occurrence, issue, method and revision. Retain native date, publication, participant availability and assigned close separately. Resolve the applicable [time correspondence](../04-Plan-and-value-lifetime/03-LLD-SBX-A01-000130-Operand-correspondence.md#lld-sbx-a01-000130r02) once from the original occurrence. A later projection consumes that resolved assignment. Never move an already assigned end another period.

Use the survey and eligible first-day closing observations for the preceding month end only where their rule allows it. Under [the register rule](../../../02-What/01-Stratbox/02-Publisher-coverage/12-Federal-Tax-Service-publications.md#1-select-the-issue-behind-a-month) place the regular SME tenth in its own closing month and the legal first on the immediately preceding close. For the reported January population use the preceding December on all three axes. No interpolation follows. Resolve an equally named later correction by actual selection terms. A second equivalent support retains its identity. An unresolved competition blocks the affected value.

## 2. Establish the economic operation

### LLD-SBX-A01-000560#R02

Select one of the following from the measure definition. If several materially different readings remain, withhold the contested assignment. A verified alternative can support a separately identified question.

| Type | Required evidence at the assigned end |
| --- | --- |
| Level | Eligible final snapshot. Earlier missing snapshots do not invalidate this one unless an independent control requires them. |
| Additive monthly flow | One comparable contribution per complete required month in the interval. |
| Native period amount | Matching native start, end, definition, valuation and status. |
| Cumulative amount | Governing start through this end, including any reset and basis. |
| Rate, change or index | Defined reference, denominator, population, prices or weighting and interval. |
| Dated quotation | Actual observation with its full qualification, including unknown accumulation for Y3. |

For a monthly sum enumerate the last 1, 3 or 12 calendar months according to frequency. Include the ending month. At the opening close this means December, October through December and January through December 2019 respectively. Check each contributor once for the same definition and disjoint time coverage. A reported zero counts. Missing, disputed or protected amounts cannot be replaced with zero. Require [the lending method](../02-Source-methods/01-LLD-SBX-A01-000020-Monthly-loan-disbursements.md#lld-sbx-a01-000020r02) for disbursements. For released accounts and transfers require separate monthly field evidence under [the survey rule](../../../02-What/01-Stratbox/01-Statistical-objects/08-Escrow-balances-and-monthly-releases.md#3-monthly-and-longer-releases). No inference from account balances can supply either.

### LLD-SBX-A01-000560#R03

For a cumulative difference require a verified common origin and proof of inclusion of the earlier portion on the later basis. Use the complete [quarter disposition](../03-Period-and-unit-rules/01-LLD-SBX-A01-000010-Quarterly-increment.md#lld-sbx-a01-000010r02) for the eligible QI profile. A monthly increment after January needs its actual preceding close. A signed fiscal balance can be negative. A nonnegative gross flow cannot use that convention. A changed reset reopens correspondence. A valid endpoint difference alone grants neither the eligibility of each internal month nor authority to reveal a protected remainder.

Use source-native windows for reported quarters, annual amounts and indices. A June column does not collapse January through June, Q2 and June alone. Preserve the rate definition and comparator. Require a supported national basis before aggregation. Y3 remains a dated quotation even if an adjacent observation is smaller. A shorter annual caption changes no time support.

## 3. Preserve precision and change

### LLD-SBX-A01-000560#R04

Use integral units for counts. Represent money and published rates by exact signed decimal coefficients and their native scales. Convert monetary units by the exact ratio, for example divide million rubles by 1,000 for billion rubles. Keep denominated-in-rubles and reported-in-rubles distinct. A percent level p represents p/100 as a fraction. The difference between two such levels is in percentage points. Relative growth requires its own eligible base.

For an exact linear combination collect the signed weights by identical observed value and revision before calculating a reporting bound. Sum absolute net weights times confirmed input allowances. Do not cancel independent releases solely because amounts coincide. Keep unknown precision explicit. Preserve the supplied domain controls, including observations with net weight zero. Apply display rounding only after numerical checks.

**BOUNDED_OPEN.** Where authorized, return native and calculated readings separately. On a changed input traverse affected obligations, publications and statements through [actual uses](../05-Selective-recomputation/05-LLD-SBX-A01-000060-Correction-impact.md#lld-sbx-a01-000060r02). Keep every changed support even when aggregate values offset. Recheck access and disclosures before revealing either the difference or a reconstructible protected component.

## 4. Remove one contribution

### LLD-SBX-A01-000560#V01

Eleven monthly flows are 12 million each and December is zero. The three December readings are 0, 24 and 132 million. Remove February and only the annual sum fails among the three. Remove December and all three fail. A supported December balance can still stand independently.

### LLD-SBX-A01-000560#V02

Cumulative March 6 and June 21 can give a qualified Q2 increment of 15 despite a missing May close. A request for each Q2 monthly increase still fails. Increase a January monthly figure by two and reduce February by two on a compatible basis. Q1 may be unchanged. The two monthly readings and their earlier uses still require review.
