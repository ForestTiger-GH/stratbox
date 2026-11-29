# Output acceptance and execution completion

A named output becomes available only after its actual type, source context and semantic predicates pass. Composite output guards preserve additional result promises before downstream consumption. Required checks and effect obligations determine enclosing completion; a useful output does not prove that its whole scenario completed.

Terminal outcomes preserve failed, cancelled, partial and unknown work. An unconfirmed external mutation stays unknown until evidence reconciles it. Cancellation stops future admission and requests cooperative interruption; it does not undo confirmed writes.

`RunResult.close()` releases result ownership. A result that remains open counts against the service retention budget. Journal facts distinguish output acceptance, command completion, effect confirmation and run completion.

Final plan seals include output guards, logical acceptance, required checks and
effect/completion obligations. Recipes preserve authored restrictions when they
select a graph variant. Typed diagnostic occurrences retain their scope and
causes through finalization; an output or effect failure cannot be reduced to
an unrelated string code. Binding and intent identities connect those facts to
the actual selected execution.
