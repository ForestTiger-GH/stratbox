# Provider compatibility for a specific use

Two readers return **160 million** from the same table. One opens the edition the analyst selected. The other opens the most recent edition, which happens to contain the same figure. Only the first answer establishes what the selected edition said. If the second reader can also open a specified edition and retain its qualifications, it may be a suitable replacement.

A **provider** supplies a service through a public interface. Substitutability depends on what the consumer can ask for, what it may observe and what the provider may do on its behalf. The examples below compare hypothetical contracts. They establish conditions for a substitution claim, without endorsing a particular extension or installation.

## Contents

1. Define the use and decide which differences matter.
2. Compare readers with equal results and different histories.
3. Identify the service behind an extension name.
4. Distinguish a qualifying offer from permission to use a resource.
5. Check the lifetime, cost and limits of the replacement.

## 1. The direction of substitution

Suppose an analyst can request **any retained issue** of a table, including an issue that has since been corrected. The answer must identify the issue, observation period, population, unit, value and any qualification restricting use. For an unavailable issue the analyst expects a specific explanation. Substituting a later issue would defeat the purpose of the request.

To test a provider B in place of A, take the contract on which A's consumer relies. Include the environment and earlier actions that the contract allows. The comparison has two parts.

1. **Requests.** For every case the consumer can legitimately present, B must be able to handle it under the stated conditions. Requiring a local filename when the consumer has only an authorized stream adds a precondition. A request outside the permitted scope still requires the specified refusal.
2. **Consequences.** For each such case, every possible observable behavior of B must be allowed. These behaviors include effects on others, information disclosed, error reports, resource retention and progress. If a valid read is owed by a deadline, indefinite silence or a blanket refusal fails the test even when every returned figure is correct.

The direction matters. A reader supporting both specified issues and an explicit choice of the latest issue can satisfy a latest-only consumer, given the same meaning of latest and the same access and timing guarantees. A latest-only reader fails the historical consumer on the first older issue. Extra operations in the replacement confer no new rights on the caller.

There are three useful conclusions. A derivation from adequate premises can establish compatibility for the stated use. A single admissible request with a forbidden outcome defeats that claim. If the provider has only demonstrated a few successful calls, the unexamined cases remain open. Lack of evidence about an operation differs from a demonstrated inability to perform it.

## 2. A reader change with the arithmetic held fixed

Take a table giving cumulative amounts of 100 million through March and 260 million through June. Both cover the same population from 1 January in one year. The measure adds over disjoint intervals. The second quarter therefore contributes 260 − 100 = 160 million. The source labels the result provisional. The requested issue is A.

Suppose a file reader and a stream reader each open A twice. Each execution has a distinct run identifier. All four recover the same source material, qualification and result. Now vary one condition at a time.

| Case | Difference | Claim that survives | Claim at risk |
| --- | --- | --- | --- |
| R1 | Only the run identifier changes | Either answer can serve the same statistical comparison. | A new run cannot stand in for the record of a particular earlier execution. |
| R2 | A reader rewrites the table in a different encoding, preserving all fields and interpretation | The calculated fact can survive. | A promise to furnish the exact original bytes fails. |
| R3 | The stream now supplies issue B under the same name. Both amounts are unchanged. | The numerical difference is still 160 million. | A question about A remains unanswered. A path or heading cannot resolve the conflict. |
| R4 | Issue B changes March to 105 million and keeps June at 260 million on the same basis. | The answer for A remains 160 million. | The answer for B is 155 million. A silent refresh changes the historical comparison by 5 million. |
| R5 | The reader drops the provisional qualification. | The subtraction remains reproducible. | A consumer deciding whether the result is final has lost decisive evidence. |

Comparing every field of a run record would reject R1 for ordinary analysis. Comparing only the number would accept R3 and R5. The right comparison retains the distinctions that can change the consumer's answer. For exact material, compare the bytes actually interpreted with an independently established expectation. A listing taken before opening the object can be correct even if the object is replaced between the two actions.

If the service also discovers eligible issues, changing the store can change the candidate set. Two readers can agree on every common issue while one omits the correction. A test that fixes the input and varies only the reader leaves discovery, completeness of the listing and concurrent replacement untested.

## 3. From an extension name to a running service

A plugin package groups code and resources. A technical host can supply providers for a session. An application determines which services it needs. A client requests work for an actor. A package can offer several services or none at startup. The actor's permission to read a table is a different fact from the host's ability to supply a reader.

Consider a loading convention allowing several ordinary packages and at most one package marked as host. A client needing a host requires exactly one. Under this convention these failures have different explanations.

