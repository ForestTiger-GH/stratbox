# LLD-SBX-A01-002500 · Centred sums and linear correlation

**A coefficient of zero requires positive variation on both sides.** This proposed [linear association rule](../../../02-What/01-Stratbox/01-Statistical-objects/46-Correlation-of-levels-changes-and-ranks.md#2-how-is-linear-association-measured) calculates [Pearson correlation](../../../03-How/01-Stratbox/04-Integration-and-calculation/47-Calculating-linear-and-rank-correlations.md) on a fixed list of equally weighted pairs and preserves the exact basis for the sign.

[Direct dependencies](142-Linear-association-dependencies.md#lld-sbx-a01-002500) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000140#M04](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m04) · [R02](#lld-sbx-a01-002500r02). Determines the centred sums, validity and exact basis of the statistic.
- Contributes [ARC-SBX-A01-000140#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m01) · [R01](#lld-sbx-a01-002500r01). Supplies the one eligible population for the paired totals.

## Contents

1. Count the pairs.
2. Recover the centred sums.
3. Resolve the coefficient and its use.
4. Distinguish zero, absence and a forced magnitude.

## 1. Count the pairs

### LLD-SBX-A01-002500#I01

**FIXED.** The coefficient owner uses the same n eligible positions for both means, the signed product sum and both sums of squares. A unit conversion preserves dimensionless correlation only to the extent it preserves the actual variables, order and sample.

### LLD-SBX-A01-002500#R01

Accept [the specified comparison](139-LLD-SBX-A01-002490-Association-request.md#lld-sbx-a01-002490r03) with unique intended pair occurrences and resolved transformations. For each pair read both finite signed quantities on the target basis. A conflict, missing role or unexamined position cannot silently enter as zero. For exact reported values preserve their rational interpretation. An enclosure of the underlying quantities requires separate treatment.

Start all six totals at zero. For each included pair (x, y) add one to n and add x, y, x², y² and xy to X, Y, XX, YY and XY respectively. Count the pair only after both values and all contributions are secured. A partial batch can join another only on evidence of disjoint occurrence sets, identical terms and no omitted block. Add corresponding totals before centring.

## 2. Recover the centred sums

### LLD-SBX-A01-002500#R02

For n below two return insufficient pairs and undefined coefficient. Otherwise form the following exact quantities.

| Quantity | Expression | Meaning |
| --- | --- | --- |
| A | n XX − X² | n times the centred square sum of x |
| B | n YY − Y² | n times the centred square sum of y |
| C | n XY − X Y | n times the centred product sum |

Expanding (x − X/n)(y − Y/n) and summing gives XY − X Y/n. The other identities follow by using the same variable twice. A and B have squared input units on their respective sides. C has the product unit. All include the same factor n. A negative exact dispersion or C² above AB indicates an inconsistent calculation. Reject it. Cancellation in limited arithmetic calls for stronger evidence, never automatic clamping.

## 3. Resolve the coefficient and its use

### LLD-SBX-A01-002500#R03

If A or B is zero, identify every constant side and return undefined. Otherwise return the dimensionless signed quantity C/√(AB) with n, support, totals or their exact recoverable equivalent and [supported precision](145-LLD-SBX-A01-002520-Correlation-precision.md#lld-sbx-a01-002520r02). C = 0 now gives an exact zero. With n = 2 and both varying, the centred rows are opposites. Flag the forced magnitude one.

Apply the declared minimum count, movement or spread floor in its proper unit and footing, missing coverage and use restriction separately. An exact number with inadequate use support stays qualified. An unresolved spread affecting definition cannot supply a valid point claim.

### LLD-SBX-A01-002500#R04

**BOUNDED_OPEN.** Use exact totals or an equivalent centred accumulation with certified bounds. A common-denominator integer calculation may translate each side by one fixed origin to limit magnitude. Show the same A, B and C after translation. Bound digits, count, input visits and retained membership. On interruption retain only reconciled batches and the unfinished extent. A correction invalidates every affected sum. No partial coefficient replaces the commissioned whole.

## 4. Distinguish zero, absence and a forced magnitude

### LLD-SBX-A01-002500#V01

With x = (1, 2, 3) and y = (2, 1, 2), A = 6, B = 2 and C = 0. Replace y by (2, 2, 2). The same zero cross term now has B = 0. With one pair, report insufficiency first.

### LLD-SBX-A01-002500#V02

For (1, 5) and (3, 1), A = 4, B = 16, C = −8. The result is −1. A minimum of three rejects its intended use. Replacing x by 1,000x + 7 leaves the coefficient unchanged. Replacing y by −y reverses it.
