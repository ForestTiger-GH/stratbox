# Alternative routes and joint constraints

A path from a local file to a requested indicator shows how the file might contribute. **Feasibility requires every necessary input of one complete route, on compatible terms.** A preferred route can still cost more than another feasible one. A refusal can be sound even when the explanation omits the most consequential reason.

Consider an analyst preparing two regional indicators. The examples distinguish deciding what is possible, ranking alternatives, charging shared work and interpreting a limited search. They use hypothetical costs and eligibility rules.

## Contents

1. Recover a complete route from the available evidence.
2. Check compatibility across inputs and outputs.
3. Compare path length, cost and joint work.
4. Distinguish an exhausted search from an incomplete explanation.
5. Establish what another analyst can repeat.

## 1. Complete routes for one indicator

An analyst wants offices per 100,000 residents. Assume positive population, a common reference boundary, comparable coverage and an agreed definition of an office. Exactly two routes are offered.

- Calculate `100,000 × offices / residents` from qualified office counts A, population B and a correspondence C that places both on the required geography.
- Use an already qualified integrated table D covering the same measure, date, units and geography with its own supporting evidence.

Here an available input means one independently eligible for its stated role. The first calculation needs A, B **and** C. The second needs just D. An approved correspondence supplied automatically can satisfy C. Merely having the same territorial label in two workbooks cannot.

| A, B and C | D | Availability sets | Feasible choices before joint checks |
| --- | --- | ---: | --- |
| All present | Present | 1 | Either |
| All present | Absent | 1 | Direct calculation |
| At least one missing | Present | 7 | Integrated result |
| At least one missing | Absent | 7 | Neither |

Seven is the number of incomplete subsets of three inputs. **Nine of sixteen** sets admit a route. Accepting any one of the four admits fifteen sets, six too many. Requiring all four permits just one, excluding eight feasible sets. Counting inputs alone also fails. With two available, A and B leave a gap while A and D can suffice.

The result changes when the request includes the act of recalculating from original counts, a separate copy of the correspondence or the ability to show each contribution. Even a numerically identical D may then cover only part of the request.

## 2. A compatible combination

Assume the analyst needs both an office rate and another indicator using the same population. Each has an individually eligible calculation. Only one population edition may be used across this comparison.

| Candidate | Admissible population editions | Cost if used alone |
| --- | --- | ---: |
| Office route O1 | Earlier | 2 |
| Office route O2 | Later | 4 |
| Second indicator T1 | Later | 2 |

The cheapest isolated choices cost two apiece. Their joint result violates the common-edition condition. With additive costs the only feasible pair costs six. If O2 is unavailable, the request for the pair fails even though both indicators can be calculated separately. Allowing two named vintages in an explicitly qualified comparison changes the problem.

Joint feasibility can also fail when every **pair** of demands agrees somewhere. Suppose three demands permit editions {1, 2}, {2, 3} and {1, 3}. Each pair shares one edition. The three together share none. The intersection test assumes a single common edition is required and each demand can use any listed edition. A constraint on combinations of several series can require more than a list per series.

That same check protects legitimate alternatives. Two operationally different ways of obtaining one qualified input might be interchangeable. Two versions producing different economic quantities under the same title need a decision about the quantity before a cost comparison has force. A deterministic tie-break on filenames could give a reproducible answer to an unresolved economic question.

## 3. Preferred, cheapest and shared work

A preference for fewer steps selects a one-step operation costing 100 over a two-step route costing one per step. A preference for the least total charge selects the latter. Both rankings can be deliberate. Costs in arbitrary units make sense only with an agreed comparison. One external change, two network requests and three seconds are not naturally six of anything.

Now consider acquiring the inputs for two eligible outputs. One purchase supplies both for five. Two separate purchases each supply one for three. Other work is identical.

| Demand | Least charge | Choice |
| --- | ---: | --- |
| First only | 3 | First separate purchase |
| Second only | 3 | Second separate purchase |
| Both and one common acquisition permitted | 5 | Joint purchase |
| Both with incompatible vintages and no single qualifying purchase | 6 | Separate purchases, assuming each supplies its required vintage |

For each row, examine the eight subsets of three purchases. Discard any that fail to cover the demand. Charge every selected purchase once. In the last row the joint purchase offers no saving even if it could individually satisfy one demand. If the common source charges separately on each use, its apparent advantage can vanish even on one vintage.

When the eligible shared purchase has already been made and remains available, its past cost may be irrelevant to the **additional** charge. Withdrawing one request before purchase changes the best choice. Withdrawing it afterwards need release neither money nor a reader's retained material. One feasible minimum also need not meet a deadline or a live storage limit.

## 4. Search limits and explanation limits

Suppose a search must compare all equally preferred candidates because they might disagree on identity. Finding one candidate and running out of search capacity establishes a possibility. It can leave eligibility under the comparison rule unresolved. Conversely, if only existence matters, a single complete witness can suffice even with unexplored alternatives. A route that depends on its own result supplies no starting evidence. An independent route can still work.

A limit on the **explanation** has a different effect. Suppose there is one route and it requires five inputs. All five fail. Four inputs each have 32 missing alternatives. The last has a single conflicting alternative. The search examines everything but remembers only the first 128 rejection reasons, grouped in input order. A conflict takes precedence over missing data when the summary is prepared from the retained reasons.

| First inputs examined | Evidence retained | Summary |
| --- | --- | --- |
| The four with missing alternatives | 128 missing | Missing |
| The one with the conflict, then the others | One conflict and 127 missing | Conflict |

All 129 leaf alternatives were examined. Refusal of the parent route adds one more reason after the limit. There are 120 orders of the five distinct inputs. The conflict is lost in the 24 orders where its input comes last. In the other 96 it is retained. Remove one missing alternative from any of the four groups and all orders keep the conflict.

The refusal has the same justification in both rows. A proposed remedy can differ. Downloading every missing file cannot resolve the conflicting contribution. Even a reliable count of omitted reasons leaves their kinds open. An independent summary over **all** reasons could identify the conflict without keeping every detail. Explaining which two observations disagree still takes more evidence.

## 5. Repeating the assessment

To challenge a positive result, recover the intended measurement, the complete route and the compatibility proof for the chosen combination. To challenge a cost claim, add the competing routes, ordering, cost basis and assumptions about sharing. For a refusal, identify which alternatives were actually searched, where the limits applied and which reasons survived.

A user can reasonably choose a qualified, already available result despite an unresolved cheaper option. That supports the claim of availability. It does not establish least cost, permission to retrieve a missing file or completion of the requested calculation. Any change to the promised output, admissible inputs or authority can reopen the decision even when all the filenames stay fixed.

## Related reading

[Completion of a request](01-Completion-of-a-request.md) · [Conditions for a shared read](02-Conditions-for-a-shared-read.md)
