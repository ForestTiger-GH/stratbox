# Selective execution and recovery dependencies

Direct consumer records for [Who can reuse or stop a calculation](01-Selective-execution-and-recovery.md). Use these with the [architecture profiles](../../README.md) on the same publication tree. A condition applies only to its row. Treat an unknown prerequisite as unestablished.

## Contents

1. Operation planner.
2. Execution supervisor.
3. Independent evaluation.

## ARC-SBX-A01-000160

The operation planner consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000160#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000160p01) | [ARC-SBX-A01-000010#P01](../01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000010p01) | requires compatible named ports and output roles | catalogue action |
| [ARC-SBX-A01-000160#P02](01-Selective-execution-and-recovery.md#arc-sbx-a01-000160p02) | [ARC-SBX-A01-000160#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000160p01) | requires complete dependencies and authorized variants | candidate plans |
| [ARC-SBX-A01-000160#P02](01-Selective-execution-and-recovery.md#arc-sbx-a01-000160p02) | [ARC-SBX-A01-000530#P01](../../06-Plugins/01-Provider-and-consumer-ports/01-Service-capabilities-and-commitments.md#arc-sbx-a01-000530p01) | requires the declared operation and resource terms | a chosen route relies on a provider |

## ARC-SBX-A01-000170

The execution supervisor consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000030#P02](../01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000030p02) | requires the qualified revision attribution | revised quarter |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000040#P03](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000040p03) | requires evidence from a particular visit | source observation step |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000050#P01](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000050p01) | requires the selected supplied edition | supplied reports |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000050#P02](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000050p02) | requires eligible populations | supplied comparison |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000050#P03](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000050p03) | requires the original archive membership | report return |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000060#P01](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p01) | requires the registered banking interpretation | network, lending or funding operation |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000060#P02](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p02) | requires the dated form contract | reporting form operation |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000060#P03](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p03) | requires the qualified survey population | project finance |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000060#P04](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p04) | requires explicit estimation limits | regional credit reconstruction |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000060#P05](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p05) | requires the qualified native selection and outstanding checks | rolling monetary and debt operation |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000070#P01](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000070p01) | requires the register population | enterprise intake |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000070#P02](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000070p02) | requires confirmed coverage | register comparison |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000080#P01](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000080p01) | requires a selected statement | fiscal intake |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000080#P02](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000080p02) | requires reconciliation and remaining residual | fiscal calculation |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000090#P01](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000090p01) | requires the specific industrial or economic basis | economic indicator |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000090#P02](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000090p02) | requires the dated population | population operation |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000090#P03](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000090p03) | requires affected positions and their prior basis | population revision |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000100#P01](../02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000100p01) | requires a separately authorized method decision | accepting a method change |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000100#P03](../02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000100p03) | requires the affected explanation list | methodology change |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000110#P01](../02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p01) | requires the requested analytical transform | standard comparison |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000110#P02](../02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p02) | requires the expected comparison population | panel work |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000110#P03](../02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p03) | requires a qualified decomposition | component analysis |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000110#P04](../02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p04) | requires an identified reference group | rank or attribution |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000120#P02](../02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000120p02) | requires the actual definition and inputs | personal indicator |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000120#P03](../02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000120p03) | requires the actual component and reader evidence | correcting an interpretation |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000130#P02](../02-Domain-and-action-owners/05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000130p02) | requires the estimator's qualified disposition | seasonal run |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000130#P03](../02-Domain-and-action-owners/05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000130p03) | requires matched origin and refit evidence | adjusted series comparison |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000140#P02](../02-Domain-and-action-owners/05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p02) | requires scope and consumption of evidence | association search |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000140#P03](../02-Domain-and-action-owners/05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p03) | requires a qualified conclusion | reported association |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000150#P01](../02-Domain-and-action-owners/05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000150p01) | requires model support and estimates | regression run |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000150#P02](../02-Domain-and-action-owners/05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000150p02) | requires conditional inputs and protected dates | prediction run |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000150#P03](../02-Domain-and-action-owners/05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000150p03) | requires the retained question and inputs | revised fit |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000160#P02](01-Selective-execution-and-recovery.md#arc-sbx-a01-000160p02) | requires the selected plan and stop conditions | planned request |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000180#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000180p01) | requires the declared independence test | independent comparison |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000190#P02](03-Editions-and-reader-products.md#arc-sbx-a01-000190p02) | requires the pinned selection | integrated reading |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000190#P03](03-Editions-and-reader-products.md#arc-sbx-a01-000190p03) | requires the authorized edition change | integrated publication |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000200#P02](03-Editions-and-reader-products.md#arc-sbx-a01-000200p02) | requires the complete roster and its qualifications | economic book set |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000210#P01](03-Editions-and-reader-products.md#arc-sbx-a01-000210p01) | requires the chosen analytical representation | display request |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000220#P01](03-Editions-and-reader-products.md#arc-sbx-a01-000220p01) | requires a separate release decision | issuing a reader product |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000220#P03](03-Editions-and-reader-products.md#arc-sbx-a01-000220p03) | requires explicit settlement terms | external placement |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000230#P02](../04-SDK-and-extension-ports/01-Library-callers-and-adapters.md#arc-sbx-a01-000230p02) | requires the actual set of search opportunities | quality assessment |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000250#P04](../04-SDK-and-extension-ports/01-Library-callers-and-adapters.md#arc-sbx-a01-000250p04) | requires the selected service and permitted operation | delegated operation |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000570#P02](../../06-Plugins/02-Package-and-activation-boundaries/01-Provider-selection-and-retirement.md#arc-sbx-a01-000570p02) | requires capacity accounting before dispatch | acquired provider resource |
| [ARC-SBX-A01-000170#P02](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p02) | [ARC-SBX-A01-000550#P02](../../06-Plugins/01-Provider-and-consumer-ports/01-Service-capabilities-and-commitments.md#arc-sbx-a01-000550p02) | requires original disposition before an unprotected repeat | uncertain service effect |
| [ARC-SBX-A01-000170#P02](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p02) | [ARC-SBX-A01-000570#P03](../../06-Plugins/02-Package-and-activation-boundaries/01-Provider-selection-and-retirement.md#arc-sbx-a01-000570p03) | requires remaining consumer and resource evidence | shared provider work |
| [ARC-SBX-A01-000170#P03](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p03) | [ARC-SBX-A01-000420#P02](../../03-Engine/04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000420p02) | requires a permitted projection | application diagnostics |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000140#P01](../02-Domain-and-action-owners/05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p01) | requires the usable intervals and exclusions | paired history request |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000140#P04](../02-Domain-and-action-owners/05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p04) | requires a qualified coefficient or explicit non-numeric outcome | correlation request |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000140#P05](../02-Domain-and-action-owners/05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p05) | requires the scoped links and unresolved roles | economic connection request |
| [ARC-SBX-A01-000170#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | [ARC-SBX-A01-000140#P06](../02-Domain-and-action-owners/05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p06) | requires the assessment at the requested error criterion | uncertainty request |

## ARC-SBX-A01-000180

The independent evaluation consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000180#P01](01-Selective-execution-and-recovery.md#arc-sbx-a01-000180p01) | [ARC-SBX-A01-000160#P02](01-Selective-execution-and-recovery.md#arc-sbx-a01-000160p02) | requires an independent eligible plan | repeat using planned operations |
| [ARC-SBX-A01-000180#P02](01-Selective-execution-and-recovery.md#arc-sbx-a01-000180p02) | [ARC-SBX-A01-000530#P01](../../06-Plugins/01-Provider-and-consumer-ports/01-Service-capabilities-and-commitments.md#arc-sbx-a01-000530p01) | verifies the claimed independence of providers | comparison uses services |
