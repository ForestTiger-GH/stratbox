# Wave III qualification work

This route owns the State & Evidence release qualification record, requirement
traceability, reviewed regression-test dispositions and captured raw evidence.
The [qualification record](qualification.md) states the current decision and its
limits. The [acceptance matrix](acceptance-matrix.md) and [stage gates](stage-gates.md)
map it to executed checks. [Final decisions](final-decision.json),
[step decisions](step-decisions.json) and [traceability](traceability.json) preserve
the exact evidence roles, node IDs, hashes and scope.

Keep baseline, development and frozen-release captures separate. A static test
mapping or a preliminary passing run does not close a final-tree gate. Refresh
the work records with `refresh_traceability.py --evidence <capture-directory>`
after checking that the input files are complete. This command records evidence
and preserves the open qualification status; it never runs tests or approves a
release. After a trace refresh, run `finalize_qualification.py --evidence
<capture-directory>` to restore the explicit completed-evidence decisions.
It verifies capture identity and the narrow 03→04 test-only bridge, and leaves
unfinished roles pending. Its final acceptance flag requires the complete paired
matrix, the independent performance-cost review and an exact final main-tree
match. The release owner supplies that flag only after reviewing the complete
criteria and measured costs. It never erases a regression threshold flag.

`qualification-working-history.md` is a superseded working narrative. Original
failures, earlier freeze captures and refused million-row mapping entrances stay
preserved in the evidence inventory; they are not the current release decision.

[Final local publication checks](evidence/development/publication-checks-final-04.json)
passed release integrity, internal imports, README links and pinned-source links
on the unchanged qualified main tree. Their [capture](evidence/development/publication-checks-final-04.capture.json)
and [compressed log](evidence/development/publication-checks-final-04.log.gz) retain
the exact command results and source identity.
