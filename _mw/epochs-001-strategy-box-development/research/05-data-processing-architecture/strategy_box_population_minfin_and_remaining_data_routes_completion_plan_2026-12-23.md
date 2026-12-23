# Completing Stratbox statistical routes after P19 — population, fiscal tables and end-to-end operation

**2026-12-23 · Engineering research and implementation plan · P20–P25 · Rosstat population, Minfin, CBR, FNS, Frank RG, shared actions and SDK**

The first deliverable should be a regional population CSV with exactly four fields, `region,total,urban,rural`. Its directory and filename identify the source, observation date and table. A projection of 19 existing regional files into 19 stock tables and seven separately addressable annual means reduces visible CSV bytes by 94.4%. The second deliverable is a fiscal parser family. The nine budget workbooks alone expose 324 coded row occurrences across three different fiscal perimeters. A global three-row dictionary cannot represent them. Both changes require a saved statistical file to work after restart with its original absent.

This is a proposed engineering programme. Measurements below concern published table representations and exported data. Code findings are static. Native workbook qualification, runtime and host acceptance remain implementation work. The release covers 96 registered source series at explicitly defined depths, their applicable calculations, delivery and products. Rosstat KEP and SEP are frozen throughout, including their discovery, calculations and dependent outputs. Mass conversion of OBS 20 into indicators and deployment of a physical Universe database remain outside this release.

## Contents

1. Completion boundary and audit — distinguish registered assets, working routes and evidence still needed.
2. Contracts for a reusable statistical file — specify identity, optional retention, replay, selection and execution.
3. Population files — define the exact CSVs, the filename grammar, observed defects and expected values.
4. Population extraction and consumers — rebuild the historical series and replace dependent readers.
5. Fiscal sources and parser design — identify each publication, workbook and document.
6. Fiscal indicators, calculations and verification — distinguish meanings and test actual exceptions.
7. Other source families — qualify CBR, FNS, Frank RG and shared analytical products.
8. Public actions and workflows — specify callable units, combinations and execution costs.
9. Implementation sequence — assign changes, dependencies, tests and exit criteria to P20–P25.
10. Release acceptance — exercise failures, restart, hosts, efficiency and the final handover.
11. External evidence — locate the publications behind the measurements and separate unverified inputs.

## 1. Completion boundary and audit

### 1.1 What counts as working

For every declared capability the same request must work independently, as a named result in a combined request, and from its admitted saved input in a new process. A downloaded file demonstrates acquisition. A fixture with caller-supplied cell coordinates demonstrates a primitive. Neither establishes an executable domain specification. Test the public route with the coordinate arguments removed. Require a reviewed output table, a real edition, a negative variant, a repeatable read and a downstream use. For acquisition-only scope require the same discipline through delivery of the original and an explicit refusal of unsupported extraction.

Paths below are relative to `src/stratbox/` unless rooted at `tests/`, `docs/` or `scripts/`. Evidence comes from the main branch examined on 23 December. Counts use the declarations and additions in `tests/actions_target/test_catalog_census.py`, especially lines 12–365 and 434–469. Recompute them from the assembled catalogue before migration. The old 98 commands and 52 operations plus 7 command and 8 operation additions give **105 commands, 60 operations, 7 scenarios and 2 cascades**, 174 action definitions. The domain census has 98 series, 7 publication feeds, 21 calculations and 12 products. Neutral cross-domain products and calculations require separate coverage. Action counts are useful drift checks, never a completion score.

| Code | Registered scope | What to keep | Remaining proof or change |
| --- | --- | --- | --- |
| R01 | Rosstat population, 2 | Reviewed editions, bounded archive extraction, separate publication channels | Replace 37/34-column exports and mandatory pair, qualify selection and offline consumers |
| R02 | Minfin, 13 | Four discovery families, source identities, numeric and period helpers, calculation and product owners | Nine budget matrices, one fund matrix, two DOCX and one DOC profile, native records, field bindings and real validation |
| R03 | Frank RG, 14 | Delivered report recognition, inventory, cell methods | Replace caller-owned rules with qualified report specifications and local replay |
| R04 | CBR forms, 8 | Form-specific acquisition and modelling | Close the technical DBF route, guarantee independent model records and rebuild workbooks |
| R05 | CBR service network, 2 | Captures by bank and dated territorial series | Standalone snapshot, component-aware comparisons, neutral density with the new population reader |
| R06 | CBR lending and funding, 40 | Worksheet roles, selective demand, industry calculations and separate renders | Run real edition, capacity, restart and regional equivalence checks |
| R07 | CBR project escrow, 1 | Independent source and history product | Demonstrate optional originals, persistent records and offline final workbook |
| R08 | Other CBR, 14 | Six monetary, one exchange, two household, three external debt, one securities and one structural source | Qualify 13 workbook families by role. Keep OBS 20 at explicit bounded material scope |
| R09 | FNS, 2 | Independent native tables, post-parse procedures and views | Re-run the goal matrix with compact file import, composition and restart |
| R10 | Excluded, 2 | `rosstat.short_term_indicators` and `rosstat.socioeconomic_regions.industrial_production` | Freeze associated short-term, national and regional socioeconomic feeds, presentation, index growth and dependent branches. No implicit calls |

The in-scope arithmetic is 65 CBR + 2 FNS + 14 Frank RG + 13 Minfin + 2 Rosstat. The corresponding domain declarations have four applicable feeds, 20 calculations and 11 products after exclusion. Count the two population channels independently. A later preferred regional view does not erase their individual results. Distinguish the three fiscal frequencies per perimeter even where dates coincide.

### 1.2 Where the common path breaks

| Code | Evidence in the current implementation | Consequence and decision |
| --- | --- | --- |
| A01 | `actions/catalog/domains.py`, `actions/catalog/statistics.py` and `domains/{cbr,fns}/domain.py` compared with `domains/{rosstat,minfin,frank_rg}/domain.py` | A series can exist without the record profiles, indicators, members and field bindings used by the statistical route. Register these for every supported family. Test resolution with no SDK fallback |
| A02 | `actions/preparation/goals.py` lines 12–22, 115–137 and `sdk/space/intake/recognition.py` lines 25–56 | A date-or-rolling request grammar is narrower than year, native, capture and month partitions already recognised at intake. Parse once with a registered partition codec |
| A03 | `sdk/space/acquisition/sources.py` lines 121–152, `domains/minfin/methods/publications/discovery.py` lines 57–65 and `sdk/space/execution/producers.py` lines 24–30, 90–144 | A CBR-specific publisher issue convention and direct equality cannot safely resolve an indexed asset with a modification date or document ID against a rolling request. Resolve the actual occurrence before matching and sharing |
| A04 | `actions/preparation/selection.py`, `lowering.py` lines 83–125, `sharing.py`, `solver.py` and `sdk/space/planning/named.py` | A fixed list of allowed steps, a service requirement and selection by target/partition can miss a role, a grouped reader or a different revision. Bind capabilities and role coverage before choosing latest |
| A05 | `shared/data/space/statistical_csv.py`, `core/storage/space/record_groups.py`, `sdk/space/acquisition/groups.py` | The single-table group has a useful strict inverse. Its data, descriptor and identity members describe one CSV. Compose several such results for a publication. Keep the existing size bounds and avoid one fictitious mega-table |
| A06 | `sdk/space/acquisition/records.py` lines 95–120, `sdk/space/acquisition/contributions.py` and population-specific branches | Direct source reads and eligible Universe contributions have distinct checks. A pair with a ready parent is too restrictive for detached population. Implement verified profile-specific projection for each use, retaining the guard on direct raw reads |
| A07 | `sdk/space/planning/requirements.py` lines 85–95, `sdk/space/acquisition/population.py` lines 21–90 | The SDK requires an original and both tables even though the domain operation already accepts material. Remove the physical-parent requirement and the fixed pair together with the reader change |
| A08 | `sdk/space/session.py`, `sdk/space/acquisition/network.py` and `shared/data/space/layout.py` | A local run, a CBR-only network policy and a registered-host policy differ. Respect both host and request restrictions. Preserve the existing stage roots |

### 1.3 Evidence needed for every capability

Generate a table in tests from the active declarations with one row per `series × asset × role × input position × requested use`. Record occurrence codec, producer, allowed retention, parser, required support roles, reader, indicator bindings, calculation or product, edition fixture, failure fixture, actual disposition and test result. Include the four feeds and all applicable consumers even if several share a series. Derive declared cells from production specifications and expected coverage from an independent reviewed test list. A missing declaration must fail the comparison.

Use `supported` only after successful real qualification. `synthetic_only`, `needs_edition`, `needs_provider` and `failed` keep that capability open. `outside_scope` is restricted to the exclusions above and genuinely inapplicable stages, such as a network download of a delivered local report. No blanket reduction in scope when a binary is missing. A product assembled from qualified inputs can close while unrelated editions remain pending. The programme closes only under section 10.

## 2. Contracts for a reusable statistical file

### 2.1 Store a table that is intelligible on its own

A reader who receives a folder of population records should be able to tell what each file means from the folder and basename and use it with an ordinary CSV reader. No metadata columns, companion JSON or hidden database are required for normal statistical use. The project already distinguishes visible files and internal state. Use that distinction consistently.

| Code | Location or owner | Information and behaviour |
| --- | --- | --- |
| D01 | `records/<registered collection>/<filename>.csv` | Only data and dimensions that vary inside the table. Folder and filename identify the constant dimensions. Permit domain-specific flat folders |
| D02 | Domain record profile | Reversible path grammar, encoding, exact columns, units, period basis, labels, sorting, validation, supported uses and optional mappings. Same profile for writing, scanning and opening |
| D03 | Runtime result and existing internal store | Capture facts, checksums, selection, extraction method, revisions, warnings and optional source coordinates. Keep them out of the visible records tree. Store once per artifact or exception, only if retained |
| D04 | `_registry` and existing internal `.stratbox` services | Reuse existing ownership of indexes and revisions. Rebuild statistical inventory by scanning the visible hierarchy alone. Treat an index as an acceleration mechanism. Never fabricate missing provenance |
| D05 | `wiki/` or explicit delivery destination | Presentation formatting, renamed headers for a customer, Excel replicas, dashboards and optional audit export. Deliver CSV or ZIP with relative names. An archive of records by itself must remain usable |
| D06 | `originals/` and `readables/` | Exact source material on explicit retention. Genuine AI conversion has a distinct representation. Native XLS, XLSX, HTML, DBF and DOCX parsing requires no AI stage |

Two read paths converge at one typed table. Managed data additionally validates the stored digest and interpretation. Detached CSV validates path, content, edition, uniqueness and allowed values and establishes a new local observation of the file. It supports offline tables, mapping, ordinary calculations and Wiki. A proof requiring original bytes, an earlier publication time, a specific revision or unobservable distinctions between empty cells returns `evidence_unavailable` until supplied. Managed corruption is an error, never a silent downgrade to detached mode. Changing an input by hand requires explicit import as a new local revision. The portable ZIP preserves the path below `records/`. A bare ambiguous filename prompts an explicit source binding or a typed rejection.

### 2.2 Resolve occurrence, selection and retention separately

| Code | Contract | Invariant |
| --- | --- | --- |
| I01 | Request selector | A year, month, day, native week, exact instant, enumerated issue, latest eligible or rolling discovery is parsed by the source. Never convert an unknown day into 1 January for storage convenience |
| I02 | Resolved publication | Series, channel, publisher card, asset, native issue, observed revision, acquisition instant and content fingerprint are distinct facts. A rolling selector resolves to an observed asset. A reused URL may yield new bytes |
| I03 | Observation | The date or interval in the table has its own basis. The revision of a fiscal history may postdate all periods in it. A population bulletin year can expose a stock and a previous-year mean |
| I04 | Cutoff | Apply knowledge and publication cutoffs independently with declared precision and timezone. An unknown publication time cannot prove an earlier as-of claim. Use compatible local capture evidence for knowledge claims |
| I05 | Coverage | Filter by use, required roles, completeness, revision, checks and permitted origin before ranking. Equal candidates with different bytes require an explicit pin or reviewed supersession |
| I06 | Effects | `return` defines named results. `retain` requests writes. `deliver` requests copies or archives. All three are independent. Require a storage provider only for reads or writes that actually need it |

For example, one request can fetch a bulletin once, return regions in memory, retain municipalities, and render a regional workbook without saving the bulletin or re-reading regions. A failed municipality validation blocks a requested complete bundle, while an independently requested good regional result survives. A prior complete visible release stays available until its replacement validates. A table requested independently may have its own revision. A multi-role snapshot must bind one coherent edition and the exact declared role set.

### 2.3 Implement shared mechanics once

