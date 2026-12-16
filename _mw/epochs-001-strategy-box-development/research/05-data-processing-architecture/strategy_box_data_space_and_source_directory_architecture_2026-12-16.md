# Strategy Box data space and source directory architecture

**2026-12-16 · Updated 2026-12-17 · Architecture research · Proposed layout `stratbox.space/1` · Source preservation, offline intake, typed records, integration and analytical products**

An analyst should be able to put a downloaded publication in a known directory, open one data root and run the same analysis in a notebook or a desktop application. The proposal gives original bytes, readable publications and structured records the **same source address**. The common database lives in **`universe/`**, where economic organization starts. **`wiki/`** holds all derived presentations, marts, reports and exports. **`_registry/`** holds the source register, dictionaries and mapping tables. The priority case has network access to Bank of Russia publications and receives other sources as files.

The shared source hierarchy, one-root workflow, separate database role, `_registry/` for reference data and `wiki/` for all derived presentations are design requirements. The database directory is named `universe`. The detailed path grammar, publication protocol and API are design proposals. Sections 3 and 16 distinguish existing behavior and bounded experiments from the proposed design. This study changes no runtime behavior, moves no user data and assumes no pre-existing database service.

## Contents

1. **The working contract** gives the six visible directories and a first offline run.
2. **The meaning of the six roles** settles naming and explains which files deserve persistence.
3. **What already works** identifies the gaps between existing execution, storage and application behavior.
4. **The source tree** fixes geography, source class, publisher and collection across all three layers.
5. **The address grammar** specifies issues, assets, revisions, builds, files and portable names.
6. **The initial directory register** maps five domains and covers additional source types.
7. **Manual intake** follows a file from copying through recognition, acceptance and reuse.
8. **Version selection** separates documents, observations, revisions, builds and reproducible snapshots.
9. **The shared execution model** locates each responsibility and sketches a one-root SDK.
10. **Deployment profiles** apply one layout to a restricted network, Colab and a hosted desktop.
11. **The integrated database and its dictionaries** explains how `universe` consumes `_registry` and evaluates storage options.
12. **Products and deliveries** keep working results, issued editions and copies distinguishable.
13. **Worked routes** trace multi-file publications, repeated use and a regional mart.
14. **Operating the space** covers concurrent writers, partial failures, recovery, retention and cost.
15. **Adoption** sequences implementation, migration and the first operating pilot.
16. **Checks and open decisions** reports the path experiment and defines acceptance tests.
17. **External technical references** identifies the limited claims supported by each source.

## 1. One root should be enough to find every input and destination

### 1.1. The proposed public layout

Give a script the resolved root `S` of one Strategy Box data space. The same relative path then means the same type of material in every environment. The script still declares its analytical question, such as a period and a set of banks. It should never need to know where a previous task happened to write its results.

| Code | Visible child of `S`, sorted by name | Question answered | Primary organizer |
| --- | --- | --- | --- |
| R00 | `_registry/` | Which source addresses, dictionaries and mappings apply? | Registry type, stable key and effective edition |
| R01 | `originals/` | What exactly was received? | Publication origin and release |
| R02 | `readables/` | What does the publication say, including its context? | The same origin and release |
| R03 | `records/` | What structured data did this source publish? | The same origin and release |
| R04 | `universe/` | Where is the unified database and which facts can be queried together? | Integrated model, database and snapshot |
| R05 | `wiki/` | Which marts, Excel files, reports, visualizations and other derived outputs can people use? | Product, scope and edition |

The five data roles from `originals` to `wiki` sort in the natural order of a full data route. The peer `_registry` supports the whole route across editions. For a local database the proposed default file is `universe/economy/database/economy.sqlite3`. The placement is independent of the choice of engine. One reserved child, `.stratbox/`, contains space metadata and machine-managed state with a separate lifecycle. A leading dot is only a naming convention. The application can hide technical entries in its normal data view.

**Default placement applies inside every nested action.** The session binds one root. The declaration of a physical material and the purpose of the current operation determine its first persistent role. Acquiring original files, converting a DBF into readable CSV and capturing office observations directly into records are all valid entry points. A later transformation receives precise input references. The operation publishes every declared file under its own role even when the caller supplied no destination. No implicit working directory or per-step retention switch is needed.

**The invariant is precise.** Once an asset revision is registered, replacing only the first segment of its canonical path with `originals`, `readables` or `records` reaches the corresponding directory for that very revision. The remaining filenames can differ. The directory can be absent when the corresponding representation has never been produced. Changing a model of the economy, an industry classification or a dashboard must leave all three addresses intact.

### 1.2. The first run from an analyst's perspective

Assume a configured, initially empty space. The operator has installed the required readers and prepared the permitted intake routes. The analyst receives two files.

| Step | Analyst action | Expected system behavior |
| --- | --- | --- |
| U01 | Copy the SME register response, with its downloaded name, into `originals/russia/authorities/fns/sme/`. | Identify the statistical date in the JSON and show the proposed publication. |
| U02 | Copy an archive for the legal entity statistics into `originals/russia/authorities/fns/1yur/2026/2026-11-01/`. | Treat the folder date as a declaration to verify. Retain the complete archive and identify the applicable workbook. |
| U03 | Run the standard November analysis with `S`. | Inspect just the selected drops and previously accepted material. Make no FNS web request. Show any unresolved selection before issuing a final result. |
| U04 | Open the output under `wiki/`. | Show the issue dates, revision references, scope and whether all requested files were delivered. The two dates remain distinct. |
| U05 | Run again after changing the workbook format. | Reuse qualified source data. Render and deliver only the changed representations. |

The month in U03 comes from the analysis. It is not a storage setting. A saved task can also carry a default period rule, such as the last complete month for the requested sources. An explicitly requested November with a missing file must stay incomplete even if October is available. The analyst gets the exact destination for the missing material.

### 1.3. What to freeze first

| Code | Stable part of the contract | Changeable without moving source material |
| --- | --- | --- |
| F01 | The six role names, the reserved namespace and one resolved root | Drive letter, mount point, host and notebook runtime |
| F02 | One registered source prefix and one common revision coordinate across R01–R03 | Localized captions, search terms and economic classifications |
| F03 | A known source collection for every supported manual route | Acquisition by file, scheduled retrieval or a supplied snapshot |
| F04 | Exact member identity, source basis and selection semantics | File encodings and method versions admitted for a new build |
| F05 | Integrated snapshots and product editions | Database engine, deployment scale and delivery channel |

Start with a working file space. A source-only space can leave `universe` and `wiki` empty. A user who only needs a faithful archive or a spreadsheet should be able to finish the job before the integration layer exists.

## 2. Six storage roles keep publication evidence separate from economic interpretation

### 2.1. Why these names

| Code | Choice | Alternatives and trade-off |
| --- | --- | --- |
| N00 | `_registry` | One visible peer for reference data and registries. The underscore sets common resources apart from the source sequence. It is a literal part of the name. |
| N01 | `originals` | `raw` also describes temporary decoder output. The chosen name points to the received object. |
| N02 | `readables` | `readable` is a natural adjective. The plural treats the directory as a collection and pairs it with `originals`. `documents` also describes the originals. |
| N03 | `records` | `extracts` is precise about extraction but can sound like an arbitrary sample and sorts ahead of the originals. `tables` fits many statistics files but undersells hierarchies, assertions, flags and related dictionaries. `series` is easily confused with analytical time series. |
| N04 | `universe` | The unified analytical database combines source records across domains. The name sorts between `records` and `wiki` and allows either local or server-backed storage. Display it as “Unified database” in the application. |
| N05 | `wiki` | One place to find every derived presentation, from a one-time Excel export to a published mart. No web interface is required. Source-faithful documents stay in `readables` and controlled dictionaries stay in `_registry`. |

In Strategy Box terms, a **readable** is a faithful reading form of a publication. **Records** are typed data governed by the contract of a particular source. These roles correspond to the ideas called scrolls and flakes in Tabularium. The useful principle from Mercatorium is that a readable reconstruction retains the document's own assertions and structure. An analyst's corrections, reconciliation and conclusions need separately attributable outputs.

Source-oriented navigation and economic navigation answer different questions. Consider a statistical table that contains bank funding, household accounts and sector totals. Filing it by subject either chooses one imperfect home or creates several apparent copies. Filing it once under its publication family allows `universe` to associate each measure with several subjects using explicit definitions in `_registry`. The proposal intentionally applies this rule to **all three** source roles, including structured records.

### 2.2. What each representation must preserve

| Code | Minimum evidence for admission | Typical carrier | A misleading shortcut |
| --- | --- | --- | --- |
| R00 | Registry identity, owner, edition, effective dates, source basis, acceptance and digest | Stable source routes, typed code lists, relationship tables and declared schemas | Treating a changed lookup table as an invisible correction to every historical report |
| R01 | Original bytes, size, full digest, receipt context, original name if known, attribution status | ZIP, RAR, XLS, XLSX, JSON, HTML, PDF, DOCX | Re-saving a workbook and calling it the downloaded file |
| R02 | Source receipt, reading order, labels, units, notes, tables, locators, omissions and conversion basis | Markdown, faithful HTML, DBF-to-CSV with preservation evidence, structured text plus figures | A summary that silently discards a footnote or a table |
| R03 | Series, schema edition, row grain, source keys, types, periods, units, source value status, evidence locator and coverage | Typed value, CSV plus schema, Parquet, related tables | A rectangular dump whose header or scale is still guesswork |
| R04 | Source occurrence, common dimensions, mapping edition, perimeter, time basis, unresolved links and snapshot membership | Queryable tables, frozen analytical files or database | Equating two quantities because both are labelled “SME” |
| R05 | Product definition, inputs, scope, status, edition, members and delivery evidence where requested | XLSX, CSV, chart, report, data mart, package | Treating one successfully written file as proof of the complete request |

A CSV supplied directly by a publisher may already satisfy a records contract. A native HTML page may be perfectly readable. A receipt can identify a direct observation even when the transport body is transient. Preserve the exact source file separately when that role is requested. Reprocessing from a retained table then has a different scope from re-extraction of the historical source bytes. Never create a second edited copy merely to occupy a directory. A missing optional layer is distinguishable from a failed required conversion.

### 2.3. The graph permits short routes

```mermaid
flowchart TD
    A["Manual delivery or approved retrieval"] -->|Original requested| B["Retain original"]
    A -->|Direct conversion| C["Readable publication"]
    A -->|Direct observation| D["Source records"]
    B --> C
    B --> D
    C --> D
    D --> E["Integrate in universe"]
    J["Definitions and mappings in _registry"] --> E
    D --> F["Source-specific output in wiki"]
    E --> G["Cross-source output in wiki"]
    C --> I["Reading and search"]
```

A multi-source calculation can also run over a pinned in-memory alignment. Its mapping rules and evidence are the same as for a persisted integrated snapshot. A dedicated folder for every operation would make a change in the processing graph into a storage migration. Only independently reusable representations deserve a permanent address.

## 3. Existing Stratbox behavior establishes a useful base and several gaps

### 3.1. A working profile and a portable data space serve different purposes

The following findings concern the core and desktop interfaces inspected on 16 December 2026. They describe the relevant behavior at the boundary, with no claim that every route has the same implementation.

