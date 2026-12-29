# Territorial naming rules

`normalize_region_label()` builds a comparison key. `RegionNameResolver` applies
reviewed rules with source, date, subject-kind, source-code and perimeter context.
A naming match preserves those qualifications; it does not establish an
unreviewed territorial or aggregation crosswalk.

[Rule loading](registry.py) verifies packaged inputs.
[Resolution](resolver.py) handles exact, alias, unmatched, ambiguous and
out-of-scope outcomes. Domain parsers retain their own source row identities.

See [the geography interpretation contract](../../../../../docs_old/2.0/current-how/geography-name-resolution.md).

## Regional reporting

Use the [reporting profile](regional.py) to align source rows with a workbook,
produce map labels, or review unfamiliar geography. The ordered `ROWS` include
distinct perimeters for the two oblast totals. `row_id` identifies one display
slot. `geo_id` alone may cover more than one slot. The `map_0105a` flag selects
the disjoint part of that one source layout. A display parent describes grouping
in the current workbook. Use dated territory membership for historical sums.

```python
from datetime import date

from stratbox.shared.reference.geography import (
    ROWS, format_regions, order_regions, replace_regions, resolve_regions,
    review_region_aliases,
)

labels = ["г. Москва", "Московская область", None]
matches = resolve_regions(labels, source="fns.sme", code=["77", "50", ""],
                          as_of=date(2026, 12, 10))
short = format_regions(matches, "short")
issues = review_region_aliases(matches)
full = replace_regions(labels, strict=True)
grid = order_regions(labels[:2], [12, 0])
```

Call `resolve_region` for one diagnostic or `resolve_row` for a qualified key.
Each context argument accepts either a scalar or a positionally aligned column
in batch calls. Source codes are text, including leading zeros. A bare FNS code
can identify a label only in a listed dated example. A supplied code is checked
against the source and label. Keep the declared release date distinct from the
reporting date. Confirm the publisher's row structure before setting a role such
as `rf_total`, `inclusive`, `exclusive`, `region` or `federal_district`.

Lists, tuples and pandas Series retain their order, duplicates and missing data.
Series retain the original index and name. Forms include `full`, `short`, `raw`,
`geo_id`, `row_id` and `code`. Unresolved names retain the input text in display
modes. Strict mode reports every failing position in `RegionalResolutionError.issues`.
The ordered grid rejects duplicate keys and leaves absent values empty.

`registry_bytes()` returns the verified JSON payload. Pin its `registry_digest()`
alongside the source edition for replay. New variants belong in the packaged
registry with evidence, source restrictions and a fresh manifest digest.
Review groups are suggestions only.
