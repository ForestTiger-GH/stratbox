# What a valid native table proves at the alignment boundary

Work 06 after SRC-010 O08 and SYN-009. The reader needs to distinguish validation of a native worksheet, calculation of a share, acceptance by an identified alignment port and evidence of the original occurrence. This bounded static contribution tests whether those four facts can be inferred from each other. Use S in sources/SRC-005. Paths below start at `src/stratbox/` except the test. No execution, release, operating installation, deployment pairing, current acceptance decision or historical intent is established.

## Mechanism and first discriminating check

Assume a valid non-derived native table from the workbook producer with an ordinary 64-character lowercase hexadecimal edition e, a matching series and issue and no other material wrapper.

1. `domains/russia/cbr/methods/records/workbooks.py` 75–79, 150–169 sets the edition from the first lineage item and the origin to the seven-character scheme prefix followed by e. Its verifier at 200–221 checks the edition against the source metadata, that exact prefixed origin and further properties. Holding the prefix is necessary here. It cannot alone prove the other conditions.
2. `shared/data/datasets/statistical.py` 101–138, 190–207 provides the source and issue separately from the table's source uses. It produces no source uses if the origin length differs from 64 or any character is outside the lowercase hexadecimal alphabet. The 71-character representation fails both conditions. This is a distinction between the internal consistency of the native object and the evidence it exposes for a further use.
3. `actions/commands/observations/align.py` 14–38 declares a dataset input permitting this table type and asks for identified inputs and outputs. `actions/preparation/binding.py` 45–51, 83–113, 150–174 binds source requirements when a series record is supplied. Include this premise. A definition or capability declaration by itself is insufficient evidence of the effective port.
4. `actions/model/contracts.py` 239–246 checks the port type and then the source. Lines 77–145 distinguish wrapper evidence, mismatched source, issue and an optional requirement. For this plain table, `shared/data/materials/attribution.py` 90–97, 116–162 gives no material semantics. The source-use property exists even when empty. With matching source and issue, an identified requirement and no earlier error, the missing match reaches `source.qualified_use_required`. The catalog meaning in `shared/errors/definitions/source.py` 45 fits that narrower conclusion.
5. The point of refusal depends on the route. `actions/preparation/compilation.py` 183–202 and 263 validates a direct supplied value when no binding requires restoration. A producer reference can defer checking. For an input guard, `core/execution/graph/engine.py` 194–212 resolves, where needed restores, then validates and can block the dependent task. For outputs, `core/execution/acceptance/engine.py` 92–106 and `validation.py` in the same directory 4–10 apply the port validation separately. No statement here identifies one of these as the first failure for every high-level route.

## Counterexamples and status

| Change | Consequence under those premises |
| --- | --- |
| Supply the bare e | The source-use representation test could now pass for a non-derived table. The original workbook check on the unchanged edition would fail. No permission to rewrite evidence follows. |
| Change the issue but preserve the origin | A conflicting issue can fail earlier. A diagnostic about a missing qualifying use cannot by itself identify the origin mismatch. |
| Use an optional requirement | The empty-use exception under optional attribution does not settle the identified alignment question. |
| Compute a number directly | Equal quantities after a direct method call do not establish the bound input, managed acceptance or permitted release. |
| Reopen the unchanged member or retry with more capacity | The unchanged predicates yield the same mismatch. A separately justified reconstruction of evidence would change the premise and require its own checks. |

At S, `tests/integration/standard_routes/test_cbr_worksheet_goals.py` 69–122 asks for 0.1 and an unavailable second share, exercises direct bound-method calls and expects the restored combined managed request to succeed. Its local helper invokes the resolved method, which does not by itself exercise the full managed admission path. A separate assertion at 204–218 expects a valid principal to survive damage to the other sheet. These expectations are evidence of different test questions. IN-0093 166–188 reports success for one goal and failure for alignment on its earlier cut. The static contradiction explains a sufficient condition for that outcome. It does not prove that the entire test would fail in precisely that way at S.

A consumer who sees a valid stored member therefore still needs the actual goal outcome, relevant series, effective issue, control status and exact qualification finding. A successful sibling cannot supply the missing evidence. Withhold an unconditional claim of successful cold alignment. Preservation of the earlier evidence is compatible with investigating a corrected interpretation. Any change to policy, representation, producer, source requirement, material resolution or binding order reopens this contribution.

The affected current-use reader belongs to the statistical records and alignment route in Work 15. Check the actual consumer path and alternate materials there. Keep the pending operating claim separate from the scientific distinction and from decisions about a future contract. This study proposes no implementation or migration.