| Code | Existing behavior | Design consequence |
| --- | --- | --- |
| C01 | `AnalyticalWorkspace` takes a working directory and an `output_root`. Each task has its own profile, retained material and runs. A new execution gets a task and run-specific output directory. | Pointing both arguments at one folder would still leave separate task histories. A common resolver must address material independently of the task that acquired it. |
| C02 | The notebook builder uses separate working and results directories under `/content`. Several workflows take task-specific input locations. | The builder can supply a single resolved space and keep task options focused on the request. |
| C03 | Existing local FNS processing selects a source file, issue, series and output location explicitly. The SME and legal entity methods already distinguish their formats and dates. | Automate location and binding while reusing the domain methods. A new generic parser cannot replace the scientific checks. |
| C04 | `offline` and `rebuild` replace the HTTP provider for the analytical workspace. `update` and `refresh` are workspace modes. | A single global mode cannot express a mixed access policy. Prepare allowed acquisition per source and enforce the resulting limits during execution. |
| C05 | `LocalProfile` owns a cooperating local writer, a journal, immutable objects, source-state projection, datasets, effect receipts and notification state. | Keep these responsibilities together. A directory inventory is a discovery aid. Accepted uses and effect evidence retain their own authority. |
| C06 | The regional mart already accepts pinned prepared inputs with an inventory, byte identities, date rules and a current pointer. `DataLayout` version 1 admits `originals`, `datasets` and `references` for its three representation classes. | This is an input package contract. A general data space also needs manual intake, builds, multiple selections, integrated data and product editions. Current validation would reject a direct substitution of `records` for `datasets`. |
| C07 | The desktop resolves a selected location into a workspace and initializes generic input and output directories. Some analytical routes recognize local files with their own naming rules. | Resolve the final root once. Move publication discovery, conflicting dates and layout initialization into common contracts. |
| C08 | Existing product operations distinguish immutable editions, conditional publication, exact delivery and simple retention. | Adapt storage destinations to these operations. Avoid a second release mechanism based on filenames. |

### 3.2. Three identity problems are more consequential than the folder names

**Physical publication and scientific series.** Reporting forms have a common feed and distinct analytical series. A retained form can support raw export, a financial report and a later re-interpretation. Conversely, an unmodelled form can be archived without inventing a scientific series.

**Manual and network attribution.** FNS discovery supplies asset identities such as `statistics` and `main`. A person supplying a file often knows only the series and date. The same registered rule should fill in a uniquely determined asset. In a `SourceStateKey` query, `None` can mean any issue or asset. It cannot stand for a resolved material coordinate. A rolling source may instead use an exact empty issue identifier by contract.

**A current selection and a historical observation.** A new download can reproduce earlier bytes. A new extraction method can change the typed data while preserving the original. Neither a filename nor a timestamp orders all three events. The layout must permit a new observation, source revision or build independently.

## 4. The same four source segments organize every publication

### 4.1. A fixed depth keeps the manual route predictable

Use the following public grammar. The first four segments after the role form the **source prefix**. A domain registers it once. Every representation of a publication uses the registered value.

```text
<role>/<scope>/<class>/<publisher>/<collection>/
```

| Code | Segment | Meaning and stable rule | Examples |
| --- | --- | --- | --- |
| S01 | `scope` | Origin of the publishing mandate or reporting entity. Independent of the territories in the observations. | `russia`, `world` |
| S02 | `class` | Capacity in which this publication is issued. Classify the publication, as an organization may act in several capacities. | `authorities`, `corporate-disclosures`, `surveys` |
| S03 | `publisher` | Stable identifier of the responsible publisher, reporting entity or registered joint publication. | `fns`, `cbr`, `rosstat`, `minfin`, `frank-rg` |
| S04 | `collection` | Continuing publication, form family, report line or coherent set of releases with a common intake rule. | `sme`, `1yur`, `reporting-forms`, `short-term-indicators` |

The prefix answers a practical question. If next month's publication arrives from the same source, where should a colleague put it? Choose a collection the colleague can identify **before opening the analytical model**. A collection can cover several recurring assets, and an asset can yield several series. Keep the next subdivision at the asset level when the issue and intake procedure are genuinely shared.

### 4.2. Geography is a routing convention, with finer identity in the register

Freeze `russia` for Russian publication mandates and Russian reporting entities. Use `world` for other national authorities, foreign reporting entities, supranational organizations and joint international publications. Store jurisdiction, reporting residence, covered territories and the basis of attribution separately. A foreign authority can report on Russia, and a Russian authority can publish a table for several countries.

For other national authorities, a qualified code such as `de-central-bank` can disambiguate a short publisher identifier. It is a single registered token. Introducing a country subdirectory only in `world` would make all relative lookups conditional. Shared dimensions in `universe` and a subject index in `wiki` can provide a country tree if demand grows. A change of publisher name preserves the token. A transfer of legal responsibility receives an explicit continuity decision and effective date. Historical releases remain where they were accepted.

### 4.3. Source classes must resolve difficult cases

| Code | Class | Positive rule | Boundary case |
| --- | --- | --- | --- |
| K01 | `authorities` | A public body, regulator or statistical authority owns the statistical publication or compilation. | A regulator's continuing package of reports for many banks has one home under the regulator. Each reporting bank remains identifiable in the data. |
| K02 | `corporate-disclosures` | An entity or group is responsible for a disclosure made in its own reporting capacity. | A company report rehosted by an exchange stays with the reporting entity. Record the distributor and retrieval location separately. |
| K03 | `surveys` | A publisher produces a recurring independent survey, monitoring report, industry compilation or market review. | A research provider reporting on banks is the publisher. Its own financial statements would be corporate disclosures. |
| K04 | Extension by registration | Add a class only for a durable publication responsibility outside K01–K03 with a defined admission rule. | A future direct transaction tape may justify `market-data`. A spreadsheet extension, restricted access, monthly frequency or new subject does not. |

An official statistical survey published by a public authority belongs to K01. In K03 the word “surveys” is the label for a broader group of independent recurring studies. A jointly issued report has one registered publisher key and a participant list. A mirror site is a distribution channel. An independently republished statistic with a changed perimeter is a distinct publication linked to its inputs.

For corporate disclosures use the same positions, for example `world/corporate-disclosures/issuer-0042/financial-reporting`. Bind the real reporting entity in the register. A separate legal entity and a consolidated group may require different reporting-unit keys or distinct registered assets. Preserve reporting standard, consolidated scope, period, language, audit status and restatement as explicit fields. Only put a distinction in the path where it addresses simultaneous independent files. Two language variants can be separate assets, while a restatement of the same versioned asset is a revision.

### 4.4. What never belongs in the source prefix

Keep download method, analyst, team, notebook, run, workstation, file format, geography of a data row, economic classification and downstream use out of the four segments. A folder for “manual FNS” alongside “online FNS” would split a single source history. Moving a series from a small-business dashboard to a regional dashboard should require no file operation. Business permissions can justify distinct spaces, with the same relative grammar in each.

The shared hierarchy also applies to a publisher-specific collection name that happens to describe an economic subject. `cbr/funding` denotes a publisher family. A bank statement containing deposit data stays in that bank's disclosure collection until the integrated database applies a reviewed mapping from `_registry`.

## 5. One address through the source revision, separate files below it

### 5.1. Canonical relative paths

In these templates `P` stands for the four source segments. `I` is the registered issue path, `A` a stable asset token, `R` a source revision token and `B` a build token. Angle brackets indicate placeholders. The first two paths show the manual inputs. A file can sit directly in its collection, or in a dated issue directory when the analyst supplies the issue. The remaining paths show managed material.

```text
originals/<P>/<filename>
originals/<P>/<YYYY>/<issue>/<filename>

originals/<P>/<I>/<A>/<R>/source.<ext>
readables/<P>/<I>/<A>/<R>/<B>/publication.md
readables/<P>/<I>/<A>/<R>/<B>/<member>.csv
readables/<P>/<I>/<A>/<R>/<B>/<member>.csv.preservation.json
records/<P>/<I>/<A>/<R>/<B>/<table>/part-0001.csv

universe/<model>/database/<database-file>
universe/<model>/snapshots/<snapshot-id>/manifest.json
wiki/<product>/<scope-key>/<edition-id>/<member>
_registry/dictionaries/<dictionary>/<edition>/
```

The stable shared coordinate is `P/I/A/R`. An extraction can create multiple named tables, each with partitions. A readable edition may include figures, annexes and a coverage file. One revision can have both CSV and columnar representations under distinct registered names. Build numbers belong to a role and revision, so `b000001` in two roles conveys no equality. The original extension reflects the validated carrier. Keep the supplied filename exactly in the receipt even when the canonical file is called `source.zip`.

**Example for one FNS publication.** All three links below identify the same source revision. The middle file exists only when a readable edition was requested.

```text
originals/russia/authorities/fns/sme/2026/2026-11-10/statistics/r000001/source.json
readables/russia/authorities/fns/sme/2026/2026-11-10/statistics/r000001/b000001/publication.md
records/russia/authorities/fns/sme/2026/2026-11-10/statistics/r000001/b000001/counters/part-0001.csv
```

This mirror is stronger than “same publisher somewhere in the path” and more flexible than copying every filename. A script uses `resolve` to select a suitable build and member. Replacing the leading role lets a person browse related material without knowing how the parser names tables.

### 5.2. Issue models must survive rolling sources and delayed delivery

| Code | Issue model | `I` example | Exact interpretation |
| --- | --- | --- | --- |
| I01 | Dated | `2026/2026-11-10` | Registered day of the issue or statistical snapshot. The rule states which. |
| I02 | Monthly, quarterly, annual | `2026/2026-11`, `2026/2026-q3`, `2026/2026` | A declared issue label at its actual precision. The year prefix partitions the files. |
| I03 | Rolling | `rolling` | A continuing attachment. Group versions under its stable asset. Preserve any exact publisher or discovery issue identifier with each version. |
| I04 | Capture | `2026/c20261216t090000z` | Time of observation in UTC for a capture-based object. Retain the reporting timezone and local business date independently. |
| I05 | Native issue identifier | `issues/i000042` | Stable token mapped to an exact non-calendar publisher identifier. Preserve punctuation and case of the original identifier in metadata. |
| I06 | Delivery lacking a proven issue | `deliveries/d000042` | A documented delivery occurrence when the source contract supports that identity. Later claims about the reporting period require evidence. |

The year repeats intentionally to make a copied issue directory unambiguous. For I04, include an assigned suffix when independent captures share a second. Partition by UTC capture year, including at a local year boundary. A date printed on the page can supply another field. The ingestion machine's clock cannot create an official release date.

The physical `rolling` partition never replaces an exact query key. A Minfin attachment can carry a dated discovery identifier even while its address stays under `rolling`. Keep the precise identifier and evidence with that occurrence. The period of accumulated flows inside it is a separate fact. A fixed CBR source can instead require the empty issue key.

A rolling workbook can contain thirty years of observations. Its folder remains `rolling`. A workbook explicitly distributed as the November issue can also contain thirty years. Its folder is the November issue. A local file labelled with a month is usable as a declared edition only under a rule that admits that evidence. The latest row in the workbook supplies no general rule for its publication date.

### 5.3. Asset, revision and build have independent keys

| Code | Token | Example | Assignment rule |
| --- | --- | --- | --- |
| A01 | Asset | `statistics`, `form-0409101`, `main-workbook`, `dep-corp` | One distinct address within a collection and issue. Resolve from a registered publication and asset binding. |
| A02 | Revision | `r000001` | Assign once under the full asset coordinate when registering a distinct source version. Keep the exact external version, material identity and acceptance evidence. |
| A03 | Build | `b000001` | Assign once under role and revision to an independently retained rendering or extraction with an exact basis and coverage. |
| A04 | Table | `counters`, `balances`, `notes` | A stable output within the registered series contract. Add a series token to the table key when several series would collide. |
| A05 | Partition | `part-0001.csv` | Deterministic member of a sealed build. The manifest declares its grain, order and full member set. |

Numbers have a minimum width, grow without wraparound, allow gaps and are never reused. Allocate them under the operating owner with a uniqueness check. A number expresses local registration order. A later number can be an older historical edition. The full digest, size, source identity and issue remain available even if a space is imported into a different namespace. A compact token is always qualified by its enclosing address and space identity.

