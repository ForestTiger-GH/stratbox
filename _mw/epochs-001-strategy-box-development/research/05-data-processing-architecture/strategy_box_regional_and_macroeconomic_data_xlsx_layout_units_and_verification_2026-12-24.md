# Regional and macroeconomic data in Excel — navigation, dates and comparable amounts

**24 December 2026 · Engineering research and proposed design · Stratbox and Tabularium · Four XLSX workbooks · Published calendar through November 2026**

The four books can keep their existing observations, calendars and source lineage. The largest user-visible risk is the change of scale. **97,512 positive regional amounts would appear as zero** when shown in whole billions of roubles. In 1,833 territory rows every populated amount would look like zero, although at least one amount is positive. Convert the quantity once, retain its fractional part and make the display convention explicit.

This study verifies the published workbooks, examines the statistical rules and tests selected Excel file features in isolation. It proposes a common layout for the next authorised publication. No production code, existing workbook, record or workflow was changed. Excel desktop interaction and print fidelity remain acceptance work.

## Contents

1. **Decisions for the next publication** resolves the competing requirements for A1, row 7 and the three national frequencies.
2. **What the four books contain** quantifies the conversion, small amounts, precision and missing-date exposure.
3. **Financial units and number formats** specifies which quantities change, where scale belongs and which values survive untouched.
4. **The shared data-sheet layout** gives exact coordinates, dimensions, pane settings and return-button behaviour.
5. **Contents and the macroeconomic row plan** gives the initial outline state, grouping and destinations for each book.
6. **Last populated date** defines the rule, the three-frequency case and checks against real observations.
7. **Implementation boundaries** identifies the affected writers, quantity rules, acceptance checks and release controls.
8. **Acceptance and rollout** defines measurable checks for a future change and the remaining decisions.
9. **External technical references** ties each file-format claim to its supporting documentation.

## 1. Decisions for the next publication

### 1.1 Product names and navigation

The public identity of a workbook comprises its filename, title in file properties, visible title, first tab, links, messages and delivery labels. Use these exact Russian strings in the reader-facing product. Keep internal action identifiers stable so the same two scenarios can still run separately or together.

| Code | Proposed filename | Title in the book |
|---|---|---|
| N | `Макроэкономические_данные.xlsx` | `Макроэкономические данные` |
| RM | `Региональные_данные_по_месяцам.xlsx` | `Региональные данные · По месяцам` |
| RQ | `Региональные_данные_по_кварталам.xlsx` | `Региональные данные · По кварталам` |
| RY | `Региональные_данные_по_годам.xlsx` | `Региональные данные · По годам` |

Use `Оглавление` for the first tab in each book and `В ОГЛАВЛЕНИЕ` for both layers of the yellow control. Renaming the tab from `Содержание` is a proposal to keep the wording consistent. Scan visible text, workbook properties, filenames and hyperlink display text for every inflected form of the retired term `витрина`. Keep the concise Russian sheet names and the three macroeconomic tabs `Месячные`, `Квартальные` and `Годовые`. Previously accepted releases keep their original names.

### 1.2 Three layout decisions require an explicit interpretation

| Code | Competing constraints | Recommended interpretation |
|---|---|---|
| D1 | A1 was the return cell. Management now reserves the entire first column. | Hide and leave A empty on all 276 data tabs. Move the functional cell and matching floating rectangle together to B1. A remains visible on all four contents tabs. |
| D2 | The previous layout put the first observation on row 7. A separate green heading must now precede every macroeconomic group. | Keep the column headings on row 6. Regional territories start on row 7. The macroeconomic body starts on row 7 with its first group band and the first indicator follows on row 8. This is the one proposed exception to the earlier first-value coordinate. |
| D3 | A regional contents entry leads to one sheet. A macroeconomic entry leads to three different time series. | Show one actual last date per sheet. Give the national contents page three sheet summaries and preserve the three per-indicator links. Show each link's own latest period and one clearly defined cross-frequency maximum. |

If keeping the first macroeconomic observation at row 7 takes precedence, put the first group band in row 5 above the date row, move the fiscal qualification to row 4, and start the remaining groups at rows 14, 18, 37 and 41. This leaves the first group title frozen while later groups scroll past. It also breaks exact group-row parity with a conventional contents layout. The rest of this study uses D2 and describes its consequences explicitly.

### 1.3 Scope of change

Keep the four-book release, three independent manual production stages, domain-owned Russian indicator names, statistical definitions and coverage rules. Preserve the regional issuer as plain text and the report link on the contents page only. Keep the national issuer visible on every indicator row in its new column C. Neither issuer field needs a clickable label.

The production action remains `cascade.marts.build`, using `scenario.macro_mart.build` and `scenario.regional_mart.build` on the same sealed selection. The proposed change can be delivered by reprojecting the retained records. New downloads, a bulk rewrite of CSVs, a new scheduled job and an additional workbook are outside this design. If a separate domain audit later corrects a source interpretation, publish that correction with its own evidence.

## 2. What the four books contain

### 2.1 Scope and method of verification

The reference is the 23 December 2026 release `2026-11-f779f17fa4fd-60774977`, built with Stratbox `607749775b841050183d5b48e0d25ea2b957b8bb` and published in Tabularium commit `c31e888cec38599b1cd6f874178bfad9dfceddb8`. The next day's inspected branch still contained the same four workbook blobs. All four SHA-256 digests matched their release manifest. That manifest lists 488 selected record tables and qualifies the edition as partial.

I read all data tabs with openpyxl, matched each territory sheet to its coverage entry, and counted the populated cells under the row-6 dates. An independent pass over worksheet XML read the numeric tokens as decimals and checked the scale reversal. Both passes reconciled the counts. The audit covers the **published numerical cells** and their declared units. It uses the manifest for input lineage. Re-extracting the 488 tables and certifying the original statistical sources are separate tasks.

| Book | Tabs including contents | Data tabs | Last calendar heading | Populated observations | Published range of data |
|---|---:|---:|---|---:|---|
| N | 4 | 3 | 30.11.2026 / 30.09.2026 / 31.12.2025 | 4,317 | 40 indicators on each of 3 tabs |
| RM | 93 | 92 | 30.11.2026 | 666,516 | 103 territory rows × 84 dates per tab |
| RQ | 91 | 90 | 30.09.2026 | 219,176 | 103 territory rows × 28 dates per tab |
| RY | 92 | 91 | 31.12.2025 | 55,686 | 103 territory rows × 7 dates per tab |
| All | 280 | 276 | Starts with 31.12.2019 | **945,695** | Four separate contents tabs |

