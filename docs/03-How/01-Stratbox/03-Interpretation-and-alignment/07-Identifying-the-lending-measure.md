# Identifying the lending measure

**First identify what each observation counts.** The same business can produce three new loans, two recipients and one continuing contract for one of those recipients.

**Target Stratbox procedure.** For a credit question entered in a library call, a notebook or a client. Use the actual definition of the [publication and table](../02-Collection-and-decoding/08-Selecting-lending-and-funding-tables.md) selected.

## Contents

1. Choose the event and time basis.
2. Resolve borrower coverage.
3. Identify the territory and currency.
4. Choose the rate and weights.

## 1. Count what happened

**A1 · Assign the unit.** Under [UD-01](../../../02-What/01-Stratbox/01-Statistical-objects/63-Lending-amounts-counts-and-rates.md#1-what-is-counted) suppose three loans of 4, 6 and 10 million are each disbursed once. The first customer receives two and the second one. The total is 20 million, the mean per loan is 20/3 million and the mean per borrower is 10 million. To count contracts identify each contract and the treatment of further draws. A new advance under a continuing contract can change money without changing the contract count.

For [UD-02](../../../02-What/01-Stratbox/01-Statistical-objects/63-Lending-amounts-counts-and-rates.md#1-what-is-counted) fix the point or full interval. Compare June advances with January through June only as separately defined flows. Distinguish outstanding debt, overdue debt and a portfolio including purchased rights. A person borrowing in April and May can count once in each month and once across the quarter. Restrict [monthly addition](../04-Integration-and-calculation/12-Building-quarterly-and-annual-loan-disbursements.md) to qualified additive quantities.

## 2. Establish inclusion before subtraction

**A2 · Compare the definitions.** For [UD-03](../../../02-What/01-Stratbox/01-Statistical-objects/63-Lending-amounts-counts-and-rates.md#2-which-borrowers-are-included) the combined corporate publication includes legal entities and individual entrepreneurs. If the order requires legal entities alone, obtain the narrower evidence or leave the request unresolved even if only one corporate table is available.

Under [UD-04](../../../02-What/01-Stratbox/01-Statistical-objects/63-Lending-amounts-counts-and-rates.md#2-which-borrowers-are-included) let the small and medium enterprise (SME) amount of 80 million include 15 million for individual entrepreneurs. Verify the common period, valuation, coverage and complete inclusion. Adding gives an overstated 95. The eligible remainder of 65 still excludes any legal entities outside the SME population. If definitions differ, preserve both readings and withhold that subtraction.

## 3. Where and in which currency?

**A3 · Check both assignments.** Under [UD-05](../../../02-What/01-Stratbox/01-Statistical-objects/63-Lending-amounts-counts-and-rates.md#3-where-and-in-which-currency) a borrower may reside in A, be registered in B and receive a loan booked at an office in C. Identify the applicable [territorial role](03-Resolving-territories-and-reporting-rows.md) independently for both operands. Resolve location of the publisher, booking and economic exposure separately.

For [UD-06](../../../02-What/01-Stratbox/01-Statistical-objects/63-Lending-amounts-counts-and-rates.md#3-where-and-in-which-currency) separate denomination from valuation currency and display scale. A total of two billion rubles can contain contracts denominated in other currencies. Obtain the actual split and the applicable valuation dates and basis before quoting ruble-only lending. A change to 2,000 million preserves the same portfolio.

## 4. Which rate answers the question?

**A4 · Name the exposure.** For [UD-07](../../../02-What/01-Stratbox/01-Statistical-objects/63-Lending-amounts-counts-and-rates.md#4-which-lending-rate) assume 90 million of existing principal at 8 percent and 10 million of new principal at 14 percent, comparable annual terms and no repayments. At close the principal-weighted rate is (90 × 8 + 10 × 14) / 100 = 8.6 percent. For the new business alone it is 14 percent. Specify whether the order weights closing principal, advances, exposure over time or another supported quantity.

Under [UD-08](../../../02-What/01-Stratbox/01-Statistical-objects/63-Lending-amounts-counts-and-rates.md#4-which-lending-rate) distinguish new lending, outstanding debt and quoted offers where applicable. A policy rate has a different subject. If the order leaves that distinction open, show the supported alternatives under their own labels and seek the missing choice. Keep a narrower [unanswered question](../01-Discovery-and-preparation/12-Resolving-an-analytical-question.md) visible when none fits.

**FIXED.** The unit, population, geography, denomination, time and weighting basis determine the result.

**BOUNDED_OPEN.** Use a direct published measure or a supported reconstruction. Add a second draw without a new borrower and move one loan between booking locations without moving the borrower.