**Separate assets from interchangeable encodings.** Where a publisher supplies a workbook and its independent methodological note, each has an asset address. Where two carriers are alternatives for the same required table, keep separate physical receipts, declare an alternative group and require a rule for deciding equivalence. If both representations need preservation under one declared revision, use a sealed member set with distinct member names. Two different files are never silently collapsed into one `source.xlsx`.

### 5.4. Shared archives and derived collections

When preserving the original is requested, retain a publisher-issued archive at its own coordinate once. Identify members by parent identity, archive entry identity and selected member digest. When an archive contains multiple tables or years, route records to separate tables or partitions under the archive's publication address. A lookup by reporting date can resolve these partitions without moving the archive. Where an analyst merely bundles separate publications for transfer, register the transfer as a receipt and resolve the individual publications at their own addresses. The transport envelope has no power to redefine their issuer.

A retained table formed by joining several independent releases belongs to an integrated snapshot in `universe` or a product. Placing it under the last original would give that file undue responsibility for the whole table. A source publication that itself includes historical data remains a single valid parent.

### 5.5. Portable spelling and path limits

Persist relative paths with forward slashes. Register directory tokens using `[a-z0-9]+(?:-[a-z0-9]+)*`, initially at most 48 ASCII characters per named token. Validate generated filenames separately, including their basename and allowed extension. Reject empty, absolute, drive-qualified, parent and reserved device components. Reject case-equivalent duplicates, embedded separators, trailing dots or spaces, and path resolutions escaping the designated root. Windows naming restrictions inform these rules [E01]. Apply equivalent confinement to archive members and to traversal through filesystem links.

A manually supplied filename may contain spaces or non-Latin characters. Keep its exact spelling in provenance, avoid deriving permanent identifiers from transliteration, and display a localized name independently. Test the final expanded path against the selected host, including staging and office application limits. A short physical root helps. A standardized 48-character token limit alone gives no whole-path guarantee.

## 6. A proposed register for five publisher domains and future sources

### 6.1. Register the mapping once, next to the domain definitions

Static domain declarations already identify continuing series and publication methods. Add one shared collection record per intake responsibility, with per-asset bindings in the owning domain. Compile a lookup from these declarations. A space stores the version and fingerprint of the mappings used by a snapshot, including the accepted historical addresses. A second hand-maintained routing spreadsheet would introduce another authority.

| Code | Domain and class | Proposed collections below the publisher | Declared scientific series in the check |
| --- | --- | --- | ---: |
| D01 | `russia/authorities/cbr` | `banking-sector-structure`, `corporate-lending`, `exchange-rates`, `external-debt`, `funding`, `household-finance`, `household-lending`, `monetary-statistics`, `project-finance`, `reporting-forms`, `securities`, `service-network` | 57 |
| D02 | `russia/authorities/fns` | `1yur`, `sme` | 2 |
| D03 | `russia/authorities/minfin` | `conbud`, `fedbud`, `nwf`, `subbud` | 13 |
| D04 | `russia/authorities/rosstat` | `population-municipalities`, `short-term-indicators`, `socioeconomic-regions` | 3 |
| D05 | `russia/surveys/frank-rg` | `express`, `rbm`, `regional`, `special` | 14 |

These 25 collection keys seed the tested routes. Publication-only families are independently legitimate. For example, `rosstat.socioeconomic_russia` can add `russia/authorities/rosstat/socioeconomic-russia` for a national report before an admitted numerical series exists. That extra collection was outside the 89-series path check. Scope and classification for future publishers require a deliberate entry.

### 6.2. Exact scientific IDs remain distinct from directory tokens

| Code | Scientific target or publication | Collection and physical slot | Binding or constraint |
| --- | --- | --- | --- |
| B01 | `fns.sme` | `sme` → `statistics` | Dated JSON. Preserve published `stat_date` and geography levels. |
| B02 | `fns.1yur` | `1yur` → `main` | Dated first-day issue, workbook or archive. Part I has its own coverage. |
| B03 | `cbr.reporting_forms.f101` | `reporting-forms` → `form-0409101` | Parent feed `cbr.reporting_forms.publications`. Keep both feed and series uses on the same material. |
| B04 | `cbr.funding.dep_corp` | `funding` → `dep-corp` | Rolling. The source asset can be `main`, with the physical slot identifying which continuing workbook is meant. |
| B05 | `cbr.project_finance.escrow` | `project-finance` → `escrow` | Dated publication. The period used in a monthly product may differ from its issue day. |
| B06 | `cbr.service_network.bank_offices` | `service-network` → `bank-offices` | Direct records capture from the recognized office table. Preserve observation time and any independently qualified official date. HTML retention is optional. |
| B07 | `cbr.service_network.territorial_offices` | `service-network` → `territorial-offices` | Dated publisher workbook. A separately prepared CSV needs an admitted representation contract. |
| B08 | `rosstat.short_term_indicators` | `short-term-indicators` → `main-workbook` | Bind `rosstat.short_term_indicators.publications` and `main_workbook`. Keep historical workbooks and related tables in distinct slots. |
| B09 | `rosstat.socioeconomic_regions.industrial_production` | `socioeconomic-regions` → `regional-archive` | The numerical table is selected from a wider regional release. |
| B10 | `rosstat.population_municipalities` | `population-municipalities` → `population-workbook` | Retain annual issue precision and the actual population reference date. |
| B11 | `minfin.fedbud.annex3.monthly` | `fedbud` → `annex3-monthly` | Rolling asset `annex3_monthly`. Quarterly and annual attachments have distinct slots. |
| B12 | `minfin.nwf.volume` | `nwf` → `volume-report` | A DOCX can be retained before its numerical cells are qualified. |
| B13 | `frg.express.issuance` | `express` → `issuance` | Delivered report from `frank_rg.delivered_reports`. Receipt time, stated period and revision evidence remain separate. |

For the first registration pass, group CBR series by publication family and assign the final series component as the slot except for the eight explicit form assets. Use declared attachment codes for Minfin, reviewed primary assets for Rosstat and FNS, and report family plus report type for delivered studies. Normalizing punctuation is a way to propose tokens once. **Never generate the permanent route by splitting a live series ID at run time.** For example, `cbr.external_debt.debt_cur-mat_new` already mixes underscores and a hyphen. The chosen `debt-cur-mat-new` token cannot reconstruct that ID by reversal.

### 6.3. Minimal declaration and validation

The following example is a proposed registry record. It is maintained by developers with the domain and compiled into the installed catalog. Analysts need no copy of it.

```json
{
  "collection_id": "fns.sme",
  "prefix": ["russia", "authorities", "fns", "sme"],
  "publication_id": "fns.sme",
  "issue_model": "dated",
  "bindings": [
    {
      "asset_id": "statistics",
      "slot": "statistics",
      "series_ids": ["fns.sme"],
      "carriers": ["json"],
      "issue_rule": "fns.sme.stat-date",
      "manual": true
    }
  ]
}
```

Validate uniqueness of prefixes, canonical slots and aliases. Several series can point to the same declared asset, but two distinct assets cannot accidentally share its address. Require exactly one usable mapping per requested purpose or an explicit unsupported outcome. Check reverse lookup, role invariance, legal issue rules, expected member groups and recognizable intake instructions. Reject ambiguous renames at catalog build time. An updated SDK can add a series within a collection while continuing to resolve recorded historical prefixes by their exact mapping edition.

### 6.4. One top-level `_registry` for shared dictionaries and registers

Put reference material beside the source roles. The application locates `_registry` by the layout contract alone. Its own address must be resolvable even if a domain route is missing. The underscore is a reserved top-level exception to the token grammar in section 5. The same applies to the private machine namespace `.stratbox`. Neither exception authorizes arbitrary underscore-prefixed domain tokens.

| Code | Proposed path | Content and update authority |
| --- | --- | --- |
| RG1 | `_registry/routes/routes-0001.json` | Versioned publication addresses, roles, manual destinations and reverse lookup, generated from admitted domain bindings |
| RG2 | `_registry/publishers/p000001/` | Stable publisher codes, display labels, mandates, name changes and continuity decisions |
| RG3 | `_registry/dictionaries/geography/g000004/` | Territories, historical codes, hierarchy and effective dates |
| RG4 | `_registry/dictionaries/banks/b000012/` | Bank identities, registration keys, group distinctions, changes and effective periods |
| RG5 | `_registry/dictionaries/okved2/k000003/` | Classification edition, codes, names, hierarchy and validity |
| RG6 | `_registry/mappings/fns-geography/m000006/` | Reviewed source-to-common correspondences with applicability, unresolved cases and exceptions |
| RG7 | `_registry/models/economy/m000003/` | Common measures, units, aggregation rules and applicable schema edition |
| RG8 | `_registry/catalog/` | Published inventories, selection pointers and portable receipt partitions. Only the designated owner updates these projections. |

Separate three lifecycles inside the same directory. Installed declarations generate addresses. Reviewed reference data and mapping decisions receive immutable editions. The operating owner publishes inventories of actual material. Editing a generated inventory cannot qualify a supplied file or authorize a new source. Mutable locks, queues, temporary transfers, credentials and execution databases remain outside this public register.

For each dictionary publish a descriptor and its exact members. Record the version, validity interval, observation or approval time, source evidence, schema and digest. Preserve an unknown correspondence as unresolved. Keep the mapping from a source code to its common identity separate from the source code itself. Record which edition was used in every dependent build. If the underlying classification arrives as a publisher workbook, the workbook enters `originals` and its structured publication enters `records`. The reviewed dictionary serving several domains belongs in `_registry`. An integrated database may load the selected edition for joins without becoming a second authoring location.

## 7. Manual intake is a normal way to supply a publication

### 7.1. Make the correct destination visible before the file arrives

Provide a single initialization action that creates the six visible directories, a validated space descriptor and the selected collection directories under `originals`. A user can copy an original directly into its collection. The SDK method `space.incoming(target)` returns this folder. For a dated delivery, `space.incoming(target, issue=...)` returns the corresponding year and issue folder within the same collection. The default restricted profile can prepare FNS, Rosstat, Minfin and delivered studies immediately. Create historical partitions and optional builds on demand. A read-only directory guide generated from the registered mappings should be available in the notebook and desktop.

| Code | Destination below `originals/russia/` | What the analyst can place there | How much the system can infer |
| --- | --- | --- | --- |
| M01 | `authorities/fns/sme/` | The original register statistics JSON response | A single valid `stat_date` establishes a candidate day. An XLSX export requires its own inspected format. |
| M02 | `authorities/fns/1yur/2026/2026-11-01/` | An XLS, XLSX, ZIP or RAR for the declared issue | The declared date supplies context. Recognize Part I, verify contradicting evidence and check the historical layout. |
| M03 | `authorities/rosstat/short-term-indicators/` | A workbook such as `2026-11.xlsx` | A reviewed filename can declare the issue month. For an explicitly dated delivery, place `main-workbook.xlsx` under `2026/2026-11/`. |
| M04 | `authorities/minfin/fedbud/` | Original budget workbooks | Distinguish the three annex frequencies. Read coverage and accumulation from the workbook under the domain rule. |
| M05 | `surveys/frank-rg/express/` | Delivered reports in a supported Excel format | Show the recognized family, period evidence and competing versions. Keep the delivery intact. |
| M06 | `authorities/cbr/reporting-forms/` | A manually supplied official archive such as `101-20260401.zip` | Apply the same feed, date and form rules as for an approved retrieval. |

Show expected formats, acceptable date hints, most recent accepted issue, unresolved candidates and missing inputs next to each destination. A “copy path” action should return the actual path on that host. An issue hint can be created by the script for a particular request. Keep downloaded names when the domain can identify the material unambiguously. In a collection with several similar attachments, display the recognized filenames for each slot. An optional machine-produced inventory can accelerate a large import.

