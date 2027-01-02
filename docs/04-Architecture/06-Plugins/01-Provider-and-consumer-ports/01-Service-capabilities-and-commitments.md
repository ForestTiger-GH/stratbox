# Who answers for an optional service's work?

**A service offers a bounded capability and attributable evidence. The caller retains the meaning of its request. A receiving authority can decide an external effect independently of both.**

Proposed architecture for Plugins. Use the [profile and dependency rules](../../README.md) for this edition. The linked procedures define the user outcomes.

## Contents

1. Allocation and operating boundary.
2. Elements and interfaces.
3. Failure and recovery test.
4. Permitted variation.

## 1. Allocation and operating boundary

Bind the selected operation, extent, effective permission, resource custody and actual consequences. A supplied object needs a separate interpretation. An original receipt can cover placement but leave a notice or charge open. One success flag for the whole call would hide that distinction.

**FIXED.** [Service contract boundary](#arc-sbx-a01-000530) · [Object and source service](#arc-sbx-a01-000540) · [Effect and inquiry service](#arc-sbx-a01-000550). The [direct bindings](02-Service-capabilities-and-commitments-dependencies.md) identify the applicable responsibilities for each interaction.

## 2. Elements and interfaces

### ARC-SBX-A01-000530

**Service contract boundary.** The contract boundary identifies what a provider actually offers. The caller owns its required interface and tests each return against the intended use. The provider admits operations within its own capability and authority. Neither side can broaden the other side's permission.

[Direct dependencies of service contract boundary](02-Service-capabilities-and-commitments-dependencies.md#arc-sbx-a01-000530)

#### ARC-SBX-A01-000530#P01

[Physical assignment ARC-SBX-A01-000530#M01](../03-Provider-layout/01-Supplier-and-caller-boundaries.md#arc-sbx-a01-000530m01)

**Qualify.** Match operation, edition, input, required extent, resource limits, error evidence and permission at use. Check any claim of independent evaluation against shared inputs, stored answers and common services. A successful discovery cannot establish execution readiness.

Read [BX-01](../../../02-What/06-Plugins/02-Compatibility-and-permissions/11-Independent-evaluation-across-providers.md#1-which-difference-matters) with [Checking independence across services](../../../03-How/06-Plugins/02-Binding-and-use/02-Checking-independence-across-services.md) · [Choosing a service for an actual request](../../../03-How/06-Plugins/01-Discovery-and-activation/04-Choosing-a-service-for-an-actual-request.md) · [Checking readiness for the actual operation](../../../03-How/06-Plugins/01-Discovery-and-activation/08-Checking-readiness-for-the-actual-operation.md) · [Verifying permission at the point of use](../../../03-How/06-Plugins/02-Binding-and-use/03-Verifying-permission-at-the-point-of-use.md) · [Testing a claim of support](../../../03-How/06-Plugins/01-Discovery-and-activation/09-Testing-a-claim-of-support.md).

#### ARC-SBX-A01-000530#P02

[Physical assignment ARC-SBX-A01-000530#M02](../03-Provider-layout/01-Supplier-and-caller-boundaries.md#arc-sbx-a01-000530m02)

**Resolve material.** Bind a supported catalogue result to the exact object, date, revision and extent required. Preserve evidence of a partial result. A byte count alone cannot identify the requested issue.

Read [OB-01](../../../02-What/06-Plugins/01-Provider-capabilities/03-Objects-names-and-reads.md#1-which-object-does-the-name-select) with [Reading the right object and extent](../../../03-How/06-Plugins/02-Binding-and-use/04-Reading-the-right-object-and-extent.md) · [Qualifying a catalogue match](../../../03-How/06-Plugins/02-Binding-and-use/05-Qualifying-a-catalogue-match.md).

#### ARC-SBX-A01-000530#P03

[Physical assignment ARC-SBX-A01-000530#M03](../03-Provider-layout/01-Supplier-and-caller-boundaries.md#arc-sbx-a01-000530m03)

**Present and exchange.** Accept the actual display, file, print or transfer contract. Return the resulting representation, used treatment and unsupported features. Let the caller compare independently. A change in the renderer cannot change the approved meaning.

Read [VV-01](../../../02-What/06-Plugins/01-Provider-capabilities/06-Preparing-a-view.md#1-what-does-the-offer-preserve) with [Preserving the meaning of a view](../../../03-How/06-Plugins/02-Binding-and-use/10-Preserving-the-meaning-of-a-view.md) · [Drawing an existing answer](../../../03-How/06-Plugins/02-Binding-and-use/11-Drawing-an-existing-answer.md) · [Checking the destination and the action](../../../03-How/06-Plugins/02-Binding-and-use/12-Checking-the-destination-and-the-action.md) · [Assembling a report treatment](../../../03-How/06-Plugins/02-Binding-and-use/13-Assembling-a-report-treatment.md) · [Replacing a report resource](../../../03-How/06-Plugins/02-Binding-and-use/14-Replacing-a-report-resource.md) · [Qualifying a file operation](../../../03-How/06-Plugins/02-Binding-and-use/15-Qualifying-a-file-operation.md) · [Testing a reader and writer change](../../../03-How/06-Plugins/02-Binding-and-use/16-Testing-a-reader-and-writer-change.md).

#### ARC-SBX-A01-000530#P04

[Physical assignment ARC-SBX-A01-000530#M04](../03-Provider-layout/01-Supplier-and-caller-boundaries.md#arc-sbx-a01-000530m04)

**Suggest.** Limit assistance to the active question and disclose the scope and quality of the suggestion. A suggestion carries no authority to perform a subsequent operation. Include failures in the evaluation population.

Read [BU-01](../../../02-What/06-Plugins/01-Provider-capabilities/13-Suggesting-an-analytical-action.md#1-what-could-the-service-contribute) with [Checking a suggested action](../../../03-How/06-Plugins/02-Binding-and-use/17-Checking-a-suggested-action.md) · [Measuring errors on complete requests](../../../03-How/06-Plugins/02-Binding-and-use/18-Measuring-errors-on-complete-requests.md).

#### ARC-SBX-A01-000530#P05

[Physical assignment ARC-SBX-A01-000530#M05](../03-Provider-layout/01-Supplier-and-caller-boundaries.md#arc-sbx-a01-000530m05)

**Qualify a historical inquiry.** Use the original inquiry terms, actual custodian, question, participant, present inspection grant, permitted audience and remaining time and cost. Determine the covered interval and protection term independently. A read may remain available after withdrawal of write rights. Establish that the inquiry cannot place, submit, close intake or release an unrelated resource. Refuse an unavailable guarantee or return only a separately authorized narrower observation.

### ARC-SBX-A01-000540

**Object and source service.** The service supplies identified source material within an agreed extent. It controls the acquired reader or observation handle. The publisher or analytical consumer interprets the returned evidence. A valid service observation can reveal a problem with the selected source.

[Direct dependencies of object and source service](02-Service-capabilities-and-commitments-dependencies.md#arc-sbx-a01-000540)

#### ARC-SBX-A01-000540#P01

[Physical assignment ARC-SBX-A01-000540#M01](../03-Provider-layout/01-Supplier-and-caller-boundaries.md#arc-sbx-a01-000540m01)

**Observe.** Return the actual publication observed, requested extent, response time basis, completeness and limits of a retained copy. Distinguish change evidence from a gap in observation. A monitoring-only offer cannot promise a parsed series.

Read [PU-01](../../../02-What/06-Plugins/01-Provider-capabilities/05-Retrieving-a-source.md#1-what-did-the-provider-ask-for) with [Checking a source response and a retained copy](../../../03-How/06-Plugins/02-Binding-and-use/06-Checking-a-source-response-and-a-retained-copy.md) · [Reporting what changed at a source](../../../03-How/06-Plugins/02-Binding-and-use/07-Reporting-what-changed-at-a-source.md).

#### ARC-SBX-A01-000540#P02

[Physical assignment ARC-SBX-A01-000540#M02](../03-Provider-layout/01-Supplier-and-caller-boundaries.md#arc-sbx-a01-000540m02)

**Move material.** Bind the exact edition, source condition, destination and retained copy. Require the destination's attributable answer before a separately permitted removal. A copied object does not establish that the source disappeared.

Read [PW-01](../../../02-What/06-Plugins/01-Provider-capabilities/04-Creating-copying-and-moving-material.md#1-what-may-change) with [Copying or moving a specific edition](../../../03-How/06-Plugins/02-Binding-and-use/08-Copying-or-moving-a-specific-edition.md).

#### ARC-SBX-A01-000540#P03

[Physical assignment ARC-SBX-A01-000540#M03](../03-Provider-layout/01-Supplier-and-caller-boundaries.md#arc-sbx-a01-000540m03)

**Lend a reader.** Specify ownership, initial state, position, permitted operations and return condition for a borrowed reader. Share a retrieval only across compatible independent consumers. Isolate an unusable reader and return or account for its state on every exit.

Read [RO-01](../../../02-What/06-Plugins/03-Resource-obligations/01-Borrowed-and-owned-resources.md#1-who-controls-the-resource) with [Borrowing a reader and returning its state](../../../03-How/06-Plugins/02-Binding-and-use/19-Borrowing-a-reader-and-returning-its-state.md) · [Sharing one retrieval between reports](../../../03-How/06-Plugins/02-Binding-and-use/20-Sharing-one-retrieval-between-reports.md).

### ARC-SBX-A01-000550

**Effect and inquiry service.** The service exposes evidence of the actual decision at an external destination. It owns the account of the provider's contacts and replies. The destination can be a different deciding party. Never infer a recipient's action or a common transaction from the presence of a local receipt.

[Direct dependencies of effect and inquiry service](02-Service-capabilities-and-commitments-dependencies.md#arc-sbx-a01-000550)

#### ARC-SBX-A01-000550#P01

[Physical assignment ARC-SBX-A01-000550#M01](../03-Provider-layout/01-Supplier-and-caller-boundaries.md#arc-sbx-a01-000550m01)

**Prepare and place.** Take the authorized unit, prior condition, audience, destination, representation and exact consequence required. Record possible contact before a write. Obtain an attributable answer for each promised effect, including partial sets, internal repeats, notifications and charges.

Read [PD-01](../../../02-What/06-Plugins/01-Provider-capabilities/07-Delivering-one-or-several-members.md#1-what-is-due-to-the-recipient) with [Testing delivery of a complete set](../../../03-How/06-Plugins/02-Binding-and-use/09-Testing-delivery-of-a-complete-set.md).

#### ARC-SBX-A01-000550#P02

[Physical assignment ARC-SBX-A01-000550#M02](../03-Provider-layout/01-Supplier-and-caller-boundaries.md#arc-sbx-a01-000550m02)

**Inquire.** Require live inquiry authority before contacting the original history. Resolve the order, every actual attempt, protection terms and evidence interval. Preserve late commitments and distinguish absence through a time from inability to act later. A pure inquiry never writes on a miss. Apply the current disclosure decision before returning even a negative to a protected audience.

Read [IQ-01](../../../02-What/06-Plugins/03-Resource-obligations/06-Inquiry-and-repetition.md#1-which-operation-is-still-open) with [Settling an uncertain effect](../../../03-How/06-Plugins/03-Replacement-and-cleanup/01-Settling-an-uncertain-effect.md).

#### ARC-SBX-A01-000550#P03

[Physical assignment ARC-SBX-A01-000550#M03](../03-Provider-layout/01-Supplier-and-caller-boundaries.md#arc-sbx-a01-000550m03)

**Recover evidence.** Recover the history and its missing interval only within the inspection grant. Verify custody and access separately for receipts and retained material. An effective exclusion now cannot prove absence before its boundary. Withhold an answer that requires an unavailable history.

Read [RK-01](../../../02-What/06-Plugins/03-Resource-obligations/07-Retaining-decision-evidence.md#1-what-must-still-be-answerable) with [Recovering decisions and material](../../../03-How/06-Plugins/03-Replacement-and-cleanup/02-Recovering-decisions-and-material.md).

## 3. Failure and recovery test

Let a service read an earlier edition while a second service can read only the latest. Equal values cannot prove exact recovery. Change the delivery destination after preparation. Withhold the changed operation, preserve possible earlier effects and check each outstanding consequence.

## 4. Permitted variation

**BOUNDED_OPEN.** A provider may use its own transport, reader and internal resource management. It must expose enough evidence for the claimed operation, including hidden retries relevant to cost or duplicate effects. Otherwise the caller must select a narrower offer.
