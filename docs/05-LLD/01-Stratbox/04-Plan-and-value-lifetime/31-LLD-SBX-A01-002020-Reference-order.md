# LLD-SBX-A01-002020 · Reference resolution and circular definitions

**Returning to a definition still being resolved creates a cycle. Using an already settled term twice can be valid.** This proposed [reference decision](../../../02-What/01-Stratbox/03-Operation-contracts/22-Expressions-quantities-and-operand-roles.md#1-which-expressions-may-i-use) fixes [which names and uses](../../../03-How/01-Stratbox/04-Integration-and-calculation/43-Checking-a-personal-expression.md) belong to each requested output.

[Direct dependencies](32-Reference-order-dependencies.md#lld-sbx-a01-002020) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000120#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000120m01) · [R02](#lld-sbx-a01-002020r02). Identifies circular references separately from repeated complete terms.
- Contributes [ARC-SBX-A01-000160#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000160m01) · [R01](#lld-sbx-a01-002020r01). Expands the finite roles of a named composite operation.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R03](#lld-sbx-a01-002020r03). Verifies actual observation identity and correspondence for every use.

## Contents

1. Establish the reachable positions.
2. Resolve a finite order.
3. Preserve all uses of a shared term.
4. Report the affected outputs.

## 1. Establish the names

### LLD-SBX-A01-002020#I01

**FIXED.** The indicator owner resolves every reachable name in the frozen scope. A definition, an occurrence referring to it and a concrete observation bound to that occurrence each have their own identity.

### LLD-SBX-A01-002020#R01

Index the declared names by exact scope and spelling. Retain all candidates, including duplicate declarations. Resolve the requested roots in their declared order and each expression in its original left-to-right occurrence order. Require one eligible definition for each reachable name, fixing owner, revision, ordered parameters, requested position, applicable edition and output role. Keep a missing declaration, competing definitions and an unavailable operand distinct. A declaration hidden from the caller cannot be disclosed by a more specific diagnostic than permitted.

Keep the accepted table finite. A reference can select only an already declared position. A rule generating a new period or another parameterized name on every visit cannot extend this table while it is being traversed. Require a separately authorized [finite repeat rule](15-LLD-SBX-A01-000230-Obligation-expansion.md#lld-sbx-a01-000230r04) for iteration. A formula claiming eventual convergence supplies no such authority.

## 2. Establish termination

### LLD-SBX-A01-002020#R02

For each resolved position keep unseen, active or finished state local to this inspection. The finished state includes its outcome. Enter an unseen position once, mark active and place it on an ordered path with the next reference to inspect. Before descending, record the source span, referenced position and ordinal. A finished target returns its stored finding and a fresh use association. An active target identifies a return to a pending position. Record the path segment from that position through the closing reference. Mark that cycle unusable. Continue inspecting independent branches within the budget.

When all required uses of a position have been inspected, remove it from the path and mark it finished. Require valid predecessors before declaring the position usable. Propagate each missing, ambiguous or cyclic dependency to the roots requiring it, retaining the actual reason. Where overlapping cycles require complete membership, group mutually reachable positions using the forward and reverse relations. A multi-position group or a self-reference prevents this finite evaluation. A downstream blocked consumer need not itself be cyclic.

## 3. Preserve occurrence obligations

### LLD-SBX-A01-002020#R03

For each selected root and bound occurrence retain the exact parent, ordinal, definition revision, applicable controls and eligible [observation identity](03-LLD-SBX-A01-000130-Operand-correspondence.md#lld-sbx-a01-000130r03). Derive reverse uses from those same relationships. A shared definition can support many positions, each with its own economic restrictions. Reuse an established answer only with identical effective meaning, admissible evidence and permitted sharing for that use. Keep the two occurrences even when a value is calculated once.

For n positions and e direct references an indexed traversal records n states and e associations and takes order n + e visits. Avoid copying all expanded paths. For complete cycle classification traverse the reversed links in decreasing finish order of a full forward depth-first traversal, allowing only as yet unassigned positions in each reverse visit. Keep malformed or unresolved edges outside any proof of successful order.

### LLD-SBX-A01-002020#R04

**BOUNDED_OPEN.** Validate selected outputs or the whole declared collection for an expressly requested collection review. An invalid unreachable draft cannot be cited as reviewed merely because one selected output passed. Check name, edge, depth, time, storage and diagnostic limits. Preserve incomplete scope on interruption. Reuse no active state as a successful result on retry. A change to a declaration, selection or permission reopens the dependent positions under the new basis.

## 4. Distinguish shared and circular terms

### LLD-SBX-A01-002020#V01

Let p use x and y, q use p twice and r use p and q. With distinct resolved inputs the three expressions are finite. A visit from r to p followed by another through q is a finished reuse. Counting one use of p in q would change the expression.

### LLD-SBX-A01-002020#V02

Make p depend on q while q still requires p. A return to p is a cycle and r is blocked. A separately requested sum of x and y can survive. Add a second declaration of x and that sum instead fails at the ambiguous reference.