A file intentionally supplied with the wrong extension, a web page saved as an Excel file, a spreadsheet exported from a portal in place of its JSON or a pre-processed CSV is a different intake problem. Detect the actual carrier and report the required alternative or register a separate importer. Preserve potentially useful material under a bounded pending receipt. Never promote it to a reviewed publication merely because the user chose that directory.

### 7.2. Intake has an explicit completion boundary

| Code | Step | Evidence and permitted next action |
| --- | --- | --- |
| M10 | Discover | Consider only regular files directly under the selected collection or its valid year and issue directories. Check that the year agrees with the issue. Skip managed asset and revision trees. Bound the listing. Separate empty, missing, access denied, unavailable and incomplete listing. |
| M11 | Establish completion | Use explicit submission after copying, a verified batch inventory or a controlled final rename. Exclude temporary Office files, partial downloads and unfinished batches. A quiet size interval alone is weak evidence. |
| M12 | Seal bytes | Stream into controlled staging, measure size and full SHA-256, check the held source version and expected identity when available. Stop if the source changed. Reuse these exact bytes for parsing. |
| M13 | Attribute | Combine registered collection, envelope, carrier signature, permitted name patterns, internal evidence and optional declaration. Resolve publication, issue and asset or return a bounded ambiguity. |
| M14 | Preserve | Register the designated first representation and receipt. When the original is required, preserve its immutable bytes and applicable archive inventory. A readable but unfamiliar layout can finish this step and fail the next. |
| M15 | Interpret | Invoke the domain's existing extraction, interpretation and validation methods. Report actual coverage, including missing members and unsupported scientific scope. |
| M16 | Select | Compare admitted revisions under the requested policy, seal the selection and run only the required later stages. |
| M17 | Report | Return accepted, reused, conflicting, rejected, pending and unobserved counts, with exact affected addresses and actions available. |

For a single-user notebook, running the chosen analysis after copying is explicit submission of its own eligible supplied files. Starting an analysis on a shared root cannot confirm that another person's upload has finished. An unattended watcher on a shared drop needs a completion protocol with the producer. A supplier that can only copy directly to the final name needs a separate acknowledgement before automatic processing. Ordinary manual use requires no sidecar or checksum entry.

Leave a manually supplied file untouched by default. For recurring names such as `report.xlsx`, offer the corresponding year and issue directory, for example `2026/2026-11-01/`. For a correction to the same issue, distinguish the two files using a supported alternate name or submit a separate file explicitly. Never overwrite an earlier pending file. Bind consumption to a reliable object version or a verified digest. A matching name, size and modification time cannot rule out replacement. A separate cleanup action may remove or relocate a verified unchanged drop after durable retention, under explicit policy. With a cooperative managed uploader, a conditional handoff can avoid a persistent second copy. If the drop is writable only by the supplier, store the receipt outside it. Intake must never rename or delete a collaborator's file as an implicit consequence of generating a report.

### 7.3. Conflicts need predictable outcomes

| Code | Situation | Outcome |
| --- | --- | --- |
| X01 | Same coordinate and same bytes arrive again under another name | Record the new observation if useful. Reuse the retained version unless independent publisher evidence establishes a different edition. |
| X02 | Same issue and asset, different bytes, no reliable order | Retain a competing candidate. Show the difference in evidence and request a choice for that coordinate only. Preserve the earlier pinned selection. |
| X03 | Same bytes appear under two independently evidenced releases | Share storage where possible. Keep both logical attributions and their distinct uses. |
| X04 | The FNS SME issue folder says `2026-11-10` while `stat_date` declares `10.10.2026` | Block automatic admission to November. Compare only claims about the same date type. An October observation in a November release is legitimate. |
| X05 | Old file arrives after a newer edition | Fill the historical gap without advancing the current pointer unless the declared selection rule requires it. |
| X06 | Two plausible Part I workbooks or multiple plausible report versions | Return the relevant candidate names and discriminating facts. Do not select by listing order, file size or modification time. |
| X07 | No eligible file, but the drop could not be fully enumerated | Report unknown coverage. Suppress any claim that a publisher omitted the release. |
| X08 | Archive was preserved, extraction failed | Expose the successful archive obligation and the failed interpretation. Resume from the retained bytes after a corrected method becomes available. |

A conflict resolved by an analyst should keep the selected occurrence, the rejected alternatives, the reason, the scope and the decision time. Applying a local preference cannot establish a publisher's official chronology. A stable path solves location. It cannot manufacture missing evidence about which file is correct.

## 8. Snapshot selection gives the same answer after a restart

### 8.1. Keep the layers of identity explicit

| Code | Identity | What changes independently |
| --- | --- | --- |
| V01 | `space_id` and storage binding generation | A relocated mount or a newly attached volume |
| V02 | Publication, issue, asset and optional variant | The release being requested |
| V03 | Bytes as full SHA-256 and length | What the supplier actually sent |
| V04 | Receipt or observation | Who or what observed those bytes and when, with which evidence |
| V05 | Source revision | A distinct attributed version of the logical asset |
| V06 | Accepted use | Exact producer and occurrence that established a qualified claim, including the relevant stream |
| V07 | Build | Inputs, selection, method, schema, dependencies, references, parameters and encoding |
| V08 | Snapshot | An immutable selection of compatible members and coverage at a specified knowledge boundary |
| V09 | Product edition and delivery intent | The analytical promise, the representation and the separate destination effect |

This distinction follows the general catalog practice of separating continuing series and individually published members [E02]. The local identifiers and directory rules are specific to Strategy Box. Full byte equality supports deduplication. Suitability for a calculation still requires the correct accepted use, coverage and interpretation.

### 8.2. Time belongs to the evidence

Keep the source issue, reporting date, measured interval, publisher release time and precision, first observation, local acceptance time and knowledge boundary separately. Preserve the source timezone where it affects a calendar rule. The display date belongs to a product rule.

A report for 31 March built in April may use an escrow publication dated 1 April. A backtest limited to information actually known by 31 March cannot assume the same publication was then available. A December import of a March archive establishes December receipt. Earlier publisher availability needs independent evidence. A calendar date on a folder supplies neither timestamp.

| Code | Selection requested | Required evidence |
| --- | --- | --- |
| Q01 | Exact replay | Specific snapshot and members, retained dependencies, verified bytes and an admissible method or recorded historical result |
| Q02 | Latest accepted locally | Highest eligible version under the declared local policy at a fixed cut, with unresolved conflicts exposed |
| Q03 | Latest published | Competent current publisher evidence or an authoritative supplied inventory, adequate scope and revision ordering |
| Q04 | As known at a time | Only occurrences and mapping decisions admissible under that historical knowledge boundary |
| Q05 | Latest complete common period | Explicit required sources and coverage, different issue calendars, a deterministic eligibility rule and the actual chosen period |

A manually supplied space can satisfy Q01, Q02 and a qualified Q05 routinely. It needs additional evidence for Q03. The last locally accepted release may still be useful when the website is unavailable. Label it accurately and expose its basis.

### 8.3. Minimal portable descriptors

Keep the following small structures in the space. The proposed schema has its own version, independent of the installed package, the core storage epoch, individual table schemas and the existing prepared-input format.

| Code | Proposed relative location | Responsibility |
| --- | --- | --- |
| P01 | `.stratbox/space.json` | Format, stable space identity, layout version, mapping edition and supported features |
| P02 | `_registry/routes/<edition>.json` | Immutable published address bindings needed to interpret historical members |
| P03 | `_registry/catalog/snapshots/<year>/<id>/manifest.json` | Sealed selection, coverage, member identities and references to bounded inventory partitions |
| P04 | `_registry/catalog/heads/<selection-key>.json` | Optional published locator for one named selection, carrying a generation and exact manifest identity |
| P05 | `_registry/catalog/receipts/<year>/<month>/<batch>.json` | Portable intake provenance for selected deliveries when needed independently of the local operating state |
| P06 | `.stratbox/staging/` | Incomplete transfers owned by a named operation and excluded from discovery |

Give the input snapshot, integrated snapshot and product edition distinct IDs. An integrated snapshot pins its inputs. A product pins its integrated snapshot or its direct inputs. Each named slot has one publishing owner and a generation. Reopening a delivered edition follows these exact references from one manifest. Resolving three independent current pointers could combine incompatible generations.

The operating profile remains the authority for internal accepted uses, selection decisions and effect receipts. Portable descriptors are sealed publications of selected facts. A head can be rebuilt from the authority that issued it. A copied manifest proves what was requested and supplied to an importer after verification. It cannot automatically confer the originating execution authority on the receiving installation. Full continuation of an operating profile requires its coordinated recovery procedure.

A minimal descriptor for a newly initialized space could be the following.

```json
{
  "format": "stratbox.space",
  "layout_version": 1,
  "space_id": "62d3a213-0c40-47a2-93a4-383736f173c8",
  "routes": "routes-0001",
  "features": ["source-mirror", "immutable-snapshots"]
}
```

A snapshot member binds at least the following semantic fields, which may be represented by references into an immutable partition. The example uses abbreviated evidence labels for clarity and is illustrative.

| Code | Fields | Example |
| --- | --- | --- |
| SM1 | Publication, series, issue and asset | `fns.sme`, `fns.sme`, `2026-11-10`, `statistics` |
| SM2 | Path, material identity, size and role | Registered relative path to `source.json`, full digest, measured byte length, R01 |
| SM3 | Source revision and accepted occurrence | `r000001` with exact stream and accepted-use references |
| SM4 | Date meaning and source scope | Published register date, requested territories, source levels and reporting perimeter |
| SM5 | Representation basis | Admitted schema, method edition, selection, checks and dependencies required for the chosen use |
| SM6 | Coverage | Expected members, observed members, omissions, unresolved assignments and closure status |

Catalog data should never embed credentials, host-specific paths or executable instructions. Validate duplicate JSON keys, unknown mandatory features, member counts, paths, sizes and digest identities before use. Verify provenance separately when a transfer crosses a trust boundary. A digest alone establishes no publisher identity.

### 8.4. Resolve once and hold the selection

1. **Declare the request.** Establish the expected issue set, member groups, permissible representations, coverage threshold and knowledge rule. Identify streams or stores whose facts must be consistent.
2. **Observe and reconcile.** Process the eligible drops and permitted retrievals. Wait for the relevant projections to reach the selected evidence boundary or report an incomplete view.
3. **Choose exact members.** Bind source revisions, material identities, accepted uses and build coverage. A single stream can use a `KnowledgeCut`. Several independent streams require a recorded vector of cuts and an explicit consistency rule.
4. **Seal.** Write immutable members and inventory partitions, verify the manifest and record the selected snapshot. Advance only the intended named pointer using its expected generation.
5. **Consume.** Read the pinned snapshot through completion. A changed head applies to later runs. If a pinned member is missing or altered, fail that dependency instead of substituting a newer file.
6. **Release.** Retain exact dependencies for promised replay. Free temporary holds only after the remaining consumers and unresolved effects are accounted for.

For a proof by example, let the same November file arrive with bytes A, followed by B and then A again. A repeated observation of A can reuse its original and qualified build. The sequence of observations remains A, B, A. If the publisher explicitly issued a third edition with A's content, retain that logical edition separately. A pointer to B captured before the final observation must still read B. There is no general “latest file wins” rule.

## 9. A shared resolver connects static domains, actions and applications

### 9.1. Five responsibilities with one public entrance