The regional books contain 941,378 numerical observations. Of those, 935,092 satisfy planned slots and 6,286 are supplementary. There are 947,337 planned regional slots. A territory can have more than one explicit perimeter, and a valid supplementary value can lie outside the core plan. Counting worksheet cells is therefore a different test from measuring planned coverage. The national book satisfies 4,317 of 4,508 planned observations.

The audit retains the existing limitations, including 503 unresolved geographic keys and the incomplete population history. A presentation change must keep their status visible to the audit. It must never turn a gap into an observed zero.

### 2.2 Unit census across every regional sheet

Each cell in the next table gives the number of worksheets followed by the number of populated observations. A metric appearing in all frequencies contributes three sheet instances.

| Unit in the existing file | RM | RQ | RY | Total observations | Target |
|---|---:|---:|---:|---:|---|
| `млн руб.` | 68 / 527,283 | 68 / 177,728 | 68 / 44,411 | **749,422** | `млрд руб.` |
| `ед.` | 19 / 122,521 | 19 / 40,711 | 19 / 10,033 | 173,265 | Keep counts |
| `чел.` | 1 / 522 | 1 / 522 | 1 / 522 | 1,566 | Keep people |
| `%` | 4 / 16,190 | 2 / 215 | 3 / 720 | 17,125 | Keep index or rate basis |

**68 distinct financial measures** occur in each regional book. Their 204 sheet instances require a new unit label on the sheet and in the contents. One of those instances has no applicable annual observations yet. Correct its declared unit too. The full regional union has 93 distinct metric IDs across 273 data tabs.

### 2.3 The scale change affects visible interpretation

For each currently populated money cell let `x` be its published amount in millions. Count true zeros separately. For non-zero values test `0 < abs(x) < 500`. Every value in this interval is below half a billion after conversion and will appear as zero with standard zero-decimal formatting. An exact 500 is a separate boundary case.

| Book | Money cells | True zeros | Positive amounts below 500 million | Fractional after conversion | Territory rows at risk |
|---|---:|---:|---:|---:|---:|
| RM | 527,283 | 79,511 | 70,794 | 447,435 | 650 |
| RQ | 177,728 | 25,954 | 21,546 | 151,655 | 595 |
| RY | 44,411 | 6,091 | 5,172 | 38,291 | 588 |
| All | **749,422** | **111,556** | **97,512** | **637,381** | **1,833** |

A row at risk means one territory on one money sheet in one workbook. At least one value is positive and all populated values are below 500 million. Blank dates are ignored. The same territory can contribute several row instances. The small amounts represent **13.01% of all monetary cells and 15.29% of non-zero monetary cells**. There are 77 observations exactly at 500 million. A pre-conversion round would already damage the 20,713 observations containing fractional millions.

For example, the current annual sheet `Кр_ЮЛИП_долг_вал` has 438 in D10 for Bryansk Region. The revised E10 would hold **0.438** billion. A person looking only at the whole-number display could infer that the exposure disappeared. On the monthly household loan debt sheet for foreign currency and precious metals, 6,521 of 7,968 populated amounts fall below half a billion. The problem concentrates in precisely the series where small exposures matter.

### 2.4 National data require a narrower intervention

| Class | Rows per tab | Populated cells across three tabs | Quantity decision |
|---|---:|---:|---|
| N1 Aggregate money | 17 | 1,907 | Eight Rosstat rows and nine Ministry of Finance rows already use billions. Preserve scale. |
| N2 Average monthly nominal wage | 1 | 114 | Keep `руб.` per employee for the reported basis. This is an intensive monetary measure. |
| N3 Freight turnover | 1 | 115 | Keep `млрд т·км`. The shared scale word says nothing about currency. |
| N4 Indices | 21 | 2,181 | Keep percentage levels and the comparison basis. Use one decimal. |

The eight Rosstat aggregates are investment, construction, total retail sales, food retail, non-food retail, catering, wholesale and paid services. The nine fiscal rows combine revenue, expenditure and signed balance for the federal, consolidated and regional budget perimeters. Their monthly and quarterly values are cumulative from January. Keep that qualification visible. The 182 negative fiscal observations in the national financial block provide a ready sign-preservation check.

Treating every occurrence of `руб.` as an aggregate would turn the July 2026 wage of 109,524 roubles into 0.000109524 billion and display zero. Keeping the wage in roubles is the proposed interpretation of “financial absolute amounts”. A requirement covering wages too would need a separate decision on their intelligibility.

## 3. Financial units and number formats

### 3.1 Complete regional money classification

The following decomposition covers all 68 measures. It also provides a practical review matrix. Counts in the last two columns cover all three publications together.

| Code | Domain family | Measures per frequency | Populated amounts | Below half a billion and positive |
|---|---|---:|---:|---:|
| C1 | Corporate and individual entrepreneur credit | 9 | 101,952 | 5,616 |
| C2 | Household credit | 9 | 101,952 | 24,176 |
| C3 | Agricultural credit | 9 | 101,952 | 17,957 |
| F1 | Funds and deposits | 19 | 217,474 | 17,371 |
| P1 | Housing project finance | 4 | 22,188 | 685 |
| C4 | SME credit | 9 | 101,952 | 9,292 |
| C5 | Individual entrepreneurs within SME credit | 9 | 101,952 | 22,415 |

- **C1–C5.** Each family combines debt, overdue debt and issuance with total, rouble and foreign-currency/precious-metals components. The last component is a rouble-valued amount in this release. Its denomination dimension remains distinct. No exchange rate enters the conversion.
- **F1.** Client funds, organisation accounts, corporate deposits, entrepreneur funds and household funds with and without escrow each have three components. Rouble escrow balances add the nineteenth measure.
- **P1.** Convert the amount of active contracts, debt, escrow balances and funds transferred from released accounts. Preserve the four account or contract counts and the two district rates. In particular, `funding.escrow_accounts.rub` is money while `project_finance.escrow_accounts_count` counts accounts. A word search for “escrow” cannot classify either one safely.

