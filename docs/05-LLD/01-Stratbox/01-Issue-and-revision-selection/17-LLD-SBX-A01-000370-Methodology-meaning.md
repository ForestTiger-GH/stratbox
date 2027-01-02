# LLD-SBX-A01-000370 · Meaning and authority of a methodology statement

**Identify who made a claim before asking whether a number proves it.** A statistical table may support an analyst's assessment without saying what the analyst says. An accepted period rule can explain a missing result even when no addition took place.

This proposed register decision implements the [statement contract](../../../02-What/01-Stratbox/01-Statistical-objects/20-What-a-methodology-statement-asserts.md#1-what-kind-of-assertion-is-this) and [qualification procedure](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/21-Qualifying-a-methodology-statement.md). It applies to a single independently maintainable proposition with its essential qualifications.

[Direct dependencies](18-Methodology-meaning-dependencies.md#lld-sbx-a01-000370) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000100#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000100m01) · [I01](#lld-sbx-a01-000370i01). Determines the accountable proposition, evidence class and limits of reliance for each proposed statement.
- Contributes [ARC-SBX-A01-000060#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000060m01) · [R02](#lld-sbx-a01-000370r02). Resolves the measured office population or applicable lending flow when a claim depends on banking statistics.
- Contributes [ARC-SBX-A01-000120#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000120m03) · [R01](#lld-sbx-a01-000370r01). Separates an analyst's assessment from the statement attributable to a publisher.

## Contents

1. Establish responsibility and scope.
2. Test an empirical assessment and a calculation rule.
3. Determine reliance when wording or support changes.
4. Distinguish an attribution from proof.

## 1. Describe the proposition

### LLD-SBX-A01-000370#I01

**FIXED.** The methodology register owns the accepted statement and its limits. The source of a number is responsible only for assertions attributable to it. An analyst, a statistical interpreter, a display owner and a forecast author can each make a different assertion about the same observation.

### LLD-SBX-A01-000370#R01

For the proposed use identify the statement, original words, language, revision, responsible party, authority, subject, measure, population, geography, applicable interval, intended purpose and exceptions. Preserve the source of the assertion separately from evidence for its truth. Classify the claim as publisher wording, adopted interpretation, calculation rule, attributed assessment or display convention. When a passage mixes independently revisable claims, assess each separately.

Determine three things independently. Can the words be attributed to the stated source? Do the stated conditions apply to this position? Is the empirical conclusion or actual treatment established here? Record supported, contradicted or unresolved for each applicable test. Preserve a reason for an inapplicable test. A refusal to inspect leaves a gap. A contradiction blocks the dependent assertion. Preserve the narrower quotation if attributable and permitted.

## 2. Match the evidence to the claim

### LLD-SBX-A01-000370#R02

Statement `000001` is the December 2026 assessment of an overwhelming Sberbank share of mobile offices nationwide in the [OFFICES-REG context](../../../02-What/01-Stratbox/02-Publisher-coverage/05-Bank-of-Russia-office-counts.md#6-who-owns-the-mobile-offices). Preserve it as an attributed assessment. A measured share requires institution attribution, a positive total, corresponding classification, geography, count date, identical counting rules and compatible coverage. The filing month does not establish that count date. An institution-free regional total supplies no institution allocation by itself.

For a fixed positive integer total T and supported inclusive bounds L to U on the integer numerator check 0 ≤ L ≤ U ≤ T. For a strict threshold p/q with q positive, require qL > pT to establish it and qU ≤ pT to refute it. Otherwise leave it open. For an inclusive threshold use ≥ and < respectively. Compare exactly before display rounding. Keep an undefined adjective unquantified. Require a supported single numerator for an exact share. A national bound cannot establish regional shares. A zero denominator admits no share.

### LLD-SBX-A01-000370#R03

Statement `000002` specifies the monthly basis for quarterly and annual loan disbursements. Match the quantity first. Outstanding debt falls outside the rule. For a compatible flow apply the [month-by-month checks](../02-Source-methods/01-LLD-SBX-A01-000020-Monthly-loan-disbursements.md#lld-sbx-a01-000020r03) and require the actual [period result](../02-Source-methods/01-LLD-SBX-A01-000020-Monthly-loan-disbursements.md#lld-sbx-a01-000020r06) before claiming a completed sum. A missing required month can justify withholding while the statement remains applicable.

For any statement about actual treatment require the selected inputs, specific decision, governing version and actual outcome for the named step. A reported 160, three exact monthly millions 40 + 50 + 70 and cumulative closes 260 less 100 all yield 160 million. The amount alone selects none. Record a publisher qualification as operative only when its scope and role are supported. An unchanged later confirmation leaves a preliminary historical quotation preliminary.

## 3. Determine reliance

### LLD-SBX-A01-000370#R04

**BOUNDED_OPEN.** The authorized editor can offer attributable wording, a supported bound or a measured result within the respective evidence. Test every claimed use with the proposed qualification removed. If two admissible readings now differ on eligibility, meaning or the permitted conclusion, the qualification is essential. Hold the use until it is recoverable. Loss of an optional expansion can leave the number usable while a promised explanation is incomplete.

Preserve each interpretation with its author and date. A comment change alone changes that commentary. Reopen [affected comparisons](../05-Selective-recomputation/05-LLD-SBX-A01-000060-Correction-impact.md#lld-sbx-a01-000060r02) on a change of actual population, classification or treatment. Inspect each applicable claim and supporting relation once per fixed scope, bounding additional source inspections separately. On interruption return the verified scope, unsettled claims and decisive missing facts. This assessment commits no new wording or issued result.

## 4. Distinguishing checks

### LLD-SBX-A01-000370#V01

For total 12 with no other attribution evidence, allow every integer from 0 to 12. Prove a lower bound of 7. A strict majority follows but a strict three-quarter share remains open. Change the lower bound to 9. An inclusive three-quarter threshold is established, a strict one remains undecided. A missing date defeats both for a dated assertion.

### LLD-SBX-A01-000370#V02

Hide the actual calculation record behind the same displayed 160. Preserve a supported quotation and withhold the origin. Restore only the monthly rule. The origin remains open. Restore the three selected terms and the addition decision on the same perimeter and issue. Now the established treatment can accompany the quotation.
