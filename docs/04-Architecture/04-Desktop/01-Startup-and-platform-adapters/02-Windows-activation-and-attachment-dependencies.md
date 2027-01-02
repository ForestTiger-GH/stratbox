# Windows activation and attachment dependencies

Direct consumer records for [What is bound before the Windows view opens](01-Windows-activation-and-attachment.md). Use these with the [architecture profiles](../../README.md) on the same publication tree. A condition applies only to its row. Treat an unknown prerequisite as unestablished.

## Contents

1. Windows activation.

## ARC-SBX-A01-000440

The windows activation consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000440#P01](01-Windows-activation-and-attachment.md#arc-sbx-a01-000440p01) | [ARC-SBX-A01-000350#P01](../../03-Engine/01-Host-and-client-topology/01-Application-authority-and-placement.md#arc-sbx-a01-000350p01) | requires the selected local application | foreground startup |
| [ARC-SBX-A01-000440#P02](01-Windows-activation-and-attachment.md#arc-sbx-a01-000440p02) | [ARC-SBX-A01-000350#P01](../../03-Engine/01-Host-and-client-topology/01-Application-authority-and-placement.md#arc-sbx-a01-000350p01) | prohibits automatic local substitution | loss of a host connection |
| [ARC-SBX-A01-000440#P02](01-Windows-activation-and-attachment.md#arc-sbx-a01-000440p02) | [ARC-SBX-A01-000350#P02](../../03-Engine/01-Host-and-client-topology/01-Application-authority-and-placement.md#arc-sbx-a01-000350p02) | requires the verified application offer | managed or Web connection |
| [ARC-SBX-A01-000440#P02](01-Windows-activation-and-attachment.md#arc-sbx-a01-000440p02) | [ARC-SBX-A01-000360#P02](../../03-Engine/02-Application-services/01-Case-admission-and-delegation.md#arc-sbx-a01-000360p02) | requires original authority inquiry | possible prior host admission |
| [ARC-SBX-A01-000440#P02](01-Windows-activation-and-attachment.md#arc-sbx-a01-000440p02) | [ARC-SBX-A01-000480#P01](../03-Local-state-ownership/01-Local-recovery-and-history.md#arc-sbx-a01-000480p01) | requires preservation of eligible local edits and intentions | leaving a workspace |