| Case | Observation | Distinguishing check |
| --- | --- | --- |
| D1 | A table catalog opens with an optional analysis package absent. | Try the first operation of the intended client. An application that loads that package at startup can fail before displaying the catalog. |
| D2 | Two copies carry the same package name and identical bytes. | If one source location is required per name, the origin is ambiguous. Two differently named packages can instead conflict by both claiming the exclusive host role. |
| D3 | Two discovery records name the same service factory. | A rule may combine a source marker and an installed declaration only when they identify the same factory at the expected origin. A rule rejecting repeated installed registrations can reject two identical entries. Count candidates under the actual discovery rule. |
| D4 | The intended files are on disk. | A running session may still hold objects from another origin. Earlier automatic discovery can also have fixed a choice before explicit selection. |
| D5 | The catalog contains all expected operations. | Open a table requiring a classification resource. Removing both a resource family and its inventory can leave every surviving file consistent. A separately retained inventory detects the omission. |
| D6 | An activation check fails. | Determine whether the binding was already recorded. A new search path cannot demonstrate that earlier objects have gone away. A fresh session can start a new selection while old work remains outstanding. |

A small comparison separates packaging from service behavior. Start with a statistical reader. Independently include or omit an analysis package and a technical provider package. That gives four compositions. Compare each in one shared source location and in separate source locations. The eight cases include repeated controls when nothing extra is present. For each, the informative observations are the selected origin, resources actually opened and first operation of each intended client. A nested source tree and an installed distribution each add a distinct discovery question.

An **interface generation** describes a set of calling conventions. Agreement on that generation can still leave a required capability absent. The capability to fetch a table can exist without any operation for deciding its business use. A valid capability paired with an invalid selection policy is a third failure. Conflating these failures with optional absence turns a defective configuration into an apparently deliberate choice.

## 4. Selection, trust and permission

Consider a consumer requiring a reader for a specified collection through an approved route. A binding associates a provider with its role and resource scope. In one possible selection rule, the consumer first filters offers by role and any specified provider and scope. Exactly one match is required. Only then does the consumer check readiness, declared guarantees and actual operations.

| Case | Offers or restriction | Consequence under this rule |
| --- | --- | --- |
| S1 | Two matching readers, one ready and one unavailable | The selection is ambiguous. Choosing whichever is healthy would make identity depend on transient health. |
| S2 | One degraded offer can still read retained issues but cannot fetch updates | The historical use may survive if the required guarantees and operation remain. A freshness claim needs separate evidence. |
| S3 | The provider claims the approved route but offers only whole-object reads | A consumer requiring bounded streaming still lacks its operation. |
| S4 | The enclosing session requires the approved route and the caller also requires streaming | Both conditions apply. Two incompatible fixed choices for the same provider leave no admissible choice. |

A policy that filters by readiness first can improve availability where candidates are interchangeable for the entire use and the choice is delegated. A local default can similarly serve an omitted optional role. Neither argument permits bypassing a disabled operation, a required external role, a fixed selection or a missing guarantee. A dated local copy may still answer a deliberately narrower question if its age and permitted use are clear.

**Trust** concerns which claims or actions the consumer is willing to rely on, for what purpose, on whose authority and for how long. A provider's own declaration is evidence of what it offers. Evaluating a failure guarantee requires evidence of behavior under that failure. A wrapper that restricts method names can guide a cooperating adapter. It cannot establish that arbitrary code sharing the process lacks other access to the data.

**Permission** concerns this actor, operation, resource and moment. Suppose a grant permits one actor to read up to eight bytes per request from object X at revision 4. Eight fits. Nine exceeds the limit. One byte at revision 5, or for another actor, is outside the grant. Access to X supplies no right to enumerate its directory, replace X or disclose it to another reader. Two eight-byte requests illustrate why a per-request bound alone cannot prove a cumulative allowance. The later request still needs valid authority.

## 5. Resource lifetime and the cost of a substitute

A consumer can borrow a reader from its caller or acquire one for the session. Under a loan, returning the reader ends the borrower's use. Closing the underlying resource could interrupt another user. If a session owns the resource and promises to close it after the last loan, a borrower that never releases it can prevent completion. An error during close can leave cleanup uncertain after a valid answer. None of those observations settles a write the reader may have initiated earlier.

One session can share a single selected instance across callers while a second role fails on first use. A later session can obtain a different instance for the same collection. Scope identity by itself establishes neither continued possession of a handle nor custody of past receipts.

Consider a 64 MiB input and a 1 MiB limit on live input buffers. A reader retaining the whole input at once exceeds the bound by 63 MiB. A reader that consumes and releases one 1 MiB block before requesting the next can fit that particular bound in 64 steps. This says nothing about total memory if another layer retains a copy, the number of network requests, or time to the first usable answer. A consumer requiring the entire object to be verified before use may still have to wait for the last block.

A convincing comparison therefore names the use that survives. In the table example, matching material and qualifications can support a new historical read. The same comparison leaves open the cost of a much larger input, the ability to close shared resources and the fate of a transfer begun by the previous provider. Each has a different observable failure.