1. Add an occurrence codec and resolved asset contract under `actions/model/`. Consume it in preparation, intake, named planning, producer matching and storage identity. Keep calendar rules in the domains. Preserve separate `published`, `modified`, `captured` and `observed` fields when known.
2. Extend the statistical service with role declarations and a dependency closure. A role declares required source fragments, mandatory validations, support roles, return schema and allowed uses. A simple source supplies one role and default methods. A specialised source can stream several outputs from one material.
3. Keep `statistical_csv.encode_group` and `verify_group` for compatible single tables. Register a streaming profile codec where the physical CSV is source-shaped. Bind its exact bytes and profile fingerprint to the internal record reference. Group commits use a small manifest of references in the internal store. Check bounds before decoding, including the existing 128 MiB data and 8 MiB descriptor limits where that codec applies. Bound expansion, row width, number of rows and temporary space separately.
4. Add a profile reader at `sdk/space/acquisition/records.py` and an approved use projection in `contributions.py`. Bind data checksum, method, domain profile, required coverage and use. Remove the original-parent check only where the new evidence contract proves the requested use. Preserve direct `records → wiki`, `records → records` and optional `records → universe`.
5. Keep discovery, parsing, semantic mapping, alignment, calculation, presentation and storage as separate calls with typed results. After parsing, a domain may invoke a named procedure before retention. Changing a display or an alignment rule invalidates only the dependent results. Derive a material identity from bytes, a parse identity from material plus parser, layout and closed source selection, and a transformation identity from input plus procedure, rules and parameters. An already applied unit or date procedure is idempotent. A rule change rebuilds from native values.
6. For local storage stage and validate each data file, publish by atomic replacement where supported and switch a complete group reference only after all checks. On storage without atomic multi-file publication, readers needing a snapshot use the committed manifest. A plain directory scan encountering mixed revisions reports an unresolved set. A prior immutable revision or backup and an interrupted-write cleanup path are required before destructive retirement.

## 3. Population files people can use directly

### 3.1 Exact output contract

Use one flat directory `records/russia/authorities/rosstat/population-municipalities/` relative to the data root. The unsuffixed source is the bulletin. `-OP` denotes an operational estimate. Each filename is a complete key for the visible current edition. The date at the front describes the observation. The year of a mean describes its whole calendar interval. Accept only the following anchored combinations, with a real calendar date and a reviewed source channel.

| Code | Example basename | Exact CSV header | Grain |
| --- | --- | --- | --- |
| PR | `2024-01-01_POPULATION.csv` | `region,total,urban,rural` | One regional perimeter on 1 January in the bulletin |
| PO | `2024-01-01_POPULATION-OP.csv` | `region,total,urban,rural` | Same grain, operational channel, independently selectable |
| PA | `2023_POPULATION-AVG.csv` | `region,total,urban,rural` | Published 2023 mean from the 2024 bulletin. No inferred annual field in either stock file |
| PM | `2024-01-01_POPULATION-MUN.csv` or `2024-01-01_POPULATION-MUN-OP.csv` | `region,municipality,total,urban,rural` | One municipal entity in its subject. Municipality includes its type and the necessary parent names |
| PL | `2024-01-01_POPULATION-LOC.csv` or `2024-01-01_POPULATION-LOC-OP.csv` | `region,locality,total,urban,rural` | Optional separately requested published localities, with full qualifying parent path. Only where the source exposes them |

`regions` is the normal regional request. It writes one four-column file. A request for `municipalities` writes only PM. PA and PL have separate roles. An explicit all-tables request expands only to applicable roles and reports the expansion. An explicit unsupported mean or locality request returns a reason. For population use no per-year subdirectories, unrequested empty files, row numbering, ID, perimeter code, date, hash, status, source name, method, JSON or auxiliary columns. Municipal tables need one more real dimension because names repeat across subjects. Keep scope names meaningful in the first two cells. A code lookup or crosswalk belongs to a separately requested reference service.

Write UTF-8 without BOM, comma delimiter, minimal CSV quoting, LF and one final newline. The first field contains the readable regional name in the language of the source. It must include the territory qualification where needed. Counts are base-10 non-negative integer persons. A reported zero is `0`. An unavailable value is empty. A malformed number is a parsing finding that blocks the affected certified result. It cannot quietly become a blank. Do not infer a rural zero by subtracting two equal reported numbers. Keep accepted missingness distinctions in the result of the check when the source provides them. A detached empty cell means unspecified missingness.

| Code | Illustrative region label translated for this document | Total | Urban | Rural |
| --- | --- | ---: | ---: | ---: |
| E1 | Belgorod Oblast | 1500659 | 980243 | 520416 |
| E2 | Arkhangelsk Oblast including Nenets | 998072 | 778127 | 219945 |
| E3 | Arkhangelsk Oblast excluding Nenets | 955848 | 746545 | 209303 |
| E4 | Tyumen Oblast including both autonomous areas | 3890800 | 3158201 | 732599 |
| E5 | Tyumen Oblast excluding both autonomous areas | 1615454 | 1094117 | 521337 |

These are bulletin stocks on 1 January 2024. The example codes are document references only. The CSV begins with `region`. For E2 and E4 the source shorthand is ambiguous if copied out of context. Expand it with a reviewed human-readable label. Reading the four fields plus the path must recover the same regional perimeter without another file.

The existing collection is defined by `domains/rosstat/common/population/editions.py` and `domains/rosstat/routes.py`. Preserve the four collection components. Today `sdk/space/layout/naming.py:94–121` prepends the year and can drop a table token when only one member is present. Both would make this contract fragile. Add a profile-specific renderer and inverse before the generic naming fallback, shared by `sdk/space/execution/publication.py` and `sdk/space/acquisition/groups.py`. A role must receive the same basename when saved alone or with siblings. `shared/data/space/refs.py:68–89` already accepts a single filename. Keep the existing generic policy for unrelated collections. Test all file combinations, case-insensitive collisions, wrong folders, unsupported suffixes, invalid dates and ZIP extraction on a clean machine.

### 3.2 Measured redesign

The measurement set comprises bulletins for 2012–2024 and operational estimates for 2020–2025. All 19 regional exports and the first 100 data rows of each corresponding municipal export were examined. The municipal sample is geographically clustered. It establishes concrete failure cases and cannot estimate national proportions.

| Code | Observation | Implication |
| --- | --- | --- |
| M01 | 1,646 regional stocks, 2,544,636 bytes. Escaped `cell_evidence` fields alone account for 1,531,283 bytes, about 60.2% | Repetition is structural. Dropping one field leaves the identity and status duplication |
| M02 | 609 mean rows across seven bulletins, all reportable separately | Preserve the means through PA and remove six largely empty mean-related columns from PR and PO |
| M03 | 1,644 complete stock triples balance exactly. The other two have missing rural values | Check equality whenever all three are reported. Do not fill the other two |
| M04 | 435 matched region-perimeter pairs across 2020–2024 have identical totals across channels. Four comparison rows differ in components or presence | Preserve the two publications and select once per coherent role. Never merge the cells of two vintages |
| M05 | Kaliningrad urban in 2020 is 786313 in the bulletin and 786325 operationally. North Ossetia urban in 2023 is 430138 and 430141 respectively | A total-only parity test misses genuine component revisions |
| M06 | St Petersburg in 2022 and 2023 has an empty operational rural cell and a reported bulletin zero | Require distinct CSV and typed readback outcomes |
| M07 | Among 1,900 sampled municipal rows, 58 with values were classed as `unknown`. Examples include the urban-type settlement Enem and inter-settlement territory | Fix entity classification before publishing a clean list. Retain a diagnostic count and examples for every unresolved value-bearing row |
| M08 | Among 1,500 sampled settlement rows, 948 carry a code and 552 lack one | A code-only key discards valid cases. A name-only join across years is unreliable |

To reproduce the size estimate, group existing rows by channel and issue. Project the unmodified `source_label,total,urban,rural` under the new header. For rows with `average_start` project the same label and three `average_*` amounts to a separate file by year. Keep their order and use the exact encoding above. The resulting 26 streams contain **141,795 bytes**, 2,255 rows plus 26 headers. This is a 94.43% reduction in visible CSV bytes. Final spelling cleanup and geographic qualifiers can change that figure. It measures neither runtime nor storage of internal checks. No full municipal size claim is implied.

### 3.3 Rectify the data model at the source

`domains/rosstat/common/population/records.py` lines 13–38 put source identity, a physical row hash, repeated component statuses and cell evidence into `COLUMNS`. `RecordWriter.add` serialises those dictionaries. The inverse expects the same shape. `domains/rosstat/methods/population/values.py` lines 66–142 distinguish values and classify municipal strings, then mix physical origin and observation. A final-stage column drop alone would break validation, geography, the mart and reconstruction.

Retain a transient parsed row with the raw label, header context, components and source coordinates. Keep these out of the statistical file. A subsequent domain procedure chooses an unambiguous readable name, removes layout-only whitespace and resolves territorial scope with the dated alias dictionary. Keep the existing special cases for the abbreviated 2018 regional sheet and early federal cities in that dictionary. Formal harmonisation into canonical geography and indicator IDs remains separately callable. Test `read(write(table), path)` against the statistical content, independently of source row positions.

There are two existing extraction paths to reconcile. `domains/rosstat/methods/interpretation/population.py:17–55` hard-codes three bulletin layouts from 2022–2024 and checks a specific municipal worksheet. `domains/rosstat/methods/population/extract.py` and `common/population/editions.py` cover the longer two-channel history. `series/population.py` exposes the former through standard table methods and the latter through the specialised encoder. P22.2 must make the standard commands and grouped operation use the same physical role definitions. Run both against the three overlapping editions before deleting the duplicate edition list. Do not lose the title, units, date or code-header checks in the shorter path. Isolate this work to the population binding.

### 3.4 Statistical meaning outside the CSV

Register the following six existing metric identities from `domains/rosstat/common/population/records.py:195–218` through a population-specific declaration under `domains/rosstat/common/population/`. Register human-readable names in both supported languages and bind them to the dates and scopes below. A source qualifier and geographic grain belong to the typed projection. They require no extra CSV columns.

| Code | Table and native field | Projected identity | Meaning and eligibility |
| --- | --- | --- | --- |
| PI1 | PR, PO, PM, PL · `total` | `population.total` | Permanent population in persons on the reference date. Only a regional stock may supply the regional office denominator |
| PI2 | Same · `urban` | `population.urban` | Reported urban component under the same municipality or region |
| PI3 | Same · `rural` | `population.rural` | Reported rural component. An empty field remains unavailable |
| PI4 | PA · `total` | `population_mean.total` | Published average permanent population over the full calendar year |
| PI5 | PA · `urban` | `population_mean.urban` | Published annual average urban component |
| PI6 | PA · `rural` | `population_mean.rural` | Published annual average rural component |

The physical reader can return four regional fields without any long-table expansion. For alignment select the requested fields, resolve names and perimeters once per distinct territory, attach the time basis from the path, and emit the selected observations in persons at scale one. For a regional stock use total, urban and rural as separate quantities. For an annual mean check the publisher's documented rounding before interpreting a one-person discrepancy. Re-running the statistical projection must leave the visible source file byte-for-byte unchanged.

## 4. Population extraction, selection and dependent results

### 4.1 Edition contracts

Keep `domains/rosstat/common/population/editions.py`, `methods/population/books.py` and the archive safeguards. Check carrier signature, permitted members, worksheet header, unit in persons, date and source roles before reading values. Use the reviewed sheet alias within that edition, with Unicode and spacing normalisation for candidate search only. Require a unique matching layout. A similarly named sheet in a new year is a candidate for review.

| Code | Issue and physical source | Exact extraction and checks |
| --- | --- | --- |
| B12 | 2012 bulletin, XLS table 35 | Subject rows supply 84 regional perimeters. Expose municipal detail separately. No code dependence |
| B13 | 2013–2014, balance table 4 and municipal table 33 | Join three closing count columns G on validated subject and perimeter. 85 regional perimeters against 84 subject positions in municipal data. Check each component sheet independently |
| B15 | 2015–2016, balance table 4 with tables 34 and 36 respectively | 87 regional, 86 municipal subject positions. Preserve reviewed archive spelling exceptions. Codes become available in 2016 |
| B17 | 2017, balance table 4 and municipal table 36 | 87 and 87. Exclusive Arkhangelsk is present in the municipal source. No mean derived from rounded thousands |
| B18 | 2018–2021, table 1 XLS and municipal XLSX tables 26, 26, 25 and 27 | 87 stock rows each and a distinct 87-row previous-year mean. Read only the members needed by the selected roles |
| B22 | 2022–2024, single XLSX, table 1 plus the reviewed municipal sheet | Same stock and mean roles. No municipal codes in 2022 and 2023. Review the repeated Nenets block in 2023 |
| OP | Operational 2020–2025, municipal sheet | Obtain 87 unique subject stocks from reported subject lines, never by summing detail. No annual mean. Codes absent in 2023. Check repeated 2023 Nenets entries independently |
| NEXT | Bulletin after 2024 or operational issue after 2025 | Inventory, inspect and qualify each real candidate, including the next available annual release. Admit under a tested layout fingerprint and explicit year rules. Keep unreviewed materials available for inspection |

