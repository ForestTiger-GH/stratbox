# Converting calendar periods

Use `operation.timeseries.aggregate` for one numerical series with a fixed
subject, unit, currency, perimeter and revision policy. Resolve revisions and
assign observations to their economic periods before conversion. A release
dated on the first day of a month can describe the preceding month. Only
the source interpreter can establish that relationship.

```python
from stratbox.sdk import PeriodConversion, StrategyBox, TimeSeries

series = TimeSeries(
    {"metric": "issued", "subject": "RU", "currency": "RUB"},
    tuple(f"2020-{month:02}" for month in range(1, 13)),
    tuple(range(1, 13)), "million_rubles", "monthly", "flow",
)
with StrategyBox() as box:
    result = box.invoke("operation.timeseries.aggregate", inputs={
        "series": series, "conversion": PeriodConversion("quarterly", "sum"),
    })
    quarters = result.output("series")
    assert quarters.values == (6, 15, 24, 33)
    print(result.output("periods")[1].inputs)
```

The same conversion runs as `command.timeseries.aggregate` inside a larger
plan. Dates in the output are actual closing dates. Inputs accept calendar
end dates, ISO end dates and labels such as `2020-03`, `2020-Q1` and `2020`
at their own frequency. Values are integers, finite decimals or missing.
Two labels that resolve to the same period are a conflict. Output includes
the selected source identity, conversion, unit, coordinates, source references
and a per-period list of operands and gaps. An incomplete history cannot turn
into a complete assessment through conversion.

| Rule | Input measure | Meaning |
|---|---|---|
| `sum` | `flow` | Add all component months or quarters. Any missing component leaves the result blank. |
| `end` | `stock`, `as_of`, `rate_as_of` | Require the exact final observation. Earlier observations cannot replace it. |
| `direct` | Any declared measure | Retain a published value at its native frequency. |
| `ratio` | `ratio`, `index`, `rate` | Require the original comparison interval. A December index cannot stand for an annual index. |
| `year_to_date` | `flow_ytd`, `index_ytd`, `ratio_ytd` | Use the full calendar year ending in December, retaining its comparison basis. |
| `difference` | `flow_ytd` | Subtract the preceding closing cumulative total within the year. January resets the base. Both totals must belong to the same methodology and revision basis. |

Use `first` and `last` on `PeriodConversion` for explicit target closing
dates. By default the calendar includes only target ends within the observed
range. Bounds select output dates. Operands can come from before the first
visible column. An open final quarter is omitted by default. Supplying its
end explicitly exposes a gap. A published zero remains a number.

The [regional mart](regional-mart.md) uses the same calendar and rule
implementation directly inside its streaming matrix operation. No nested
executor is needed for individual cells.