| Code | Owner | Responsibility |
| --- | --- | --- |
| O01 | Domain | Publication and series identities, slot bindings, admissible carriers, issue evidence, recognition, selection, schema and scientific checks |
| O02 | Shared data contracts | Typed relative addresses, immutable input references, coverage, mapping editions and portable manifests |
| O03 | Action definitions and preparation | Expand a logical request into finite acquisition, acceptance, reuse, interpretation, integration and delivery obligations |
| O04 | Core operating profile and providers | Root confinement, storage capabilities, bounded reads, canonical acceptance, conditional effects, journal, recovery and replay |
| O05 | SDK and applications | Resolve the selected space, present the guide, supply task parameters, display diagnostics and open delivered results |

Keep path rendering pure. The domain supplies a publication identity and a route record. A layout object renders relative addresses. The storage provider joins them to a previously validated root. The planner requests an input by role, scope and purpose. It receives a pinned reference or a typed reason why the input cannot be used. No domain should execute a recursive search in a user directory.

### 9.2. Proposed SDK, illustrated separately from the installed API

The following Python is a design sketch. It shows the intended calls and leaves method registration, command definitions and durable implementation to a subsequent change.

```python
from stratbox.sdk import DataSpace

# Once, by the space owner
DataSpace.initialize(root, template="restricted-statistics")

# An ordinary run, in a notebook or inside a desktop adapter
with DataSpace.open(root) as space:
    print(space.incoming("fns.sme"))  # originals/russia/authorities/fns/sme/
    print(space.incoming("fns.1yur", issue="2026-11-01"))  # originals/russia/authorities/fns/1yur/2026/2026-11-01/
    plan = space.prepare(
        "regional_mart",
        date_from="2026-03-01",
        date_to="2026-03-31",
        coverage="complete",
    )
    result = space.run(plan)
    print(result.snapshot_id, result.files())
```

The root is the only storage argument. A template is selected on initialization, with the approved host binding applied at open time. No user-supplied manifest can elevate the host's network or write permissions. A controlled standalone installation can supply its policy through a local host configuration. A portable copy can open on another host under that host's narrower capabilities.

| Code | Proposed entrance | Pure read or effect | Result and guard |
| --- | --- | --- | --- |
| API1 | `open(root)` | Inspection | Resolve identity, layout, supported features, permissions, binding generation and operating mode. Opening an unknown populated directory must not initialize it. |
| API2 | `space.incoming(target, issue=None)` | Resolve the manual destination | The collection directory itself, or its year and issue directory for a declared date. The file may still be absent. |
| API3 | `inspect(target, scope)` | Bounded read | Candidate inventory, conflicting claims, inaccessible partitions and required next evidence |
| API4 | `prepare(goal, …)` | Planning | Sealed task definition, selection predicates, acquisition permissions, resource needs and precise effects. Any future discovery has bounded rules. |
| API5 | `run(plan)` | Explicit execution | Observe, accept and pin the discovered input set before consumption. Return outcomes by obligation. |
| API6 | `resolve(target, role, snapshot, scope)` | Pinned lookup | Exact members, dependency identities and coverage or a specific failure |
| API7 | `reopen(run_id)` | Verification | Prior snapshot and delivered members with verified present availability. Historical completion remains separately visible. |

A direct single-file route can remain useful as a primitive. Its material joins the same admission process when the caller requests persistence in a space. An arbitrary override must not silently change a shared current selection. The human choice and its scope become an explicit part of the plan.

### 9.3. Compose work instead of creating a second execution engine

For November FNS statistics, the new work is discovery of the registered drop and attribution of the file. Existing bounded local material reads, `command.artifact.commit`, `operation.series.extract_any`, validation, `command.observations.align` and data retention already provide useful boundaries. Place the records output before cross-source alignment. A physical workbook grid might still require interpretation before qualifying for R03. A retained aligned dataset should preserve its actual later role.

Use one managed local profile per active space and operating owner in the first implementation. Distinguish task histories by task and run IDs within it. Identical accepted material can then serve several tasks. Sharing between isolated owners requires a verified transfer or a common service. A path in another task's private retained area supplies no transferable acceptance by itself.

An artifact store may retain immutable content by digest internally. Choose one durable physical owner for each retained object wherever the provider permits. A canonical role file can be that object or a verified projection of it. Account for a required second physical copy, especially for large archives. Hard links, symbolic links and mount-specific shortcuts must remain optional optimizations. A portable export includes all selected bytes even when local storage uses indirection.

## 10. The same layout in a restricted network, Colab and a hosted desktop

### 10.1. Restricted network first

Separate what a source **can** support, what the installation **permits** and what this particular run **requests**. Effective authority is the intersection. Resolve it for each acquisition action, including index discovery, probes, redirects and background helpers. The mere absence of a local file never grants network access.

| Code | Source group in the proposed restricted template | Ordinary update | Local replay or rebuild |
| --- | --- | --- | --- |
| H01 | Approved Bank of Russia sources | Reuse qualified material and perform requested checks or retrievals through the approved routes. Retain the source occurrence once. | Use pinned or locally eligible material with no network access. |
| H02 | FNS, Rosstat, Minfin | Inspect the selected collection and dated issue directories, supplied inventories and accepted history. Return missing locations when necessary. | Reuse admitted inputs or rebuild using local methods. |
| H03 | Delivered studies and disclosures | Local intake and explicit selection of authorized material | Same evidence and access restrictions as at intake |
| H04 | Newly introduced sources | Local processing only where supported. Require explicit permission before network acquisition. | No automatic connectivity |
| H05 | Dictionaries, methodology and conversion dependencies | Use installed or deliberately supplied versions. Identify a missing dependency before expensive work. | Require the selected edition or qualify that replay is impossible. |

A network-enabled CBR run and an offline FNS run can contribute to one product. Share a bounded transport and a single eligible discovery result where requests, access scope and freshness agree. Different publication needs still get separate obligations and evidence. A failed CBR refresh leaves the previous exact version available for historical requests. A request requiring fresh publisher evidence returns an unmet requirement unless its stated policy admits a qualified local fallback.

**What an operator sets once.** Bind the permitted root and operating state, approve source access, install readers and reference editions, define the single publishing owner, choose retention and arrange a verified backup destination. Provide a readiness check for archive support, opening a representative workbook, conversion when required, writable destinations and available space. Bundled libraries and reference data must be present before the offline task begins. Keeping all storage addresses under one root does not supply a missing RAR reader.

**What an analyst supplies each time.** Select the space and analysis. Supply only the period, subjects or extra formats that differ from the saved defaults. Copy new material into the indicated directories. Resolve actual ambiguity when the publication provides insufficient evidence. No per-task input map, output root, manual JSON inventory or working-directory convention is part of ordinary operation.

### 10.2. A shared file location needs a publication owner

| Code | Operating situation | Proposed placement |
| --- | --- | --- |
| H10 | One machine, local filesystem | The resolved root contains the data and portable catalog. A local profile can occupy `.stratbox/runtime/` if the location is qualified and exclusively held. |
| H11 | Shared directories and several readers | One designated publishing process on a qualified host owns mutable state. Users can supply files to authorized drops and read completed immutable snapshots and results. |
| H12 | Multiple independent writers required | Provide a coordinated service or database managing publication authority. Independent workspaces can export sealed packages to this owner in the interim. |
| H13 | Read-only mirror | Open verified material for inspection or analysis. Explicitly choose a permitted separate destination for a new result or return an in-memory result. |
| H14 | Removable or temporarily disconnected storage | Suspend writes, retain the pinned binding and reconcile on return. A new empty space at a fallback address would hide the failure. |

In H11 the user can still specify only the shared data root. A host-level binding supplies the designated operating owner. The active SQLite files, locks and sidecars stay with that owner on storage with qualified synchronization and locking [E03]. Putting a live local profile on a mount and opening it from several notebooks would exceed the local profile's operating guarantees.

When an analyst calls `run` in H11, an eligible published snapshot can be read locally. A request requiring fresh intake or shared publication is submitted to the designated owner with a request ID and status when that channel exists. Otherwise return `awaiting_intake` or `publication_owner_required` and the specific pending location. Do not start a second local publisher on the share.

A minimal deployment needs no continuously running service. A single scheduled or manually started publisher can process closed batches and expose sealed snapshots. Other installations read them through a local read profile. If the share cannot reliably implement conditional pointer replacement, readers must use explicitly committed immutable snapshot IDs advertised by the owner. A directory listing sorted by timestamp is insufficient.

### 10.3. Colab gets a clean, exportable root

Use `/content/stratbox` by default so runtime files, uploads unrelated to the task and platform samples stay outside the space. The same script can accept `/content` itself when deliberately initialized for that purpose. Never scan all of `/content` for candidate workbooks. A standard cell should show the selected root, prepare the requested collections under `originals` in a new space and display the destinations of saved results.

| Code | Colab task | Placement under `/content/stratbox/` |
| --- | --- | --- |
| H20 | Upload a Rosstat workbook | `originals/russia/authorities/rosstat/short-term-indicators/2026/2026-11/` |
| H21 | Preserve and interpret it | The corresponding `originals` revision and `records` build |
| H22 | Deliver monthly workbooks | `wiki/kep2/monthly/e000001/` |
| H23 | Export a reusable selection | A package of the selected relative paths, the portable space descriptor, relevant route records, snapshot, checksums and required dependencies |

A hosted runtime has a limited lifetime [E04]. A successful write in `/content` is session-local persistence. Give a clear export summary with three sizes where available, for results only, selected replay material and a coordinated recovery package. For repeated analyses, the middle option often offers the best balance. It must include the sources for the promised replay. Saving the notebook alone cannot preserve retained data.

On import, validate the package before exposing its snapshot. A disclosure-only export may omit source files by policy. Label that package as a product delivery with restricted replay scope. Exact operating recovery also needs the original activity state and supported ownership transfer. Never merge active SQLite directories from two runtimes.

### 10.4. The desktop receives a resolved business location

AppDock supplies a host selection. The Strategy Box desktop resolves the actual workspace before the core sees `S`. The inspected desktop distinguishes a selected folder from a volume root and can derive an application workspace for a volume. Adding another application directory unconditionally inside the SDK would create a different location on the next launch.

| Code | Desktop event | Required behavior |
| --- | --- | --- |
| H30 | Ordinary folder selected | Resolve once and pass the actual workspace root. Display this exact location for manual intake. |
| H31 | Volume or virtual disk selected | Let the host and desktop resolve it using their boundary contract. Treat a display label such as `A:` purely as a navigation label. |
| H32 | Missing, degraded or read-only binding | Allow only supported browsing or read operations. Distinguish access failure from an empty collection. |
| H33 | Rebinding during execution | Hold the original space identity and binding generation. Refuse publication into a different space even if its display path matches. |
| H34 | Relocation of the same space | Verify the descriptor, identity and selected snapshot before accepting a new binding. Preserve relative references. |
| H35 | Two writable clones of one space | Choose a controlled transfer of ownership or assign a new identity to an independent fork, retaining its parent snapshot. |

The platform owns its node, process, application and host configuration lifecycle. The data root holds business artifacts and their portable metadata. Keep application logs, executable environments, update files and transient UI state outside the public roles. The same rule allows another client to implement its own picker without reproducing the address grammar.

The desktop's current use of path-derived workspace identity is unsuitable for a portable historical reference. Adopt a persistent `space_id`, with a binding generation checked independently. The application's local forecast documents may include manually authored decisions. Keep them under their own persistence and backup policy. Rebuilding the integrated database cannot recover those decisions.

## 11. The common database in `universe` and the definitions in `_registry`

### 11.1. A common database can preserve several kinds of fact

A unified database should allow one query contract to address all admitted data. A single universal scalar table would lose the structure of balance sheets, geographic hierarchies, source annotations and relationships. Use a common catalog with typed tables. A long observation table is appropriate for many measures. Specialized tables can retain double-entry fields, institutional group membership and more complex structures.