Use `BUL_MO_YYYY` with the qualified ZIP, RAR or workbook handling. A repacked carrier retains its own byte identity and the underlying member checks. Use Latin C in `Chisl_MO_01-01-YYYY.xlsx` for normalised names. Accept the existing scoped Cyrillic initial and 2022–2023 site variants on input. A filename by itself never proves the member, table or year.

### 4.2 Municipal hierarchy and validation

1. Parse the region header, current parent, heading level, type, indentation, merged context and optional code as a state machine constrained by the edition. Recognise municipal districts, urban and municipal okrugs, intra-city municipalities, urban and rural settlements, and inter-settlement areas. Distinguish an urban-type locality from a settlement municipality. Reset parents on a new subject or parent level. Invalid transitions stop the affected partition.
2. Emit one PM row per reviewed municipal unit. Use a readable full parent chain within `municipality` when a lower level needs it. Escape the path separator deterministically. Keep the legal type in the name. Route settlements in the geographic sense to PL only when they are actually published. Country, district and subject controls, headings, subtotals and repeated labels do not become PM rows. No summing parents with descendants.
3. Preserve TERSON-MO as text where present, including leading zeroes, in the optional mapping evidence. Do not infer OKTMO or historical continuity from its appearance. Maintain a dated mapping keyed by source system, channel, period, region, parent chain and entity. A restructuring is a new relationship unless a reviewed transition permits comparison. A valid unmatched local table is useful even when a longitudinal join is unavailable.
4. For both 2023 channels compare the repeated Nenets subtrees by qualified paths, kinds, values and missingness. Keep occurrence counts in the check report. Collapse a proven duplicate once. A disagreement blocks the affected role with both source locations. Never drop a value-bearing unknown row simply to make the output clean.
5. Produce conservation counts per sheet. Input rows equal emitted rows plus separately routed controls, sections, duplicate occurrences, excluded roles and unresolved rows. Require zero unexplained omissions. The existing 2024 corpus expectation of 20,407 populated total positions checks extraction coverage. Reconcile it by category before fixing a new PM row count.
6. Apply person-count integrality, non-negativity, stock component equality and uniqueness of fully qualified names within each role. Compare regional totals to controls with mutually exclusive coverage, using 83 perimeters in 2013–2014 and 85 from 2015 for the reviewed national comparisons. Keep inclusive rows available for matching consumers. For 2012 check its own coverage. Compare parent and children only for a documented complete disjoint partition.

### 4.3 Independent consumers and replacement of old exports

| Code | Current owner | Required change and test |
| --- | --- | --- |
| PC1 | `domains/rosstat/methods/population/extract.py` and `actions/operations/records/extraction/population.py` | Pass declared roles and support requirements. Read one material once. A table 1-only request skips the municipal member whenever the edition permits |
| PC2 | `sdk/space/acquisition/population.py`, `planning/objectives.py` and `planning/requirements.py` | Replace hard-coded pair eligibility with a role manifest. Admit a validated visible PR by itself. Reject an inconsistent complete group. Test no-original, no-retention and optional-original paths |
| PC3 | `domains/rosstat/common/population/selection.py` and `sdk/space/population.py` | Preserve bulletin preference, distinct cutoffs and digest pins. Use OP when the bulletin is absent by policy. A known failed or ambiguous bulletin yields an explicit unresolved decision, with an explicit OP request still possible |
| PC4 | `sdk/analytical/regional/population.py` and `actions/products/regional_mart/periods/inputs/real_economy.py` lines 165–194 | Replace direct header inspection, `publication_id` and `cell_evidence` decoding by one typed regional iterator. Use 1 January as the source date. The mart alone can display the previous day |
| PC5 | `sdk/space/derivations.py` and `sdk/space/acquisition/contributions.py` | Supply exact 1 January total and matching perimeter to density. Project urban and rural counts independently. Give means an interval basis. A PM subject header can never contribute another regional fact |

Prefer rebuilding from checked originals. When only the old records exist, provide a bounded, explicit one-time converter outside normal resolution. Verify the old schema and digest when present, recover scope and observation basis, split means, run hierarchy checks and mark uncertain branches for review. Compare old and new values by semantic keys and publish a discrepancy report. Never require re-downloading historical files. Stage outputs in isolation, verify the fresh-process read without the original or registry, switch the visible inventory, then retire the legacy reader after a recoverable copy is confirmed. Migration of any external collection is a separate operator action.

## 5. Minfin source catalogue and actual parsers

### 5.1 The 13 entry points

`domains/minfin/common/access.py` defines four official indexes. `common/publications.py` binds the document IDs and filenames. All 13 IDs were present in preserved listings. The following periods and row counts come from extracted workbook text. Dates in the card column describe the observed listing. Neither a formatted month nor a text line number proves the native Excel cell type or coordinate.

| Code | Series after `minfin.` | Card namespace and ID | Listed date | Content to support |
| --- | --- | --- | --- | --- |
| F3M | `fedbud.annex3.monthly` | `id_57:80042` | 2026-11-12 | 3.3, Jan 2011–Oct 2026, 190 periods, 47 coded rows |
| F3Q | `fedbud.annex3.quarterly` | `id_57:80039` | 2026-11-12 | 3.2, 2011 Q1–2026 Q3, 63 × 47 |
| F3Y | `fedbud.annex3.annual` | `id_57:80041` | 2026-05-05 | 3.1, 2006–2025, 20 × 47 plus four uncoded numeric lines |
| C8M | `conbud.monthly` | `id_57:93447` | 2026-11-12 | 8.3, Jan 2011–Sep 2026, 189 × 28 |
| C8Q | `conbud.quarterly` | `id_57:93448` | 2026-11-12 | 8.2, 2011 Q1–2026 Q3, 63 × 28 |
| C8Y | `conbud.annual` | `id_57:93449` | 2026-05-05 | 8.1, 2006–2025, 20 × 28 plus three uncoded numeric lines |
| S6M | `subbud.monthly` | `id_57:88391` | 2026-11-12 | 6.3, Jan 2011–Oct 2026, 190 × 33 |
| S6Q | `subbud.quarterly` | `id_57:90142` | 2026-11-12 | 6.2, 2011 Q1–2026 Q3, 63 × 33 |
| S6Y | `subbud.annual` | `id_57:90143` | 2026-05-05 | 6.1, 2006–2025, 20 × 33 plus four uncoded numeric lines |
| NW | `nwf.flows` | `id_57:93488` | 2026-11-13 | `Dannye_20261101.xlsx`, Jan 2008–Oct 2026, 226 months, 20 numeric series |
| NV | `nwf.volume` | `id_4:27068` | 2024-11-08 | DOCX fund volume. Confirm the as-of date inside the document |
| NP | `nwf.preferred_shares` | `id_4:300002` | 2023-11-20 | DOCX placement details. Require proof of the subject from internal headings |
| ND | `nwf.veb_deposits` | `id_4:117699` | 2024-11-08 | Legacy DOC deposit publication. Require controlled conversion and schema verification |

The annual, quarterly and monthly members on one page are different assets. Select by page, namespace and stable ID with compatible file identity, title and type. Support varying filename punctuation, case, long dashes and the actual `_mes`, `_mesyats` and `_Kvartal` endings. Quarantine contradictions, duplicate matching cards, an HTML error page in place of a workbook or a nominally current link to a different annex. Retain the checked index acquisition once per compatible request. A missing sibling does not invalidate a uniquely established card when the requested coverage is proved.

A comparison of all 13 cards should need four successful page reads under a single network policy and observation window, followed by at most one acquisition per requested distinct material, excluding retries and necessary pagination. An unchanged card is a hint. Distinguish listing freshness from byte equality, period extension and a historical correction. A new path with unchanged bytes reuses the parse. New bytes with the same last period require a revision comparison.

### 5.2 Keep the useful primitives and replace the assumptions

| Code | Code evidence under `domains/minfin/` | Required implementation |
| --- | --- | --- |
| MF1 | `common/semantics.py` lines 18–44 defines default rows 1, 2, 3 and fund rows 2, 5 | Replace the universal defaults with a domain-owned row catalogue and family overlays. Keep a selectable headline set |
| MF2 | `methods/tables/budget.py` lines 8–52 chooses a row with most recognised periods among the first 12, minimum two, and requires one sheet | Discover candidates with the existing bounds. Prove annex, perimeter, unit, period grammar, header band and row anchors. Reconcile every column in the selected span |
| MF3 | `methods/interpretation/budget.py` lines 54–113 expects numeric codes, skips missing codes, uses label prefixes and admits runtime `row_rules` | Use section plus exact reviewed label alternatives and effective date. Handle multiline labels, uncoded numeric lines and validity spans. Fingerprint actual resolved rules. Reject unreviewed caller overrides on the public route |
| MF4 | `methods/interpretation/budget.py` lines 19–45 supports stock and interval bases. `common/periods.py` and `common/numbers.py` centralise parsing | Extend bases for opening versus closing position, rate and reference data. Preserve numeric types and cell formatting before textual fallback |
| MF5 | `methods/validation/budget.py` lines 22–29 applies an absolute 0.05 residual check, and compares fund totals | Separate structural failures, rounding envelopes, publication discrepancies and consumer requirements by period |
| MF6 | `methods/alignment/budget.py` and `series/_budget_commands.py` | Require a real projection through version-independent domain dictionaries with indicator, basis, perimeter, scale and definition identity. A changed dataset wrapper alone does not establish harmonisation |
| MF7 | `routes.py` lines 25–28, `common/semantics.py` and `methods/interpretation/documents.py` | Move required text, field locations and semantic scope into three source-owned document profiles. Raw caller-provided fields remain a development aid only |

### 5.3 Physical recognition and native output

1. Inspect all sheet names and visibility, merged ranges, date system, formula caches, header cells and a bounded set of row anchors. Normalise NBSP, narrow spaces, line breaks, dash variants, Unicode and repeated whitespace for comparison. Preserve originals in transient evidence. A numeral in a sheet name alone cannot identify an annex. Match exact qualified aliases or a unique full structural signature. Reject an unresolved tie.
2. Locate code and label columns relative to the period grid. The current A/B/C defaults are a hypothesis to verify on native books. Distinguish a numeric fiscal year from an Excel date serial using type, format, workbook calendar and row context. Read native dates before formatted strings. Accept reviewed month forms, Russian quarter abbreviations with or without spaces and years. Include mixed-language month renderings and the first annotated January of the fund in tests. Resolve abbreviated years against declared source coverage.
3. Build a strictly increasing calendar, flag duplicates, unparsed internal header slots, truncated ranges and gaps. Accept a deliberate gap only with coverage metadata. Scanning recognised headers and skipping all failures can silently lose a month. Map row labels with their full hierarchical code as text. Strip a terminal separator only. `2.10` and `2.1` differ. Preserve indentation and merged ancestry through recognition. Never reconstruct a lost trailing zero by guessing.
4. Distinguish headings, coded lines, uncoded sublines, control totals, note markers, genuinely empty cells and unknown numeric lines. A selected missing row is a failure for that selection. An extra numeric row blocks a full-coverage claim and produces a review finding. A known unselected row is not an error. Read multiline federal `4.1.1` as one logical label with the exclusion of account-balance changes.
5. Read native numerics as decimals with unit and formatting context. For text, accept only an approved grouping and decimal grammar. Handle signed spaced amounts, non-breaking spaces, decimal comma, displayed grouping comma and decimal point, negative zero and attached notes. Preserve the difference between `- 0`, a dash, empty and `0.0001`. A missing formula cache is an unresolved value. Never calculate an untrusted workbook formula during ingestion.
6. Use a single native record per logical matrix. Under `records/russia/authorities/minfin/{fedbud,conbud,subbud,nwf}/` use e.g. `2026-11-12_ANNEX3-M.csv`, `2026-11-12_ANNEX8-Q.csv`, `2026-05-05_ANNEX6-Y.csv`, `2026-11-13_NWF-M.csv`. The prefix identifies the reviewed edition date by profile. For an undated card use the explicitly distinguished capture form `CAP-YYYYMMDDThhmmssZ`. Preserve collision history in the store and require a pin for unordered revisions.
7. For budgets use `line,indicator,<ordered periods>` with native codes, descriptive labels and periods such as `2026-01`, `2026-Q1` and `2025`. Give each uncoded subline a reviewed mnemonic within its parent, visibly distinct from source codes. Units are constant for that profile. For the fund use `line,indicator,unit,<ordered months>` since units vary. Keep every accepted native amount at published scale. A downstream iterator yields typed observations lazily. Do not copy one metadata envelope per cell.
8. Save only full validated coverage under canonical matrix names. A small subset can be returned, exported or retained under an explicit registered subset name. A partial selection cannot replace a complete history. The compact profile plus filename must fully determine basis and scope on offline re-import. Test independent extraction, encoding, reopening and harmonisation without network or original.

