# Ministry of Finance statistics

The [domain catalog](domain.py) assembles independent [series](series/),
[calculation](calculations/) and [product](products/) declarations.
[Common facts](common/) own publication rules, fiscal periods and reviewed row
semantics. [Methods](methods/) separate publication access, table selection,
interpretation, validation and alignment.

Each definition keeps publication dates, stock dates and measured intervals
separate. Numerical profiles require explicit compatible operands. The reviewed
fund closing-balance rows retain their stock meaning.

See [fiscal data interpretation](../../../../../docs_old/2.0/current-how/minfin-data-route.md)
and [command bindings](../../../../../docs_old/2.0/current-how/minfin-action-migration.md).