The 55 retained bank header qualifications record RUB at scale 1,000,000 for 36 credit and 19 funding measures. The agricultural calculation declares the same unit and scale for the nine additional credit measures. Four project-finance amount definitions complete the set. Qualify each using domain identity, scope, basis and effective interval. The 68-measure count is a regression fixture for this selection. Future catalogues must be evaluated on their own definitions.

### 3.2 Use the existing exact conversion once

The domain's common quantity catalogue already uses RUB at scale 1,000,000,000 for relevant bank amounts. The regional display catalogue still labels amounts in millions, and the regional matrix is populated on the native numerical basis. Replacing the label constant alone would overstate readable amounts by a factor of 1,000. Applying a second division to a standardised amount would understate it by the same factor.

1. **Declare the quantity.** Bind the source field and the metric to a domain-owned quantity class, actual unit and scale, approved output unit and scale, quantity basis, effective dates and label. Keep the financial aggregate, wage, physical amount, count, rate, index and share classes distinct. Bind these by stable keys. Preserve the source definition even if a key includes `_mln_rub`.
2. **Preserve the statistical calculation.** Keep the retained CSV, interpreted amount, currency reconciliations, agricultural coefficients, geographic scope, stock dates and flow operands on their proven basis. Use exact arithmetic upstream. Select the closing stock or form the valid period flow before projecting the result. A cumulative fiscal interval stays cumulative. Suppressed, unavailable and inapplicable observations keep their statuses.
3. **Select the output quantity.** For equivalent units use `output = input × input_scale / output_scale`. Apply the existing exact conversion to a finite integer or Decimal. For a qualified million-rouble amount use `10⁶ → 10⁹`. For a qualified billion-rouble amount use `10⁹ → 10⁹`. Admit identity only when the producing route proves that scale. A source contract that only accepts millions must still reject an unexplained scale change.
4. **Bind the label and amount together.** Pass the projected value, unit caption, format class, definition key and conversion evidence to the workbook layer. A shared measure plan can hold the scale pair once for an entire homogeneous series. Where source editions differ, qualify their units before aggregation. Keep the native and projected units identifiable in the audit even if only the projected unit is shown.
5. **Verify independently.** Reconstruct the amount on the source scale from the exact projected result. Compare the written number to the approved numeric serialisation. The reader must be able to catch a double conversion even if the writer and its normal readback share a helper.

The recommended first implementation preserves the current matrix and its evidence in their declared units. It applies the domain's common quantity rule to the final period observation before creating display rows. The Excel writer only selects styles. A later route delivering an already aligned matrix can take the explicit identity path. The current native observation contract continues to describe its actual numbers. Preserve the existing metric IDs and record the scale of each evidence value. A suffix such as `_mln_rub` describes a native quantity and must never leak into a reader-facing label.

The distinction also matters for published totals. Fourteen retained currency reconciliation reports cover 148,146 comparisons. The residual `total − rouble − foreign component` is zero in 126,092 cases, +1 million in 11,206 and −1 million in 10,848. Preserve the published totals and the 22,054 non-zero residuals. After projection their magnitudes are 0.001 billion. Never recompute the total from displayed integers or discard residuals that become visually invisible.

### 3.3 Formats control display only

Define the style on the measure, then combine it with the country, district, ordinary, alternate and special row fills. All format strings below are stored in Excel's invariant syntax. The viewer supplies the local decimal and thousands separators. The units are already stated separately. [E5–E7]

| Code | Stored quantity | Suggested Excel number format | Example in a Russian locale |
|---|---|---|---|
| A0 | Monetary or physical absolute, wage, count or population | `#,##0;[Red](#,##0);0` | `6060.6` → `6 061` |
| S0 | Signed budget balance | Same as A0, retaining the existing negative convention | `−4721.118467…` → `(4 721)` in red |
| PC | Rate or index already expressed as a percentage level, including indices above 100 | `#,##0.0;[Red](#,##0.0);0.0` | `100.2` → `100,2`. A rate of `3.625374507…` shows `3,6`. |
| SH | Share supplied as a fraction with a domain declaration to show percent | Use `0.0%` on the fraction, or standardise to percentage levels and use PC with the unit in the label. Choose one path. | The fraction `0.125` represents `12,5%`. A stored percentage level of `12.5` already has the desired scale. |
| R1 | Ratio explicitly presented in units of one | `0.0` without percentage scaling | A ratio of `1.27` shows `1,3`. |
| DT | Observation date on a contents page | `dd.mm.yyyy` on a date cell | `30.09.2026` |

All 19,306 populated rate and index cells in this release use percentage levels. None of the observed units requires guessing a fractional share from a small magnitude. In particular, an index equal to 100.2 must not become 10,020%. A rate below one can also be a true percentage level. Derive representation from the source contract. SH and R1 provide the rule for future measures.

Do not round the stored amount, cast it to an integer, write a formatted string, use a display-only scaling comma, or enable “precision as displayed”. Preserve exact source evidence before Excel serialisation. Excel has a 15-significant-digit numeric precision limit. Keep the existing guard for exceptionally long exact integers and track any text-preserved observation explicitly. An identifier or a string of digits cannot become a date-bearing observation just by looking numeric. The published numerical blocks in this audit contained numeric values throughout. [E6]

### 3.4 How the reader can distinguish a small amount from zero

A strict whole-number display makes 209,068 monetary cells look like zero, including the 111,556 actual zeros. Three states must remain distinguishable in the underlying file. A real zero is numeric zero. A value of 0.438 remains numeric 0.438. A missing observation stays empty.

For an unqualified whole-number requirement, use A0 and a short visible note such as `Суммы показаны в целых млрд руб. Значения меньше 0,5 млрд руб. могут отображаться как 0.` Give the user the full number when selecting a cell. Avoid scientific notation in these publication styles, including the current special handling for tiny values.

**Optional decision for the owner.** If the distinction must be visible cell by cell, use a dedicated style with a literal asterisk, such as `0"*"`, assigned only where `0 < abs(amount in billions) < 0.5`. Keep a negative section and a corresponding legend, for example `0* — ненулевое значение меньше 0,5 млрд руб. по модулю`. This remains a numeric cell with zero decimal places. The extra symbol requires explicit acceptance. Never silently introduce fractional digits, text substitutes or a threshold that suppresses a value.

