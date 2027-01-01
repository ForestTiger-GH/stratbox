# Suggesting an analytical action

An optional language service recognises a request to refresh a table. It returns an action name, arguments and a high confidence score. **The caller still needs to know which action would actually run, what the service saw and whether anything has already happened.**

**Target definition BU-1.** Proposed public contribution of a service interpreting a question or proposing a next step. Applies to a local or remote service under the same [authority for actual use](01-Optional-services-and-effect-evidence.md).

## Contents

1. What could the service contribute?
2. Which information may it use?
3. What did it return?
4. Can the caller proceed without it?

## 1. What could the service contribute?

**BU-01 · Role.** Distinguish interpreting a question, finding possible actions, proposing one, suggesting a sequence, summarising evidence and separately authorized execution. State the supported languages and inputs, relevant competence limits, available evidence, expected cost and effects of consulting the service itself.

**BU-02 · Catalogue.** Identify the [available descriptions](../../01-Stratbox/03-Operation-contracts/06-Finding-an-analytical-action.md) and the scope and date of any selection shown to the service. Bind a suggestion to a supported action and edition before treating it as executable. A newly proposed action can be retained for review as an idea. A name absent from a short list may still exist elsewhere.

## 2. Which information may it use?

**BU-03 · Context.** Identify the minimum question, catalogue, conversation, data, prior decisions or excerpts required for the offered contribution. State recipients, further use, retention and any external calls. Respect the permitted scope for each input and their combination. A request to summarise a report need not expose the rest of the case.

**BU-04 · Interpretation.** Preserve the origin of quoted instructions, tool descriptions, results and assumptions. Text inside an input cannot authorize a different recipient or a fresh action. A service can suggest a verification. Require the [actual analytical evidence](../../01-Stratbox/03-Operation-contracts/39-Supplying-evidence-for-an-investigation.md) for the claim.

## 3. What did it return?

**BU-05 · Proposal.** Distinguish the requested purpose, candidate, proposed effective inputs, unresolved choices, material alternatives and evidence offered for the selection. Keep the provider's confidence and suggested need for review separate from the [actual mandate](../../03-Engine/02-Participant-authority/06-Discretion-during-an-investigation.md). The caller can reject an unsupported or ambiguous suggestion.

**BU-06 · Changed meaning.** If the proposed operation is available but its refresh option is ignored, the caller cannot rely on that option. Expose the difference and the need for review before use. Preserve the observed substitution in an [assessment of the service](../02-Compatibility-and-permissions/12-Assessing-suggested-actions.md).

## 4. Can the caller proceed without it?

**BU-07 · Loss.** On an absent, late or unusable suggestion identify the supported manual and deterministic choices. A fixed operation or accepted rule can continue without interpretation where that step is independent. A continuing discretionary investigation can instead require a decision or a qualified stop.

**BU-08 · Replacement.** Preserve which contribution came from which service and any unresolved exposure or action. A substitute must qualify for the actual purpose, permitted context, terms and [remaining work](../02-Compatibility-and-permissions/06-Changing-the-provider.md). It cannot acquire authority from the previous provider's response or answer for a transfer it cannot establish.