### 5.4 Documents are independent fiscal sources

The listings establish three document candidates. Their actual bodies were unavailable for this research. Treat every field below as a specification to qualify against real content. Do not hard-code invented coordinates, issuer lists or values.

| Code | Recognition and proposed statistical grain | Required rejection test |
| --- | --- | --- |
| NV | Confirm heading, as-of date, fund volume and source units. Identify RUB amount, USD equivalent and GDP ratio only if separately reported. One validated value per measure and date | A nearby historical comparison or a publication date cannot substitute for the observation |
| NP | Confirm that the generic filename actually covers preferred shares. Use institution, instrument, date, reported quantity or amount and unit where available. Establish which lines are totals | Reject a different placement report with the same filename stem, merged headers or duplicate institutions without a qualifying instrument |
| ND | Verify DOC signature and deposit subject. Bind the converted DOCX digest to its DOC parent and converter identity. Extract institution, instrument, reported time basis, balance and denomination when proven | Missing conversion provider yields an explicit capability outcome. A retained validated conversion or records must work offline without that provider |

Implement anchored paragraph and table extraction with a reviewed reading order and explicit row and column header tests. Use a configured local conversion provider for legacy DOC. A deterministic conversion is technical. Keep original retention optional and separate. On a host lacking conversion, support direct use of a verified preconverted input. The full qualification host must run the real conversion and compare the resulting table to independent human transcription. If a document only contains narrative, specify the actual supported fields or a reviewed document-only purpose before claiming completion.

## 6. Fiscal indicators, calculations and verification

### 6.1 Domain-owned indicator lists

Create `domains/minfin/statistics/indicators.py`, `members.py`, `bindings/{federal,consolidated,subjects,fund,documents}.py` and `profiles.py`. Import them through `domain.py` using the existing statistical catalogue. An indicator owns its stable ID, Russian and English titles, definition, quantity kind, unit, scale, admissible dimensions and comparability. A binding owns source, sheet role, row signature, context, effective dates, original unit, time basis, perimeter, applicable procedures and any explicit breaks. Validate both directions. Two bindings to the same semantic key and period require a precedence or reconciliation rule.

| Code | Family and source lines | Target meaning and restrictions |
| --- | --- | --- |
| B0 | All, 1, 2, 3 | `budget.revenue`, `budget.expenditure`, `budget.balance`. Signed surplus positive. Use distinct federal, consolidated including state extra-budgetary funds, and aggregate subject-budget perimeters. The latter is a nationwide aggregate, with no individual regional split |
| B1 | Federal and consolidated 1.1, 1.2 and 3.1 | Oil and gas revenue, non-oil revenue and reported non-oil balance under the source definition. No substitution for subject-budget lines |
| B2 | Federal 1.2.1 and children 1–4 | Domestic production subtotal, domestic VAT, excise, profit tax and personal income tax. Keep the parent distinct from VAT |
| B3 | Federal 1.2.2 and children 1–3, 1.2.3 | Import-related subtotal, import VAT, import excise, import duties and other receipts |
| B4 | Consolidated 1.2.1–1.2.7 | VAT, excise, profit tax, personal income tax, import duties, mandatory social contributions, other. Code 1.2.1 has a different scope from federal |
| B5 | Subject 1.1, 1.2 and 1.2.1–1.2.3 | Transfers from other budgets, own revenue, profit tax, personal income tax and other. Own revenue control uses 1 minus 1.1 only when comparable |
| B6 | All, 2.1–2.14 | Public services, defence, security, economy, housing, environment, education, culture, health, social policy, sport, media, debt service and general transfers. Split historical combined classifications by actual label and applicable years |
| B7 | Federal 4, 4.1, 4.1.1–7 and subordinate lines, 4.2 and children | Financing, domestic and external sources, borrowing and repayment, budget lending, disposals, exchange effects, balances and other sources. Keep reported signs and excluded components |
| B8 | Subject 4, 4.1–4.4 and borrowing/repayment children | Securities, budget loans, bank credit and other financing. Separate net and gross lines |
| B9 | Consolidated 4 | Unallocated single tax account balance. Treat as a position subject to the source date rule. No period differencing as a YTD revenue flow |

The nine editions have 324 coded row occurrences, including repeats across frequencies, and eleven additional uncoded annual candidates. Build a coverage test for all of them. Retain the debt-service inclusion line and historical culture/media, health/sport and transfer splits where present. Some annual lines apply only to the earlier years. Treat empty later functional detail separately from a zero. Bind preliminary markers to the specific workbook notes. Review the change in reporting basis from 2023 and pre-2011 classifications before linking series. Do not add federal, consolidated and subject aggregates together.

### 6.2 Fund rows have different units and dates

| Code | Source lines | Interpretation |
| --- | --- | --- |
| N1 | 1 and 2 | Opening position and closing `nwf.total` in billion RUB. Preserve the reference month and boundary. Verify the actual balance dates before converting them to calendar instants |
| N2 | 1.1, 1.1.1, 1.2 and 1.3 | Receipts, included placement income, withdrawals and currency/gold revaluation. Separate the included item from independent flows. Validate a bridge only under a reviewed sign and scope rule |
| N3 | 2.1 | Percentage of GDP. A formatted numeric fraction and a string with a percent sign map to one percent value exactly once |
| N4 | 3.1–3.3 | Closing USD equivalent in billions, income transferred to the federal budget, and estimated placement income at the central bank at period end. Keep distinct definitions and flow versus position bases |
| N5 | 4.1–4.7 | Central bank balances in USD, EUR, GBP, JPY, CNY, unallocated gold in tonnes, and RUB. Resolve scale by the actual notes and units before standardising. No raw sum across currencies |
| N6 | 5, 5.1 and 5.2 | `nwf.other_assets` and its RUB and foreign-denominated components. Preserve the distinction between denomination and valuation currency |

Rows 3 and 4 are section headings. Across the two observed workbooks, 225 months through September 2026 become 226 through October. All 4,500 common displayed numeric positions matched after consistent parsing. The later table adds 20 positions and has 225 consecutive opening-to-prior-close matches. Preserve that as a regression case, alongside a synthetic revision of an earlier month. Include the real footnoted strings `12 405,77³`, `13298,63⁴`, `142,04⁶` and `6,12⁷` in parser tests. A superscript note is recognised in its context. Stripping arbitrary suffixes from an unknown token is unsafe.

### 6.3 Numerical checks that the real publications require

For each of the 818 displayed budget periods, compare lines 1, 2 and 3 using signed integer tenths of a billion RUB. Set `residual = published_balance - (revenue - expenditure)`. The 2,454 displayed cells give 601 exact identities, 215 differences of 0.1 in absolute value and two larger discrepancies. Applying the existing 0.05 cutoff directly to these displayed amounts would flag **217** periods. This is a counterfactual on the displayed values. Native cached workbook numbers can have greater precision. A runtime rejection count requires the actual workbook reader.

| Code | Comparison on the inspected editions | Release requirement |
| --- | --- | --- |
| QA1 | Federal 2022 annual, 27824.4 minus 31119.0 gives −3294.6. Reported −3295.0, residual −0.4 | Keep the three published values. Inspect native precision, notes and later revisions. Flag the discrepancy on this period |
| QA2 | Consolidated 2022 annual, 53074.2 minus 55182.0 gives −2107.8. Reported −2107.6, residual +0.2 | Apply the same rules. No global tolerance increase to absorb these two cases |
| QA3 | Month-end YTD versus corresponding quarter, 562 of 567 headline comparisons agree | Five differences, all federal. Compare only common periods and compatible definitions |
| QA4 | Federal 2017 Q2 reports 8371.2, 8793.0, −421.8. June reports 7122.0, 7529.9, −407.8. All three quarterly values match July | Verify native headers and note references independently. Do not shift time or silently substitute July. Require explicit review for a combined comparable series |
| QA5 | Federal 2022 Q4 expenditure and balance differ by 0.1 from December. Across budgets 3 of 135 December versus annual comparisons and 2 of 135 Q4 versus annual comparisons differ | Keep frequency and release provenance. Period equality alone is insufficient for deduplication |

For each arithmetic control compute an interval from the reported or documented precision of each operand. With independent nearest rounding at step 0.1 the absolute bound for this three-term identity is 0.15. With different steps the bound is half the sum of steps for unit coefficients. For a weighted linear identity use absolute coefficients. Unknown precision yields a review finding. Compare raw cached numbers separately and disclose whether an exception only appears after display rounding. Keep `exact`, `rounding_compatible`, `inconsistent` and `not_testable` distinct. Structural errors block parsing. A source arithmetic discrepancy preserves native data, attaches the affected keys to the assessment and blocks calculations whose prerequisites require reconciliation. A strict release fails when a required input is ineligible. A display of reported values can carry an explicit warning.

### 6.4 Five existing fiscal calculations and two outputs

| Code | Registered target | Contract and negative case |
| --- | --- | --- |
| MC1 | `minfin.budget.period_flows` | Difference consecutive YTD flows in the same year, frequency, definition and compatible vintage. January and Q1 are the first flow. Missing predecessor leaves a gap. December YTD and an annual report stay independent |
| MC2 | `minfin.budget.changes` | Compare matching intervals or stocks under an explicit lag. Require same fiscal perimeter, classification, observation basis, scale and coverage. Reject a gap disguised as the previous row |
| MC3 | `minfin.budget.ratios` | Bind numerator and denominator by exact role and period. Validate sign policy and nonzero denominator. Return a labelled ratio or percent once |
| MC4 | `minfin.nwf.changes` | Compare eligible closing positions of the same unit, definition and valuation. Separate a change in stock from cash receipts and revaluation |
| MC5 | `minfin.nwf.liquid_assets` | The formula in `calculations/fund/definition_liquid_assets.py` is total minus other assets. October 2026 gives 13055.34 − 9476.86 = 3578.48 billion RUB. Identify this as a calculated residual. Require documentary equivalence before using an official liquidity label |
| MW1 | `minfin.budget.overview` | Produce a checked Wiki table of reported figures with frequency, fiscal perimeter, explicit optional period flows and alerts. No hidden cross-frequency substitution |
| MW2 | `minfin.nwf.overview` | Separate stocks, flows, currencies, tonnes, percentage and calculated residual in the presentation. No dependency on unrelated placement documents |

Calculations return new records with explicit basis and dependencies. A Wiki table consumes records. Preserve the existing CSV presentation where sufficient. An optional formatted workbook shares the same prepared data. Tests should call each calculation directly and through a product, then compare the underlying typed values and restrictions.

## 7. Remaining routes by source and product

### 7.1 Bank of Russia lending, funding, escrow and SORS

The 40-series workbook inventory is divided into 20 corporate, 11 household and nine funding series. Use `domains/cbr/domain.py`, the worksheet profiles behind `docs/current-how/cbr-worksheet-records.md` and the real-case readers below as the binding and qualification points. Keep inspected candidates distinct from proven economic roles. The decisive tests concern actual workbooks, checksums, outputs and restart.

| Code | Scope | Qualification and residual changes |
| --- | --- | --- |
| CB1 | C01–06, H01–02, F01–07 | 55 direct roles from 15 workbooks. Preserve date, currency, included components, source zeroes and withheld values. Test F06 applicability from 2019-07-01 and distinguish F07 household escrow |
| CB2 | C07–08 | Six debt/arrears and three issuance matrices. Derive nine APK records with formula, operands and controls. Exercise LPK independently. A publisher-shaped reproduction is a Wiki product |
| CB3 | C09–16, F08–09 | Verify the declared 45 roles against actual tabs, title, intervals, cash versus stock, currencies and components. Verify F09 budget level and account scope before assigning I18. Leave unresolved rows native |
| CB4 | H03–08, H09–11 | Qualify 36 roles and separately adjudicate nine mixed candidates. Verify acquired rights, units, quantities, loan populations and weights. Reject the sum of rates |
| CB5 | C17–20 | Check 8 districts × 16 activity groups on a complete grid, compatible dates and populations, borrower counts versus loan counts and C20 evidence for balances including acquired rights, benchmark and interest type |
| CB6 | `cbr.project_finance.escrow` | Retain optional HTML or XLSX original, parse and validate native records in memory or storage, reopen records alone to build `cbr.escrow.history` XLSX under Wiki. Test withheld data and periods of applicability. Never alias to funding F07 |
| CB7 | `cbr.sors.crosswalk` and `cbr.sors` | Pin 52 worksheet inputs for ten mandatory source roles per accepted date, optional history separately. Run restoration on the required source set without APK. Produce six debt and overdue records across region × activity for total, RUB and source FX. Verify all six before publishing the calculation snapshot |

