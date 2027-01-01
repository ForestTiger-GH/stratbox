# Which effects could a request actually have?

Work 05 and 06 under DEC-397. Same scope as SRC-347. Distinguish the definition owner, the branch considered, the caller's exact selection and a completed external effect. Reconstruct the conservative call relation at P18.11–21,72–110 without loading the product.

## 1. Recover the edges

Use every standard owner in SRC-347. Form D from distinct Call and MapCall targets in the authored body, following repeats and alternatives. Resolve literal IDs and imported .id names. Include the nested wave at P225, the constructed steps at P335, the default invocations of the step helpers at P301,330 and P245 via P213, the initial single steps at P244,296,300 and the five decoder substitutions of P214.136–145. P300 uses only its read step initially. Include both invocations of P247.9–22. A collector has no child action. Neither the generated graph of a recipe nor a required-call list is itself the authored body.

Form M separately from possible_calls. Resolve imported action constants, P403.10–28 with its sixteen alternatives, the nine scenarios in P11 and 111 commands in P270. There are 28 recipe references and 27 nonempty M sets. P328 declares a recipe with two authored calls and no extra list. P259 and P422 show why taking M alone can lose a declared call. Take A as the union per root. Compute the transitive closure by repeatedly adding destinations through each intermediate in turn. Remove each root from its own result after traversal.

| Starting kind | D pairs | M pairs | A pairs | D transitive | A transitive |
| --- | ---: | ---: | ---: | ---: | ---: |
| Command | 0 | 0 | 0 | 0 | 0 |
| Operation | 135 | 196 | 296 | 154 | 353 |
| Scenario | 7 | 36 | 41 | 23 | 153 |
| Cascade | 3 | 12 | 14 | 12 | 215 |
| Total | 145 | 244 | 351 | 189 | 721 |

Of the 296 edges from operations, 280 lead to commands and 16 to other operations. All scenario edges lead to operations and all cascade edges to scenarios. The three cascades reach 6, 93 and 116 distinct descendants for marts.build, sources.refresh and analysis.release. Only the two generic and archive extraction owners P288,285 reach themselves. Their 22 destinations each before removal count the root too. P283.25–80 distinguishes the tables entrance from format dispatch. For generic archive recursion compare current depth with a limit defaulting to one and capped at eight. At the limit remove archive alternatives or reject explicit nesting. A mapped child drops the outer format. P345.210–221 separately checks expansion ancestry. See T2.1–73 and T29.129–162. Neither a static cycle nor a finite manifest proves an unbounded run.

## 2. Compare the conservative obligations

Read effects, required and optional provider tuples at every command, including defaults of P33.46–60. Include the root and all descendants under A. Union each kind separately and subtract required providers from optional ones for each root. Count distinct pairs of root and label. In parentheses count roots with a nonempty result.

| Starting kind | Effects | Required providers | Remaining optional providers |
| --- | ---: | ---: | ---: |
| Command | 27 (24) | 49 (43) | 20 (17) |
| Operation | 43 (24) | 68 (40) | 20 (16) |
| Scenario | 10 (7) | 15 (7) | 5 (4) |
| Cascade | 8 (2) | 12 (2) | 4 (2) |

With only D the effect column would have 27,26,3,0 pairs. Twelve roots gain at least one label through the enlarged relation. Eight would appear effect-free with D alone. At the other extreme P270 alone names all commands, including seventeen otherwise lacking incoming action edges. It brings all twelve effect labels, fifteen required provider names and two remaining optional names into one conservative scope. P274.11–110 requires matching assessment and request counts through 100 decisions. Fulfilled work can use accepted evidence with no command. A blocked decision, conflict, unsuitable result port, invalid dependency or path longer than twelve can stop construction. A collection of earlier outputs can add a separate graph node, as can the final collection. The 1,201 node bound therefore cannot be inferred merely from 100 times twelve plus one. Check P18.23–52 and P351.71–110 before claiming fit.

Four settlement-only declarations P44,74,110,156 carry effects too. They deal with a previous uncertainty. A label alone gives neither authority to create another occurrence nor proof one happened. P18 takes maxima for resource dimensions and bounds. These values cannot stand for total cost, peak simultaneous consumption or actual elapsed time. Retain the current guides on measurement and recipient inquiry.

## 3. A search match that cannot authorize a write

P29.26–85,252–264,311–317 attaches the contract effects to general and bound variants. The effect facet is drawn from those effects. P247.9–22 builds the watch and collect cases with state, source check and record. P253.70–89 allows a possible storage effect via acquisition. See the destination choices at P252.14–82 and P218.11–31. Both parent operations thus expose storage.write through the static closure. Their own cases at P247 allow only network.read and publication.record. The source-check inputs on this path carry baseline and optionally query, with no destination. No permission for storage.write follows from the static match.

P1647.572–610 offers only a subset of the advanced filters. For an effect use the transition index on the actual snapshot. It intersects variant positions, then projects entries. T20.71–121,169–204 distinguishes impossible input and output combinations, physical evidence versus readables, exact source and profile, and static availability versus live evidence. Grouping by action before the intersection would invent matches. Applying the correct intersection still leaves the effect limitation above.

P356.126–179 tests facts and requires one fit. A nested direct alternative on an inherited target has limited fallback under lines 162–171. It creates no managed binding to that target. Lines 188–237 check required calls, outputs and active cut. Lines 246–325 take the union of possible branch effects, retain common methods and require common checks and rules for a dispatch. An explicit allowed list rejects excess. Dataset and assessment must have the proper validator witness when required. An absent allowed list is distinct from an explicitly empty one. P351.71–110 keeps recipe changes within the declaration. Compare T7.86–177, T10.37–61, T20.134–221, T22.31–47, T26.30–95 and T29.43–145 for independent failure questions. A refused output after a confirmed write must preserve the evidence of that write.

P1654.318–379,461–476,542–553 and P1647.517–523. Read the authored possible_calls separately from contract.direct_calls and contract.possible_calls. The first is M, the second D and the last the descendants under A. The prepared view recursively treats conditional commands, templates and alternatives as possible. An unconditional command on the main path contributes a selected label. The same label can occur in both. The view expressly leaves actual effects unobserved. Git comparison of actions, core, domains, SDK and shared trees against 8dd5bc5f gives no difference. This preserves applicability to the original guide. The three changed tests are accounted for separately at sources/SRC-049.

No selection counts here establish how often a branch runs. Reopen for a new constructor, alias, overlay, dynamic target, recursion control, provider policy or evidence of an actual effect.
