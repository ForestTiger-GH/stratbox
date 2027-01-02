# LLD-SBX-A01-000990 · Signed bank statement expressions

**A code can contribute to two different results and still occur exactly once inside each.** This proposed evaluator binds the [BM-1 definitions](../../../02-What/01-Stratbox/01-Statistical-objects/06-Bank-statement-formulas.md#1-one-basis) to [signed observations on 101, 102 and 123](../../../03-How/01-Stratbox/04-Integration-and-calculation/15-Evaluating-bank-statement-formulas.md). The linked definition tables are the exact term lists for this edition. A financial interpretation beyond these expressions requires separate grounds.

[Direct dependencies](56-Statement-expressions-dependencies.md#lld-sbx-a01-000990) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000060#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000060m02) · [R04](#lld-sbx-a01-000990r04). Decides each signed expression on the applicable definition.
- Contributes [ARC-SBX-A01-000020#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m02) · [R01](#lld-sbx-a01-000990r01). Establishes each exact source variable and unresolved competing assignments.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R05](#lld-sbx-a01-000990r05). Qualifies exact unit correspondence and scope across the signed operands.
- Contributes [ARC-SBX-A01-000420#M02](../../../04-Architecture/03-Engine/05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000420m02) · [R05](#lld-sbx-a01-000990r05). Checks combined application disclosures of shared positions and results.

## Contents

1. Form the signed roster.
2. Resolve account and capital keys.
3. Preserve income codes and signs.
4. Calculate and reopen the affected expressions.

## 1. Bind the definition

### LLD-SBX-A01-000990#I01

**FIXED.** The form interpreter controls definition edition, term assignments, exact result and qualifications. The chosen measure is a key into the specified table on that edition. Reject an unknown measure. Never derive an expression from the available accounts, a displayed subtotal or a similar title.

### LLD-SBX-A01-000990#R01

Freeze selected bank, issued form, occurrence, revision, effective layout and definition, account plan, actual date or interval, perimeter, unit and information cutoff. Require an effective correspondence at this issue. Obtain the exact ordered expression for each requested result. Treat a code as a text token with every dot and meaningful zero. The first coefficient is positive unless an explicit minus precedes the token. Each subsequent plus or minus determines the following term's coefficient. Reject missing operands, unexpected syntax and repeated variables in one expression.

Allocate one position per (expression, ordinal, coefficient, qualified variable). Retain a reverse relation by variable to all use positions. A qualified variable may support several expressions on the same basis without duplicating its source reading. Check one [eligible source field](47-LLD-SBX-A01-000950-Reporting-subjects.md#lld-sbx-a01-000950r03) per variable. A collision, incompatible assignment, undisclosed, unreadable or missing amount blocks each dependent expression. Keep verified zeros. Preserve independently qualified results.

## 2. Establish two stock layouts

### LLD-SBX-A01-000990#R02

Expand the [eleven form 101 expressions](../../../02-What/01-Stratbox/01-Statistical-objects/06-Bank-statement-formulas.md#2-form-101) with the indicated side on every term. Require [the exact chapter A closing total](53-LLD-SBX-A01-000980-Account-windows.md#lld-sbx-a01-000980r05). The complete reference has 129 positive uses of 90 distinct side and code pairs. Code `45.0` cannot become `45`. For corporate funds compare the actual multiset with the union of government funds, corporate accounts including escrow and corporate deposits. Require their twelve, four and twenty-two exact positions once each. An equal number of positions cannot validate a substitution.

For a proposed comparison with client funding require [the actual coverage of the other balance](29-LLD-SBX-A01-000860-Portfolios-and-funding.md#lld-sbx-a01-000860r03). A similarly named reconstructed stock cannot inherit a publication's account perimeter.

### LLD-SBX-A01-000990#R03

For [the three form 123 expressions](../../../02-What/01-Stratbox/01-Statistical-objects/06-Bank-statement-formulas.md#4-form-123) bind `C1` to each numeric code and `C3` to its value at the reporting date. Only under the approved numeric layout accept equivalent integer encodings. Preserve the observed spelling. A blank is never code `000`. Two eligible rows normalizing to one code are a conflict. Total capital requires `000`, base requires `102` and main requires `102` plus `105`. Check four uses of three fields. A missing total can coexist with complete base and main capital.

## 3. Establish the income interval

### LLD-SBX-A01-000990#R04

Expand the [eight form 102 expressions](../../../02-What/01-Stratbox/01-Statistical-objects/06-Bank-statement-formulas.md#3-form-102) on the [actual year-to-date interval](45-LLD-SBX-A01-000940-Form-calendar.md#lld-sbx-a01-000940r03). Identify the admitted statement total field under the selected layout. For an approved numeric-code representation use a five-digit identifier, padding leading zeros to width five where supported. Preserve an explicit text identity and reject unsupported truncation. Retain the sign of the reported amount before applying the definition coefficient.

Check 39 signed uses of 38 distinct codes, with 20 positive and 19 negative coefficients. Preserve both positive uses of `24000`. Their results overlap. Use `01000` less `02000` for profit before tax, `03000` less `04000` for taxes and `61101` less `61102` for net profit. A separate signed quarter request needs the [additive cumulative selection](../03-Period-and-unit-rules/01-LLD-SBX-A01-000010-Quarterly-increment.md#lld-sbx-a01-000010r02) and its own precision assessment. It supplies no evidence of gross loan issuance.

## 4. Evaluate and review

### LLD-SBX-A01-000990#R05

**BOUNDED_OPEN.** Evaluate a named subset or the complete set of 22. For an eligible expression normalize finite decimal inputs to thousands of rubles. Represent each x as signed integer c times 10 raised to integer e. Let h be the least exponent among the terms. Sum coefficient × c × 10^(e − h) in exact integers and apply 10^h once. Permit no rounding before a declared presentation. Preserve the reporting precision and the distinction between an observed amount, the signed contribution, the result and the display.

Bound source inspection separately. Once qualified, a full selection has 172 term uses and 131 distinct form-scoped variables. With indexed assignments evaluate once per use. Check integer widths, scale expansion and access before returning. On interruption withhold every unfinished expression. Protect indirect disclosure via differences, combined results and diagnostics.

Return the selected definition, signed contributions, actual positions, qualifications and amount or supported reasons within rights. On changed eligibility, observation or definition [review every affected expression](../05-Selective-recomputation/05-LLD-SBX-A01-000060-Correction-impact.md#lld-sbx-a01-000060r02) including exclusions and prior negative dependencies. Recompute the applicable roster after a definition change. Preserve prior selections for permitted citation. A changed result grants no publication authority.

### LLD-SBX-A01-000990#V01

Give each corporate position one thousand rubles. The total is 38. Change `408` to three. Accounts rise from four to six and total corporate funds to 40. Adding separate escrow again would give 43. Restore all ones and substitute an unused code for one required term. A sum of 38 still fails membership.

### LLD-SBX-A01-000990#V02

Set all qualified form 102 inputs to zero except `24000` equal to one. Net interest and other income both equal one. On separate trials a reported −19 at `27000` stays −19, while 12 at `48000` contributes −12. On form 123 take `102` equal to eight and `105` equal to three. Replacing eight by seven changes both base and main capital and leaves an independently reported total on its own evidence.