For the regional lending and funding benchmark request 55 direct, nine native industry and nine calculated APK records. From 17 workbooks expect 73 distinct records, 64 consumed positions after a new process starts. Compare with the accepted prior calculations for the same editions, geography and controls. No file reads of original workbooks on the second run. Keep source-date selection and workbook-wide constraints when only one output is requested. A changed input invalidates its dependent records without a whole-domain refresh.

Use `sdk/analytical/sors.py` with `retain_inputs`, `reopen_inputs` and `restore(snapshot_id=...)`. Compare June and July independently and in sequence. Check feasibility, accounting margins, hierarchy, tolerances, solver status, required capabilities and sensitivity to a revised input. Test reading the six derived records without the solver and producing `cbr.sors.workbook` from them. A workbook-only result cannot satisfy a SORS records request. Measure elapsed time and memory separately from correctness.

### 7.2 Fourteen other CBR workbook series

`domains/cbr/series/_statistics.py`, `methods/interpretation/statistics.py` and the family declarations supply the starting contracts. Use the same physical inspection and matching as the lending profiles. Add a profile per genuinely different layout. Inventory all tabs including hidden ones, classify support and control sheets, and qualify only the demanded roles.

| Code | Series suffixes under `cbr.` | Work and test |
| --- | --- | --- |
| C1 | `monetary_statistics.annex_survey_dc` | Distinguish the adjusted annex and measure population. Prove the adjustment basis and vintage |
| C2 | `monetary_statistics.balance_odc` | Review four declared tab roles, assets and liabilities, sign conventions, balance checks and period alignment |
| C3 | `monetary_statistics.monetary_agg` | Verify five roles, month markers, visually similar Cyrillic and Latin abbreviations, amounts and rates |
| C4 | `monetary_statistics.survey_cb`, `survey_dc_new`, `survey_odc` in the same family | Verify the five declared roles per family including reported positions, transactions and changes by horizon. Keep institution coverage distinct |
| C5 | `exchange_rates.exchange_rate` | Separate monthly and quarterly data and shares. Confirm quote direction, denominator, unit, period average versus endpoint and currency applicability from the workbook |
| C6 | `household_finance.households_bm` and `households_om` | Separate balances and transactions, seasonal adjustment and frequency. Preserve revisions and separate unadjusted facts |
| C7 | `external_debt.debt_cur-mat_new`, `debt_maturity`, `debt_new` | Resolve variable year-range sheets, boundary overlaps, original versus remaining maturity, currency, sector and instrument. Conflicting overlapping cells require an explicit revision choice |
| C8 | `securities.debt_securities` | Keep nominal and market values and M/Q observations apart. Check instrument, maturity and holder dimensions on the actual layouts |
| C9 | `banking_sector_structure.obs_table_20s` | Inspect, identify, check, fetch and optionally preserve or deliver the original with strict size limits. Report the absence of an approved indicator profile. No automatic full worksheet expansion |

Roles in this table describe review targets. Each accepted role needs a real file and a signed-off cell comparison. A declaration or regular expression is insufficient. Assign an existing indicator only if the population, basis and unit match. Otherwise define an indicator and qualifiers inside the CBR catalogue. Avoid a second dictionary in the regional mart.

### 7.3 Reporting forms, technical formats and readables

The eight source IDs are `cbr.reporting_forms.f101`, `f102`, `f123`, `f134`, `f135`, `f802`, `f803` and `f805` in the same namespace. The corresponding calculations are `cbr.forms.fNNN.model`. The workbook is `cbr.forms.workbook`. A source field, a reviewed formula and a financial model have different evidentiary requirements.

| Code | Scope | Required result |
| --- | --- | --- |
| T1 | Archive and DBF | Select exact form, bank, issue, member and encoding. Preserve ordinals, deleted-record policy, field scales and identity in the technical export when required. Reopen without the archive if preservation permits |
| T2 | 101 | Separate opening and closing balances from debit and credit turnover. Qualify account, currency and period. Exercise zeroes, missing banks and duplicate accounts |
| T3 | 102, 123, 135, 802, 805 | Review each model against its actual field definitions and applicable bank/date population. Commit per-form field, formula, unit and time-basis fixtures. One form's successful decoding cannot certify another |
| T4 | 134, 803 | Close the known formula gaps using authoritative field rules and independent arithmetic. Preserve raw extraction while unresolved. Missing formula evidence keeps model acceptance open |
| T5 | Technical transport | `sdk/space/acquisition/dbf.py` currently looks for a companion under `readables` and invokes `operation.readables.restore_dbf`. Move the pair under the technical artifact contract. Keep independent export of the exact pair and optional Wiki CSV |
| T6 | AI transcription | `core/commands/publications.py` and `actions/operations/_transitions.py` must bind a genuine rendition, provider, source anchors, checks, confidence and review. A physical pass-through cannot establish transcription. A reviewed stored rendition can be opened offline |

Use retained technical artifacts in the existing artifact store, or an explicit transfer destination, without a new statistical stage root. An orphaned DBF CSV may be a useful detached table, but cannot prove faithful DBF reconstruction. Inventory old pairs read-only and import verified pairs on explicit migration. No automatic deletion. In each host admission test verify the distinction among source-only, records-only, technical-only and transcription-only retention. A deterministic test provider demonstrates orchestration. A user-facing AI capability requires the configured provider and real evidence.

### 7.4 Offices and the neutral population denominator

`domains/cbr/methods/tables/service_network/bank_offices/representation.py` demonstrates a directly readable wide CSV with a strict inverse. Its capture-specific columns are unnecessary for population. `sdk/space/derivations.py` lines 31–81 currently knows the office component roles and denominator. Keep the existing coupled calculation in `actions/catalog/neutral.py` and the component rule in `shared/data/datasets/comparison.py`. Move the duplicated source eligibility in `sdk/space/derivations.py` into domain bindings. Adapt `sdk/space/execution/density.py` and `actions/products/office_density.py` to verified direct operands as well as approved snapshots. Leave common orchestration and storage in the SDK.

| Code | Target | Required test |
| --- | --- | --- |
| OF1 | `cbr.service_network.bank_offices` | Live or delivered snapshot to records with an actual capture instant, bank identity and territorial grain. Multiple same-day captures remain distinct. Compare accepted snapshots. A future capture cannot satisfy a historical request |
| OF2 | `cbr.service_network.territorial_offices` | Use the publisher date and component definitions on either side of 2022-04-01. Verify totals and coverage. Do not substitute bank-level observations |
| OF3 | `regional.stationary_offices_per_100k` | For the reviewed 1 January calculation select the exact regional stock and perimeter. Calculate required stationary components divided by persons times 100000. Missing component, zero denominator, mean population, wrong interval or overlapping territory fails that result |
| OF4 | `cbr.offices.table` and `regional.stationary_offices_per_100k.table` | Present the accepted observations and derived records, preserving the comparison date and source dates. Offline read from four-column PR or PO must reproduce a qualified managed run |

### 7.5 Frank RG delivered workbooks

`domains/frank_rg/common/recognition.py` recognises 14 series. `routes.py`, `common/layouts.py` and `methods/tables/extraction.py` rely on supplied table rules. `CellRule` identifies individual cells and `CellAnchor` guards geometry. The missing work is a library of real report layouts, named data roles and mappings, including repeatable variable regions. The inventory scope is the supplied delivery. No online publisher completeness can be inferred.

| Code | Registered series within the stated prefix | Qualification focus |
| --- | --- | --- |
| FR1 | `frg.express.` — `issuance`, `issuance_cards`, `issuance_weekly`, `passives`, `portfolios` | Disambiguate exact titles and card subsets, native month/week versus calendar period, issue and as-of dates, flows and stocks |
| FR2 | `frg.rbm.` — `portfolios_q`, `volumes_cards_q`, `volumes_q` | Establish the actual quarterly, cumulative or snapshot basis from headings and notes. Validate total market versus institution and subgroup |
| FR3 | `frg.regional.` — `issuance`, `issuance_cards`, `issuance_mortgage`, `portfolios`, `portfolios_mortgage` | Resolve geography, bank/product, hierarchy, totals and overlaps. Cross-check selected rows against the full interpreted block |
| FR4 | `frg.special.mortgage_refinancing` | Separately review inclusion, units, denominator and time basis. Reject any automatically inferred equivalence to total mortgage issuance |

For each series run recognition over the delivered folder without staging files. Select by full report identity and native issue. Reject a defective or colliding delivery with a precise reason. Preserve the last accepted snapshot. Inspect an authoritative edition, a structurally different historical edition when available and an adversarial near-match. Define exact anchors, variable header ranges, table regions, blank and formula policy and allowed selections. Keep fixed cell rules for small stable forms. Add a bounded repeatable row-block rule for multi-bank or multi-region matrices. Put these profiles in `domains/frank_rg/statistics/`, reusing current identification, validation and numerical primitives.

Test a local-only call with no supplied `table_rules`, an update, a wrong report carrying a valid filename, a competing digest and restart from records. Route ambiguous deliveries to the existing rejection report. Folder maintenance and archive delivery remain explicit operations. Use synthetic fixtures in the repository and an operator-provided comparison manifest for material that cannot be redistributed. Real layout verification is open until each family has passed. A cell coordinate invented from the filename would make the catalogue misleading.

### 7.6 FNS remains a regression reference

Keep `domains/fns/domain.py`, `common/bindings.py`, `common/service.py` and `tests/integration/space/fns/test_goal_matrix.py` as the small-source reference for every shared change.

| Code | Required cases | Expected behaviour |
| --- | --- | --- |
| FN1 | `fns.1yur` Y1, Y2, Y3, legal-kind subsets | Respect Y2 availability from February 2021 and the January/February 2023 column change. Y3 remains a reported value with unknown accumulation interval. No fabricated period flow |
| FN2 | `fns.sme` M02 and M04 | Corporate microenterprises require M02, M05 and M06 controls. An M04-only request returns only its selected result. Preserve actual day 10 and add day 1 of the following month, including December rollover |
| FN3 | `fns.register_subtotals`, `fns.stock_change`, `fns.stock_share` | Explicit derived records. Protect overlapping totals, incompatible populations and missing predecessors. A repeated alignment leaves native values intact |
| FN4 | `fns.1yur.regional`, `fns.sme.regional` and combined panel | Separate products, single-source operation, compatible aligned dates and combined offline render. No mandatory network, archive or model during replay |

## 8. Public actions, examples and composition

### 8.1 A common callable inventory

A command invokes one checked capability. An operation defines a reusable transition with inputs, result ports, mandatory checks and optional explicit effects. A scenario binds a user purpose to existing operations. A cascade coordinates several scenario results and their release rules. The SDK plans and submits these definitions. Individual parsers and indicator dictionaries belong in their domains. The execution core owns dependency scheduling, cancellation, progress, journal facts and resources. Keep separate catalogues of actions and source bindings. Adding a new annual edition should normally touch one layout and its tests.

| Code | Commands and operations | Inputs, primary result and responsibility | Change |
| --- | --- | --- | --- |
| K1 | `command.material.list`, `command.publication.scan`, `command.issue.select`, `operation.source.check` | External listing or local inventory to dated candidates, selection and source assessment | Keep. Share one listing where policy permits |
| K2 | `command.inventory.inspect`, `operation.inventory.inspect`, `command.processing.assess`, `operation.processing.assess` | Existing inventory and demanded roles to availability, stale or missing coverage and options | Extend with path recognition, occurrence and use |
| K3 | `command.material.fetch`, `command.material.read`, `command.material.identify`, `operation.material.acquire`, `operation.originals.open` and `operation.originals.retain` | Locator, supplied bytes or retained original to checked material and optional receipt | Keep acquire, open and save independent |
| K4 | `command.workbook.decode`, `command.table.extract`, `command.table.interpret` and `operation.series.extract_workbook` | Material or physical evidence to source tables, native data and assessment | Keep. Require actual domain bindings without operator coordinates |
| K5 | `operation.series.extract_archive`, `operation.series.extract_document`, `operation.series.extract_structured.dbf` | Archive, document or DBF to qualified native data | Keep specialised readers and verify exact declared coverage |
| K6 | `command.records.extract_group`, `operation.records.extract_group` | One material and role closure to named native tables, checks and coverage | Create N16. Reuse population implementation behind a binding. Retire `command.rosstat.population.encode` and `operation.rosstat.population.extract` after all callers migrate |
| K7 | `command.records.validate`, `command.records.encode`, `command.records.commit`, `command.records.reconstruct`, `operation.records.encode`, `operation.records.retain`, `operation.records.open` | Table to visible data, optional managed receipt and independently readable table | Extend with compact profiles, portable import and group consistency |
| K8 | `command.observations.validate`, `command.observations.standardise`, `command.observations.align` and corresponding operations | Parsed or reopened data to a checked procedure result, applications, unresolved items and optional aligned projection | Keep selective procedures and full alignment. Reuse `command.coverage.observe` for source coverage separately from representation checks |
| K9 | `operation.calculate.flow`, `.change`, `.ratio`, `.formula`, `operation.comparison.prepare` and `operation.constraints.restore` | Compatible operands to a new independently returnable and retainable record | Extend source, comparison and solver bindings. Validate input vector before execution |
| K10 | `operation.universe.integrate`, `operation.universe.slice` and `operation.universe.derive` | Eligible observations to a supported model result or slice | Optional. Require qualified mappings and provider. Direct records paths bypass this facility |
| K11 | `operation.product.prepare`, `.render`, `.retain`, `command.product.verify` | Checked native, aligned or calculated rows to a representation and separate receipt | Keep. Verification precedes publication. A Wiki-only request never requires a record save |
| K12 | `operation.delivery.files`, `operation.delivery.zip` and `operation.release.publish` | Explicit members or rendered files to delivery or approved publication | Preserve relative paths, reject collisions and escaping names, ensure explicit partial policy |
| K13 | `command.technical.restore_dbf`, `operation.technical.restore_dbf`, `operation.dbf.export_csv` | Technical pair to physical evidence or the inverse | Implement N17, remove the old readables restoration identifiers and split conversion from retention |
| K14 | `command.publication.transcribe`, `operation.publication.transcribe`, `operation.readables.open` and `operation.readables.retain` | Material plus provider or accepted rendition to reviewed text and evidence | Implement N14, N18 and N19 and their named goal ports. Keep this optional capability away from ordinary workbook parsing |

