# Bank of Russia reporting forms and calculated records

There are eight source series under `cbr.reporting_forms.fNNN`. Extraction
returns published fields. Six reviewed models supply the financial workbook.
Two other forms support narrower, explicitly qualified calculations.

| Form | Native coordinates and amount | Meaning | Calculated table |
| --- | --- | --- | --- |
| 101 | REGN, PLAN, NUM_SC, A_P, B1 amount channel | Opening and closing stocks, debit and credit turnover, currency breakdown when disclosed | Chapter А closing total formulas |
| 102 | REGN, CODE, SIM_ITOGO or a reviewed alias | Income flows over the checked year-to-date interval | Income formulas |
| 123 | REGN, C1, C3 | Capital at the reporting date | Capital formulas |
| 134 | REGN, C1, C3 | Published reporting-date stock, explicit unit and scale | Selected positive/negative field pairs only |
| 135 | REGN, C1_3, C2_3 | Published ratio in percent | Section 3 model |
| 802 | REGN_GKO, STR, VSEGO, optional KORR columns | Consolidated group amount at the reporting date | Group balance model |
| 803 | REGN_GKO, RAZDEL, STR, KORR_P, KORR_M, VSEGO | Explicit interval, unit and scale | Net consolidation adjustment only |
| 805 | REGN_GKO or REGN, NAME_NORM or C1_3, FAKT_ZN or C2_3 | Percent with separate bank and group namespaces | Normative model |

### Managed extraction and replay

```python
from stratbox.sdk import DataSpace
from stratbox.sdk.analytical.forms.records import calculate_records, workbook_from_records
from stratbox.sdk.space.acquisition.records import records_dataset

with DataSpace.open("profile", mode="offline") as space:
    # Supply a reviewed local file or a complete DBF technical export.
    run = space.run("banking_forms", form_codes=("135",),
                    date_from="2026-04-01", date_to="2026-04-01",
                    banks=(("2000", "Selected bank"),), save_models=True)
    raw, = [r for r in run.records_refs if r.member.startswith("form-observations/")]
    model, = [r for r in run.records_refs if r.member.startswith("form-model/")]

with DataSpace.open("profile", mode="offline") as space:
    typed = records_dataset(space, model)
    workbook = workbook_from_records(space, [model])
    xlsx_bytes = workbook.data
    # Explicit recomputation from the accepted observations is also possible.
    rebuilt = calculate_records(space, raw)
    assert records_dataset(space, rebuilt).identity == typed.identity
```

By default `banking_forms` saves the source observations in the managed space.
`save_models=True` adds a separate `-form-model.csv` for each observed issue.
`save_originals=True` retains publisher material. Model records bind
the source table digest, dataset identity, exact formula resource and period.
Reading them restores a derived dataset. They are ineligible as source
observations. The independently pinned workbook route accepts one form with
one model per issue, rejects conflicting dates and uses the existing history
and rendering operations. A changed formula revision requires a matching
model environment or a deliberate recalculation. The caller chooses whether
to retain the XLSX in Wiki.

### Form 101

The [2020 B1 and N1 format](https://www.cbr.ru/vfs/credit/formats/101-20200301.PDF)
describes the account chapter, side, currency and period keys. The
[2024 disclosure](https://www.cbr.ru/Content/Document/File/158506/101-20240101.pdf)
marks several fields as withheld. The 2024 layout is the conservative default
for later issues pending review.

| Movement | Total | Rubles | Foreign currency and precious metals | Time |
| --- | --- | --- | --- | --- |
| Opening | VITG | VR | VV | Start of the bank reporting window |
| Debit | OITGA | ORA | OVA | Reporting interval |
| Credit | OITGP | ORP | OVP | Reporting interval |
| Closing | IITG | IR | IV | Reporting date |

Use the reporting period flag from the N1 register by REGN. It distinguishes
one, three and six months. Alternatively supply `period=(start, end)` with
ISO dates of a complete window ending immediately before the report date.
Conflicting assertions fail. A missing window leaves the closing stock usable
and marks omitted reported operands in the assessment. Suppressed amounts are
never inferred from placeholder zeroes. The 2024 policy permits only the
opening and closing totals. Monetary amounts use thousands of rubles. Older
depositary-plan counts have their own unit.

Only the chapter А closing total enters the balance formulas. The model
resolves the account code and asset/liability side within each bank and
reporting date. A repeated variable fails. An identical code in another
chapter cannot inflate the model. A blank physical amount, an absent bank and
a reported zero have distinct outcomes.

### Narrow calculations on 134 and 803

The [134 DBF format](https://www.cbr.ru/vfs/credit/formats/f134-20120801.pdf)
enumerates six signed pairs of conditional row codes. The
[803 DBF format](https://www.cbr.ru/vfs/credit/formats/f803-20230701.pdf)
distinguishes positive and negative consolidation adjustments and a separate
reported total. The field names alone do not establish whether the supplied
negative amounts are signed or stored as magnitudes. Verify this against the
particular release. Then call
`calculate_records(space, raw, negative_values="magnitudes")` for non-negative
amounts, or `negative_values="signed"` for non-positive negatives.
The result is a separate `-form-adjustments.csv`.

For 134 the supported roots are 104.2.2, 106.1.2, 111.1.2, 112.2.2,
203.2.2 and 207.1.2. Within each root, match U-prefixed positive and negative
siblings by bank, issue, perimeter, unit and scale. For 803 match KORR_P and
KORR_M on the same group, section, row, interval and measurement. Compute
positive amount minus the magnitude of the negative amount. A missing operand
leaves the result missing. Contradictory sign conventions and duplicate
operands fail. VSEGO remains independently reported. Neither scoped operation
certifies a complete capital or profit-and-loss model. The six-model workbook
excludes these scoped calculations.

### Verification

Run the following suites in a Python environment with the form dependencies.

- `tests/unit/macrobanks/cbr_forms/test_reviewed_measurements.py` covers the eight field sets, frequency, disclosure, duplicate accounts and sign conventions.
- `tests/unit/macrobanks/cbr_forms/test_member_roles.py` distinguishes the data member from directories and participant tables.
- `tests/integration/space/test_banking_forms_reuse.py` covers raw, technical and calculated replay including a model-only workbook.

The fixed numerical tests are synthetic. Recheck authored formulas against
approved real releases whenever a layout or disclosure policy changes.
