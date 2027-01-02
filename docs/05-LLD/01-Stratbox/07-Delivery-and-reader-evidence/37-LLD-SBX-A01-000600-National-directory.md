# LLD-SBX-A01-000600 · National directory and expected cells

**A national plan can have 118 rows on every sheet and 13,100 due readings.** This proposed [national directory](../../../02-What/01-Stratbox/05-Product-and-release-obligations/11-Macroeconomic-book-membership.md#1-recognize-the-four-sheets-and-common-rows) determines the identities, eligibility and authorized additions for the [macroeconomic book](../../../03-How/01-Stratbox/06-Edition-and-delivery/20-Assembling-the-macroeconomic-book.md). The figures describe the November 2026 reference case.

[Direct dependencies](38-National-directory-dependencies.md#lld-sbx-a01-000600) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000200#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000200m02) · [R03](#lld-sbx-a01-000600r03). Resolves the final directory and the fixed or conditional status of each row.
- Contributes [ARC-SBX-A01-000090#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000090m01) · [R01](#lld-sbx-a01-000600r01). Qualifies the national economic and industrial interpretations.
- Contributes [ARC-SBX-A01-000080#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000080m03) · [R01](#lld-sbx-a01-000600r01). Supplies the nine national fiscal roles with periods and captions.

## Contents

1. Set the fixed order and native definitions.
2. Place the 93 regional roles.
3. Admit a discovery or an extension.
4. Reconcile positions with an independent count.

## 1. Reserve the national rows

### LLD-SBX-A01-000600#I01

**FIXED.** The national assembler owns one ordered sequence of measure identities per issue. Its projections onto contents, month, quarter and year must agree exactly, even on an entirely inapplicable row. Build the standing set from the [requested products](27-LLD-SBX-A01-000550-Economic-order.md#lld-sbx-a01-000550r01) before inspecting availability. Date, frequency and observation status belong to a position on a row. A sheet ordinal is local to one edition.

### LLD-SBX-A01-000600#R01

For the full order use the following expansion, including the optional positions at the named insertion points. For each of the ten level topics in [the national economic definitions](../../../02-What/01-Stratbox/02-Publisher-coverage/20-Short-term-economic-indicators.md#1-the-national-offer) expand level, comparison with the corresponding period a year earlier and comparison with the immediately preceding period of equal frequency in that order. Keep the published scope, price basis and [units](../../../02-What/01-Stratbox/05-Product-and-release-obligations/06-Economic-indicator-tables.md#4-contributions-to-other-books).

| Block in order | Roles within the block | Fixed |
| --- | --- | ---: |
| Production and investment | Investment, construction, agriculture against a year earlier, then industrial comparisons | 10 |
| Transport | Freight turnover | 3 |
| Trade and services | Retail, food retail, nonfood retail, catering, wholesale, paid services | 18 |
| Labour and income | Wages | 3 |
| Demographics | Additional population where qualified | 0 |
| Public finance | Revenue, expenditure and signed balance for each perimeter | 9 |
| Legal entities and bankruptcy | Y1, Y2 and Y3 | 3 |
| Corporate, household and agribusiness lending | Regional blocks 1, 2 and 3 | 27 |
| Client funds | Regional block 4 | 19 |
| Project finance | Survey positions 1 through 6, 9 and 10 | 8 |
| SMEs | Regional blocks 9 and 10 followed by eligible register additions | 18 |

Expand [the fiscal rows](../../../02-What/01-Stratbox/05-Product-and-release-obligations/05-Fiscal-overviews-and-national-tables.md#3-national-fiscal-block) first for the federal budget, then consolidated including state extra-budgetary funds, then aggregate constituent consolidated budgets. Select the cumulative monthly and quarterly readings in billion rubles. Require annual issues for annual cells. For economic levels and comparisons select the published observations at the requested frequency. Require the three investment roles on the common list even though all their monthly positions are outside this example. Retain any discrepancy with an alternative reconstruction for investigation.

## 2. Account for all regional identities

### LLD-SBX-A01-000600#R02

From the [regional order](31-LLD-SBX-A01-000570-Regional-directory.md#lld-sbx-a01-000570r01) carry the five lending groups with nine denomination and measure combinations each, all nineteen funding balances, three legal rows, eight project finance rows and three industrial comparisons. Use the same within-block sequence. For industry use both monthly roles, then the annual role. Keep 78 distinct transfers. Bind each due reading through [the country test](35-LLD-SBX-A01-000590-Country-correspondence.md#lld-sbx-a01-000590r01), [independent projection](35-LLD-SBX-A01-000590-Country-correspondence.md#lld-sbx-a01-000590r02) and [national support](35-LLD-SBX-A01-000590-Country-correspondence.md#lld-sbx-a01-000590r03). Use the same three tests for the additional observations below. The two regional rate series have district scope. Record both exclusions and reserve a distinct identity for any approved national rate.

The remaining thirteen regional roles supply potential additions. For each SME register identity in [register order](31-LLD-SBX-A01-000570-Regional-directory.md#lld-sbx-a01-000570r03) and for population examine the entire authorized visible interval across all three frequencies. Admit the row once on the first [qualified country value](35-LLD-SBX-A01-000590-Country-correspondence.md#lld-sbx-a01-000590r04), including zero. Continue through all dates to establish coverage. Keep the search boundary, limit on evidence, eligible positions and explanation for each omission. Only a completed search establishes absence. An interrupted discovery with no hit stays unresolved.

## 3. Resolve variants before placing rows

### LLD-SBX-A01-000600#R03

**BOUNDED_OPEN.** Use the commissioned selection. For a regional base with both native groups remove eight survey roles and three industrial comparisons, yielding 107 standing rows. Native only has 31 economic and nine fiscal rows. Bind any expressly requested extension and its eligible dates before discovery. If the identical role qualifies under both routes, reserve the required occurrence once and retain the evidence of discovery. An extra scope needs its own identity and approved order. Keep the SME block last.

Finalize the selected sequence only after all inclusion decisions are resolved for the promised extent. Mark the same additions on all sheets. A lost final qualifying value removes a discovery-only addition after a complete reassessment. Keep the removal in the comparison history. A required extension or fixed row survives with its gap. Recompute the position correspondence, navigation and summaries on every changed sequence. A partial directory can serve only an explicitly limited use.

## 4. Count separately and reconcile

### LLD-SBX-A01-000600#R04

Enumerate every row and [axis close](27-LLD-SBX-A01-000550-Economic-order.md#lld-sbx-a01-000550r02). Classify applicability from the native rules and [the dated regional windows](33-LLD-SBX-A01-000580-Regional-obligations.md#lld-sbx-a01-000580r02). Match each applicable role to its selected evidence, then distinguish present material, qualification, open duties and additional support. Count distinct due roles once. Reconcile all qualified, disputed, excluded and unused candidates in reverse. Preserve the fixed, required extension and discovery accounts separately. Bound the traversal by the row and date product plus actual evidence and controls. On a stop keep the last resolved position and all pending groups against the original denominator.

### LLD-SBX-A01-000600#V01

For 84, 28 and seven dates, start with 14,042 places. Remove 252 monthly investment cells, 182 industrial frequency exclusions, 20 early Y2 cells, 482 ineligible survey cells and six later monthly industrial cells. Independently count the following by eligible row and actual interval.

| Axis | Native | Transfers | Total due |
| --- | ---: | ---: | ---: |
| Month | 3,108 | 66 × 84 + 71 + 336 + 162 | 9,221 |
| Quarter | 1,120 | 66 × 28 + 23 + 108 | 3,099 |
| Year | 280 | 66 × 7 + 5 + 26 + 7 | 780 |

Both paths yield 13,100. With 4,317 of 4,508 native and 8,521 of 8,592 transferred positions qualified, retain 191 and 71 gaps. Swapping two equal-numbered industrial readings fails the identity test even at the right totals.

### LLD-SBX-A01-000600#V02

The only visible eligible register value was zero. Treating it as false wrongly reduces the four row lists by one each. With it present, the lists have 119 rows. A zero in a supporting period before the opening cannot restore the addition. Neither can a disjoint sum presented in place of a missing published national stock. With a fixed register extension its loss keeps the four lists at 119 and opens the affected duty.
