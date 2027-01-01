# Choosing a standard calculation

“Show November growth” can mean growth in the November flow, growth in the cumulative amount since January or growth in the November closing balance. **The caller should be able to identify the quantity, comparison and evidence behind the answer before relying on it.**

**Target definition UT-1.** Proposed standard calculation choices in Stratbox for a local Python caller, an SDK or notebook user and a client acting on that user's behalf. A standard calculation has an identifiable shared meaning and an applicability rule.

## Contents

1. What can I ask for?
2. Which choices change the meaning?
3. Can one request contain several steps?
4. Which answer did I receive?

## 1. What can I ask for?

**UT-01 · Entry.** Permit a direct calculation over supplied data under [AR-01 through AR-03](01-Analytical-requests-and-result-scope.md). Offer the same economic definitions through the SDK and notebook. Let a caller find an eligible method from a measure or ask which inputs a selected method requires. Distinguish a meaningful question, a supported calculation and the ability to perform it here under [SI-05 through SI-08](06-Finding-an-analytical-action.md).

**UT-02 · Ordinary choices.** For flows make period totals, increments, current and prior periods and like periods a year apart discoverable. For stocks offer closing observations, net movement and eligible growth. For rates and shares identify point changes, spreads and appropriate averages. Expose relevant alternatives and missing prerequisites. A popular choice cannot turn a rate into an additive flow.

## 2. Which choices change the meaning?

**UT-03 · Definition.** Make the calculation name and revision, economic roles, units, admissible inputs, output meaning, required evidence and inapplicable cases recoverable. Distinguish the shared definition from the conditions for one domain and the actual selection. An author may define a separate comparison. Using the same expression as a named calculation does not establish its eligibility or authority.

**UT-04 · Effective question.** Identify the [selected series](../04-Data-identity-and-reuse/05-Finding-and-fixing-a-series.md), output roles, [calendar rule](../01-Statistical-objects/21-Choosing-the-comparison-period.md), perimeter, basis of valuation, adjustment, sign convention, precision, treatment of absence, issue and information cutoff. Expose consequential defaults and changes. If both ordinary monthly and cumulative growth remain possible, state the chosen authorised interpretation or require a choice. Do not decide from the number of rows available.

## 3. Can one request contain several steps?

**UT-05 · Named result.** Support a named composition without requiring the caller to choose each intermediate operation. Make each necessary claim inspectable. Quarterly turnover growth needs two qualified quarter totals. A quarterly share needs the appropriate numerator and denominator for the quarter. A change in an arrears share needs both paired shares. An average of monthly growth rates does not generally answer any of these questions.

**UT-06 · Alternatives.** Respect the distinction between an exact procedure and discretion to use an equivalent route under [JR-01 through JR-05](11-Choosing-compatible-routes.md). Retain the selected method and [required support](19-Required-history-and-shared-checks.md). Substituting an estimate for a missing reported value, a fitted series for an observed one or a local calculation for a publisher's figure requires a separately identified and authorised result.

## 4. Which answer did I receive?

**UT-07 · Several outputs.** Allow the caller to change the measure, method, period or [requested set](18-One-result-or-a-table.md) independently where meaningful. Identify the result, reason or unresolved work for each requested combination. A request for all members of one table with one method implies neither every registered method nor every pair of members. State material limits and side effects before commitment under [WC-01 through WC-04](12-Work-limits-and-cost.md).

**UT-08 · Use.** Let the reader inspect [why a value or gap was shown](16-Asking-why-a-value-is-shown.md), preserve a dated answer and repeat the calculation on the same permitted evidence. Distinguish a new question, a revised input and a different method. A successful calculation gives no automatic right to publish, send a notice or replace another result. [Quotation and notification](../05-Product-and-release-obligations/17-From-a-release-to-a-quoted-comparison.md) have separate conditions.
