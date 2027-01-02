# Application authority and placement dependencies

Direct consumer records for [Which application answers for the request](01-Application-authority-and-placement.md). Use these with the [architecture profiles](../../README.md) on the same publication tree. A condition applies only to its row. Treat an unknown prerequisite as unestablished.

## Contents

1. Application composition.

## ARC-SBX-A01-000350

The application composition consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000350#P01](01-Application-authority-and-placement.md#arc-sbx-a01-000350p01) | [ARC-SBX-A01-000400#P02](../03-State-and-worker-boundaries/01-Job-control-and-continuity.md#arc-sbx-a01-000400p02) | requires verified continuity and exclusion | recovering a previous authority |
| [ARC-SBX-A01-000350#P01](01-Application-authority-and-placement.md#arc-sbx-a01-000350p01) | [ARC-SBX-A01-000430#P01](../04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000430p01) | prohibits dependence on an open browser session | both host profiles |
| [ARC-SBX-A01-000350#P01](01-Application-authority-and-placement.md#arc-sbx-a01-000350p01) | [ARC-SBX-A01-000440#P01](../../04-Desktop/01-Startup-and-platform-adapters/01-Windows-activation-and-attachment.md#arc-sbx-a01-000440p01) | prohibits dependence on interactive Windows startup | both host profiles |
| [ARC-SBX-A01-000350#P02](01-Application-authority-and-placement.md#arc-sbx-a01-000350p02) | [ARC-SBX-A01-000410#P01](../04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000410p01) | requires a confirmed application session | every protected attachment |
| [ARC-SBX-A01-000350#P03](01-Application-authority-and-placement.md#arc-sbx-a01-000350p03) | [ARC-SBX-A01-000390#P02](../03-State-and-worker-boundaries/01-Job-control-and-continuity.md#arc-sbx-a01-000390p02) | requires a disposition for each accepted job | quiescing an application |
| [ARC-SBX-A01-000350#P03](01-Application-authority-and-placement.md#arc-sbx-a01-000350p03) | [ARC-SBX-A01-000400#P04](../03-State-and-worker-boundaries/01-Job-control-and-continuity.md#arc-sbx-a01-000400p04) | requires a responsible successor or an explicit limit | retiring an authority |