### 8.2 Proposed public request examples

These are target integration tests for the existing `DataSpace`, `Goal`, `Request` and `Ref` API. The year grammar, new table bindings and product ports are proposed changes. Each example uses a separate test space. Bare strings such as `regions` name domain roles. The application supplies the path and permitted provider, never row coordinates.

**8.2.1 Open one supplied bulletin, return one region table and persist only the municipal table.**

```python
from stratbox.sdk import DataSpace, Goal, Ref, Request

population = "rosstat.population_municipalities"
source = Goal("book", target=population, result="originals", issue="2024",
              inputs={"material": bulletin_bytes}, retain=())
request = Request((
    source,
    Goal("r", target=population, result="records", issue="2024", table="regions",
         inputs={"material": Ref("book", "material")}, retain=()),
    Goal("m", target=population, result="records", issue="2024", table="municipalities",
         inputs={"material": Ref("book", "material")}, retain=("records",)),
), network="offline", forbid=("originals", "wiki"))
with DataSpace.open(root, mode="offline") as space:
    with space.run(space.preflight(request)) as run:
        regional_rows = run.goal("r").output("dataset")
        municipal_files = run.goal("m").output("group")
```

Repeat with `retain=("records",)` on `r` and no `book` or `m` goals in the next process. Use `read_from=("records",)` on the new `r`, omit its material input, and admit the four-column CSV through its canonical path. Assert zero material fetches and workbook decodes. For a known municipal-only failure, `r` must still be independently usable when its own validation succeeds.

**8.2.2 Resolve the federal workbook, calculate period flows, prepare a Wiki view, save only the view.**

```python
budget = "minfin.fedbud.annex3.monthly"
request = Request((
    Goal("ytd", target=budget, issue="rolling", result="records",
         table="budget", select=("budget.revenue", "budget.expenditure",
                                  "budget.balance"), retain=()),
    Goal("flows", target="minfin.budget.period_flows", result="records",
         inputs={"dataset": Ref("ytd", "dataset")}, retain=()),
    Goal("view", target="minfin.budget.overview", result="wiki",
         inputs={"reported": Ref("ytd", "dataset"),
                 "flows": Ref("flows", "dataset")}, retain=("wiki",)),
), network="registered", forbid=("originals", "records"))
```

Use `DataSpace.open(root, mode="update", network="registered")` with the registered fiscal hosts. A compatible source lookup should produce one index request, one file fetch, one header analysis and one selected matrix extraction before the two downstream uses. Repeat offline with `read_from=("originals",)` and then with complete retained budget records. In a separate request, retain `flows` under a derived profile and reopen them without the source. Never save them over YTD.

**8.2.3 Acceptance examples for other combinations.**

| Code | Request | Expected physical work |
| --- | --- | --- |
| EX1 | Select PR and PA of the 2024 bulletin with a complete table 1 and no municipal request | One member read and one shared scan. Return 2024 stock and 2023 mean. No municipal decoding where physically separable |
| EX2 | Federal M, Q and Y plus fund M from live sources | Two index reads in the ordinary successful case, four assets and independent matrix checks. A fund failure cannot invalidate the three budget results |
| EX3 | Regional offices plus existing PR and a standalone density output | Read only required components and stock. Calculate once. Persist only the requested derived dataset. No external lookup |
| EX4 | Project escrow original, records, Wiki and ZIP in one run | Fetch a selected issue once, feed the accepted value to both requested writes and the renderer. ZIP the requested members directly |
| EX5 | Weekly Frank RG plus the two FNS monthly registers | Independent intake. Retain the native week and align the two register dates through their own procedures. No implicit mixed-calendar aggregate |
| EX6 | Stored APK, SORS and fiscal records to three views | No source fetch, workbook parse, solver call or implicit recalculation. A missing required role fails only the dependent view |

### 8.3 Executor and scenario convergence

Use `actions/preparation/{selection,sharing,solver,lowering}.py` and `sdk/space/{planning/named,execution/producers}.py` for planning and binding. Compile goals into an acyclic graph. Share discovery by compatible owner, page, authority, filter, observation window and policy. Share material by admissible identity and revision. Share physical decoding by digest, decoder, required fidelity and compatible bounds. Group overlapping selections into one safe support closure, then project each named result independently. A larger read cannot silently expand the smaller result or leak unrelated validation failures. Incompatible authority, cutoff, checks or proof scope prevent sharing.

Schedule unrelated work in parallel under source, memory, CPU and store limits. Bound the number of open workbooks and solver jobs separately from HTTP transfers. Use checkpointing at page, member, row-block, calculation and commit boundaries. One cancelled consumer releases its claim. A producer with other active consumers continues. Retry transient acquisitions under the declared policy and never blindly repeat a possibly committed external effect. Preserve root-cause, blocked and cancelled states separately.

Keep the existing execution and journal infrastructure. Record planned and completed logical goals separately from physical reads, bytes, decoded sheets, rows, transformations, reused work, failed prerequisites, elapsed time and remaining known units. Keep unknown totals marked as such until enumerated. Journal factual transitions before asynchronous notification delivery. Test a slow observer, a disconnected recipient, journal replay, deduplicated delivery and interruption between file commit and receipt. Preserve independent action, operation, scenario and cascade correlation.

| Code | Existing route | Resolution |
| --- | --- | --- |
| SC1 | `scenario.series.refresh` | One source selection, role closure and explicit effects. Preview and run use the same plan |
| SC2 | `scenario.archive.originals` | Explicit file selection and safe ZIP. No acquisition of missing materials unless requested |
| SC3 | `scenario.analysis.prepare` | Bind accepted datasets, calculations and optional model uses. Forward typed results without staging |
| SC4 | `scenario.product.member` | Render exactly the requested member from a checked prepared result |
| SC5 | `scenario.regional_mart.build` | Converge the pilot recipe and full workbook planning into declared profile expansion, qualification and rendering |
| SC6 | `scenario.release.publish` | Verify manifest, completeness and destination before publication. Keep failed partial output separate |
| CA1 | `cascade.sources.refresh` | Share acquisitions across refreshes, keep per-source outcomes, reject incompatible snapshots |
| CA2 | `cascade.analysis.release` | Link accepted analysis to the release policy, avoid rereading intermediates, block a required incomplete bundle |
| HOLD | `scenario.kep2.render` | Frozen and absent from the completion request |

`actions/scenarios/regional_mart/recipe.py` imports the pilot profile while `sdk/analytical/regional/run.py` lines 164–270 orchestrate the broader path. Consolidate common planning and publishing in the action recipe. The SDK supplies options, storage and observation. Keep `actions/products/regional_mart/periods/catalog.py` as the sheet-plan owner. The existing `ru-core` has 81 sheets including navigation in each book. Existing `ru-macro` has 93/91/92 and includes industrial comparisons. Leave those contracts intact. Add **`ru-core-escrow`** as the explicit completion profile by composing the 81 core sheets and ten project-finance sheets. Expect 91 monthly, 91 quarterly and 91 annual sheets including navigation, with no deferred-source requests, diagnostics or artificial missing sheets. Verify exact sheet IDs, order, dates, links, cell types, missing values and formulas, including the 30 SME sheets. Keep office density standalone. Strict and partial releases use separate destinations.

## 9. Implementation sequence and engineering changes

### 9.1 Order, dependencies and first usable results

Preserve the P20–P25 responsibility boundaries. The suffixes below are implementation increments. Execute the dependency order rather than numerical sorting. **Start with P19.V and P20.0–P20.2. Deliver P22 population first, then P21 density and P23.M fiscal processing.** Gather real fiscal, Frank RG, form and CBR material from the start. Technical conversion and the other domains can proceed independently once their shared contracts exist. Population needs the compact file and group contracts. It has no dependency on a completed bank model or AI provider.

Use a separate reviewable change for each increment where possible. Each change includes tests beside the implementation and updates the relevant current behaviour documentation. Public examples run through the same catalogue as the SDK. Place parser fixtures under `tests/fixtures/<domain>/` and small synthetic tests under `tests/domains_target/<domain>/`. Keep large real cases external with a reproducible manifest. Do not copy entire working collections into source control.

### 9.2 Qualification and shared prerequisites

| Step | Depends on | Implementation and owners | Test, exit criterion and usable result |
| --- | --- | --- | --- |
| P19.V | Current declarations | Extend `tests/actions_target/test_catalog_census.py` with a separate capability matrix test. Inventory current proof, skipped cases and conflicting transitions. Run the existing FNS, CBR, population and release checks against the unmodified baseline | Freeze a reproducible before/after comparison. Every in-scope series and applicable calculation, product, scenario and cascade is accounted for. Record each existing failure separately |
| P20.0 | P19.V | Add `actions/model/occurrences.py` and domain codecs. Adapt `actions/preparation/goals.py`, `sdk/space/intake/recognition.py`, `acquisition/sources.py`, `planning/named.py` and `execution/producers.py`. Replace CBR-only issue conversion | Test annual population, fiscal rolling card, two monthly issues, native week and same-day captures. Pins, unknown publisher time, future-only and changed-URL cases resolve deterministically |
| P20.1 | P20.0 | Extend statistical profile registration and `sdk/space/layout/naming.py` with reversible domain paths. Adapt `acquisition/{records,groups,contributions}.py`, `core/storage/space/{record_groups,projections}.py` and `shared/data/space/refs.py` where necessary. Reuse existing publication intents | Extend `tests/integration/space/test_record_filenames.py`. Check managed and detached reads, corrupt CSV, collision, copy-only restart, ZIP root and interrupted publication. A usable CSV survives without original or catalogue |
| P20.2 | P20.0–1 | Create N16 definitions in `actions/commands/records/` and `actions/operations/records/`. Register named roles and their closure in `actions/catalog/statistics.py`. Update `actions/preparation/{selection,sharing,lowering,solver}.py` and the SDK producers | A two-role fixture gives one shared physical read, per-role outputs and independent effects. Inject one invalid role. Complete-snapshot replacement fails safely while an independent good result survives |

Do not start with a global CSV rewrite. Prove a single compact four-column table and a two-table publication. Keep the existing group codec available for consumers such as SORS that need an exact statistical inverse and companion data. Keep evidence outside the population records tree. Generalise a primitive only when an actual second family needs it.

### 9.3 Population and offices

