# Entering a future factor path

Pasting October above September is harmless when each row names its period and each column names the factor. **The same two numbers in the wrong roles can change the prediction.** A factor path is evidence for one conditional calculation.

**Target definition VL-1.** Proposed direct entry and review of future values for an existing fit. The user can test a temporary assumption without editing historical observations or replacing an approved forecast.

## Contents

1. What needs an entry?
2. Which edits can take effect?
3. Which values were known?
4. How do revisions affect the result?

## 1. What needs an entry?

**VL-01 · Requirements.** For each requested period show the needed terms, definitions, source or assumption, dates after lagging, units, scale and eligible known values. Distinguish a known calendar counter from an unknown activity index. A blank input is unresolved. A valid zero is an explicit value.

**VL-02 · Destination.** Bind the active fit, selected scenario, expected dates and factor roles before accepting a table or paste. Under the [activity equation](../01-Statistical-objects/51-Linear-equations-and-fitted-values.md) an analyst can supply this block using a declared comma decimal convention. Match values to the named coordinates even when both the columns and rows arrive in a different order.

| Period | Z in survey units | X in index points |
| --- | ---: | ---: |
| October | 1,0 | 10,0 |
| September | 1,0 | 9,0 |

The example presumes a single specified year. Require explicit dates where a month name alone could match several positions.

## 2. Which edits can take effect?

**VL-03 · Check.** Identify the proposed assignments, existing values affected, lexical number convention, precision, permitted blanks and constraints before applying changes. A duplicated September, unknown field, incompatible unit, ambiguous number or formula in a numeric block prevents replacing the active values. Identify the affected row and role without evaluating arbitrary text.

**VL-04 · Partial path.** Allow an explicit incomplete assumption path with visible gaps. A missing October X leaves September calculable at 29 while October awaits X. The incomplete path is distinct from a malformed block. Preserve the prior accepted path on refusal. A delayed edit intended for an earlier selection cannot change a newly active one.

## 3. Which values were known?

**VL-05 · Status.** Identify known inputs at origin, user assumptions, projected factors, observations first available later and revised factors separately. The block supplied at the end of August yields 29 and 31. The same values learned only in November permit a conditional replay. They cannot establish what the analyst knew in August.

**VL-06 · Bounds.** Flag extrapolation beyond training ranges and novel combinations of factors even if individual inputs are within range. Identify plausible constraints and the effect of [input precision](../01-Statistical-objects/55-Scale-and-sensitive-coefficients.md). Acceptance of a correctly formed block cannot establish that the scenario is likely or that its factors will occur.

## 4. How do revisions affect the result?

**VL-07 · Variant.** Keep the original October pair (10,1) in X,Z order. At (11,1) the two-factor prediction becomes 33. At (10,3) it is also 33. The X-only competitor gives 32 and 30 respectively. Preserve each version, rationale, authorisation and affected periods. Equal predictions cannot recover the input path.

**VL-08 · Reach.** Reuse the fit only when all [estimation inputs and terms](../04-Data-identity-and-reuse/28-Reusing-a-fitted-analysis.md) still agree. Reassess dependent predictions, lags, assessments and copies. An explicitly adopted new path or a separate forecast submission requires its own authority. An observed later value cannot silently overwrite the original assumption.
