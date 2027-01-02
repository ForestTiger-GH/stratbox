# Comparing rates, spreads and index readings

**Read the reference behind each number before subtracting.** A factor of 1.05, an index of 105 with base 100 and an interest rate of 1.05% require different operations.

**Target Stratbox procedure.** For readers comparing rates, shares and index series, including a change in a spread or a chain of movements.

## Contents

1. Convert rates and select a change unit.
2. Keep the orientation of a spread.
3. Identify the comparison already supplied.
4. Rebase or chain only with compatible evidence.

## 1. Which increase does the reader mean?

**A1 · Under [GY-01](../../../02-What/01-Stratbox/01-Statistical-objects/27-Rate-movements-spreads-and-indices.md#1-what-changed-in-a-rate) verify the rate or share convention and convert both to percent.** Multiply a fraction by 100. Subtract earlier from later for percentage points and multiply that difference by 100 for basis points. From 0.08 as a fraction to 9% the movement is +1 percentage point or +100 basis points. From −0.5% to +0.2% it is +70 basis points.

Under [GY-02](../../../02-What/01-Stratbox/01-Statistical-objects/27-Rate-movements-spreads-and-indices.md#1-what-changed-in-a-rate) keep the denominator and reference period of each share. For explicitly [eligible relative growth](29-Calculating-movement-and-growth.md) on a positive base, the first pair gives 100 × (9 − 8) / 8 = 12.5%. From zero to 1% a +100 basis point movement survives while relative growth is undefined.

## 2. Which rate comes first?

**A2 · For [GY-03](../../../02-What/01-Stratbox/01-Statistical-objects/27-Rate-movements-spreads-and-indices.md#2-which-side-of-a-spread-is-first) name left and right instruments and compare periods, terms, currencies and compounding.** Record intentional differences. Subtract the right rate from the left on the same percent scale. Lending of 12% less funding of 8% gives +4 percentage points. Reverse the order and obtain −4.

For [GY-04](../../../02-What/01-Stratbox/01-Statistical-objects/27-Rate-movements-spreads-and-indices.md#2-which-side-of-a-spread-is-first) keep that same pair and order across dates. At 13% and 10% the spread is +3 percentage points. Its movement is −100 basis points. Preserve all four inputs. If the funding term changed, hold the original spread comparison until a compatible counterpart is established.

## 3. What did the publisher already compare?

**A3 · Under [GY-05](../../../02-What/01-Stratbox/01-Statistical-objects/27-Rate-movements-spreads-and-indices.md#3-is-the-growth-rate-already-known) check the [meaning, comparator and native base](25-Calculating-growth-and-comparing-indices.md).** For 105 with equality at 100 subtract 100 to recover +5%. For factor 1.05 subtract one and multiply by 100. Treat a quoted interest rate of 1.05% as a rate on its own terms.

For [GY-06](../../../02-What/01-Stratbox/01-Statistical-objects/27-Rate-movements-spreads-and-indices.md#3-is-the-growth-rate-already-known) read consecutive year-on-year indices of 105 and 106 as +5% and +6%. Their growth rates differ by one percentage point. Earlier-year levels of 100 then 100 imply current levels 105 then 106. Earlier levels of 100 then 90 instead imply 105 then 95.4. Opposite monthly directions fit the same two releases. Identify any local reconstruction separately.

## 4. Can a common reference be built?

**A4 · For [GY-07](../../../02-What/01-Stratbox/01-Statistical-objects/27-Rate-movements-spreads-and-indices.md#4-when-may-i-rebase-or-chain) use comparable positive levels on one scale.** Keep the originals and selected base period. Divide each by the base level and multiply by 100. Levels of 80, 100 and 120 stay at those values when based on the second. Based on the first they become 100, 125 and 150. The last to first ratio remains 1.5.

Apply [GY-08](../../../02-What/01-Stratbox/01-Statistical-objects/27-Rate-movements-spreads-and-indices.md#4-when-may-i-rebase-or-chain) by checking each successive factor, its start and end, coverage and method. Multiply compatible consecutive factors, retaining every link. A 10% rise and 10% fall give 1.10 × 0.90 = 0.99. Overlapping annual factors cannot supply a monthly chain. Hold an exact chain for a break, a lost link or insufficient [precision](../08-Recipient-verification/13-Verifying-precision-and-rounding.md). Check any separately evidenced endpoints on their own terms.

**FIXED.** The economic reference, rate scale and direction of each comparison survive conversion.

**BOUNDED_OPEN.** Offer a native movement, a supported chain or a separately labelled reconstruction. Test a reversed spread and two admissible monthly paths.
