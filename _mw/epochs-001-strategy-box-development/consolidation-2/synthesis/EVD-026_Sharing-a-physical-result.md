# Which operations can share a physical result?

At SRC-024, tree 1fbb062c404b6fd409d02fa60c7cd43e7c97f9e6 under src/stratbox. Work 05 for SYN-129. Starting from the 111 standard commands in synthesis/EVD-024, trace every authored reuse option and the reverse path from the running and completed work indexes. Include specialized binding and the first place that can refuse a candidate. Exclude the separate Space decision to reuse a previously saved product, custom installations and actual provider behaviour. Compare the three exceptional declarations with controls. Work 06 follows the physical result to the next admission. A single supported counterexample defeats reuse by action name.

## 1. What does the caller see?

Use actions as A, core/execution as E. Inspect the DEFINITION calls under A/commands without imports. Of the 110 calls to C, 105 take the default at _contracts.py 46–62. The direct CommandDefinition for archive/select.py 6–13 also uses the default under A/model/definitions.py 97–123. Two further contracts explicitly use the same inactive policy. In request/prepare.py 18 the observation travels with the request. In dbf/decode.py 18 encoding can depend on the material. Thus 108 of the 111 declarations lack permission to share physical work. This count precedes specialization.

| Exception | What the author permits | What can still differ |
| --- | --- | --- |
| command.material.fetch, material/fetch.py 13–44 | Join a live observation of a network read | Observation, placement, retained representation, transport protocol |
| command.json.decode, json/decode.py 10–28 | Deterministic work including possible completed reuse under a parser revision | Physical input, carrier access, character set, parser limits |
| command.calculate.formula, calculate/formula.py 10–23 | Deterministic work including possible completed reuse under an arithmetic revision | Data, settings, accepted basis, method or arithmetic revision |

A/model/reuse.py 8–73. In order deterministic, shareable, completed, observation-scoped, the valid patterns among sixteen are 0000, 1000, 1100, 1110, 0101. Each has three mutation modes. Exclusive removes all five from live sharing. With the other two modes four further cases are inactive, two can share deterministic work only in flight, two also allow completed work and two join observations. The command check excludes settlement and restricts effects of eligible commands to observation reads or receives. See A/plan/models.py 124–159 for the bound check.

At sdk/machine.py 344–354 the description projects the definition. A/preparation/binding.py 116–172 uses a specification's policy or a fresh default on the specialized path, preserving an exclusive declaration. It also collects provider requirements and unresolved scientific limitations. The declared settings in a full response still cannot certify the eventual bound route.

## 2. Can both inputs share one invocation?

E/work/reuse.py 10–30 and owner.py 45–64. Even optional participation by the secrets role, unresolved scientific limitations, no explicit work dependencies, an inappropriate observation output or predicates outside the inspected forms exclude a key. An empty dependency tuple is distinct from an absent declaration. Interpreter limits enter the activation check. On detecting drift this owner drops its active lookup index and evicts cached entries. That change does not establish that the work already running was cancelled.

E/work/basis.py 16–105,107–212. Compare command, bound method, invocation shape, ordered inputs and parameters, settings, target, acceptance, dependencies, build, catalogue, runtime activation, providers and interpreter. Omission from the physical comparison is conditional. For example a decoder can ignore the issue label in a neutral projection. Access to retained material still depends on the provider, scope, location, guarantee, effect and accepted value. Staged material carries a session and stage. A qualified handler can bring logical identity back into the comparison. A missing dependency or unsupported identity can leave no key.

Hold the HTTP request and the operation ID fixed. A buffered request with observation freshness, suitable transport identity, protocol and no retained input passes the initial transport checks. An otherwise equivalent staged request fails them. Even on the buffered path a missing explicit observation identifier introduces the run identifier into the key. Holding the run fixed does not establish that the two calls overlap.

## 3. What happened to the candidate?

E/coordinator/engine.py 1278–1356. A preliminary hit can avoid a resource wait. Input reliance still has its own admission which can fail or release the condition. A subsequent lookup can obtain an eligible cached completion, join active work, wait or need a fresh handoff. E/work/owner.py 146–159,255–306,343–378 checks the actual generation. A finished future is removed from the join index. If the read completes between the two lookups, an observation cannot switch to completed reuse. A second request can therefore need new work even after the preliminary hit.

E/coordinator/engine.py 726–825 and E/work/owner.py 380–405. The physical observation, candidate and selected outcome have different lifetimes. Caching checks the producer's successful candidate without findings and an intact journal, among other conditions. Selection can separately account for cancellation and commitment can remain uncertain. The cache guard also needs uninterrupted demand, a completion, no persistent authority read, no referenced values in the checked graph and sufficient retention budget. At equal budget the size comparison alone permits retention. A byte more prevents it. Cache eligibility cannot establish the consuming task's acceptance, a durable publication or the right to repeat an effect.

Stop at those distinctions. This is static control and data flow plus a truth table, without scheduling, running a handler, timing a race or asserting its frequency. Return user-facing questions about inspecting actual work to the current guide owner and retain semantic substitution in SYN-129.
