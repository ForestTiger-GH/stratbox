# One revised balance in two annual forecast errors

Work 12 on SYN-001 F with M and V, then 10 for the three claims a report can make. At 7bbbf53c573dfbc6d5e1629ad8c5baa5070a840d use the exact comparison in verification/EVD-038 and source lineage there. Distinguish the repeated worked example in IN-0098 and 0099 from the arithmetic below. The purpose is to let a reviewer settle what a first and a last estimate can establish under explicit hypotheses. This is a new derivation from definitions, with no finding about the prevalence of corrections or actual accuracy.

## 1. Why the two assessments agree

Let comparable positive stocks be 100, x and 120. Score the same two predictions at a common origin, both for the first and second year, against a consistent outcome edition for both. In percent the rates are u = x − 100 and v = 12000/x − 100. Their gross factors multiply to 1.2. The substitution x → 12000/x exchanges u and v. In particular 96 and 125 give (−4,25) and (25,−4).

For a path predicting the same r in percentage points of growth in each year take L(r) = (u−r)² + (v−r)². The exchange preserves that score. The sum of the growth rates can change even with a fixed product of the gross factors. In comparing two such paths a < b, the terms u² and v² cancel. L(a) − L(b) = 2(b−a)(u+v−a−b). A larger sum of rates favors b. Holding one at its high end while choosing the other's high end is generally impossible.

For a=9, b=11 the difference is

    D(x) = 4(x + 12000/x − 220) = 4(x−100)(x−120)/x.

Positive D favors B at 11%. On the full closed interval [96,125], B wins on [96,100) and (120,125], A at 9% wins on (100,120), and there are two ties. A finite list containing only 96 and 125 gives two wins for B, with D=4 at each. A report that merely bounds the amount by these two numbers can support no such conclusion. One must distinguish all possible observations from actual dated official releases. Inclusion of 110 is enough to defeat the claim of B throughout. Excluding 110 alone leaves the other interior reversals.

## 2. A sharp bound and a bound that loses the common observation

The two annual rates each lie in [−4,25]. Under separate variation D could span [−112,120]. The joint upper bound is 4 since (x−96)(x−125) ≤ 0 implies x + 12000/x ≤ 221. The lower bound is 4(2√12000−220), about −3.644. Subtracting 2√12000 from x + 12000/x leaves (x−√12000)²/x. The lower bound is achieved at √12000 inside the interval. This proof assumes that interior amount is possible. With whole amounts it is not.

For a finite check give x=p/100 for integers p from 9600 to 12500. Use denominator h=100p for both rates and numerators p(p−10000) and 10000(12000−p). Compute both losses before subtraction as squared integer residuals. Their numerator difference equals 4h(p−10000)(p−12000) for every p. Count 1,999 wins for A, two ties and 900 wins for B in 2,901 cases. The minimum over this grid occurs at 109.54. For the 30 integers there are 19, two and nine respectively. These counts check the boundaries, with no probabilistic weighting.

## 3. Work 10 · What a change of question buys

* Score only the first year and the better path depends on whether x is below or above 110. Score only the second and the boundary moves to 12000/110 with the order reversed. Weight the first by w and second by 1−w. For 96 the weighted loss difference is 4(15−29w). For 125 it is 4(29w−14). B wins both strictly only for 14/29 < w < 15/29. Check on all p above and w=k/29 for k=0,…,29. For each of 87,030 pairs the weighted numerator difference after multiplying by 29 is 4h times the sum of k·p(p−11000) and (29−k)·1000(120000−11p). The two boundary weights give one tie each. At equal weights the weighted difference is half the sum in §1.
* Use the sum of absolute annual errors instead. Both paths lose 29 percentage points at either endpoint. At 110, A loses 12/11 and B loses 32/11. The choice of loss must precede the claim.
* Score the change over the two years by absolute percentage-point error. Actual growth is 20% for every positive x. The compounded predictions are 18.81% and 23.21%. A wins by 1.19 versus 3.21 in error even at both endpoints. Compounding the two actual growth factors cancels the middle level. Compounding the predictions is meaningful here because each forecast describes one consistent path. In general marginal expected growth rates alone do not define a prediction of compounded growth.
* Take annual rates separately from two versions. Using 96 first and 125 second gives two rates of −4%, hence −7.84% after compounding. The opposite order gives two 25% rates and 56.25% growth. Neither pair is the path for a single x. Successive release rules for different horizons can legitimately select such a pair. That changes the estimand and breaks the common-balance argument.

Rate changes from a zero denominator are outside the calculation. A rebased series, intervening scope change, missing submission, midcourse forecast update, different rounding or revision policy also needs fresh premises. The ratio-unit growth calculations in SYN-159 use 0.09 and 0.11. Multiplying both actual and predicted rates by 100 multiplies both squared losses by 10,000 without changing order. No score, approval, expert fitness or choice of preferred benchmark follows automatically. Reopen under any changed premise, new evidence on support, contrary arithmetic or transfer to a different decision.