## 4. The shared data-sheet layout

### 4.1 Physical coordinates

Apply the shift to the entire data sheet. Reserve physical A with hidden width and no content, hyperlinks, merged ranges, objects or named destinations. Set the initial pane and selection on a visible cell. Avoid a workbook-wide shift that would disturb the four contents pages. Moving A to B also moves each previous B and every later column one place to the right.

| Row or feature | Regional data | Macroeconomic data |
|---|---|---|
| 1 | Unmerged B1 with the return cell and its overlay | Same |
| 2 | Empty across the full row | Same |
| 3 | B3 `Показатель`. C3:I3 contains the full domain title in large bold type. | B3:D3 contains the large title, e.g. `Макроэкономические данные · По месяцам`. |
| 4 | B4 `Единица измерения`. C4:I4 contains the final unit. | B4 `Период наблюдения`. C4:D4 contains the interval description. Units vary by indicator and remain in D. |
| 5 | Empty unless a domain qualification is indispensable | B5 `Государственные финансы`. C5:D5 `С начала года по конец отчётного периода` when fiscal series are selected. Otherwise empty. |
| 6 | B6 `Территория`. Dates begin at C6. | B6 `Показатель`, C6 `Ведомство`, D6 `Единица измерения`. Dates begin at E6. |
| 7 | First territory at B7. First possible value at C7. | First group heading in B7:D7. No statistical values on a band. |
| 8 onward | Remaining territories in their unchanged order | First indicator at B8, first possible value at E8. Section 5 fixes the group layout. |
| Freeze boundary | `C7`, keeping the visible territory and rows 1–6 | `E7`, keeping the three visible identity columns and rows 1–6 |
| Repeated print titles | Rows 1–6 and column B | Rows 1–6 and columns B:D |
| Last date columns for this release | Monthly CH, quarterly AD, annual I | Monthly CJ, quarterly AF, annual K |

The regional title, unit and optional qualification stay in the top block. Keep source, reporting range, completeness and last date on the contents page. Split the title and label at the freeze boundary. Keep each merge within one row. Where a shorter calendar needs extra title width, reserve the visual span separately from the date axis. It must not create artificial periods or change the count of statistical cells.

### 4.2 A uniform height that can carry the longest title

The published regional top rows measure 29, 6, 45, 24 and 6 points. The national rows measure 33, 6, 24, 24 and 6 points. Start a client review at **36 points for each of rows 1–5**, equivalent to 48 layout pixels in the writer. Use 14-point bold for row 3, 10–11 points for normal labels, a wrapped title and vertical centring. Keep row 2 visibly empty at that same height. A regional title uses the C3:I3 span. Giving C:I at least 117 pixels each leaves over 770 pixels after a modest allowance for insets. Disable automatic resizing that could change the button geometry. Reserve row 6 for the existing header style.

The longest regional title has 131 characters. A width estimate using Liberation Sans Bold at 19 pixels placed all 127 distinct regional titles within two lines with 770 usable pixels. Two estimated line boxes already consume 46 of 48 pixels. Arial in Excel can have different metrics. Test the longest title and a narrow display first. If needed, widen the title span or adjust the common height for all five rows together. Preserve the complete domain wording. At 85% zoom the five fixed rows and the heading still consume a meaningful part of a laptop screen.

### 4.3 Two clickable layers in exactly one cell

1. Give B1 the existing solid yellow `#FFEA00`, dark green `#104D42`, centred bold underlined text and a real internal cell hyperlink to `'Оглавление'!A1`.
2. Cover precisely B1 with one rectangular DrawingML textbox. Give it the same text, font, fill, alignment, accessible description and internal link. The object intercepts the pointer, so it needs its own click target. A matching cell remains available to keyboard users and readers that ignore drawings.
3. Use a single pixel definition for B's width and row 1's height. Illustrative widths of 376 regional and 467 national pixels preserve the approximate current widths. Use zero offsets, no visible border or shadow, and move-and-size-with-cells positioning. “Square” is interpreted as the complete rectangular cell footprint. A literal square would sacrifice usable column width.
4. The control is an ordinary linked shape in an XLSX file. A form button would introduce a macro-oriented control for a navigation task. Keep the package free of VBA, ActiveX, external return links and scripts. [E2–E3]

**Isolated format check.** With XlsxWriter 3.2.5 in constant-memory mode and openpyxl 3.1.5, two in-memory samples used a hidden first column and the two proposed widths. The drawing started at zero-based (1, 0) and ended at (2, 1) with zero offsets. Its extents were 3,581,400 or 4,448,175 by 457,200 English Metric Units. The cell had a `location` and the shape had an `a:hlinkClick` relationship to `#'Оглавление'!A1` without external target mode. These samples establish the file representation. Clicking the object in Excel, printing and changing zoom or column width require separate checks.

## 5. Contents and the macroeconomic row plan

### 5.1 Regional contents

Retain rows 1–7 as a compact introduction. Row 1 identifies the book and frequency. Rows 2 and 3 explain the calendar and period rules. Use row 4 for `Как читать` and the small-amount and blank-cell convention. Remove the `К разделу МСП` shortcut and its internal hyperlink entirely. Preserve coverage totals and a clear completeness notice in rows 5 and 6. Update any visible instruction referring to an “отчёт” to use the same source terminology as column D. Freeze at A8.

| Column | Row 7 heading | Detail entry |
|---|---|---|
| A | `Показатель` | Full Russian domain title. Internal destination is the indicator sheet's B1. |
| B | `Единица измерения` | Exact same presentation unit as C4 on that sheet |
| C | `Ведомство` | Plain issuer name |
| D | `Источник` | `Открыть источник` linked to the domain's approved HTTPS report section |
| E | `Последняя дата` | Date of the last populated period or a missing-date marker |
| F | `Заполнено / план` | Existing satisfied and required counts, or `Вне охвата` |
| G | `Пропуски` | Count of missing required observations |

Expand title and note spans to G. Give E enough width for ten-character dates. Keep dates and counts distinct from the numerical matrix and exclude them from amount formatting and observation counts.

