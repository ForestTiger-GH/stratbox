# LLD-SBX-A01-000340 · Coverage of a common method

**Count the complete combinations, then test the common method.** An April–June series can require evidence from March. An amount available in every region can still lack a single acceptable calculation across those regions.

This proposed coverage decision implements the [position contract](../../../02-What/01-Stratbox/03-Operation-contracts/33-Availability-for-the-requested-positions.md#1-what-is-due), [alternative methods](../../../02-What/01-Stratbox/03-Operation-contracts/34-One-method-for-two-regions.md#1-which-inputs-can-supply-the-quarter) and [coverage procedure](../../../03-How/01-Stratbox/01-Discovery-and-preparation/13-Checking-coverage-and-common-methods.md). It establishes eligibility for a use. A physical plan must still fit its own constraints.

[Direct dependencies](14-Common-method-coverage-dependencies.md#lld-sbx-a01-000340) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000230#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000230m02) · [R04](#lld-sbx-a01-000340r04). Decides whether one eligible method covers all required positions and reports the unsupported intersections.
- Contributes [ARC-SBX-A01-000160#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000160m01) · [R01](#lld-sbx-a01-000340r01). Expands the hidden prerequisite positions for each proposed route.
- Contributes [ARC-SBX-A01-000160#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000160m02) · [R04](#lld-sbx-a01-000340r04). Checks joint feasibility under the actual plan constraints before representing a common route as available.

## Contents

1. Derive the population and control positions.
2. Determine which positions qualify.
3. Test common support and disagreements.
4. Distinguish marginal from joint coverage.

## 1. Derive the expectation

### LLD-SBX-A01-000340#I01

**FIXED.** The catalogue owns the scope and the extent of the coverage claim. Each source and calculation owner establishes the premises of the corresponding route. The reader chooses whether different methods are acceptable. A route used solely as a control cannot substitute for a requested observation.

### LLD-SBX-A01-000340#R01

Freeze the series, effective population, classifier, territory and role, period, issue, method policy, inputs, controls and applicable time and access boundaries. Take the required joint positions from the actual obligation. Form a Cartesian product only where the question requires every combination. Keep order, repeated positions and common versus member-specific rules. When the denominator is unknown, record the known subset and open remainder without issuing a complete percentage.

For each result and authorized alternative generate a distinct list of required evidence including coverage of the relevant period, observation dates, qualifiers and controls. Retain the output interval separately. For a January-origin second quarter an eligible cumulative route requires March and June closes even when only April–June will be displayed. A ban on earlier evidence disqualifies that route. A ban on new reads can permit previously qualified material. Put additional inspections before the caller as separately costed, permission-dependent actions.

## 2. Evaluate the joint keys

### LLD-SBX-A01-000340#R02

Match each required position to a qualified observation and its evidence. Check actual [issue timing](01-LLD-SBX-A01-000040-Issue-eligibility.md#lld-sbx-a01-000040r02), [source qualification](03-LLD-SBX-A01-000070-Publisher-and-table-scope.md#lld-sbx-a01-000070r04), [multiplicity](../04-Plan-and-value-lifetime/03-LLD-SBX-A01-000130-Operand-correspondence.md#lld-sbx-a01-000130r03) and intended role. A scheduled issue, visible listing, retrieval and successful interpretation are different findings. Measure coverage separately for required positions, results and any joint obligation. Count a multiply used observation once per satisfied logical role and preserve its one physical identity.

A verified zero fills its position. Preserve failed transfer, pending release, unavailable access, unchecked remainder, absence after complete inspection, unsupported interpretation, inapplicability, method conflict and contradictory evidence. Record the controlling obstacle and any other known findings. Expose only permitted distinctions. Classify each route as blocked on a decisive failure, eligible when every necessary fact holds together or open otherwise. An observed contradiction remains material even if another route is eligible under a rule requiring agreement.

### LLD-SBX-A01-000340#R03

For each qualified method record source, version, effective options, target unit, evidence lineage and permitted roles. Apply its full calculation contract. A direct quarter requires the published value. A monthly sum requires a complete disjoint partition of the period on the common basis. For loan disbursements require [each month](../02-Source-methods/01-LLD-SBX-A01-000020-Monthly-loan-disbursements.md#lld-sbx-a01-000020r03) and the period qualification. A cumulative increment needs [admissible closes and prefix evidence](../03-Period-and-unit-rules/01-LLD-SBX-A01-000010-Quarterly-increment.md#lld-sbx-a01-000010r02). Reconstructed months derived from these closes do not provide independent confirmation of the closes.

## 3. Establish what can proceed

### LLD-SBX-A01-000340#R04

For uniform use intersect eligible method identities including version and effective parameters across every required position. Remove each inconsistent joint choice. For mixed use examine the authorized assignments with a supported common basis and preserve the method per position. Check shared restrictions, provenance and independence, then require a [physically feasible assignment](../04-Plan-and-value-lifetime/19-LLD-SBX-A01-000250-Feasible-plan-selection.md#lld-sbx-a01-000250r02) for a claim of executable work. A witness establishes possibility. To deny possibility account for every allowed assignment, including open alternatives.

Compare competing answers in a common unit with the declared precision, coverage and [agreement rule](../05-Selective-recomputation/09-LLD-SBX-A01-000210-Reproduction-agreement.md#lld-sbx-a01-000210r02). If agreement is mandatory, any decisive disagreement blocks the combination. Evidence insufficient for agreement keeps it open. Overlapping uncertainty cannot select which observation to cite. Apply an authorized priority only after the eligibility and agreement rules.

**BOUNDED_OPEN.** For an existence inquiry the analyst may accept the first full witness in declared order. For best, unique, exhaustive or discrepancy claims inspect every relevant competitor or establish an exclusion proof. With r requirements and m common method identities the joint membership check takes at most r × m tests after local evaluation. Unrestricted mixtures can require m to the power r assignments. Bound expansion, inspection and time separately. Stop with the tested alternatives, exclusions and missing checks. Reassess the original roster after a change. Apply each [replacement scope](01-LLD-SBX-A01-000040-Issue-eligibility.md#lld-sbx-a01-000040r03) before removing or retaining earlier positions. Keep usable parts and smaller new requests distinct.

## 4. Distinguishing checks

### LLD-SBX-A01-000340#V01

For one region take six independent availability flags, one direct, three monthly and two cumulative. Assume every present position qualifies, the three routes agree and all are allowed. The 64 masks contain 32 direct, 8 monthly and 16 cumulative witnesses with overlap. Exactly 21 masks have none. For two regions test whether each mask has a witness and whether the two masks share a method. Of 4,096 pairs, 1,849 pass the first question and 1,261 the second. Give one region only a published 160 and another only monthly amounts 40, 50 and 70 in comparable millions. Expect two answers and no common method.

### LLD-SBX-A01-000340#V02

Take A with March only, B with June only and C with both. Four of six required positions support at most one pair. Add the missing closes, then replace the population with a full issue covering A and B alone. For the original question C loses support. A separately reported country can still qualify. A difference of 130 between country 500 and regional sum 370 supplies no missing region without a complete disjoint partition.