| Step | Depends on | Implementation and owners | Test, exit criterion and usable result |
| --- | --- | --- | --- |
| P22.0 | P19.V | Add independent expected tables, edition summaries and count reconciliation under `tests/fixtures/rosstat/`. Preserve `tests/integration/space/test_population_corpus.py` source identities. Inventory every old consumer of `COLUMNS`, `rows`, `table_metadata` and the fixed pair | Cover B12–OP, 19 issues, 1,646 stocks, 609 means and the four bulletin/OP comparisons. Freeze differences before changing the reader |
| P22.1 | P22.0, P20.1 | Rewrite `domains/rosstat/common/population/records.py` into a compact writer and strict inverse. Add `profiles.py` and `naming.py` there. Bind PR, PO, PA, PM and PL in `domains/rosstat/routes.py` and the population-specific registration in `domain.py` | Golden CSV headers and directory tests. PR, PO and PA always have four columns. Preserve person counts, zeroes, missingness and the two overlapping oblast pairs. Offline scan needs no sidecar |
| P22.2 | P22.1 | Unify the two parsers described in section 3.3. Split `methods/population/values.py` into physical extraction, territory qualification and hierarchy handling. Update `books.py`, `extract.py` and `common/population/editions.py`. Keep new editions pending until checked | Verify three-sheet alignment, shifted headers, false sheet matches, units, national totals, no child double counting, repeated Nenets subtrees and 2024 conservation. Inspect all municipal rows in the native corpus |
| P22.3 | P22.2, P20.2 | Bind N16 through `domains/rosstat/series/population.py`. Add population-owned indicator definitions, units, permanent population scope, urban/rural members, mean and observation bases and aliases. Replace population branches in `sdk/space/planning/{requirements,objectives}.py` and `acquisition/population.py` | Run `test_population_records.py` with role subsets, no original, original only, direct supplied bytes and all saves forbidden. A missing municipal member need not block an independently provable regional table |
| P22.4 | P22.3 | Adapt `sdk/space/population.py`, `sdk/analytical/regional/population.py`, `actions/products/regional_mart/periods/inputs/real_economy.py` and the contribution bindings. Remove the direct CSV evidence reader after comparison | Run `test_population_consumers.py` with bulletin preference, failed announced bulletin, explicit OP, pinned correction, PR-only copy, date cutoffs and 1 January versus mart display. Compare a qualified optional model projection |
| P22.5 | P22.4 | Implement explicit old-export import in `sdk/space/intake/` with a domain adapter. Update `docs/current-how/{rosstat-data-route,data-space}.md` for population only. Remove old runtime bindings after migration tests | Rebuild a second clean space from available originals and another from old records. Compare all resolvable values and account for exceptions. Rerun is idempotent and preserves the previous collection on failure |
| P21.0 | P20.1–2 | Bind the two `domains/cbr/series/service_network/` sources, capture clocks and comparison policies. Adapt the snapshot and territorial readers, `sdk/space/execution/operations.py` and `actions/products/regional_mart/periods/inputs/offices.py` where applicable | Extend `tests/unit/cbr_offices/test_snapshot_replay.py`. Demonstrate two same-day captures, past cutoff, live-to-records and no immediate reread |
| P21.1 | P21.0, P22.4 | Consolidate neutral comparison and product eligibility as specified in section 7.4. Replace remaining SDK operand special cases. Keep derived records independent from the display | Extend `tests/unit/shared/qualifications/test_office_comparison.py`. Verify component boundary, no available denominator, wrong geography, zero and exact direct versus pinned result. Reopen the output offline |

### 9.4 Fiscal processing from discovery to Wiki

| Step | Depends on | Implementation and owners under `domains/minfin/` unless noted | Test, exit criterion and usable result |
| --- | --- | --- | --- |
| P23.M0 | P19.V | Collect native listings, nine budgets, the two NW vintages and the three documents. Create `tests/fixtures/minfin/` expected identities, manually verified cells, notes, calendar spans and exception keys. Include old and revised content | Reproduce section 5 identities and distinguish raw Excel from rendered precision. Report missing bodies individually. Work on the available matrices proceeds independently |
| P23.M1 | P20.0, M0 listing cases | Update `common/{publications,access}.py`, `methods/publications/discovery.py` and `routes.py`. Bind stable card and resolved edition through the shared occurrence mechanism | Four listings yield 13 compatible assets. Test renamed files, repeated IDs, mismatched extensions, ambiguous siblings, unchanged and silently revised history, redirected hosts and offline originals |
| P23.M2 | P20.1–2, M0 workbooks | Build `common/layouts.py` and reviewed budget/fund sheet profiles. Revise `common/{periods,numbers}.py` and `methods/tables/budget.py`. Add a dedicated fund layout. Preserve physical selection and logical header coverage separately | Native date, text, merged header, formatting, constrained period selection, duplicate calendar, numeric formats and note fixtures pass. Every column in a demanded span has a disposition |
| P23.M3 | M1–2 | Add federal, consolidated and subject bindings. Update `series/{federal_budget,consolidated_budget,regional_budgets}/`, `series/_budget_commands.py` and `methods/interpretation/budget.py`. Encode native budget matrices | Verify all nine histories, coded and uncoded lines, signed balances and 818 periods. Full and selected results agree at common keys. A fresh reader recovers the three perimeters and frequencies |
| P23.M4 | M1–2 | Implement `methods/interpretation/fund.py`, fund bindings and mixed-unit profiles. Move the movement workbook off headline-only budget rules. Keep all twenty rows separately addressable | Match 225 and 226 months, 4,500 common positions, twenty additions and opening controls. Fail ambiguous scale, percent duplication and invalid month basis |
| P23.M5 | M3–4 | Register `statistics/` definitions in `domain.py`. Revise `methods/validation/budget.py`, `methods/alignment/budget.py` and add fiscal control reports. Split native validation from economic eligibility | Reproduce the displayed residual distribution, compare native residuals separately and exercise QA1–QA5. Verify scale, historical breaks, semantic duplicates and aligned replay |
| P23.M6 | M5 | Update `calculations/{budget,fund}/` and `products/` for MC1–5 and MW1–2. Bind returnable derived group outputs and checked presentation inputs | Test January, Q1, missing predecessor, YTD versus annual, zero denominator, negative balance, stock and liquid residual. Public combined call shares extraction and replays its saved result |
| P23.M7 | M1, P20.1, real documents | Add source-owned document profiles and correct `methods/interpretation/documents.py`. Bind the controlled DOC conversion and verified DOCX replay. Remove required public coordinate arguments | Hand-check all three documents and corrupt near-matches. Missing provider affects only ND conversion. NV, NP, NW, budgets and prior validated records work independently |

### 9.5 Forms, transcription and remaining families

| Step | Depends on | Implementation and owners | Test, exit criterion and usable result |
| --- | --- | --- | --- |
| P20.3 | P20.1 | Implement N17 in `actions/commands/technical/` and `actions/operations/technical/`. Move restoration from `actions/operations/readables/dbf/`. Update `core/commands/{tabular_export,space_readers}.py`, `sdk/space/acquisition/dbf.py` and transition declarations | Verify archive, pair-only import, companion mismatch, encoding, ordinals and exact restoration policy. A technical pair never fulfils a transcription request |
| P20.4 | P20.3, P20.2 | Update `domains/cbr/series/reporting_forms/`, form model specifications, `domains/cbr/routes.py` and `sdk/analytical/forms/`. Register raw and calculated tables independently | Per-form native and model fixtures for all eight. Separate 101 balances/turnover, qualify 134/803 calculations explicitly. Rebuild a workbook from accepted records only |
| P20.5 | P20.0–1 | Implement N14, N18 and N19 in operations, `core/commands/publications.py`, goal ports, selection and storage. Validate source anchoring and review status independently of the provider | Fake-provider contract, actual configured-provider check, unavailable generation and offline reopen. Native workbook use is unaffected |
| P23.F0 | P20.0 | Update `domains/frank_rg/common/{recognition,layouts}.py`, publication methods and `sdk/analytical/frank_directory.py`. Keep maintenance opt-in | Run `tests/integration/notebook_tasks/test_frank_directory.py`. Confirm immutable inventory, bounded preflight and deterministic accepted or rejected deliveries |
| P23.F1 | F0, P20.1–2 | Add FR1–4 in four review batches under `domains/frank_rg/statistics/`. Bind in `series/`, `routes.py` and `domain.py`. Extend `methods/{tables,interpretation,validation,alignment}/`. Migrate `sdk/analytical/execution/context.py` | Extend `tests/domains_target/frank_rg/test_runtime_routes.py`. Fourteen real report identities have reviewed outputs, local replay, selection and negative fixtures without supplied coordinates |
| P23.C0 | P19.V, P20.2 | Close CB1–7 qualification. Adjust only failed worksheet profiles, `sdk/analytical/sors.py`, escrow, industry and regional bindings. Preserve a parity oracle until the independent comparisons pass | Run actual worksheet, 17-workbook regional, project escrow and two SORS cases. Meet the 73/64 counts, six solved tables per accepted day and records-only Wiki replay |
| P23.C1 | P23.C0 shared worksheet mechanisms | Bind C1–4 then C5–8 under `domains/cbr/series/` and the corresponding methods and statistical profiles. Keep C9 bounded. Audit remaining aggregate, historical and revision routes | Family-by-family native geometry, tab inventory, selected versus full extraction, period and unit tests. Thirteen reviewed families plus the declared OBS material route |
| P23.X | All domain increments | Recompute the section 1 matrix and the compiled catalogue. Review all unknown or unsupported cells, missing indicator definitions and invalid operation transitions. Keep explicit exclusions immutable | All 96 series have evidence at their required depth. All applicable calculations and products have at least one independent public call and integrated replay. An unresolved core case blocks completion |

### 9.6 Workflow convergence, retirement and release

| Step | Depends on | Implementation and owners | Test, exit criterion and usable result |
| --- | --- | --- | --- |
| P24.0 | P20.2, P22.4, P23.C0 and FNS parity | Update `actions/products/regional_mart/periods/catalog.py`, profile validation and folder projection. Move reusable planning from `sdk/analytical/regional/run.py` into `actions/scenarios/regional_mart/recipe.py` and existing regional operations | Produce the 81/81/81 core and 91/91/91 completion bundles. Check every source role, 30 SME sheets, dates and links. Verify zero deferred requests and zero synthetic gaps |
| P24.1 | P24.0, P23.X | Unify SC1–6 and CA1–2 in `actions/{scenarios,cascades}/`. Pass named results and pins via common preparation. Keep SDK adapters limited to typed request construction and host resources | Run standalone, nested and mixed-success cases. One operation graph, observable independent results, explicit partial destinations and safe replay |
| P24.2 | P24.1 | Instrument physical counts in the shared execution test harness. Change `core/execution/` only where measurements demonstrate duplicate work, lock contention, progress or cancellation defects. Reuse journal consumers and notification dispatch | Run the cost and interruption tests in section 10. A slow external observer does not serialise unrelated workers. Cancellation releases all temporary resources |
| P25.0 | P24.2 | Remove superseded SDK business branches, fixed population pair, old action aliases, hard-coded issue translation, external row-rule requirements and obsolete comparison paths after parity. Update census, imports and maintained route documentation | Static import checks, clean registry assembly, no orphan profiles or legacy call sites, guarded migration and repeatable read on a clean space. Keep deferred Rosstat routes unchanged |
| P25.1 | P25.0 | Update applicable `docs/current-how/` pages, public examples and tests. Run host and evidence matrix. Record exact input identities, outcomes, performance and unresolved qualifications | A fresh host runs each promised route with its stated inputs and permissions. Publish the acceptance report only after the required evidence exists |

## 10. Acceptance of an operational model

### 10.1 Required release tests

A green unit suite is necessary. Acceptance also requires a reproducible end-to-end report of the real editions and measured calls. Entries that require unavailable evidence remain open. No hidden network lookups, test-only injection of domain semantics or silent sample fallbacks.