Use **one visible band per meaningful section**. Retain the sequence of corporate lending, household lending, agriculture, funding, project finance, legal entities, demography, industry where present, SME lending, individual entrepreneurs within SME lending and the SME register. Present the three SME headings as siblings labelled `МСП · кредитование`, `МСП · в том числе ИП` and `МСП · реестр ФНС`. Drop the redundant parent-only band or incorporate its full name into the first SME heading. A parent with no directly owned leaves should not offer an empty expansion.

| Book | Visible expandable headings | Hidden detail rows on opening | Total rows under this design |
|---|---:|---:|---:|
| RM | 11 | 92 | 110 |
| RQ | 10 | 90 | 107 |
| RY | 11 | 91 | 109 |

Quarterly industry has no active sheet in this release. Produce sections from the active plan. The same rule handles future additions, a shorter regional profile and a section containing exactly one sheet.

### 5.2 Excel outline mechanics

Use native Excel row outlines and keep the outline symbols visible. Set summary rows above detail with `symbols_below=False`. Emit a dark green group row (`#087454`, white bold text) at level 0 with `collapsed=True`. Emit its contiguous leaf rows at level 1 with `hidden=True`. The next group starts a new visible level-0 row. This also handles the final group without a dummy footer. A section with no leaves is omitted. [E1]

Only headings are visible in the list area on initial open. Users can expand a single group with the plus symbol or show all detail through the outline controls. Never hide the top information block, column headings, summary links or group headers. Do not rely on an AutoFilter or manually hidden rows without an outline. No formula, subtotal or macro is needed.

An isolated write/read check showed `summaryBelow="0"`, visible collapsed headers and level-1 hidden leaves, including a one-item group. In streaming mode, assign the level, hidden state, collapsed state, height and format in the same row operation as the content. The writer cannot safely patch flushed rows at the end of the book. [E4]

### 5.3 Macroeconomic contents and identical section locations

The national book keeps one row per indicator and direct access to every frequency. Use the extra space above the table to make the three sheet dates unambiguous.

| Row | A:D | E |
|---|---|---|
| 1 | Book title, spanning A:E | Part of the title |
| 2 | `Лист данных` and a short explanation of the date convention | `Последняя дата` |
| 3–5 | One visible link per row to the monthly, quarterly and annual B1, respectively | Maximum actual observation date on the corresponding sheet |
| 6 | A `Показатель`, B `Месячные`, C `Квартальные`, D `Годовые` | `Последняя дата` for the indicator across available frequencies |
| 7 onward | A group band or a domain title and three frequency-specific navigation cells | Group band or maximum of that indicator's nonempty frequency dates |

In the recommended detail block, B:D show the corresponding typed observation dates as clickable links. This makes the three dates visible together after expansion. Where the indicator has no number for a frequency, retain a short linked label such as `Нет данных` to reach its reserved row. An empty E has no date. Explain that E in the detail block gives the latest date **across** frequencies. The three top summary rows answer the sheet-level question directly. A user can therefore distinguish a recent budget release from a delayed wage series.

A constant-memory check wrote an internal hyperlink and then a date to the same cell before advancing the row. The numeric date and link both survived openpyxl readback. Supply a matching human-readable date for the link's display attribute too. If a target viewer mishandles typed date links, retain plain frequency links with the frequency dates in their tooltips. The typed E entries remain mandatory.

Build the contents and the three data tabs from **one ordered plan**. Each entry is either a group band or a metric with its stable key, title, issuer, quantity, frequency applicability and physical row. The existing five groups have these positions under D2.

| Band row | Exact section name | Metric rows on all four tabs | Count |
|---|---|---|---:|
| 7 | `Производство и инвестиции` | 8–14 | 7 |
| 15 | `Транспорт` | 16–18 | 3 |
| 19 | `Торговля и услуги` | 20–37 | 18 |
| 38 | `Труд и доходы` | 39–41 | 3 |
| 42 | `Государственные финансы` | 43–51 | 9 |
| Total | Five bands | 40 metric rows | 40 |

The contents list starts collapsed and freezes at A7. The three data tabs start **expanded**, with matching dark green bands and all indicators visible, so a link opens onto a readable row. Use the same ranges at outline level 1 on each data tab, with leaf rows visible and headings uncollapsed. A manually collapsed target can remain hidden in some clients. Keep the plus control available and test navigation after manual collapse. Keep each group label in B:D so it remains visible while scrolling. Apply the band fill through the last date column without merging across the pane split. No band participates in the data count.

Generate jumps from the planned physical row. For example, the investment row moves from 7 to 8, retail from 17 to 20, wages from 35 to 39, and federal revenue from 38 to 43. The monthly retail link is `'Месячные'!B20`. Keep a row when a frequency is inapplicable or blank. Omit an entire optional section only when the common selected catalogue omits it from every tab. A Rosstat-only selection has four groups and 31 indicators, ending at row 41. Do not hard-code the five-group fixture.

With 40 indicators the proposed national contents has 120 detail links and three sheet links. Regional contents retain 273 indicator links and 273 external sources across the three books. The former three SME shortcuts disappear. The data tabs add 276 object links alongside the 276 cell links.

## 6. Last populated date

### 6.1 Use the displayed period end

For a regional indicator sheet, take the maximum date in row 6 for which **at least one territory** has a publishable numeric observation in that column. For a national indicator and frequency, use only its own row. The sheet date is the maximum of the populated indicator dates. The cross-frequency indicator date is the maximum over its three frequency rows. Keep missing dates as null internally and present an em dash where a plain date is expected. Use actual Excel dates with `dd.mm.yyyy` when present.

Include direct values, legitimate calculated values, numeric zero and structural zero. Exclude blanks, suppressed observations, parse failures, unavailable values, unqualified geography and cells containing only a style, heading or navigation text. The presence of a number is tested before display rounding. The date means that **some** data are available. Completeness is measured separately. Never infer freshness from the file modification time, publication issue, right edge of the calendar or last non-zero amount.

