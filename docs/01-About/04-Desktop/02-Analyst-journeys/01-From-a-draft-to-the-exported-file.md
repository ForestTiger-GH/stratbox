# The forecast in the grid and the file you deliver

**A visible draft of 115 can coexist with an export of 110.** This example follows Strategy Box Windows 0.2.1 with Stratbox 26.1221.2053. Use a known forecast document and an existing export to check which version the recipient has. The final section describes the proposed handover.

## Contents

1. Identify the loaded document and the selected revision.
2. Read the workbook as the recipient would.
3. Recover from an uncertain save.

## 1. Identify the loaded document and the selected revision

In the [documented editor example](../../../03-How/04-Desktop/03-Editing-and-inspection/01-Current-forecast-editor.md), the author sealed a Base corporate balance of 110 for 2028 and then changed the draft to 115. The grid shows the loaded draft. The revision selector can still point at that earlier sealed copy.

Verify the returned document after opening it. If opening a second document failed, the first can still be active. Read the scenario and the period heading before editing. Expanding a years-only table can put a quarter at a position previously occupied by a year.

## 2. Read the workbook as the recipient would

On `Basis`, check B2 for draft or sealed status, B3 for the document and B6 for the full sealed revision when applicable. On `Forecast`, find the Base corporate balance and read the actual 2028 heading. In this example the annual amount is in W2. That address depends on the selected periods.

| Copy | 2027 balance | 2028 balance | 2028 growth |
| --- | ---: | ---: | ---: |
| Earlier sealed revision | 100 | 110 | 10% |
| Updated draft | 100 | 115 | 15% |

A recipient looking at the earlier copy can accurately report 10% while the author sees 15%. Identify the intended copy before describing either as wrong. Inspect the other scenarios, checks and notes before sharing.

## 3. Recover from an uncertain save

Both export choices can replace a file. After a warning, inspect the destination and actual revision before saving again. A filename by itself cannot tell you which attempt created the file.

In the **proposed workflow**, [verify the positions changed by a paste](../../../03-How/04-Desktop/03-Editing-and-inspection/04-Pasting-a-range-into-a-draft.md), [identify the delivery](../../../02-What/04-Desktop/03-Result-and-draft-visibility/11-Finding-and-opening-a-delivery.md#1-locate-the-item) and [check the copy now at the destination](../../../03-How/04-Desktop/03-Editing-and-inspection/06-Finding-the-delivered-copy.md) separately. If the writer may still act, [reconcile the earlier transfer](../../06-Plugins/02-Selection-and-availability/01-Changing-a-writer-after-a-lost-reply.md). After a local edit, a [decision on a different revision](../../02-Forecast/02-Review-and-agreement/01-A-decision-on-a-revised-table.md) remains attached to that earlier copy.
