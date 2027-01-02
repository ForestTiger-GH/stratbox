# LLD-SBX-A01-000620 · Exact numbers and visible previews

**A preview of zero can describe a positive amount, a negative amount or an observed zero.** This proposed [preview rule](../../../02-What/01-Stratbox/05-Product-and-release-obligations/12-Reading-an-economic-workbook.md#2-read-the-unit-and-number) binds the [actual reading](../../../03-How/01-Stratbox/06-Edition-and-delivery/21-Presenting-economic-workbooks.md) to the underlying number, its original precision and its permitted use. It governs the economic workbook profile.

[Direct dependencies](42-Exact-and-displayed-values-dependencies.md#lld-sbx-a01-000620) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000200#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000200m03) · [R02](#lld-sbx-a01-000620r02). Distinguishes the workbook preview from both the underlying value and a true zero.
- Contributes [ARC-SBX-A01-000250#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000250m03) · [R03](#lld-sbx-a01-000620r03). Compares recovered quantities and representations on the promised route.
- Contributes [ARC-SBX-A01-000210#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000210m02) · [R04](#lld-sbx-a01-000620r04). Carries the permitted meaning on the actual detached view.
- Contributes [ARC-SBX-A01-000470#M03](../../../04-Architecture/04-Desktop/04-Client-layout/01-Windows-activation-and-local-state.md#arc-sbx-a01-000470m03) · [R04](#lld-sbx-a01-000620r04). Establishes what survived a desktop export or print action.
- Contributes [ARC-SBX-A01-000500#M01](../../../04-Architecture/05-Mobile/03-Device-layout/01-Android-participation-and-return.md#arc-sbx-a01-000500m01) · [R04](#lld-sbx-a01-000620r04). Qualifies the actual small-screen scope and reading.

## Contents

1. Preserve the qualified number.
2. Round the preview in one step.
3. Distinguish numerical use from exact text and blanks.
4. Check what leaves the workbook.

## 1. Preserve the quantity

### LLD-SBX-A01-000620#I01

**FIXED.** The economic reader judges the received value against the selected evidence. A display treatment can reduce visible precision only within the approved profile. No display step supplies a missing operand or changes source precision.

### LLD-SBX-A01-000620#R01

Resolve the position and its [exact quantity](29-LLD-SBX-A01-000560-Common-period-treatment.md#lld-sbx-a01-000560r04) first. Keep native sign, digits, scale, unit, source resolution or uncertainty, effective conversion and target unit. For a qualified rational value retain signed numerator a and positive denominator b after exact conversion. Keep its origin and input precision separately even when factors cancel. For percent levels express 0.0525 as 5.25 percent before preview, exactly once. Distinguish an index with base 100, a percentage-point change and a relative rate. Require the actual comparison definition.

## 2. Derive and check the preview

### LLD-SBX-A01-000620#R02

Set s to 1 for an absolute quantity and 10 for percent levels in the reference workbook. Select a separate declared profile for another kind of reading. Compute nonnegative q and remainder r from |a| × s = bq + r with 0 ≤ r < b. Increase q by one if 2r exceeds b or if 2r equals b and q is odd. Restore the sign, divide by s and show the prescribed places, including a final zero. Use zero as the label for a rounded magnitude of zero. Identify a nonzero original and its direction there. Provide the authorized exact reading at the point of use. Keep established zero distinct even when source resolution limits its interpretation.

Apply the rule directly to the qualified value. Re-rounding an intermediate decimal can create a false tie. Reject reliance on an application default unless the actual output satisfies the rule. A separate [percentage quotation](11-LLD-SBX-A01-000470-Quoting-a-release.md#lld-sbx-a01-000470r02) can require another scale and tie rule. Recompute from the exact operands for that claim.

## 3. Decide usable representations

### LLD-SBX-A01-000620#R03

For each promised reader and operation check the underlying representation, interpreted unit and value returned by the complete route. For numerical use require a working numeric cell wherever it preserves the requested quantity. Compare a recovered exact ratio c/d, d positive, by ad = bc for exact value. Compare source precision and representation separately where required. Bound coefficients, intermediate products, visible width and reading work before promising the result. Resource exhaustion gives an unestablished reading. Never truncate digits to finish the check.

**BOUNDED_OPEN.** Where the number cannot survive in the intended numeric form, choose an authorized exact alternative with explicit scope. Preserve exact digits or a recoverable ratio, sign, scale and unit. Mark any approximation separately. Warn about lexical ordering, arithmetic ignoring text and conversion during export. If the required export must retain exact numeric cells and no route does, refuse that export. An exact label can still support a permitted quotation. Do not mix approximate and exact columns as additive measures.

For a nonnumeric position keep its state and permitted reason. Distinguish absent, withheld, unusable evidence, unresolved assignment and outside the plan. For an empty row retain the applicable period definition and coverage. Where even a cause is restricted, return only the allowed uncertainty. Exclude formatting defaults, carried values and estimates from the blank and zero counts unless independently required as different roles.

## 4. Check a detached reading

### LLD-SBX-A01-000620#R04

Bind the actual excerpt to the edition, position, measure, sign, unit, multiplier, period, basis, qualification and permitted evidence route. Check the recipient's copy, chart, print page, desktop output or narrow device view with color, hover, expanded groups and active connections unavailable. Keep each material warning with the reading. If an exact alternative is required, establish its accessibility within the promised use. A disconnected link alone cannot satisfy that requirement.

Compare each promised use on its own observed version. Hold the affected use on lost context or a stale result. Preserve the original finding, identify the affected outputs and restrict any surviving statement to what its recipient can still establish. Check disclosure before releasing a replacement.

### LLD-SBX-A01-000620#V01

At one decimal place 5.25 becomes 5.2 and −5.35 becomes −5.4. At whole units 2.501 becomes 3. Rounding first to 2.50 and then to 2 yields the wrong label. Both 0.438 and −0.438 billion display as zero. They need opposite indications. An absent amount remains blank.

### LLD-SBX-A01-000620#V02

The adjacent counts 9,007,199,254,740,992 and 9,007,199,254,740,993 differ by one. A reader returning the first for both fails the exact route. Keeping only the second as text can recover the digits while a numeric sum still returns the first count alone. The required complete sum is 18,014,398,509,481,985. Recheck the exported form as well as the open sheet.
