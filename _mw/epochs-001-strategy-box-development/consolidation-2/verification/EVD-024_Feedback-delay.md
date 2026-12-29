# Which past errors could the forecaster use?

Work 10, V and F at `7eabb9026711e9705d9f488b3fca76fa9cf600bb`. Bind sources/SRC-003 to 005, SYN-003 §§1 and 4, SYN-011, SYN-051 §2, SYN-068 §3 and SYN-069 §1. Compare IN-0088 637–657 and 714–768 and IN-0065 420–434. The first study's historical forecasting examples support asking whether a date shown with a result also constrained the inputs. Its historical implementation checks do not establish the behavior of another route. The model below adds an exact information lag as a constructed comparison.

## 1. Three time claims

Under src/stratbox at S `8dd5bc5f7c5713098bc08dd3e28b17742758e59e`, compare domains/russia/rosstat/common/population/selection.py 18–65 and sdk/space/population.py 66–147. In the first predicate, a date denotes the end of its UTC day, receipt and publication have separate tests and a candidate in a preferred channel with a relevant unknown time can affect the decision. In the second, for a matching target and source digest, original material can supply the candidate times. Selection of the greatest revision and build covering the roles can then use a later table. The choice still requires an eligible group and matching membership. A pinned selection checks a different claim. A saved member cannot establish earlier access by this reader.

Suppose a Friday release is received on Sunday. The question concerns Monday. A Tuesday calculation with that material and only definitions available by Monday may support a retrospective calculation. The Tuesday table cannot be evidence of its own existence on Monday. Replace one definition with an invention first available on Tuesday. The Friday material is still eligible. The calculation now uses later knowledge. If instead a qualifying table and right to read both existed on Monday, the analyst still might not have used it. Compare sdk/space/planning/named.py 39–88 for a further distinction between a required bound and a fallback field. This comparison does not imply a forecasting function in the population selector.

## 2. A moving information boundary

Assume a sequence of eight forecast origins numbered 1 to 8. At origin t, two fixed forecasts A = 100 and B = 110 are available for case t. The exact outcome of case j, either 100 or 110, becomes available for choosing a method at the start of origin j + 2. No revisions. By evaluation time all eight outcomes are available. Fix the rule before starting. Predict with the method that was exact on the most recent eligible outcome. Before any such outcome use A. Record a letter for each outturn indicating which method was exact. A mistake costs ten units of absolute error.

A legitimate historical comparison uses letters from two positions back, with A first and second. An improper comparison for this delay uses yesterday's letter, with A first. Each method uses a prior label, but the latter uses one that was still unavailable. For origin 2 the proper choice is A even if the first letter turns out to be B. The difference survives even with completely eligible predictor variables.

| Outcomes | Eligible choices | Mistakes | Premature choices | Mistakes |
| --- | --- | ---: | --- | ---: |
| AABBAABB | AAAABBAA | 6 | AAABBAAB | 3 |
| ABABABAB | AAABABAB | 1 | AABABABA | 7 |
| AAAAAAAA | AAAAAAAA | 0 | AAAAAAAA | 0 |
| BBAABBAA | AABBAABB | 8 | ABBAABBA | 4 |

For the first row the mean absolute errors are 7.5 and 3.75. In the second row they are 1.25 and 8.75. Favorable error is neither necessary nor sufficient to identify the timing defect. The last row is a maximum error example for the eligible rule.

## 3. Complete check and limits

I enumerated each binary sequence of length eight. Construct each choice string by prefixing one or two As to the outcomes and keeping the first eight letters. Count mismatches at the same positions and compare. Of 256 histories, the premature choice has fewer mistakes in 113, more in 89 and as many in 54. For both rules the number with 0 through 8 errors is 1, 8, 28, 56, 70, 56, 28, 8, 1.

There is an independent proof of the equal marginal counts. For any proposed sequence of error indicators, reconstruct the outcomes from left to right. The rule already determines the next choice from known earlier letters or the initial default. Select that letter on a hit and the other one on a mistake. There is exactly one history for every error sequence. Choosing the locations of k errors gives C(8,k) histories. The same marginal distribution does not establish that the same information was available on the two paths. The exhaustive population is a logical set without frequencies or a statistical estimate.

For a three-origin delay the same enumeration comparing delay one with delay three gives 95 premature wins, 103 losses and 58 ties. A different issue clock, irregular arrival, delayed qualification, an incomplete record, revisions, different horizons, shared estimation inputs or selection by a fitted model requires rebuilding the eligible set for each origin. A current result can be reproduced under an intentionally retrospective rule without implying that anyone could or did use it at the time. Reopen for a changed target definition, cutoff inclusivity, score, label version, channel or decision evidence.