| Code | Relation or relation group | Grain and essential links |
| --- | --- | --- |
| W01 | `publication_revision`, `material`, `source_use` | Attributed release, exact assets and accepted occurrences with input coordinates |
| W02 | `series`, `schema_edition`, `measure` | Continuing source table, versioned schema and economic construct, including stock, flow, ratio and scale |
| W03 | `entity`, `geography`, `classification`, `perimeter` | Versioned subjects, group boundaries, administrative assignments and reference editions |
| W04 | `source_observation` | One source-local assertion, with dimensions, interval, reported token, typed value, status and source locator |
| W05 | `mapping`, `mapping_issue` | Source key, shared identity, rule version, validity interval, relationship and unresolved qualification |
| W06 | `observation` and specialized facts | Common queryable coordinates plus the exact source observation and transformation applied |
| W07 | `calculation`, `derived_observation` | Model and parameter basis, inputs, computed value, uncertainty and result status |
| W08 | `snapshot`, `snapshot_member`, `publication_slot` | Selected versions and dependencies, coverage, knowledge boundary and conditional current selection |

A reported zero, a suppressed value, a blank, a structural zero, an unknown region and a parse failure require different states. A reported total and a computed total can coexist with a discrepancy. Keep cell, JSON field or DBF record locators where required. A normalized unit conversion must retain the reported unit, multiplier, precision and method. Keep exact decimals or integers under a declared scale for financial amounts.

### 11.2. Economic equivalence requires an explicit rule

| Code | Apparently convenient join | Evidence needed before use |
| --- | --- | --- |
| J01 | SME register count and number of SME borrowers | Population definition, borrower coverage, reference dates and eligibility. Use an explicitly labelled ratio only after establishing its meaning. |
| J02 | Regional counts over time | Territory codes, administrative assignments, reporting perimeter and treatment of composite regions. A reused label alone cannot bridge an administrative change. |
| J03 | Bank and consolidated group | Legal entity and group identifiers, effective membership, reporting basis and elimination policy |
| J04 | Monthly budget amount and cumulative year-to-date publication | Period start and end, revision basis, units and method for differences. Keep the published cumulative number. |
| J05 | Reported, restored and forecast values | Distinct assertion types and versioned methods. A restored value or analyst forecast must remain traceable as such. |

Organize subject browsing, such as banking, service networks or business demography, through versioned classifications in `_registry` and downstream views. An observation can have several topic memberships. A change to this classification invalidates the dependent model or result only. It never relocates its publication.

### 11.3. Physical choices can evolve independently

| Code | Option | Appropriate first use | Constraint |
| --- | --- | --- | --- |
| DB1 | No persistent integrated database | Source-only work, reading, single-series checks and small ad hoc alignments | Record the alignment basis in any issued result. |
| DB2 | Immutable analytical files and manifests | Portable single-publisher snapshots on a shared location, with local queries | Publish complete member sets. Use typed schemas, column projection and sized partitions. |
| DB3 | Local DuckDB database or query over files | One analytical owner building local snapshots and evaluating multi-series products | Use a qualified local process model. Ordinary embedded read-write operation has one process owner [E05]. |
| DB4 | Server database such as PostgreSQL | Multiple active clients, centrally managed publication, transactional relational updates | Configure database ownership, isolation, recovery and access. A repeatable-read transaction can supply one consistent database view [E06]. |
| DB5 | Local SQLite analytical database | An embedded, transactional first deployment with a single writer | Keep execution evidence and operational indexes in their own stores. Back up the published data and its pinned inputs together. |

**Recommended progression.** Start by publishing verified records and file-backed integration snapshots where worthwhile. Evaluate Parquet plus local DuckDB on representative larger data. Use a server database when concurrent publication, access management or measured workload makes it worthwhile. The role `universe` remains present in every profile. For a database service, keep a non-secret logical binding, schema edition, published snapshot inventory and selected exports there. The server owns its physical database files. No live database directory has to be synchronized through a notebook.

### 11.4. A concrete layout for the common model

Reserve `universe/economy` for the default common database and `_registry/models/economy` for its semantic definitions. The shared model key links them. Keep files serving the same logical snapshot addressable regardless of storage engine. The following placements are alternatives or complements according to the chosen profile. They do not require multiple mutable copies of the database.

| Code | Proposed path | Contents and authority |
| --- | --- | --- |
| WK1 | `_registry/models/economy/m000003/` | Definitions of measures, dimensions, joins and source mappings for a fixed model edition |
| WK2 | `_registry/dictionaries/geography/g000004/` | Shared reviewed reference edition, its validity and relationship to original source evidence |
| WK3 | `universe/economy/snapshots/s000021/manifest.json` | Exact model version, selected inputs, included tables, checks and unresolved mappings |
| WK4 | `universe/economy/snapshots/s000021/data/` | Immutable relation files or references to immutable shared partitions in the file-backed profile |
| WK5 | `universe/economy/database/economy.sqlite3` | The local database for a qualified single-owner deployment. A pinned release also needs its generation or closed export. |
| WK6 | `universe/economy/database/binding.json` | Non-secret logical database and schema identifier for the service profile. The host resolves connection details. |
| WK7 | `wiki/topics/banking/e000007/index.md` | Optional generated navigation over measures, definitions and related sources. No second editable copy of the facts. |

**One authority for each kind of information.** A release in `_registry` defines the meaning of a measure, the source-to-common mapping and any applicability conditions. Store the executable method in the domain or integration implementation. The integrated snapshot in `universe` pins the exact method, mapping and dictionary versions it used. It may materialize these as searchable dimension tables. Those tables are derived copies with an identified basis. Editing a workbook or page in `wiki` cannot mutate a released snapshot. An approved mapping change produces a new version and a new affected integration, while spelling corrections to generated pages leave the facts untouched.

For example, the definition of “territorial office” and the correspondence table for a boundary change live in `_registry`. The dated counts by territory and the resolved geography keys live in `universe`. A workbook comparing selected territories lives in `wiki`. The corresponding publisher rows remain in `records` at their original source address. This is the boundary between economic organization and the physical mirror.

A reference publication can itself have `originals`, `readables` and `records`. Its use as a harmonized dictionary belongs in WK2 with links to the admitted source version. Package-supplied reference editions can also be pinned by immutable identity and included in a replay package where needed. A subject description explains the database. Queries consume the versioned model and data, independently of whether that description has been rendered as a page.

### 11.5. Incremental integration and release

1. Determine the affected source coordinates, mappings and downstream partitions from the changed basis.
2. Build candidate rows under a new generation. Keep unchanged compatible partitions by immutable reference. Preserve replaced observations and old rule versions for older cuts.
3. Check uniqueness at the declared grain, coverage, source totals, unmapped keys, duplicates across inputs and changes in unit or perimeter. Keep an exception relation alongside accepted rows.
4. Commit a complete snapshot inventory only after all required data and checks are durable. A partial exploratory generation can occupy a distinct slot with its gaps declared.
5. Advance the intended current generation conditionally. Bind readers to the exact snapshot for the whole operation. Retire old generations only after checking pins, replay promises and in-flight work.

A database transaction establishes a database boundary. It cannot atomically publish a spreadsheet in another store. Keep external effects separate, with exact member receipts and reconciliation after uncertain writes.

## 12. All derived presentations share `wiki` and are organized by purpose and edition

### 12.1. Separate working exports from published editions within the same directory

Use one visible destination for every derived representation. An analyst opening `wiki` can browse a published regional mart, an Excel workbook, a generated methodology page or an ad hoc extract. The product and scope below it distinguish their purposes. The shared database can be rebuilt or moved to a service without changing any issued edition's public address.

| Code | Example relative path | Meaning |
| --- | --- | --- |
| R50 | `wiki/exports/fns-sme/run-0042/counters.csv` | One requested file export, with its source assessment |
| R51 | `wiki/regional-mart/ru-monthly/e000007/march.xlsx` | One member of a managed edition, with a declared coverage policy |
| R52 | `wiki/banking-forms/group-a/e000012/form-101.xlsx` | A financial presentation for a given group and methodology |
| R53 | `wiki/industry-apk/regional/e000005/issuance.xlsx` | A product containing separately identified published and calculated measures |

The proposed path grammar for managed products is `wiki/<product>/<scope-key>/<edition-id>/<member>`. Reserve `wiki/exports/<purpose>/<run-id>/` for one-time outputs. A scope key can be a short registered token for a long selection. Include the exact subjects, period, filters, method and completeness rule in the edition manifest. Do not expose confidential subject lists in a filename merely to create uniqueness.

A product folder can contain a table for reuse, an Excel representation, a chart and a short methodological note. Required and optional members are explicit. A data mart materialized for a particular customer or calculation belongs to `wiki`. Reusable tables supporting many marts belong to `universe`. A lexical conversion of a DBF into CSV belongs to `readables`. A governed source observation table belongs to `records`. The file extension alone cannot select a role.

**Optional ZIP delivery.** A user may download an entire published folder, marked members or a previously selected set of CBR or Frank RG files. Freeze the selection, check each member and preserve relative names to distinguish identical basenames. Give the host a bounded temporary ZIP for the duration of delivery. Cancelled or repeated downloads leave accepted revisions, data folders and product editions unchanged. ZIP creation has no permanent directory, no edition of its own and no authority to delete or rename user files. Cleanup of manually supplied files is a separate operation with independent evidence, approval and recovery conditions.

### 12.2. Preserve four distinct outcomes

Building an immutable edition, designating it current, delivering its members and notifying a consumer are independent outcomes. If Excel has a destination workbook open and replacement fails, retain the verified edition and retry the exact delivery after reconciliation. If the XLSX was delivered and an optional CSV failed, report the qualified member outcome. A failed required file cannot be hidden behind a successful task status.

A convenient “current” button should resolve a published slot to one immutable edition and verify its members. An editable copy for an analyst belongs in a separate working destination. If a corrected value needs to enter the model, accept it through an attributed adjustment or forecast workflow. A manually edited result must never silently become a publisher original.

## 13. Worked routes from delivery to use

### 13.1. FNS files on a machine without access to the publisher

Assume a saved task requests November 2026 counts. The analyst copies `report.json` into `originals/russia/authorities/fns/sme/`. A colleague places a 1-YUR archive in `originals/russia/authorities/fns/1yur/2026/2026-11-01/`. The task supplies its date interval and requested statistics. Everything below is resolved from the space and registry.

| Code | Decision | Evidence and output |
| --- | --- | --- |
| A10 | Establish the SME release | Decode the JSON array. For the reviewed layout require one valid `stat_date` such as `10.11.2026 00:00:00`. Verify an optional hint against that same date type. |
| A11 | Preserve and assess | Retain the exact bytes as `statistics/r000001/source.json` under the 10 November issue. Check geography keys at the appropriate level, duplicates, integer counters and compatible subtotals. |
| A12 | Materialize records | Retain national, district and regional roles distinctly where present. Keep the published counter names, labels, codes, raw tokens, missing-field findings and source coordinates. A regional-only selection must carry that narrower scope. |
| A13 | Admit 1-YUR | Resolve `2026-11-01` and `main`. Preserve the ZIP or RAR. Select the reviewed Part I member, retain the archive-to-workbook relationship and apply the historical schema for the issue. |
| A14 | Keep the populations distinct | Legal entities on the register, registered SMEs and individual entrepreneurs have different populations. Keep stocks and registration movements distinct even in a common workbook. |
| A15 | Publish the requested result | Store the selected records and product basis. Show the two source dates in the workbook. A later SME correction updates only dependent builds, mappings and results. |

The same two files arriving in a second environment should resolve to the same **logical** coordinates and byte identities. Its local `r` and `b` numbers can differ if it contains a different history. Import a sealed snapshot when exact addresses and identity must move together. Compare logical identities and dependencies when merging independent spaces.