The regional matrix already supplies `latest`. Its definition follows numeric statuses across visible dates. `latest_in_scope` is restricted to planned positions, `last_direct` excludes calculated-only observations and `source_date` refers to source evidence. Use `latest` for the workbook. Independent scanning matched it on **273 of 273 sheets**, including the three empty results. The planned and visible maxima happened to agree in this release. Keep a synthetic case in which they differ.

The national projection should derive the dates from final, revision-selected, applicable facts with an actual number. Calculate them before writing the contents, as the first sheet is streamed before the data sheets. Preserve these dates per key and frequency in the audit. On readback, reconstruct the dates from the data cells alone and compare them to the audit and contents.

### 6.2 Known answers from the published release

| Case | Expected date | Why this is a useful check |
|---|---|---|
| National monthly, quarterly, annual sheets | 30.11.2026, 30.09.2026, 31.12.2025 | The most recent filled series determines each sheet date. |
| Monthly federal and regional budget revenue | 30.11.2026 | Last closed month has an observation. |
| Monthly consolidated budget including extra-budgetary funds | 31.10.2026 | November is on the axis and has no amount. |
| Retail trade | 31.08.2026 / 30.06.2026 / 31.12.2025 | The three frequencies differ. E gives 31.08.2026. |
| Average wage, monthly | 31.07.2026 | A later budget observation cannot make wages newer. |
| Investment, monthly | — | The monthly series is structurally inapplicable. Its quarterly date is 30.06.2026. |
| Regional population | 31.12.2024 | The source stock dated 01.01.2025 belongs to the previous December closing column. The indicator title explains that convention. |
| `Выд_МСП-ИП_кв_вал` | 30.09.2026 | The last populated column has 96 numeric zeros. A truth-value test would lose the date. |
| `ПФ_СтавкаСредФО` | 31.12.2022 | A historical rate definition ended. Preserve its own final observation. |
| `ПФ_СчетаСОстатком`, `ПФ_РаскрытоСчетов_год`, `ПФ_Перечислено_год` in RY | — | The first comparable monthly inputs are in 2026. The annual grid ends in 2025. All three have zero eligible annual slots. |

### 6.3 Distribution checks for the same selection

| Scope | Distribution of last populated dates |
|---|---|
| N monthly, 40 rows | 6 in November 2026, 3 in October, 25 in August, 3 in July and 3 empty |
| N quarterly, 40 rows | 9 in September 2026 and 31 in June |
| N annual, 40 rows | 30 in December 2025 and 10 empty previous-period indices |
| RM, 92 sheets | 15 in November 2026, 72 in October, 2 in August, 1 in June, 1 in December 2024 and 1 in December 2022 |
| RQ, 90 sheets | 87 in September 2026, 1 in June, 1 in December 2024 and 1 in December 2022 |
| RY, 91 sheets | 86 in December 2025, 1 in December 2024, 1 in December 2022 and 3 empty |

An empty monthly investment row and an annual index marked blank by the publisher have different reasons. The same missing-date symbol is appropriate on the contents page. Preserve that distinction in the evidence. Never copy a neighbouring index, carry an old amount forward, or invent an annual figure to fill a row.

## 7. Implementation boundaries

### 7.1 Keep one measure plan and one coordinate plan

Use existing domain keys as the common join between quantities, period rules, display labels and coverage. For every plotted series, bind the native quantity, current processing scale, target quantity, display class and evidence. For each workbook, derive its title, tab roles, visible and hidden columns, row types, group boundaries, data range, date range, freeze panes, print titles and links before writing the first row. Generate sheet positions from these plans. Preserve the independence of cell verification by reading real XML and using separate reference calculations.

| Area | Existing implementation evidence | Change to prepare |
|---|---|---|
| Q1 Domain units | `domains/cbr/common/indicators.py` defines standard financial amounts in billions and native field scale in millions. `domains/cbr/common/regional_display.py` still gives monetary sheets a display label in millions. | Reuse the standard concept or bind the missing metric explicitly. Connect its quantity and label to the regional sheet through stable keys. |
| Q2 Survey and industry | `domains/cbr/common/escrow.py` defines native units and valid time windows. `common/escrow_indicators.py` currently binds two common survey concepts. `domains/cbr/calculations/industry/records.py` declares agricultural outputs in RUB millions. | Complete the necessary quantity bindings for the ten survey measures. Reuse amounts and counts already covered. Preserve the distinction between an agricultural derived output and a native publication. |
| Q3 Exact conversion | `shared/data/harmonisation/evaluate.py` provides `convert`, using exact rational scaling. `proof.py` accepts integers and finite Decimal values. The native-table path checks input kind. | Reuse the scalar converter for eligible quantities. Pass parsed exact values before float serialisation. Keep derived records on their documented route and preserve missing status outside the converter. |
| Q4 National measures | `domains/rosstat/common/national_display.py` supplies divisor, unit, group and applicability. `domains/minfin/common/national_display.py` checks RUB at 10⁹ and fiscal basis. | Keep these conversions. Add an explicit format class where required. Preserve issuer and interval evidence. |
| Q5 Regional metadata | `shared/data/indicator.py` defines `Sheet` with a unit caption and aggregation rule. `regional_mart/periods/catalog.py` composes the active sheets by frequency. | Add a stable quantity reference or a separate immutable binding keyed by metric. Keep captions separate from arithmetic. Verify the complete union at plan construction. |
| Q6 Regional numbers | `periods/inputs/finance.py`, `finance_rules.py`, `finance_industry.py`, `real_economy.py`, `derived.py` and `controls.py` qualify and calculate the native series. | Preserve source controls, dates and aggregation. Compare final quantities to an independent conversion of `controls.expected`. Never feed projected billions back into a native-million calculation. |
| Q7 Identity | `economic_marts/snapshot.py` includes serialised catalogue fields in its digest. Regional publication also compares declared measures and their schemas. | Keep added fields deterministic and JSON-serialisable. Treat a changed catalogue digest as meaningful even if CSV hashes stay fixed. Preserve the old manifest and compare input records separately from display policy. |

In this table, domain and shared paths are relative to the Stratbox package. The two production product paths start at `actions/products/economic_marts` and `actions/products/regional_mart`. The latter contains `periods` and the separate diagnostic `pilot`. The coordinated release also covers `sdk/economic_marts.py`, in particular `publish_marts` and its inventory checks.

