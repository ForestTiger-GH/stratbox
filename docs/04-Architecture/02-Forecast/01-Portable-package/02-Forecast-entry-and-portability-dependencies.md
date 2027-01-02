# Forecast entry and portability dependencies

Direct consumer records for [What belongs to an independent forecast package](01-Forecast-entry-and-portability.md). Use these with the [architecture profiles](../../README.md) on the same publication tree. A condition applies only to its row. Treat an unknown prerequisite as unestablished.

## Contents

1. Forecast package entry.
2. Forecast exchange.

## ARC-SBX-A01-000260

The forecast package entry consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000260#P01](01-Forecast-entry-and-portability.md#arc-sbx-a01-000260p01) | [ARC-SBX-A01-000190#P02](../../01-Stratbox/03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000190p02) | prohibits mandatory access to actuals | independent contribution |
| [ARC-SBX-A01-000260#P01](01-Forecast-entry-and-portability.md#arc-sbx-a01-000260p01) | [ARC-SBX-A01-000260#P02](01-Forecast-entry-and-portability.md#arc-sbx-a01-000260p02) | requires an eligible package and supported document | opening a collection |
| [ARC-SBX-A01-000260#P01](01-Forecast-entry-and-portability.md#arc-sbx-a01-000260p01) | [ARC-SBX-A01-000280#P01](../02-Document-and-calculation-owners/01-Forecast-documents-and-quantities.md#arc-sbx-a01-000280p01) | requires attributed positions | external contribution |
| [ARC-SBX-A01-000260#P01](01-Forecast-entry-and-portability.md#arc-sbx-a01-000260p01) | [ARC-SBX-A01-000350#P01](../../03-Engine/01-Host-and-client-topology/01-Application-authority-and-placement.md#arc-sbx-a01-000350p01) | prohibits mandatory application startup | standalone document |
| [ARC-SBX-A01-000260#P02](01-Forecast-entry-and-portability.md#arc-sbx-a01-000260p02) | [ARC-SBX-A01-000560#P02](../../06-Plugins/02-Package-and-activation-boundaries/01-Provider-selection-and-retirement.md#arc-sbx-a01-000560p02) | permits qualification of an installed service package | optional service requested |
| [ARC-SBX-A01-000260#P03](01-Forecast-entry-and-portability.md#arc-sbx-a01-000260p03) | [ARC-SBX-A01-000270#P01](01-Forecast-entry-and-portability.md#arc-sbx-a01-000270p01) | requires authorized exchange | contribution to Universe |
| [ARC-SBX-A01-000260#P03](01-Forecast-entry-and-portability.md#arc-sbx-a01-000260p03) | [ARC-SBX-A01-000270#P02](01-Forecast-entry-and-portability.md#arc-sbx-a01-000270p02) | requires an explicit transfer boundary | moving a forecast collection |
| [ARC-SBX-A01-000260#P03](01-Forecast-entry-and-portability.md#arc-sbx-a01-000260p03) | [ARC-SBX-A01-000270#P03](01-Forecast-entry-and-portability.md#arc-sbx-a01-000270p03) | requires validated continuity | transferring authority |
| [ARC-SBX-A01-000260#P03](01-Forecast-entry-and-portability.md#arc-sbx-a01-000260p03) | [ARC-SBX-A01-000280#P03](../02-Document-and-calculation-owners/01-Forecast-documents-and-quantities.md#arc-sbx-a01-000280p03) | requires an ordered document change | editing |
| [ARC-SBX-A01-000260#P03](01-Forecast-entry-and-portability.md#arc-sbx-a01-000260p03) | [ARC-SBX-A01-000290#P01](../02-Document-and-calculation-owners/01-Forecast-documents-and-quantities.md#arc-sbx-a01-000290p01) | requires a calculation on the selected basis | document evaluation |
| [ARC-SBX-A01-000260#P03](01-Forecast-entry-and-portability.md#arc-sbx-a01-000260p03) | [ARC-SBX-A01-000300#P02](../02-Document-and-calculation-owners/01-Forecast-documents-and-quantities.md#arc-sbx-a01-000300p02) | requires a matched assessment | forecast scoring |
| [ARC-SBX-A01-000260#P03](01-Forecast-entry-and-portability.md#arc-sbx-a01-000260p03) | [ARC-SBX-A01-000300#P03](../02-Document-and-calculation-owners/01-Forecast-documents-and-quantities.md#arc-sbx-a01-000300p03) | requires the available prior scores | selection from earlier forecasts |
| [ARC-SBX-A01-000260#P03](01-Forecast-entry-and-portability.md#arc-sbx-a01-000260p03) | [ARC-SBX-A01-000310#P01](../02-Document-and-calculation-owners/01-Forecast-documents-and-quantities.md#arc-sbx-a01-000310p01) | requires the actual contributor panel | group projection |
| [ARC-SBX-A01-000260#P03](01-Forecast-entry-and-portability.md#arc-sbx-a01-000260p03) | [ARC-SBX-A01-000310#P02](../02-Document-and-calculation-owners/01-Forecast-documents-and-quantities.md#arc-sbx-a01-000310p02) | requires component reconciliation | proposed group total |
| [ARC-SBX-A01-000260#P03](01-Forecast-entry-and-portability.md#arc-sbx-a01-000260p03) | [ARC-SBX-A01-000320#P01](../03-Revision-and-collaboration-ports/01-Revision-review-and-distribution.md#arc-sbx-a01-000320p01) | requires review terms and representation | opening review |
| [ARC-SBX-A01-000260#P03](01-Forecast-entry-and-portability.md#arc-sbx-a01-000260p03) | [ARC-SBX-A01-000320#P03](../03-Revision-and-collaboration-ports/01-Revision-review-and-distribution.md#arc-sbx-a01-000320p03) | requires the binding response disposition | deciding a position |
| [ARC-SBX-A01-000260#P03](01-Forecast-entry-and-portability.md#arc-sbx-a01-000260p03) | [ARC-SBX-A01-000330#P01](../03-Revision-and-collaboration-ports/01-Revision-review-and-distribution.md#arc-sbx-a01-000330p01) | requires designation by the competent issuer | issuance |
| [ARC-SBX-A01-000260#P03](01-Forecast-entry-and-portability.md#arc-sbx-a01-000260p03) | [ARC-SBX-A01-000330#P02](../03-Revision-and-collaboration-ports/01-Revision-review-and-distribution.md#arc-sbx-a01-000330p02) | requires identified carryover | subsequent round |
| [ARC-SBX-A01-000260#P03](01-Forecast-entry-and-portability.md#arc-sbx-a01-000260p03) | [ARC-SBX-A01-000340#P02](../03-Revision-and-collaboration-ports/01-Revision-review-and-distribution.md#arc-sbx-a01-000340p02) | requires the disposition of each destination | mailing |
| [ARC-SBX-A01-000260#P03](01-Forecast-entry-and-portability.md#arc-sbx-a01-000260p03) | [ARC-SBX-A01-000340#P03](../03-Revision-and-collaboration-ports/01-Revision-review-and-distribution.md#arc-sbx-a01-000340p03) | requires an exposure account | withdrawing circulation |

## ARC-SBX-A01-000270

The forecast exchange consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000270#P01](01-Forecast-entry-and-portability.md#arc-sbx-a01-000270p01) | [ARC-SBX-A01-000190#P01](../../01-Stratbox/03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000190p01) | requires independent statistical qualification | integrated offer |
| [ARC-SBX-A01-000270#P01](01-Forecast-entry-and-portability.md#arc-sbx-a01-000270p01) | [ARC-SBX-A01-000190#P03](../../01-Stratbox/03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000190p03) | requires the actual designation or withdrawal | changing the integrated edition |
| [ARC-SBX-A01-000270#P01](01-Forecast-entry-and-portability.md#arc-sbx-a01-000270p01) | [ARC-SBX-A01-000280#P04](../02-Document-and-calculation-owners/01-Forecast-documents-and-quantities.md#arc-sbx-a01-000280p04) | requires the exact source representation | integrating an authored entry |
| [ARC-SBX-A01-000270#P02](01-Forecast-entry-and-portability.md#arc-sbx-a01-000270p02) | [ARC-SBX-A01-000280#P04](../02-Document-and-calculation-owners/01-Forecast-documents-and-quantities.md#arc-sbx-a01-000280p04) | requires the retained originals and versions | collection transfer |
| [ARC-SBX-A01-000270#P02](01-Forecast-entry-and-portability.md#arc-sbx-a01-000270p02) | [ARC-SBX-A01-000550#P02](../../06-Plugins/01-Provider-and-consumer-ports/01-Service-capabilities-and-commitments.md#arc-sbx-a01-000550p02) | requires original transfer history | uncertain service handover |
| [ARC-SBX-A01-000270#P03](01-Forecast-entry-and-portability.md#arc-sbx-a01-000270p03) | [ARC-SBX-A01-000320#P04](../03-Revision-and-collaboration-ports/01-Revision-review-and-distribution.md#arc-sbx-a01-000320p04) | requires a single effective holder per assignment | transferring exclusive decisions |
| [ARC-SBX-A01-000270#P03](01-Forecast-entry-and-portability.md#arc-sbx-a01-000270p03) | [ARC-SBX-A01-000400#P02](../../03-Engine/03-State-and-worker-boundaries/01-Job-control-and-continuity.md#arc-sbx-a01-000400p02) | requires current application authority and predecessor exclusion | hosted transfer |
