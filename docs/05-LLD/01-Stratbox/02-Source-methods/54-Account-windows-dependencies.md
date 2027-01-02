# Form 101 accounts and reporting windows · Direct dependencies

The [consuming decision](53-LLD-SBX-A01-000980-Account-windows.md) owns these bindings in the proposed design. Distinguish a bank-specific opening and turnover from a supported close. Apply the stated condition to each row on the same edition. Hold the affected use if the condition cannot be established.

## Contents

1. Resolve the participants and constraints for this decision.

## LLD-SBX-A01-000980

| From | To | Relation | When |
| --- | --- | --- | --- |
| [LLD-SBX-A01-000980#I01](53-LLD-SBX-A01-000980-Account-windows.md#lld-sbx-a01-000980i01) | [ARC-SBX-A01-000060#P02](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p02) | requires bank-specific account and period evidence | Form 101 |
| [LLD-SBX-A01-000980#R01](53-LLD-SBX-A01-000980-Account-windows.md#lld-sbx-a01-000980r01) | [LLD-SBX-A01-000950#R03](47-LLD-SBX-A01-000950-Reporting-subjects.md#lld-sbx-a01-000950r03) | requires an active reporting coordinate and physical evidence | Account assignment |
| [LLD-SBX-A01-000980#R01](53-LLD-SBX-A01-000980-Account-windows.md#lld-sbx-a01-000980r01) | [ARC-SBX-A01-000020#P02](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p02) | requires chapter, side and account identity | Bank position |
| [LLD-SBX-A01-000980#R02](53-LLD-SBX-A01-000980-Account-windows.md#lld-sbx-a01-000980r02) | [ARC-SBX-A01-000060#P02](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p02) | requires the movement and denomination matrix | Selecting a B1 field |
| [LLD-SBX-A01-000980#R03](53-LLD-SBX-A01-000980-Account-windows.md#lld-sbx-a01-000980r03) | [ARC-SBX-A01-000250#P02](../../../04-Architecture/01-Stratbox/04-SDK-and-extension-ports/01-Library-callers-and-adapters.md#arc-sbx-a01-000250p02) | requires the actual N1 interpretation and period field | Register available |
| [LLD-SBX-A01-000980#R03](53-LLD-SBX-A01-000980-Account-windows.md#lld-sbx-a01-000980r03) | [ARC-SBX-A01-000060#P02](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p02) | requires the applicable reporting window for this bank | Opening or turnover |
| [LLD-SBX-A01-000980#R04](53-LLD-SBX-A01-000980-Account-windows.md#lld-sbx-a01-000980r04) | [ARC-SBX-A01-000420#P02](../../../04-Architecture/03-Engine/04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000420p02) | requires combined disclosure including indirect recovery | Application return |
| [LLD-SBX-A01-000980#R04](53-LLD-SBX-A01-000980-Account-windows.md#lld-sbx-a01-000980r04) | [LLD-SBX-A01-000310#R04](../05-Selective-recomputation/13-LLD-SBX-A01-000310-Evidence-for-a-bounded-question.md#lld-sbx-a01-000310r04) | requires the same limits on diagnostic material | Explanation |
| [LLD-SBX-A01-000980#R05](53-LLD-SBX-A01-000980-Account-windows.md#lld-sbx-a01-000980r05) | [ARC-SBX-A01-000060#P02](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p02) | requires one qualified monetary closing total | Statement input |
| [LLD-SBX-A01-000980#R05](53-LLD-SBX-A01-000980-Account-windows.md#lld-sbx-a01-000980r05) | [LLD-SBX-A01-000970#R04](51-LLD-SBX-A01-000970-Form-replay.md#lld-sbx-a01-000970r04) | requires verified physical correspondence and deletion treatment | Retained conversion |
| [LLD-SBX-A01-000980#V01](53-LLD-SBX-A01-000980-Account-windows.md#lld-sbx-a01-000980v01) | [ARC-SBX-A01-000060#P02](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p02) | verifies the period flag independently of the disclosure category | Different bank windows |
| [LLD-SBX-A01-000980#V02](53-LLD-SBX-A01-000980-Account-windows.md#lld-sbx-a01-000980v02) | [ARC-SBX-A01-000020#P02](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p02) | verifies the exact side and chapter against an unchanged sum | Account exchange |
