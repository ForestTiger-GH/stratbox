# Evidence for the selected treatment

**The number, period and even the complete list of input dates can agree while the correct explanations differ.** To explain a specific result, recover the rule actually used, the observations it acted on and the outcome. A definition of the intended measure answers a different question.

An analyst reopens a quarterly calculation after the original session ends. The examples below use exact amounts in millions of one currency and calendar quarters. They establish what follows from different amounts of retained evidence.

## Contents

1. Recover three possible histories behind one detail line.
2. Follow the calculation into the next quarter.
3. Attach evidence to the selected value when sources disagree.
4. Explain a blank or a zero without inventing a calculation.
5. Establish what another reader can still verify.

## 1. One detail line, three histories

A file gives the start and end of the period, the result, the dates of the inputs used and any missing dates.

| Start | End | Result | Input dates | Missing dates |
| --- | --- | ---: | --- | --- |
| 1 January | 31 March | 6 | 31 March | None |

All dates refer to the same year. A date in the input list labels an observation. It can label either an instant or an interval ending on that day. Suppose the following are the only three candidate treatments.

| Available observation | Treatment | Accurate explanation of 6 |
| --- | --- | --- |
| The publisher reports 6 for the quarter | Use the reported quarter | The source gives the whole flow directly. |
| The publisher reports a closing balance of 6 | Take the balance at the end | The stock at the close is 6. |
| The publisher reports a cumulative flow of 6 from 1 January | Take the first increment after the annual reset | The accumulation and the requested interval begin together. |

The five fields agree in all three cases. If the authorised question specifies a flow, the balance is ruled out. Both remaining histories still fit. A fourth treatment that sums monthly flows of 1, 2 and 3 gives the same number. With complete input dates it would show 31 January, the last day of February and 31 March. If an export retains only the latest date, that distinguishing evidence disappears.

Knowing that a procedure *can* apply several rules supplies the candidates. A record of which rule it selected, with the original measure, interval convention and inputs, can settle the question. For example, the same general rule can read “Use the accumulation at the first calendar quarter and subtract the preceding end thereafter.” A reference to that sentence identifies a method. To say which part applied, recover the start of the accumulation, the chosen period, how the source was read and whether the rule succeeded. An operation that selected a different treatment before completion can leave the original request intact.

A general note saying “Quarterly values are supported” cannot.

## 2. Why it matters in June

In a second example a published year-to-date series gives 100 on 31 March and 260 on 30 June. Both belong to the same additive accumulation from 1 January. They cover the same population, definition and unit, and the June amount contains exactly the March contribution for the first three months.

For the first quarter, use 100. For the second, remove the first quarter from the half year. The result is 260 − 100 = **160**. The first calculation took one observation. The second needed two. A single correct method description can cover both cases. The statement “The earlier cumulative amount was subtracted here” is true of just the second occurrence.

Now let an independently reported second quarter also be 160. It may still be available when the March amount is missing. It has a different explanation, even if a policy allowed either route. Record which evidence justified the selection. Treat the second source as a check only if that check actually occurred.

A correction raises March to 130. The new difference is 130 if June contains that corrected first quarter on the same basis. If the common contribution is uncertain, subtraction still gives a number but the second-quarter interpretation remains unresolved. A direct report may remain usable on its own evidence. The choice of an admissible source, the arithmetic on fixed operands and the wording of the conclusion can fail separately.

## 3. One observation with conflicting support

A harmonised edition retains a conflict for one measure, region and date. The unit and population are established. Three permitted source occurrences remain.

| Source occurrence | Reported amount | Qualification on this occurrence |
| --- | ---: | --- |
| A | 7 | Provisional report |
| B | 7 | Corrected transcription of the same report |
| C | 8 | Separate return |

Suppose the reader selects the alternative supported by A and B. The common meaning of the measure applies to both alternatives. The provisional origin matters to the selected one. The separate return supports 8. Reporting three sources for 7 would be wrong. Reporting two independent confirmations would also be wrong because A and B share an origin. Whether a conflict has been settled depends on the applicable decision and evidence.

A first page limited to one occurrence shows A. That view is compatible with a single occurrence, with A and B, and with the full table. Establish the permitted extent and how the end of the result was identified. A count of all sources for the observation still cannot replace the association of each source with an alternative. If two amounts of 7.01 and 7.04 both print as 7.0 to one decimal place, matching by appearance fails even to separate the amounts.

For a derived ratio, recover the numerator and denominator separately. If each is a change between two dates, there may be four contributions with different roles. A source comment on the earlier denominator need not qualify the later numerator. A contribution whose identity is missing cannot be filled in by the most convenient note for the whole measure.

## 4. A condition on a blank

Take the rule “A quarterly sum requires all three monthly reports.” April is 1, May is absent and June is 3. The rule applies. A successful sum of three observations has no support. The reason for the absence could be a delayed publication, a failed reading or an authorised omission. The rule gives none of those facts.

If May was reported as zero, the complete sum is 4. Replacing the absent May by zero also prints 4 but cannot claim the same evidence. An amount of 0.04 displayed as 0.0 introduces another distinction. The underlying sum would be 4.04. A truly reported zero, a rounded amount and a substituted value require different statements.

Keep a governing condition, an actual reason for a gap and a display convention distinguishable. Only claim that a process rejected a value when the evidence establishes that event. A later successful recomputation answers a later question.

## 5. What can travel with a result?

A compact records table can identify a date, measure and unit once in its name or headings. The explanation of a first increment can also be stated once. The reader still needs to know which results used it. That relation can travel separately from the rows as long as it remains recoverable for the intended use.

A report drawn directly from records can explain a selected published value within the supported scope. A result drawn from Universe needs the admitted, fully harmonised meaning and the selected edition. Neither path makes a current catalogue a record of what an earlier notebook did. A saved result with its original evidence can survive the loss of the session. A new calculation with the current rule is a different observation of the process.

A limited view can truthfully present the part the reader is allowed to see. Even a count or label can disclose an excluded source. Distinguish the permitted account from a claim of exhaustive support. When a delayed response arrives, check the selection, edition and current permission before applying it. If the analyst has switched from 7 to 8, a complete answer about 7 still belongs to the earlier question.

## Related reading

- [Quarterly flows from cumulative amounts](../01-Economic-measurement/01-Quarterly-flows-from-cumulative-amounts.md)
- [Compact records and table identity](../07-Data-roles-and-transformations/07-Compact-records-and-table-identity.md)
- [Equivalent answers from different readers](../05-Reproducibility-and-cost/05-Equivalent-answers-from-different-readers.md)
- [Disclosure across separate views](../../05-Mobile/02-Constrained-participation/03-Disclosure-across-separate-views.md)
- [Methodology in a delivered workbook](03-Methodology-in-a-delivered-workbook.md)