| ID | Exercise | Required result |
| --- | --- | --- |
| AT01 | Generate the catalogue and all bindings twice in fresh processes | Identical coverage, stable IDs, no unresolved producer, unsupported implicit fallback or accidental KEP/SEP dependency |
| AT02 | Run each applicable command, operation, scenario and cascade alone and as a named member | Same domain value, checks, permissions and explicit outputs. Intentional scope differences are declared |
| AT03 | External to original, existing original to records, external directly to records and external directly to Wiki | Each route writes only requested stages. Acquisition checks and parser restrictions match |
| AT04 | Supplied bytes, extracted material and accepted detached CSV with all saves forbidden | No intermediate writes into business folders. No mandatory storage to pass a value. Managed transient resources close on success or failure |
| AT05 | Read copied records in a clean offline space with no archive, source, internal catalogue or internet | Reconstruct the intended statistical table from path and bytes. Report unavailable historical evidence truthfully. Never call a network provider |
| AT06 | Reopen a managed revision after corruption, move, ambiguous name or silently changed bytes | Fail exact validation. Permit explicit independent intake with the appropriate checks. Do not mask broken managed evidence |
| AT07 | Competing same-issue digests, cutoff at day/instant, revised rolling history and explicit pins | Stable decisions by admissible evidence. No chronological invention or accidental stale reuse |
| AT08 | One demand for a single role, another for a superset, another for a conflicting edition | Share compatible work, isolate the conflicting edition. Check support closure and return only demanded results |
| AT09 | Apply one alignment procedure, a different subset, then full alignment twice | Same canonical result as one full call. No second scaling or shifted observation date. Native input remains independently accessible |
| AT10 | Population 19 editions plus means from seven, once with source and again copied as CSV | PR, PO and PA exact four-column headers. Zero technical fields. Recover 1,646 stocks and 609 means with the measured differences intact |
| AT11 | Municipal full census by edition, hierarchy conflicts, localities and duplicate blocks | Reconcile every physical category. No numeric unknowns silently dropped, no controls or repeated subjects counted as municipalities, no false cross-year joins |
| AT12 | Offices per 100,000, Jan 1 stock versus mean, OP versus bulletin, exclusive versus inclusive territory | Correct population choice and numerator. Reject mismatches and invalid denominator. No geographic double counting |
| AT13 | Minfin discovery over all four stored indexes and an authorised live sample | Establish 13 independent identities from the stored cases. Review real changes separately. No dependency on stable filenames alone |
| AT14 | All nine native budget matrices and independent checks of historical rows | Reproduce section 5 scope and section 6 displayed comparisons, record actual raw-cell findings, preserve all approved semantic breaks |
| AT15 | Two fund histories, fund instruments, DOC conversion, three placement or volume sources | Typed opening and closing values, notes, mixed units, raw and converted replay with field-level evidence. Explicit provider failure is confined to the affected path |
| AT16 | Fiscal calculation and products from selected and full input | Equal common values and warnings, controlled resets, no derived row overwrites a reported amount. Rereading derived data requires no original |
| AT17 | FNS legal versus SME, selective checks, date rollover, independent views | FN1–4 pass, including the Y2 column change and M04 controls, and zero double application |
| AT18 | All eight form archives and models, pair corruption and AI admission | Exact technical versus statistical versus transcribed outputs. Every supported formula independently checked. One provider failure stays local |
| AT19 | Four Frank RG families and all 14 series from approved local examples | No network, deterministic detection and parsing without caller coordinates. Failed deliveries cannot displace good ones |
| AT20 | CBR worksheet corpus, variations in spaces, aliases and unrecognised tabs, lending and funding batch | No arbitrary tab selection. One decode per compatible workbook. 73 retained records and 64 downstream inputs on the regional benchmark |
| AT21 | Two real monthly SORS cases, APK/LPK and project escrow through restart | Six calculated SORS tables per accepted day, independently reusable industry records, exact escrow history from records. Presentation replicas confined to Wiki |
| AT22 | Remaining 14 CBR series | C1–8 qualified on real materials with selected equals full parity. C9 is bounded and explicitly excludes mass conversion |
| AT23 | Three coordinated regional books under both admitted profiles, complete and partial samples | Core 81/81/81, completion 91/91/91. Verify contents, geography, dates, source trace, formulas, links, order and publication destinations |
| AT24 | Selected files and ZIP from several stages, same basenames, collisions, unsafe names | Deterministic member order, relative path safety, exact bytes and successful intake of portable records |
| AT25 | Optional integration off, then on with a qualified input and a deliberately unmapped key | Direct records use always works. Eligible slices agree with the direct result. Unresolved mapping is bounded and reported |
| AT26 | Shared producer failure, cancellation of one consumer, interruption during commit and retry | No duplicate committed effect, incomplete replacement or lost valid sibling. Fresh process sees last complete state or a recoverable explicit intent |
| AT27 | Slow progress callback, replayed journal, downstream notification failure | Stable primary execution, counts of done and remaining, separate delivery outcomes and deduplication |
| AT28 | Repeat unchanged run and then change a single operand or rule | Zero unnecessary transfers or recomputation for the fixed local selection. Only affected consumers change. A requested live freshness check is counted separately |
| AT29 | Clean checkout without engineering research or heavy documentation | Public imports, discovery, supported local runs, release integrity and examples work. Source-control documentation remains intact |
| AT30 | Exclusion audit over all previews, executed tasks and coverage denominators | No KEP or SEP acquisition, parser call, computation, missing expectation or generated placeholder. Existing functionality remains untouched |

### 10.2 Cost, evidence and environment

Instrument provider boundaries and collect a trace for each isolated run and its combined equivalent. Measure actual fetched bytes, cache hits, physical opens, full workbook decodes, sheet scans, parsed rows, requested and support roles, transformations, persisted artifacts, solver invocations, peak working set and wall time. Compare cold and warm runs with the same material, configured concurrency and limits. Use at least three repeats and retain the median and maximum. Publish machine, dependencies, input identities and any retries. Do not promise arbitrary seconds independent of host and material.

| ID | Workload | Hard acceptance requirement |
| --- | --- | --- |
| PF1 | Regional stock plus annual mean from the same sheet | One physical sheet scan and two logically independent outputs. No municipal scan unless physically required |
| PF2 | Nine fiscal histories from live discovery, no retries, one page per index | Three index reads, at most nine distinct file transfers and nine full decodes. A second product reading the same selected data adds no decode |
| PF3 | Two independent fixture providers synchronised at a barrier with sufficient slots | Both start before either completes. A bounded scheduler respects the source limit and configured memory ceiling |
| PF4 | Retain and render one accepted table, then request the same Wiki from saved records after restart | Zero immediate storage rereads to supply the renderer. The separate restart reads the selected records and opens no original |
| PF5 | Archive with large irrelevant sheets and an oversized or inconsistent member | Bounded inspection and refusal at stated limits. No unrequested statistical expansion. Fail explicitly if a decoder cannot respect its declared budget |
| PF6 | Complete regional and SORS examples | Count the expected groups and calls, compare outputs against independent references and record peak memory. A speed gain with missing checks fails |

Use the existing test entry points `tests/integration/space/test_population_corpus.py` with `STRATBOX_POPULATION_FIXTURES`, `tests/integration/standard_routes/test_cbr_worksheet_editions.py` with `STRATBOX_CBR_WORKBOOK_CASES`, `tests/integration/space/test_regional_worksheet_parity.py` with `STRATBOX_CBR_REGIONAL_CASES` and `tests/integration/cbr_sors_restoration/test_worksheet_parity.py` with `STRATBOX_SORS_REAL_DATA_DIR` and `STRATBOX_SORS_REAL_20260701_DIR`. Run the separate cost cases with `STRATBOX_SORS_RUN_PERFORMANCE=1`. Add equivalent proposed `STRATBOX_MINFIN_CASES`, `STRATBOX_FRANK_RG_CASES` and `STRATBOX_CBR_FORM_CASES` manifests. Include expected rejected examples as first-class cases.

Each manifest binds relative input location, digest, document or report identity, observation and publication scope, native sheet inventory, independently transcribed cells, expected totals and discrepancies, accepted roles, rejected variants and permitted uses. Keep actual paths, credentials and restricted source files out of shared reports. A skipped case cannot be reported as a successful real test. Run `python scripts/check_internal_imports.py`, `python scripts/check_release_integrity.py`, focused tests and `python -m pytest -q` locally in the implementation phase.

| ID | Host check | Required evidence |
| --- | --- | --- |
| H1 | Isolated Jupyter with a folder of records and no internet | Read PR and PM, compute density, read fiscal matrices, build eligible views and export ZIP. No attempted network access, pre-existing catalogue or provider setup needed for plain data |
| H2 | Colab or local notebook with supplied XLSX and optional trusted network | Same goal declarations, user-selected data root and explicit retention. A second kernel reopens the results. Repeated cells have no hidden state dependence |
| H3 | Local application or programmatic UI | Preview applicability, progress, cancellation, partial errors and restart through the same SDK. No sheet names, mappings or fiscal equations in the client |
| H4 | Periodic headless refresh against a disposable local hierarchy | Simulate changed, unchanged, failed and resumed cycles with the same request and receipts. Check bounded diffs and no implicit source persistence. Scheduling and deployment are separate from Stratbox |
| H5 | Full qualification host and a reduced host | Demonstrate conversion, optional integration, transcription and solver capabilities where available. On the reduced host reopen accepted artifacts and report only truly unavailable operations |

### 10.3 Definition of done

Close each increment with the executable public request, the resulting file tree, named outcomes, proof of independent replay, negative cases and cost trace. Report planned, implemented, synthetic-tested, real-tested and host-tested capabilities separately. Publish failures and missing input classes explicitly. P25 acceptance requires AT01–30, PF1–6, H1–5 and a complete capability comparison, with no undocumented exception inside the committed scope.

The highest-risk unresolved evidence consists of native fiscal cell types and notes, the three actual fund documents, complete municipal classification, real Frank RG layouts, form 134/803 formula support and the CBR real-file and solver comparisons. Collect those inputs during P19.V. Do not postpone discovery of a missing source until final integration. The first independently useful milestone is a clean population collection that opens with four fields and works in the existing downstream calculations.

## 11. External evidence and limits of the measurements

The following publication addresses identify the relevant sources. Population counts and file sizes in section 3 are measurements on exported CSVs. The fiscal checks in sections 5–6 were calculated from preserved listings and extracted representations of the stated releases. They are independent of the Stratbox Python parser. Live availability, precise OOXML types, number formats, cached formulas, binary signatures and the text of the three placement or volume reports still require the native qualification runs.

| Code | Source | Substantive use |
| --- | --- | --- |
| S01 | [Rosstat municipal population bulletin](https://rosstat.gov.ru/compendium/document/13282) | Identifies the annual municipal population bulletin family and the reference-date context of the primary regional and municipal extracts |
| S02 | [Rosstat population statistics](https://rosstat.gov.ru/folder/12781) | Identifies the separate population statistics channel used for January operational estimates. Keep the two channels distinguishable |
| S03 | [Federal budget execution](https://minfin.gov.ru/ru/statistics/fedbud/execute/) | Annex 3 fiscal perimeter and the three publication identities F3M, F3Q and F3Y |
| S04 | [Consolidated budget execution](https://minfin.gov.ru/ru/statistics/conbud/execute) | Annex 8 series covering the consolidated budget and state extra-budgetary funds |
| S05 | [Consolidated budgets of constituent entities](https://minfin.gov.ru/ru/statistics/subbud/execute) | Annex 6 national aggregate of subject budgets, distinct from an individual territory panel |
| S06 | [National Wealth Fund statistics](https://minfin.gov.ru/ru/perfomance/nationalwealthfund/statistics/) | Movement workbook and three separate document listings. The November capture of the movement table ends in October |
| S07 | [F3M · id_57:80042](https://minfin.gov.ru/common/upload/library/2026/11/main/Prilozhenie_3_dannye_109-111_%E2%80%94_mes.xlsx) | Monthly federal YTD values, including the June and July 2017 comparisons |
| S08 | [F3Q · id_57:80039](https://minfin.gov.ru/common/upload/library/2026/11/main/Prilozhenie_3_dannye_109-111_%E2%80%94_kvartal.xlsx) | Quarterly federal values including the inspected 2017 Q2 and 2022 Q4 differences |
| S09 | [F3Y · id_57:80041](https://minfin.gov.ru/common/upload/library/2026/05/main/Prilozhenie_3_dannye_109-111_%E2%80%94_god.xlsx) | Federal annual totals and the 2022 balance residual |
| S10 | [C8M · id_57:93447](https://minfin.gov.ru/common/upload/library/2026/11/main/Prilozhenie_8_dannye_115-117_%E2%80%94_mesyats.xlsx) | Monthly consolidated span ending September 2026 and the single tax account line |
| S11 | [C8Q · id_57:93448](https://minfin.gov.ru/common/upload/library/2026/11/main/Prilozhenie_8_dannye_115-117_%E2%80%94_kvartal.xlsx) | Quarterly consolidated headline comparisons for 63 periods |
| S12 | [C8Y · id_57:93449](https://minfin.gov.ru/common/upload/library/2026/05/main/Prilozhenie_8_dannye_115-117_%E2%80%94_god.xlsx) | Consolidated annual balance comparison, historical labels and the 2022 residual |
| S13 | [S6M · id_57:88391](https://minfin.gov.ru/common/upload/library/2026/11/main/Prilozhenie_6_dannye_112-114_%E2%80%94_mes.xlsx) | Monthly subject-budget receipts, own income and financing lines through October 2026 |
| S14 | [S6Q · id_57:90142](https://minfin.gov.ru/common/upload/library/2026/11/main/Prilozhenie_6_dannye_112-114_%E2%80%94_Kvartal.xlsx) | Quarterly subject-budget execution and cumulative comparison cases |
| S15 | [S6Y · id_57:90143](https://minfin.gov.ru/common/upload/library/2026/05/main/Prilozhenie_6_dannye_112-114_%E2%80%94_god.xlsx) | Annual subject-budget functional classifications and historical sublines |
| S16 | [NW · id_57:93488](https://minfin.gov.ru/common/upload/library/2026/11/main/Dannye_20261101.xlsx) | Closing fund amount, other assets, investment composition and the twenty numeric rows through October 2026 |
| S17 | [ND · id_4:117699](https://minfin.gov.ru/common/upload/library/2024/12/main/Svedeniya_o_razmeshchenii_sredstv_FNB_na_depozitakh_v_VEB.doc) | Legacy deposit DOC attachment and the need for conversion qualification |
| S18 | [NV · id_4:27068](https://minfin.gov.ru/common/upload/library/2024/11/main/Obem_na_01.11.2024.docx) | Volume document attachment identified by its listing and filename only |
| S19 | [NP · id_4:300002](https://minfin.gov.ru/common/upload/library/2023/11/main/Svedeniya_na_01.11.2023.docx) | Candidate preferred-share attachment identified by the registered card. Actual heading requires confirmation |
