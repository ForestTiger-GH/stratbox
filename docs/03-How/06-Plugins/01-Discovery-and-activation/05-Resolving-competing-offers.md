# Resolving competing offers

**Two suppliers advertise “Delivery”. One is temporarily unavailable.** Establish which supplier the caller is entitled to use before treating availability as a reason to choose.

**Target Plugins procedure.** Discover and select a provider for one role in a direct session, notebook or application host. Reed and Pine are fictional participants.

## Contents

1. Decide what an inventory can establish.
2. Identify the actual participants.
3. Resolve restrictions and competing offers.
4. Establish the binding and its lifetime.
5. Recover after a failed selection or start.

## 1. Can the caller inspect the offers safely?

**A1 · Scope the inquiry.** For [PK-01](../../../02-What/06-Plugins/02-Compatibility-and-permissions/01-Discovering-and-selecting-an-offer.md#1-what-did-discovery-cover) identify the caller, environment, role, permitted declaration sources, selection already made, exclusions and completeness limits. Distinguish declared, visible, selected, active and eligible. An inventory at a laptop cannot establish the host's available services. Inspect permissible descriptions without initiating the advertised delivery.

Under [PK-02](../../../02-What/06-Plugins/02-Compatibility-and-permissions/01-Discovering-and-selecting-an-offer.md#1-what-did-discovery-cover) expose any consequence of looking before the inquiry. Can it load a participant, reserve the choice for this session, retain an empty lookup or prevent another selection? If so, inspect the existing decision and its term first. Require authority for consequential inspection. Where available, choose a declaration-only inquiry when the caller must keep the selection open. Label its narrower evidence.

## 2. Do two entries describe one participant?

**A2 · Check identity.** Under [PK-03](../../../02-What/06-Plugins/02-Compatibility-and-permissions/01-Discovering-and-selecting-an-offer.md#2-which-candidate-was-meant) compare stable supplier identity, display name, package and release, [actual origin](06-Checking-package-placement-and-editions.md), offered role and instance serving the use. Count two declarations as the same offer only with evidence of a supported correspondence. Identical contents at separate origins cannot determine which copy is active. Preserve separately authorized participants even when their labels match.

## 3. Which constraints can hold together?

**A3 · Resolve eligible membership.** For [PK-04](../../../02-What/06-Plugins/02-Compatibility-and-permissions/01-Discovering-and-selecting-an-offer.md#2-which-candidate-was-meant) apply the binding restrictions together before preferences. If two packages share a name and only one originates at the required location, confirm that both criteria select the same participant. Report a conflict when the required role and a prohibition leave no permitted candidate.

Under [PK-05](../../../02-What/06-Plugins/02-Compatibility-and-permissions/01-Discovering-and-selecting-an-offer.md#3-who-may-choose) resolve each independent question.

| Terms of the request | Observation | Decision |
| --- | --- | --- |
| Reed required | Only Pine found in a complete applicable inventory | Required supplier missing |
| One exclusive choice, no priority | Both declared, only Reed responding | Selection remains ambiguous |
| Any available qualifying alternative authorized | Reed qualifies, Pine unavailable | Reed can be selected for this use |
| Investigate Pine's prior write | Reed qualifies for new writes | Locate the [actual decision on the old action](../03-Replacement-and-cleanup/02-Recovering-decisions-and-material.md) |

For a combined service identify the permitted members, dependencies, priority, conflict rule and who can resolve disagreements. A default for an exclusive role cannot silently choose the contributors to a combined result.

## 4. What does the choice bind?

**A4 · Establish scope and duration.** For [PK-06](../../../02-What/06-Plugins/02-Compatibility-and-permissions/01-Discovering-and-selecting-an-offer.md#3-who-may-choose) identify who may set or override a default and which requests it affects. Fill an omitted preference only within the permitted choices. Retain the minimum guarantee, required binding and destination. An authorized automated caller need have no power to change the workspace preference.

For [PK-07](../../../02-What/06-Plugins/02-Compatibility-and-permissions/01-Discovering-and-selecting-an-offer.md#4-which-selection-is-effective) identify the actual binding for the person, role, environment and interval. A notebook using Reed can remain bound while a fresh host session selects Pine under a new default. Show which choice supplied the requested work and which is proposed for later use. A preference on another device cannot establish either.

## 5. Did the choice survive a failed start?

**A5 · Inspect the resulting state.** Under [PK-08](../../../02-What/06-Plugins/02-Compatibility-and-permissions/01-Discovering-and-selecting-an-offer.md#4-which-selection-is-effective) recover the binding, [activation outcome](07-Applying-settings-and-starting-a-provider.md), resources retained, previous effective settings and remaining obligations. A failed opening can leave Reed selected but inactive, a partially usable role or no surviving choice. Use a fresh session if the earlier selection cannot be changed there. Verify the new choice independently. A later selection cannot reverse a prior transfer or settle a pending charge.

**FIXED.** The authority, membership and lifetime of the selection must be established for the actual use.

**BOUNDED_OPEN.** The selection owner can require a named supplier, allow a stated choice among eligible offers or authorize a defined combination. Change only availability and compare the three rules.