A small, shared Excel layout module can serve both production writers. Keep it responsible for sheet geometry, literal text, styles, internal targets and package checks. Keep quantity derivation and statistical applicability with their domains. The existing national renderer already imports private workbook helpers from the regional path, so make that dependency explicit in the shared code before adding more exceptions.

### 7.2 Change the writer and validators together

| Area | Current constraint | Required coordinated change |
|---|---|---|
| W1 Shared writer | `regional_mart/periods/workbooks.py` models a prefix of values and one optional merge. `_write` assumes the home link is in the first physical column. `_styles` currently offers integer, two-to-eight decimal and tiny scientific styles. | Give each data row an explicit first column and type. Model cell and object links separately. Derive format by quantity. Keep A empty even on styled rows. Add date styles to the contents. |
| W2 National projection | `economic_marts/national.py` currently writes a band only on contents, highlights the first data label and links to `ordinal + 7` in A. | Generate the same section and detail rows for all four tabs. Derive links from the physical metric map. Precompute final dates and declare sheet and indicator dates separately. |
| W3 Regional projection | `economic_marts/regional.py` already reconciles gaps against coverage. `periods/evidence.py` tracks numeric statuses, `latest` and declared scope. | Reuse the latest populated date. Keep the gap ledger and coverage denominators unchanged. Carry output units separately from source evidence. |
| W4 File identity | The national `BOOK`, regional `BOOK_NAMES` and `TOC` feed rendering, SDK publication and additional regional paths. The pilot has separate rendering and link checks in `pilot/excel.py`. | Update product filenames, property titles, visible headings and inventory checks together. Check the managed regional route, archive readers, SDK run ordering and pilot for unintended coupling. Isolate diagnostic names if the pilot remains a separate product. |
| W5 Package acceptance | `inspect_layout` currently expects a closed list of ZIP members. `_verify_sheet` rejects hidden rows and expects a return link in A. `periods/publication.py` invokes the same package inspection for stored editions. | Extend the exact package model for the planned drawings. Admit hidden rows only where the outline plan says so. Verify each column, merge, date style, back link, button, pane and visible group. |
| W6 Host | The Tabularium publisher pins Stratbox, lists exact filenames and checks A1, A7, B7/D7 panes, row 6, B3/B4, fixed index offsets, `A{row}` jumps and the old number of rows. | Update the pinned revision, file allowlist, contents parsing, shifted columns, declared groups, matrix bounds and date checks together. Verify independent totals and hashes before a single publication. Update the reader instructions with B1, dates and scale. |

Watch for a subtle counting error. The current host iterates a rectangular block and counts any nonempty entry. A new national group band, a typed contents date or a filled formatting aid can increase the apparent data count. Restrict the count to planned metric rows and actual date columns. A merged band's styling, issuer, title, totals and hyperlink text are never observations. Select contents entries by their declared role and mapped targets rather than the presence of a hyperlink in the fourth column.

### 7.3 Verify shape and outline semantics without weakening package checks

- **Package membership.** The isolated samples added a worksheet relationships part, a drawing part and its relationships part per data tab. For the tested structure expect three additional parts for each of 276 data tabs, or 828 in total across the four books. Resolve relationships by type, owner and target, including content type declarations. Reject orphan parts, duplicate anchors, extra overlays, macros, unexpected external targets, hidden sheets and formulas. Retain the package size limits.
- **Two hyperlink representations.** Check the B1 hyperlink location, visible label, fill and internal destination. Follow the sheet's drawing relationship to a single rectangle with the expected anchor, text, fill and click relationship. The return target is internal even though a drawing relationship is present. The only approved external hyperlinks are the matching source destinations on regional contents pages. Match the destination to the specific indicator, including repeated URLs.
- **Rows and columns.** Verify that A is hidden and empty on data tabs only. Check the five equal explicit heights, empty row 2, valid merges, row 6 header dates and frozen splits. Verify that level-1 detail rows are hidden on contents, group rows are visible and carry the collapsed state, and data rows are visible on opening. Inspect both column definitions and actual cell references.
- **Styles.** Resolve cell, row and column styles through the actual style table. Check format class, true date encoding, one decimal for a percentage-level zero, integer display for amounts, and retained numeric sign and precision. Preserve colour hierarchy and alternating territory styles. Explicitly decide how a tiny value is displayed. The old scientific style must not override this rule.
- **Reader independence.** Use openpyxl for ordinary readback and the original ZIP/XML for drawings and their relationships. A validation pass must leave the workbook bytes untouched. Saving a readback copy through openpyxl can lose shapes. [E8]

## 8. Acceptance and rollout

### 8.1 Required evidence before the first replacement release

| Test | Fixture or deliberate fault | Acceptance condition |
|---|---|---|
| T01 Inventory | Same retained record selection and cutoff | One national and three regional files. Visible tab counts 4, 93, 91 and 92. New public names and four visible first tabs. No retired term in the reader-facing surface. |
| T02 Full comparison | Join old and new observations by metric, frequency, period and exact territory or national scope | All 945,695 populated positions survive. Preserve missingness, signs, units, definition, currency component and comparisons. No row-number join across the redesign. |
| T03 Money | 749,422 projected regional amounts, including 111,556 zeros, 97,512 positive small amounts, 77 exact half-billion values, 20,713 fractional-million inputs and the largest amount | At exact precision, output × 1,000 reproduces the million-rouble input. A native 155,211,207 becomes 155,211.207 billion. Run the independent scale check across every amount. |
| T04 Identity | Already aligned 10⁹ amount, fiscal balance, wage, volume, population, contract count, percentage level, fractional share and unknown unit | Existing target-scale observations retain their value. Reject missing or contradictory scale, incompatible currency or double conversion. A missing number is distinct from zero. |
| T05 Presentation | 0.438, 0.5, 6,060.6, a negative balance, 100.2, 0.125 and numeric zero | Verify underlying numeric value, actual number format, regional separator rendering and sign. Confirm the selected small-amount convention. No workbook precision-as-displayed setting. |
| T06 Dates | Final column contains only zeros, only blanks, a calculated value, a supplementary value, or a gap after a populated column | Recompute dates from the final data block and match section 6. The last visible calendar date alone is insufficient. Verify the three annual empty sheets and all 13 empty national frequency rows. |
| T07 Navigation | Follow every link, including the first and last leaf of every section | 273 regional leaf jumps, 273 report links, 120 national indicator jumps, three national sheet jumps, 276 cell returns and 276 shape returns. Every target is visible or reachable by its intended outline. |
| T08 Outline | Open, expand one group, expand all, collapse again, inspect one-element and last groups | Only expected section rows show initially. The three SME sections remain separately discoverable. All 40 national indicators retain the same positions across all four sheets. |
| T09 Layout integrity | Hidden A on contents, value in reserved A, shifted issuer, invalid print range, altered merge, duplicate drawing, mismatched cell and shape targets or external return link | Reject every altered package. Ensure the group header and the first numeric observation cannot swap silently. |
| T10 Client check | Windows desktop Excel at 85%, 100% and 125% zoom, Russian locale, narrow laptop view, print preview and a secondary viewer | No repair warning, clipped title, split button or obscured link. Check mouse clicks at edges and centre, keyboard access, scroll and return, all outline levels and the cell fallback with objects hidden. |
| T11 Alternate paths | Rosstat-only national selection, another regional profile, short calendar, historical release and long exact integer | No empty artificial group. Correct bounds, stable keys, valid dates and explicit legacy or diagnostic treatment. Preserve the old published files. |
| T12 Atomic delivery | One missing file, stale pin, changed input, mismatched hash, or a partial statistical series | Reject package, identity or input corruption. Apply the selected coverage policy separately. Publish only one internally consistent four-book edition and its audit. |