**When only one file arrives.** For an explicit two-file request, report which obligation was satisfied, the missing directory and permitted carrier. Allow the available series to finish its own requested work. A separately requested partial product can be published with a gap. Leave the strict publication slot unchanged.

### 13.2. Reporting forms and bank offices use different entry roles

For form 101 and the other reporting forms, a request to obtain the original DBF or the untouched publisher archive uses `originals`. A conversion request publishes the readable CSV and preservation evidence in `readables`. The pair records the actual encoding, header, source identity, order and treatment of deleted rows. The conversion can run without a permanent DBF copy and without a numerical interpretation. A source-specific extraction establishes the observation grain, field meaning, period, subject and value status required in `records`. A financial report separately binds the subject selection and reviewed method in `wiki`.

The paths below illustrate independent outputs for a shared revision. Only the requested roles and their actual dependencies need to exist.

```text
originals/russia/authorities/cbr/reporting-forms/2026/2026-04-01/form-0409101/r000001/source.zip
readables/russia/authorities/cbr/reporting-forms/2026/2026-04-01/form-0409101/r000001/b000001/tables/b1.csv
readables/russia/authorities/cbr/reporting-forms/2026/2026-04-01/form-0409101/r000001/b000001/tables/b1.csv.preservation.json
records/russia/authorities/cbr/reporting-forms/2026/2026-04-01/form-0409101/r000001/b000001/observations/part-0001.csv
```

A feed and a scientific series may use one acquisition. Compare the exact asset and content before attaching a later original to an existing readable build. A newly retrieved revision must never become the parent of an earlier conversion merely because its filename matches.

For `cbr.service_network.bank_offices`, a direct observation can first persist in `records`. A source page parsed at intake and an admitted external table both require a checked schema, row coverage, the observation instant, any independently supported official reference date and source evidence. Preserve blank cells, dashes and zeroes as distinct states. A later analysis can use the retained rows and evidence without downloading the page again. A new HTML parser requires the historical HTML bytes to reproduce that stage, so a task requiring this capability must explicitly retain the original too.

### 13.3. Rosstat, Minfin and the difference between issue and coverage

A November KEP workbook can produce monthly, quarterly and annual observations without three copies of the input. A monthly selection for a workbook is a product rule.

```text
originals/russia/authorities/rosstat/short-term-indicators/2026/2026-11/main-workbook/r000001/source.xlsx
records/russia/authorities/rosstat/short-term-indicators/2026/2026-11/main-workbook/r000001/b000001/indicators/part-0001.csv
wiki/kep2/monthly/e000001/indicators.xlsx
```

A future correction to the workbook creates another candidate source revision. A corrected decoder against exactly the same bytes creates another build. A change to the workbook's layout or language for the final consumer creates a new representation. Requiring a Markdown copy before a reviewed Excel decoder can run adds cost without improving this route.

For a monthly federal budget annex, a proposed physical path is `originals/russia/authorities/minfin/fedbud/rolling/annex3-monthly/r000001/source.xlsx`. An attachment identifier such as `2026-11-12` can describe discovery evidence. A table can report cumulative flows through October. Store both facts. The reporting interval belongs to the rows, and a requested month-only difference requires a separate compatible prior basis.

For a regional Rosstat archive, retain the full archive in `socioeconomic-regions` and qualify only the extracted industrial table under its member and sheet coordinates. An unprocessed regional annex is present as a file yet absent from the coverage of that table build.

### 13.4. One regional mart with two acquisition policies

The regional mart provides a useful acceptance case because three different source dates can describe one display month. The following controlled example uses March 2026. Dates illustrate the current pilot's selection rules. They make no claim about live publication availability.

| Code | Source | Intake | Date carried by the selected input | Display rule for 31 March |
| --- | --- | --- | --- | --- |
| RM1 | Project finance and escrow | Approved CBR acquisition or retained workbook | 1 April 2026 | Use the next-month-start rule for the selected measure. |
| RM2 | SME register | Manual FNS JSON | 10 March 2026 | Use the same-month register snapshot. |
| RM3 | Territorial offices | Admitted snapshots with comparable geography | 28 March and 1 April 2026 | Prefer 28 March as the previous comparable snapshot when 31 March is absent. |

The pilot prefers a direct office date, then the previous comparable snapshot, and only then a first following comparable snapshot within seven days. The seven-day condition applies to the following case. A different product may impose a maximum historical age or prohibit future observation entirely. Keep this policy out of the generic source hierarchy.

A national native input path and a prepared regional relation need different evidence. In particular, a prepared territorial CSV has its own schema, while the domain can describe a publisher workbook. Never use a matching geographic label to extend national evidence into a regional claim. A regional product identifies its geographic reference edition and effective assignments.

A future resolver assembles one input snapshot spanning RM1–RM3. If an integrated snapshot already covers that basis, reuse it. Otherwise align the eligible source records in memory or publish a new integrated snapshot. Seal the workbooks and index as one edition. A missing FNS drop leaves the strict March request incomplete. Avoid contacting FNS, carrying February forward or issuing a zero. The same product can be reopened after a new office snapshot arrives without altering the issued March edition.

### 13.5. How the existing analytical tasks would obtain their inputs

| Code | Task | Replace task-specific path selection with | Keep explicit as analytical intent |
| --- | --- | --- | --- |
| T01 | `cbr_originals` | Registered rolling publication slots, accepted originals and permitted checks | Requested sources and selection scope. Folder or subset ZIP delivery is optional |
| T02 | `dbf_csv` | Pinned form packages and exact member inventories | Forms, dates, conversion policy and optional retention of original files |
| T03 | `banking_forms` | The same packages with reviewed series targets and method bindings | Entity or group identities, reporting dates and requested models |
| T04 | `escrow_history` | Dated escrow revisions and their prior accepted records | Time range, geography policy and report scope |
| T05 | `industry_apk` | Independent debt and issuance inventories, plus the required reference editions | Families, dates, classification and geographic policy |
| T06 | `kep2` | The selected workbook and a compatible all-frequency build | Issue, indicator set, frequency and additional representations |
| T07 | `frank_rg` | Eligible completed deliveries in the selected report collections | Families and version selection. ZIP download and file maintenance are separate requests |
| T08 | `regional_mart` | A prepared selection bound to the resolved space | Period interval, geography, coverage policy and publication scope |

A form and period entered by the analyst remain business inputs. A file list assembled only to tell another script where the first script saved something should disappear.

## 14. Operate the space without relying on a perfect filesystem

### 14.1. Conditional publication and uncertain outcomes

A writer prepares a bounded plan, reserves capacity, stages the data, verifies immutable members, records the accepted basis and publishes the selected manifest. The exact expected prior generation protects the named pointer. Readers ignore staging and uncommitted inventories. Distinguish the execution evidence transaction from a filesystem transition and from any database transaction.

| Code | Interruption | Recovery action |
| --- | --- | --- |
| F10 | A copy is still changing | Reject the unstable observation and preserve the last accepted edition. Retry after a verified completion boundary. |
| F11 | Members written, manifest absent | Leave the set invisible to normal consumers. Reconcile ownership before collecting orphan members. |
| F12 | Manifest accepted, pointer unchanged | The edition can be addressed directly. Retry publication only against a verified expected generation. |
| F13 | Pointer may have changed, acknowledgement lost | Inspect the actual pointer, generation and intended effect evidence. Preserve an unknown outcome when the transition cannot be established. |
| F14 | Two workers prepare the same current update | Coalesce compatible work. At publication, one writer wins the condition. The other re-evaluates against the committed basis. |
| F15 | Disk full or destination unavailable | Preserve existing published state, report the failed obligation and free only verified disposable staging. |
| F16 | File edited after acceptance | Mark the affected member unavailable or inconsistent. Restore the exact bytes or admit a separate correction. Never rewrite historical proof. |
| F17 | Profile restored without its required evidence suffix | Report incomplete recovery. Rebuild only those projections whose full source boundary is present. |

A local process lock can coordinate cooperating writers on the qualified host. It cannot provide distributed exclusion across unrelated machines. Each deployment should declare whether it supports stable reads, immutable create, conditional replace, reliable listing, leases, durable flush and atomic visibility at the required scope. If it cannot meet a publication requirement, choose a supported owner or keep the release pending.

### 14.2. Growth and cost should follow changed material

Most activity in a monthly run should be proportional to selected changes and requested outputs. Do not walk every original, open every old workbook or rehash every retained file merely to generate a progress view. Use bounded source indexes, selected collection and issue directories, reliable provider versions and periodic integrity sweeps. Verify exact content on admission and when consuming a pinned dependency according to the provider's integrity guarantees.

| Code | Change | Earliest necessary work, subject to valid retained dependencies |
| --- | --- | --- |
| G01 | New output destination | Verify the existing representation and perform delivery |
| G02 | New Excel formatting | Render from the existing typed view or compatible dataset |
| G03 | New geography mapping | Re-evaluate the affected alignment, joins, measures and products |
| G04 | Revised source parser | Rebuild affected source records from retained originals |
| G05 | Changed bytes for one release | Admit the competing revision and recompute only consumers selecting it |
| G06 | New economic topic classification | Update topic membership in `_registry` and affected projections |
| G07 | Added historical file | Evaluate the newly covered interval, including dependent rolling differences and revisions |

Maintain separate budgets for supplied bytes, staged bytes, retained objects, decoded values, concurrent decompression, open workbooks, database writes and delivery copies. Bound archive member count, expanded size and nested extraction. Keep a file-backed stream through large operations whenever decoding permits it. Segment large manifests and indexes by collection and issue range. A logical issue path can point to references in a sealed larger partition when measurements justify compaction, preserving the public lookup contract.

For capacity planning, estimate peak space as retained source bytes plus retained builds, database and result editions, in-flight staging, temporary decoder expansion, pending delivery copies and backup reserves. Subtract shared bytes only when the physical implementation proves the sharing. Measure the peak during the largest simultaneous release, including a failed conversion and retry.

### 14.3. Access, recovery and retention

| Code | Material | Retention and recovery priority |
| --- | --- | --- |
| L01 | Manually supplied originals and supplied inventories | High. Reacquisition may be impossible. Require verified backup or an explicit loss decision before retirement. |
| L02 | Historical online releases | Preserve those supporting published results, promised replay or difficult-to-reconstruct revisions. A live URL may change. |
| L03 | Authored mappings, corrections, local selections and forecasts | Independent backup. The original source cannot reconstruct these decisions. |
| L04 | Readables, records and integrated partitions | Rebuild only when the exact original, method, dictionary, parameters and permitted environment remain available. Pin expensive or irreplaceable builds. |
| L05 | Issued editions, delivery proofs and snapshot manifests | Retain according to the publication and audit commitment. Preserve what was delivered even after current data change. |
| L06 | Staging, caches and navigation indexes | Collect by bounded policy after ruling out active readers, unresolved effects and unique evidence. |

Assign drop rights separately from publishing rights. A contributor can supply material without gaining permission to replace historical originals. Restrict results and derived models according to the inputs and allowed use. A shared physical root need not grant the same permissions to every directory. Use distinct spaces where a single visible catalog would disclose restricted holdings. Keep diagnostic messages scoped to the requester.

Test restoration into an isolated location. Verify the descriptor, route editions, snapshot chain, original hashes, authored mappings, selected records and representative product members. Rebuild disposable indexes, reconcile uncertain deliveries and establish one authorized writer before reopening publication. A successful export proves that bytes were copied. A restore exercise establishes what can actually be recovered.

### 14.4. Explain the outcome through the existing journal

Record discovery scope, receipt, attribution, retained identity, qualification, snapshot selection, build reuse, publication and delivery through the normal execution and effect owners. Include logical task, run, component, source coordinate, expected and actual scope, status, reason and a safe relative location. Record physical work separately so one shared acquisition can explain several logical outcomes without multiplying transfer counts.

