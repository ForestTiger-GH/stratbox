# From an observable commitment to a verified mechanism

## 1. Establish the expected set before counting designs

Bind the exact reviewed WHAT, HOW, Architecture and applicable decisions, constraints and configurations. Per scope identify the intended downstream consumer, protected outcomes, permitted reliance and what evidence can challenge the choice. Maintain a distinct list of expected decisions and interactions independently of the files written.

1. Traverse target obligations, prohibitions, supported combinations, acceptance conditions and qualities into realization, use, operation, diagnosis, correction, withdrawal and recovery mechanisms.
2. Start again from the units that decide, invoke, observe, persist and enforce. Inspect interface promises, data lifetimes, transactions, side effects, resource budgets, authority changes, bypasses, exceptional paths and external dependencies. Include mechanisms with no dedicated heading.
3. Reconcile both directions. Assign a design or specific gap to every expected mechanism, material variant and interaction. Group equivalent cases only with a reason and a case that would break that equivalence. Account separately for local evidence, inherited constraints, candidate choices and outstanding authority. Derive acceptance cases before inspecting the proposed answer.

The functional behavior belongs in HOW. Architecture supplies the actual boundaries, dependencies, elements, ports and deployment responsibilities. LLD resolves decisions inside those boundaries. A missing obligation returns to WHAT, a new governing procedure to HOW and a missing participant to Architecture. A substantive scientific doubt returns to its grounds. Recheck the affected consumers.

## 2. Make each consequential decision reproducible

For a distinguishing input and starting state, two implementers should be able to predict the same protected answer without reconstructing the research or filling in a major missing choice. State precisely which alternatives remain harmless.

| Concern | What the design must settle when material |
| --- | --- |
| Invocation | Trigger, participant, identity and scope, valid and forbidden calls, prerequisites, rights, configuration, defaults, refusal and safe retry. |
| Meaning | Objects, units, references, values, missingness, ordering, clocks, revision identity, precision, serialization and compatibility. Separate economic, in-memory, transport and stored meaning. |
| Procedure | Actual comparisons, selection rules, tie handling, validation order, branches, state transitions, convergence or stopping condition, resources, bounds and expected cost. Give formulas, decision tables or pseudocode where prose admits two outcomes. |
| Commit | Authoritative fact, read and write scopes, conflict rule, last effective guard, isolation, atomic boundary, durable record and visibility. Identify which effects remain external. |
| Failure | Cancellation before and after commitment, partial results, concurrent change, lost acknowledgement, duplicate delivery, unknown outcome, restart, delayed actor and recovery. Identify who can resolve uncertainty and which action is unsafe. |
| Verification | Precondition, stimulus, expected observation, prohibited effect, evidence owner, independent oracle and an alternative that would fail the check. Separate a proposed check from executed evidence. |
| Alternatives | Compare plausible choices under the same burden. Retain the deciding reason, unacceptable consequence, cost and reopening trigger. |

Classify choices as `FIXED` within a named decision or candidate, `BOUNDED_OPEN` with permitted range, selecting owner and invariant check, or `UNRESOLVED_BLOCKING` with affected use and remedy. If two apparently lawful choices differ on a protected outcome, their difference still needs resolution. At external boundaries specify observable requirements and safe failure. Do not design private internals.

Precise fields, signatures, schema constraints, examples and algorithms belong here when they determine interoperability or correctness. Stop before binding every source declaration, repository file, class member, build step or construction sequence. No parallel code design, generated stubs or masquerading implementation. Architectural views can identify a package without mandating all its source files.

## 3. Addresses and formal dependencies

Use one allocation ledger under `decisions/` when the first identity is assigned. Record kind, namespace, series, issued or reserved ranges, responsible editor, retirement and explicit succession. Bind the applicable revision and configuration separately. Preserve adequate existing identities after checking their scope. Reading order, titles and navigation never grant identity.

- Use `ARC-<space>-<series>-<number>` and `LLD-<space>-<series>-<number>`. The program uses space `SBX` with series `A01` upward per kind, independent of subject and reading order. Use an uppercase letter and two digits for each series, a six-digit nonzero number and stable local member keys such as `#P01`, `#R02`, `#I01` and `#V01`. Reserve disjoint ranges before overlapping work. Never reuse a retired key.
- Example only, without allocation, `02-LLD-SBX-A01-000010-Forecast-revision-comparison.md` carries a local index, stable identity and topic. Show the code and title at the definition. A shared architecture view can define multiple elements. Keep one definition per address and one owner per decision. Link actual Markdown anchors. A member key in prose alone need not create a valid anchor.
- Keep the condition, decision, owner, invariant and discriminating check in the mechanism. **Put formal dependency mappings in separate files even for a single row**, including direct Architecture allocations. Link each mechanism to its exact records in its own published technical family. A file such as `03-Revision-dependencies.md` can serve multiple designs with individually addressable sections. Never send readers to working records for a required dependency.
- Use one consumer-owned fact per meaning, with `From`, `To`, `Relation` and, where needed, `When`. Identify consumer member, target member, role, force and exact applicability. Distinguish obligation, permitted alternative, prohibition, verification and navigation. Use full codes by default. Give direct edges to the deciding, storing, calling and enforcing elements or relevant ports. A linked neighbor does not prove a direct link.
- Group rows only when every pair shares the same semantics. Expand to verify the Cartesian product. Avoid inherited ranges, wildcards, implied pairwise lists and unstated assumptions. Rules and checks already expressed together are authoritative where declared. Do not maintain a second editable copy. Derive reverse and transitive views from actual records and defining facts.
- Before bulk design estimate dependency volume and lookup tasks. Partition by consumer and stable subject. Define the partition index, data fields, condition evaluation, reverse traversal, cycle handling, update protocol, stale-index fallback and validation before the graph becomes large. If richer storage becomes necessary, preserve equivalent expanded facts and ordinary reading without running a program. No new runtime or external service is needed.

## 4. Composition and verdict

Trace every material path through both ends of each exchange under the same assumptions. Compare units, admissible value and state domains, authority, timing, protocol behavior, resources, retries and evidence. Challenge shared work, cancellation, restored old state, replacement of providers, clients on different revisions and simultaneous operations. Include one adverse case per distinct failure boundary. Show where the aggregate invariant is enforced.

Reconstruct the expected mechanisms and edges independently of the submitted set. Test a valid but incorrect port, a missing direct edge still reachable indirectly, an outdated reverse view, an unexpected grouped pair and a variant with a narrower grant. Verify full-code resolution, case and path collisions, anchor targets, uniqueness, prohibited uses and member-level change impact on one revision. After any split or relocation, repair affected references together and record explicit succession. Preserve stable addresses when only the location changes.

Produce a reconciled whole and submit that exact revision for a separate verification. The reviewer must test the complete declared population, coverage, composition, factual premises and design freedom. Sampling may vary additional challenge depth only. Report omissions, contradictions, unverified assumptions, external limits and evidence of independence. Record the verdict separately from repair and from the decision to rely on the result for documentation.