For a same-input regression compare the exact record paths, digests, dates and inclusion rules. The production host derives the closing month from Moscow time and attests direct register availability at checkout. Re-running on another day can change the snapshot identity even with identical CSV bytes. Pin the historical cutoff in an offline comparison fixture. If new records are used, explain differences at the affected keys and recompute expected counts.

Use the previous XLSX for locating positions and measuring the impact. Rebuild the exact comparison values from record evidence. Compare the exact decimal transformation first, then check the declared numeric serialisation. Avoid a fixed tolerance wide enough to accept a lost small balance.

### 8.2 Proposed order of work after approval

1. **Agree on the reader-facing choices.** Confirm B1 on data sheets, the separate band in row 7, the wage exception and whether a literal small-amount marker is wanted. Include a short review of the date labels and screen space.
2. **Prove the unit mapping.** Bind all 68 regional monetary measures and all 40 national indicators. Exercise source-scale, aligned, derived and empty paths. Preserve currency and period reconciliation before touching layout.
3. **Build the shared row and column plans.** Add contents summaries, typed dates, outlines and identical national group positions. Deliver the linked rectangle together with its independent package checks.
4. **Update the acceptance suite locally.** Cover national projection, regional workbooks, derived values, register precision, manual regional runs and stored publication checks. Revise coordinate assertions to use the new reference plan. Keep explicit spot checks such as retail B20 and the original zero-only quarter. Exercise the exact dependency pair used by the publication host. The broader library currently allows XlsxWriter versions from 3.2. Verify the lowest intended version before declaring linked shapes portable.
5. **Update the public host as a coordinated change.** Pin the accepted Stratbox revision, align the readback and exact file allowlist, update the reader guide and require a clean output diff. Preserve the independent manual records-to-workbooks stage. Acquisition and extraction remain untouched.
6. **Publish a fresh edition only when authorised.** Compare all four files together. Keep the preceding edition addressable. Record the input selection, policy choices, quantities, date evidence, checksums and any remaining coverage gaps. A publication failure must leave the preceding release usable.

The study stops at this design and its reproducible checks. The production cascade has not been run for this proposal.

## 9. External technical references

| Ref | Technical evidence and the decision it supports |
|---|---|
| E1 | XlsxWriter's [outline model](https://xlsxwriter.readthedocs.io/working_with_outlines.html) defines hidden detail rows, outline levels and the collapsed marker. [Outline settings](https://xlsxwriter.readthedocs.io/worksheet.html#worksheet-outline-settings) allow the summary symbol above the details. This supports independently expandable section headers. |
| E2 | [Textbox options](https://xlsxwriter.readthedocs.io/working_with_textboxes.html) describe links, text and fill. [Internal hyperlink syntax](https://xlsxwriter.readthedocs.io/worksheet.html#worksheet-write-url) identifies a workbook destination. The [form button interface](https://xlsxwriter.readthedocs.io/worksheet.html#worksheet-insert-button) is intended for macro controls. These distinctions support the linked rectangle. |
| E3 | [Object positioning](https://xlsxwriter.readthedocs.io/working_with_object_positioning.html) explains how row and column dimensions affect drawing geometry. The pinned writer’s [shape handling](https://github.com/jmcnamara/XlsxWriter/blob/RELEASE_3.2.5/xlsxwriter/worksheet.py) and [URL handling](https://github.com/jmcnamara/XlsxWriter/blob/RELEASE_3.2.5/xlsxwriter/url.py) explain the two relationship representations observed in section 4. |
| E4 | [XlsxWriter memory behaviour](https://xlsxwriter.readthedocs.io/working_with_memory.html) explains the current-row restrictions in constant-memory mode. Compute dates and group boundaries before writing. |
| E5 | Microsoft explains [display formats and stored values](https://support.microsoft.com/en-us/excel/get-started/available-number-formats-in-excel). XlsxWriter documents [locale-dependent rendering](https://xlsxwriter.readthedocs.io/format.html#number-formats-in-different-locales). Use the invariant format pattern and test the Russian locale. |
| E6 | Microsoft explains [calculation precision and the effect of using displayed values](https://support.microsoft.com/en-us/excel/change-formula-recalculation-iteration-or-precision-in-excel). This supports preserving exact evidence and avoiding destructive workbook settings. |
| E7 | Microsoft documents [percentage scaling for existing numbers](https://support.microsoft.com/en-us/excel/format-numbers-as-percentages-in-excel). This supports distinct rules for 0–1 fractions and already scaled indices. |
| E8 | The [openpyxl tutorial on loading files](https://openpyxl.readthedocs.io/en/stable/tutorial.html#loading-from-a-file) warns about losing shapes on round-trip saves. Inspect the original archive and leave its bytes untouched. |