Derive progress and notifications from committed events. A slow display or delivery endpoint should not decide whether a source was accepted. Group repeated missing-input notices by required coordinate and unresolved state. Notify again on a meaningful change. An operator should be able to answer “Which input is missing?”, “Which edition produced this value?” and “What will be recalculated?” without scanning raw logs.

## 15. Adopt the layout with an offline pilot and an explicit cutover

### 15.1. Implementation order and exit conditions

| Code | Implementation boundary | Exit condition |
| --- | --- | --- |
| I10 | Space descriptor, token grammar, registry compiler, guide and read-only inventory | One root resolves the six roles and all registered manual destinations. Missing roots and unsupported layouts remain untouched. |
| I11 | FNS SME and 1-YUR intake, supplied-date rules, immutable original retention and source records | An analyst can drop both files and run with one storage argument on a disconnected host. Repeated, revised and ambiguous deliveries give distinct outcomes. |
| I12 | Per-source access policy, CBR manual and approved acquisition through one binding | One CBR source and one FNS source can be processed together. The measured forbidden-source request count is zero. |
| I13 | Common snapshot preparation and direct product delivery to `wiki` | A regional mart can resolve the selected roots and pin its inputs. Changing a head halfway through leaves its output unchanged. |
| I14 | Reference editions in `_registry` and first integrated model in `universe` | The same mart built over a qualified database snapshot matches the directly aligned version on values, statuses, scope, units, dates and lineage. |
| I15 | Other domains, notebook builder and desktop adoption | A source copied from a notebook selection imports with the same logical coordinates. A desktop run reuses it without task-specific path edits. |
| I16 | Shared publication, recovery and scale qualification | The target storage passes interrupted transfer, exclusive ownership, conditional publication, bounded recovery and restore exercises with representative workloads. |

Treat I10–I13 as the first useful deployment on a qualified local host. Shared mutable operation needs its own qualification in I16. A restricted team can begin with a designated local publisher and sealed file exchange. A server database and a continuously running scheduler are independent decisions.

### 15.2. Move existing material by role and evidence

1. **Inventory without mutation.** Enumerate candidate inputs, task-local retained files, dated outputs, prepared-input packages, historical releases and authored data. Inventory access failures separately. Identify the owner of every mutable store.
2. **Classify.** Generate a proposed mapping by logical source, asset, release, revision, representation and confidence. Include the old path in the private migration record. Keep unresolved material outside published selections.
3. **Build in a separate destination.** Initialize the new root, import the reviewed originals and dictionaries, verify digests and load only supported typed representations. Leave the existing data intact until the new selection is verified.
4. **Preserve authority.** Use coordinated profile recovery when continued historical execution identity is required. Otherwise admit copied objects as imported material with its actual provenance. Preserve unique user-authored states separately.
5. **Compare.** Check membership, bytes, duplicates, unknowns, row grain, key totals, source dates, missingness, coverage, historical selections and representative issued products. Reopening must succeed from a relocated root.
6. **Switch once.** Bind clients to the new validated root. Freeze old writers during the final transfer and verify one active owner. Retain the former location as a controlled rollback source until the acceptance window closes. Avoid permanent dual writes and implicit fallback searches.

The existing regional input package deserves a specific transition. Preserve its interpretation of `original`, `dataset` and `reference` when importing. Inspect whether a given dataset contains faithful source records or already aligned observations. Place them in R03 or R04 according to evidence. Move reviewed shared references to R00. Generate a typed selection for the mart directly from the new resolver. An imported package can remain an exchange format without forcing all spaces to keep a second parallel directory structure.

A future change to spelling or hierarchy needs an explicit new layout version, a tested mapping and controlled migration. A method, schema, dictionary or economic grouping change normally needs a new edition within its existing role. This distinction protects the one-root promise as analytical methods evolve.

## 16. Bounded experiments, acceptance tests and remaining decisions

### 16.1. What the address experiment established

A static experiment on 16 December 2026 followed the declared scientific series in five domain catalogs. It extracted the exact identifiers and used explicit family and asset rules from section 6 to construct candidate addresses. It exercised the **geometry of the proposed layout**. It did not download publisher files or run a production ingestion.

| Code | Check | Observed outcome |
| --- | --- | --- |
| E10 | Count distinct declared series | 89 total across CBR 57, FNS 2, Minfin 13, Rosstat 3 and Frank RG 14 |
| E11 | Group into four-segment prefixes and test one primary slot per series | 25 distinct prefixes. All 89 proposed prefix and slot pairs were unique. Explicitly shared assets remain possible. |
| E12 | Inspect the CBR issue models | 42 rolling, 14 dated and 1 capture. A mandatory calendar issue at every source would misrepresent much of this catalog. |
| E13 | Generate two synthetic revision tokens for each series in three source roles | 178 matched revision coordinates and 534 distinct case-folded relative member paths. Every coordinate had all three test roles. |
| E14 | Change the root of each test path | Relative members round-tripped under two POSIX prefixes and a Windows-style prefix using lexical path operations. |
| E15 | Inspect the longest synthetic member | 133 characters in the relative path. The longest proposed asset token had 41 characters. Host and temporary prefixes still need independent testing. |
| E16 | Challenge the token validator | All 16 selected bad tokens were rejected, including reserved devices, separators, empty and overlength tokens. |

For a repeatable address probe, use synthetic labels only as spelling tests. Generate a calendar day, a month, a UTC observation or `rolling` according to the test case. Use `r000001` and `r000002`. Append `source.bin` for R01, `b000001/publication.md` for R02 and `b000001/data/part-0001.csv` for R03. Remove the role and everything after the revision. The remaining set must have 178 distinct coordinates with three roles each. The fabricated dates and `.bin` member are neutral fixtures and confer no publication eligibility. A real collection can have many more secondary assets or no readable build.

A second local exercise used small synthetic JSON arrays with a date and counter. The reported counts were test values. Two differently named copies of A, a changed file B and a return to A yielded two retained byte versions and four observations. The competing version was distinguishable from a duplicate. Both pinned versions reopened after copying to a new root. A same-length change to one pinned member failed digest verification while the other still opened. A date conflict and mixed dates were rejected. This exercised a compact independent model of intake and pinning. It did not execute the full FNS interpreter, the desktop, a live database or a shared filesystem.

### 16.2. Acceptance scenarios for the actual implementation

| Code | Test | Observable pass condition |
| --- | --- | --- |
| AT01 | Initialize twice and open a populated foreign folder | Same identity on reopen, no destructive reinitialization, clear incompatible-root outcome |
| AT02 | One delivery through three environments | Same registered relative route and logical identity. No duplicate application folder or task prefix. |
| AT03 | Manual-only FNS run with network instrumentation | Zero FNS network attempts, including discovery, probes, redirects and background requests |
| AT04 | Mixed CBR and FNS run | Only permitted CBR retrieval occurs. Missing FNS input yields the exact collection or dated issue directory. |
| AT05 | Interrupt a transfer, resume it and repeat under a new name | No partial publication. A completed identical file can reuse the retained version. |
| AT06 | Repeated filename with different bytes, same length and time | The change is detected using a reliable version or digest. Current selection never changes by accident. |
| AT07 | Incomplete archive, alternate encodings and conflicting members | Separate original preservation, verified member coverage, alternative-group satisfaction and ambiguous selection |
| AT08 | New extraction method, then new geographic dictionary, then new Excel styling | Three different recomputation boundaries. The source path remains unchanged. |
| AT09 | New snapshot appears during a calculation | All outputs refer to the original pinned selection or an explicit failed dependency. |
| AT10 | Read-only media, access denial, disconnected drive and same-name replacement volume | Four distinguishable outcomes and no fallback write into an unintended root |
| AT11 | Competing publishers, lost acknowledgement and stale head | At most one authorized current transition for a generation. Reconcile uncertain effects before retry. |
| AT12 | Move or export a selected space | Relative paths resolve, hashes verify, absent dependencies are reported and an independent writable clone receives separate identity. |
| AT13 | Lost local index and restored evidence | Derived selections agree at the verified cut. An unavailable evidence prefix remains an explicit gap. |
| AT14 | Change only the requested destination or one optional output | No repeated acquisition or unrelated parsing. Required and optional delivery outcomes stay visible. |
| AT15 | Cross-layer placement audit | The six visible names are exact. Dictionaries live in `_registry`, source paths mirror through revision, database snapshots live in `universe` and all derived presentations resolve inside `wiki`. |
| AT16 | New economic classification | The affected dictionary, database membership and reports can advance without renaming any source publication. |
| AT17 | Convert 101 to CSV with and without original retention | Both runs produce the complete readable pair. Only a separate original obligation publishes the DBF or publisher archive. |
| AT18 | Capture bank offices directly as records | Replay from admitted rows preserves the observation and official dates, without relying on HTML retention. |
| AT19 | Repeat or cancel a folder or selection ZIP download | The published inventory and member digests remain unchanged. The temporary transport object expires independently. |
| AT20 | Supply one JSON directly in the SME collection and another in its dated issue directory | Date evidence agrees with each supplied location. Repeating inspection ignores retained copies below asset and revision directories. An inconsistent year or issue blocks attribution. |

Measure the first import, a no-change run, one corrected publication, a mapping-only change, a presentation-only rerun and a recovery run on the intended machines. Record source lists and opens, remote requests by policy, bytes read and written, full decodes, peak memory and disk, elapsed time by stage, reuse counts and unresolved obligations. A warm run can legitimately verify inputs. It should explain every expensive reprocessing decision. Set quantitative thresholds after collecting representative measurements.

### 16.3. What can be settled before product changes

The design can fix the role order, one source address through revision, single-root resolution, separate reference ownership, exact snapshots and manual intake behavior now. The database role is `universe` independently of the selected engine. The physical database engine, final deployment provider, local retention periods, concrete publication authority and exact first set of historical carrier variants still require evidence from the intended installation.

The most informative first trial is a fresh restricted installation with two supplied FNS releases, one permitted CBR source, a repeated filename, one correction, a relocated selection and one reproducible workbook. Success means that the analyst changes the root once, supplies the files and asks the same business question. Every input and every value in the resulting presentation can then be traced back through the same stable source address.

## 17. External technical references and the claims they support

| Code | Primary reference | Specific support and limit |
| --- | --- | --- |
| E01 | [Microsoft, Naming Files, Paths, and Namespaces](https://learn.microsoft.com/en-us/windows/win32/fileio/naming-a-file) | Windows reserves certain characters and device names. The narrower registered-token grammar and its length budget are design choices. |
| E02 | [W3C, Data Catalog Vocabulary version 3, Dataset series](https://www.w3.org/TR/2024/REC-vocab-dcat-3-20240822/) | A continuing collection can group independently published datasets. The vocabulary leaves the physical organization to the application. |
| E03 | [SQLite, SQLite Over a Network, Caveats and Considerations](https://sqlite.org/useovernet.html) | Synchronization and file locking can vary on network filesystems. This motivates a qualified local operating owner and explicit shared publication. |
| E04 | [Google Colab, Frequently Asked Questions](https://research.google.com/colaboratory/faq.html) | Hosted virtual machines have idle deletion and lifetime limits. A persistent replay promise requires an independently saved package or storage binding. |
| E05 | [DuckDB 2.0, Concurrency](https://duckdb.org/docs/2.0/connect/concurrency) | The embedded read-write model supports concurrent threads in one process. This supports evaluating one local analytical owner and places no requirement on the eventual server design. |
| E06 | [PostgreSQL 16, Transaction Isolation](https://www.postgresql.org/docs/16/transaction-iso.html) | Repeatable Read supplies a stable transaction snapshot across successive reads. Files and external deliveries still require their own publication protocol. |
