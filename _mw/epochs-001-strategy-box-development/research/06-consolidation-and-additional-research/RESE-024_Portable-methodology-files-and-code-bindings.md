# Portable methodology files and code bindings

**RESE-024 · Strategy Box · Methodology statements, code references, package resources, Universe, wiki · Evaluation on 30 December 2026**

**Recommendation for review.** Give each short methodological statement one stable identifier. Write `METH-000003 = "..."` in a flat `methodology-*.toml` file near any convenient part of the project. Generate a sorted `methodology.ids` containing only the identifiers. Attach an ID to the declaration or selected calculation branch that makes the statement true. The same text can then serve several sectors, a Universe selection and a workbook. Authors maintain the sentence and its uses. The collector maintains the list. Colleagues can search ordinary UTF-8 text directly or browse one combined view on demand. This design adds no dates, versions, titles, scope expressions or administrative fields to a statement.

**Verified locally, with proposed parts clearly separated.** Three legitimate quarterly operations produced identical period detail objects. Only the surrounding calculation context distinguished their explanations. Moving 19 trial statements from five files to two preserved the selected explanations. Editing one statement changed the explanation for 15 uses across four trial books while preserving all 280 original worksheet XML parts in each rendering pass. The Strategy Box calculations, Universe storage, workbook layouts and source selection were exercised directly. The file reader, ID bindings, portable projection and new sheet were research prototypes. This study makes no change to the running product.

## Contents

1. **The author's entire task.** Read, search and edit one file, then follow a statement to its consumers.
2. **Why an ID earns its place.** Separate the statement, its economic subject, the executable rule and each actual use.
3. **Choosing the file format.** Compare TOML, YAML, JSON and delimited text under ordinary editing mistakes.
4. **Discovery and the ID list.** Specify the minimum grammar, automatic collection, duplicate checks and safe allocation.
5. **How a sentence travels with the source.** Test the difference between a complete checkout, a downloaded source subset and package resources.
6. **Where code should bind the ID.** Compare local variables, declaration arguments, calculation settings and result annotations.
7. **Which explanations reach a result.** Trace selection, aggregation, alternatives, gaps and reuse across a process boundary.
8. **Universe and notebooks.** Build a short answer and a complete account from the same authorized selection.
9. **One methodology sheet per wiki workbook.** Measure coverage, repeated uses, wording edits and readback.
10. **A small executable model.** Reproduce the collector, registry check, typed binding and scope projection.
11. **What the experiments do and do not establish.** Reproduce the trials, evaluate failure cases and identify the remaining decisions.
12. **External evidence.** Locate the language and packaging rules behind the format comparison.

## 1. The author's entire task

### 1.1 One statement, two places where a person makes a decision

An analyst can see 100 at the end of March and 260 at the end of June. Both numbers are cumulative amounts from January. Given comparable observations for an additive flow within the same year, the April through June increment is 160. The quarterly page could legitimately show either 160 for that quarter or 260 for the first half year. The word *quarterly* on a tab is insufficient to say which.

The person who knows the rule can write the following file. The proposed name is `methodology-periods.toml`. The three entries are independent. One entry would also be a complete file.

```toml
METH-000001 = "A cumulative amount covers the interval from the beginning of the fiscal year."
METH-000002 = "The first period uses the cumulative amount at the end of that period."
METH-000003 = "For later periods the preceding cumulative amount is subtracted within the same year."
```

The person defining the calculation points to the applicable entry. This is the proposed authoring interface for a result whose branch has already been selected.

```python
quarter = explain(result, methodology="METH-000003")
```

The ID is the whole reference. A local constant can make the reason more legible when it occurs more than once.

```python
LATER_PERIOD = "METH-000003"

quarter = explain(result, methodology=LATER_PERIOD)
```

A generated reference list for these three entries contains exactly the following lines.

```text
METH-000001
METH-000002
METH-000003
```

The two genuine authoring choices are **what the sentence means** and **where that meaning applies**. For a new statement the tooling can suggest the next free ID. For an existing statement the author only adds a reference. There is no separate entry to write in a registry, application, notebook, workbook template or central Python enumeration.

### 1.2 What comes out when a user asks

The interface can combine a stored sentence with facts it already has. All labels, amounts and dates in the following examples come from the selection. Only the quoted explanation comes from the statement file.

| Code | Reader's selection | What the reader should see | How it was chosen |
|---|---|---|---|
| EX01 | First quarter, cumulative source 100 | **100** for January through March. “The first period uses the cumulative amount at the end of that period.” | The selected operation starts at the calendar reset. |
| EX02 | Second quarter, endpoints 260 and 100 | **160** for April through June. “For later periods the preceding cumulative amount is subtracted within the same year.” | The operation actually subtracted consecutive target endpoints. |
| EX03 | Fiscal headline at the end of June | **260** for January through June. “A cumulative amount covers the interval from the beginning of the fiscal year.” | The selected headline retains the source interval. |
| EX04 | No preceding endpoint for the requested second quarter | The required endpoint is missing. The applicable rule can explain why a value is absent. | The missing-input reason comes from the operation. The presentation must preserve its failure or gap state. |
| EX05 | Workbook containing both increments and headlines | One entry for each relevant ID, with links to the rows or periods where it applies. | The edition aggregates actual and explanatory uses, including applicable gaps. |

The explanatory text stays true when the values change. A selected interval, formula substitution such as `260 − 100 = 160`, a source name, a warning or a link can be useful on screen. Each has an existing source of truth. They need no placeholders in the sentence.

### 1.3 A routine edit should have a small footprint

| Code | Author's intention | Files or code changed by the author | Expected consequence |
|---|---|---|---|
| ED01 | Fix wording without changing meaning | One value in one file | All current uses resolve the revised wording. Existing issued documents retain their rendered text. |
| ED02 | Explain a second indicator the same way | One reference beside the second indicator | The ID list and definition stay unchanged. |
| ED03 | Move a sentence closer to the sector that maintains it | Transfer its line once, keeping the key | Existing bindings and the generated ID list stay unchanged. |
| ED04 | Split a file by subject | Redistribute complete key/value pairs | No location appears in the references. |
| ED05 | Introduce a genuinely different interpretation for one branch | Add a new key and sentence, redirect that branch | Existing uses keep their meaning. The list gains the new ID automatically. |
| ED06 | Stop showing a sentence on a particular view | Remove or narrow the binding that made it applicable there | Other views remain independent. No negative tag is added to the statement. |

The preferred starting convention is to keep each file beside its domain, sector, calculation or presentation code. A statement that is widely reused can stay where it began. Its popularity creates no obligation to move it to a central directory.

### 1.4 A colleague can read and correct the file directly

A colleague may know the word *closing* and have no reason to know an identifier, a calculation name or Python. Design the file for that person. The ordinary task is to open a relevant topic file, recognize the statement, inspect the neighboring lines and occasionally correct the wording. It must work before Strategy Box has been started.

```toml
METH-000004 = "The total requires every monthly flow in the interval."
METH-000005 = "The closing observation supplies the value for this period."
METH-000006 = "A published quarterly value can be used directly, even when monthly values also exist."
```

This is an illustrative English rendering. Each code sits in the same left column. Each sentence starts in the same place. Keep related statements next to one another in reading order. An empty line between small groups is enough. An author may choose a useful sequence even when later additions have larger numbers. Sort the generated list, preserve the human order of the source. Never automatically rewrite a whole topic file during registry generation.

| Code | The colleague knows | Shortest path without programming |
|---|---|---|
| HM01 | A few words | Search inside the topic file or limit an editor's project search to `**/methodology-*.toml`. Read the matching sentence and its neighbors. |
| HM02 | An ID | Search for the literal ID in the topic files. Exactly one definition should match in the admitted source set. A wider search can show example references and code uses. |
| HM03 | The indicator on screen | Open its explanation. An optional copy-ID action can expose the key without crowding the default text. |
| HM04 | A workbook row | Use its link or the workbook's Methodology index. The delivered words are available offline. |
| HM05 | Only the subject area, with no repository knowledge | Browse a single on-demand, searchable view of the selected collection. The ID list alone cannot serve this task. |

**An ordinary correction.** Leave the identifier, equals sign and straight outer quotes intact. Change just the sentence. No comma is required after a line. To quote a term, ordinary typographical quotation marks inside the string are fine. Keep the saved file in UTF-8. Use visual soft wrapping if the editor is narrow. Avoid inserting a physical line break in a statement. A new proposition requires a fresh key. Copying an existing line without changing the key will fail validation.

**One place to browse.** Offer a simple *All methodology* view when a single file or page is convenient. A plain text preview can show the ID on one line and the sentence beneath, with a blank line between records. A two-column, searchable table is equally suitable. Use the same validated mapping that serves the application. In a developer view an *Open definition* command may use the collector's temporary location information. If the person only has a delivered book, its own Methodology sheet remains sufficient for the contents of that book.

This view is generated on demand. A saved copy is an ordinary reading copy, outside the discovered source files, with no feedback path into the authoritative definitions. A colleague who edits an original can see the correction in every future view. Editing a disposable combined copy would create conflicting expectations. The original files remain the editing surface. The one-column ID list serves the integrity check.

## 2. Why an ID earns its place

### 2.1 The statement and the subject have different lifetimes

Attaching plain text directly to a declaration is cheaper for a single isolated use. Its limitation becomes concrete when a statement applies to many existing subjects, when several statements describe one calculation or when a subject has different valid paths. If each declaration owns a copy, one editorial change requires finding all equal passages and deciding which equality was intentional. If the ID of an arbitrary first indicator becomes the address of the text, every other indicator acquires a dependency on that indicator's continued existence.

A small independent key solves both problems. The economic rule remains with the code that owns it. The wording can move. A reader joins the two only for the subject being explained. The extra cost is a reference that can be mistyped or point to a real but inappropriate statement. The study treats those as two different failure modes.

| Code | Question | Existing or proposed carrier | What changes it |
|---|---|---|---|
| ID01 | Which economic concept or product element is involved? | Existing qualified measure, definition, operation, series, sheet plan or product reference | Changing the economic subject or the declared role |
| ID02 | Which method was actually applied? | Existing rule, conversion, selected inputs, qualifications and derivation evidence | A substantive change in computation, assumptions or admitted evidence |
| ID03 | Which short statement should be available? | Proposed independent key such as `METH-000003` | A different proposition requiring an independently selectable statement |
| ID04 | Where is this statement true in this answer? | Existing result, contribution, period, branch or placement plus its reference | A change of selection, route, use or output scope |
| ID05 | Which words did a recipient actually receive? | Rendered document or retained output, when one exists | A new rendering or delivery |

The author supplies only ID03 and its wording in the methodology file. The existing program determines ID01, ID02 and ID04. ID05 follows ordinary publication practice. Encoding the other four in a note would create a second model of the statistical system.

### 2.2 Existing meanings to preserve

The current code already uses methodological language for several distinct purposes. Each one answers a separate question.

| Code | Relevant implementation | What it establishes | Consequence for short explanations |
|---|---|---|---|
| OW01 | `domains/lifecycle.py` and `actions/model/domains.py` under `src/stratbox` | Calculation and product declarations have scientific scope, limitations, applicability and generated rule references. | Keep these as the basis for scientific decisions. A readable sentence can explain a consequence without asserting eligibility. |
| OW02 | `shared/data/datasets/calculations.py` | Derived meaning depends on settings and the meanings of operands. Unknown meaning can remain unknown. | A text ID cannot supply missing analytical identity or certify a calculation. |
| OW03 | `shared/time/aggregation.py` and `shared/data/period_conversion.py` | A calculation chooses a period rule. A converted series can retain the conversion even when period detail omits it. | Capture the selected rule or reuse its retained reference before the distinction disappears. |
| OW04 | `shared/data/indicator.py` and `actions/products/regional_mart/periods/catalog.py` | A display definition has a metric key, target set, reporting unit and period rule. The active plan varies by frequency. | Bind reusable guidance at the stable owner and resolve its actual destinations from the plan. |
| OW05 | `sdk/space/universe.py` | Fact, contribution, query page and evidence access have different scopes. | Present a general measure explanation separately from source-specific evidence. |
| OW06 | `shared/reference/assets.py` | Reviewed reference assets have roles, identities and integrity requirements. | Reuse package-relative access. A managed reference dataset is unnecessarily elaborate for a sentence. |
| OW07 | `economic_marts/national.py` and `regional_mart/periods/workbooks.py` under `actions/products` | National and regional writers check the expected workbook layout and sheet content. | A new methodology sheet belongs in the projection and verification contract together. |

A publisher's methodological annex can still be preserved as source material. A domain can use its contents to justify a rule. The curated sentence is the short, reusable explanation the reader needs. Extracting every docstring, comment, source footnote or limitation field would mix evidence, developer instructions, tentative claims and user help.

### 2.3 A useful test for sharing an ID

Ask whether one future clarification should propagate to every intended use. The answer can be yes for a common closing-balance convention across dozens of sheets. It can be no for two independent definitions that happen to have identical current wording.

**2.3.1** For one shared proposition, bind the same ID repeatedly. A workbook groups it once, retaining every destination.

**2.3.2** For independent propositions, preserve independent IDs even with identical words. A review may suggest sharing. The collector has no authority to infer it from string equality.

**2.3.3** For two simultaneous propositions, attach two IDs. Use one or two short sentences per proposition. Splitting a compound note often lets the caller share the general part while keeping the exception local.

**2.3.4** When a rule itself changes, change and test the rule. If the new rule needs a different explanation, attach the appropriate statement to the new use. No old-to-new links, dates, status fields or note revisions are needed.

## 3. Choosing the file format

### 3.1 The same two facts in four encodings

The whole authoring model is a mapping from a stable string to another string. A format earns its cost when it is easy to review, survives copy and paste, fails clearly on a duplicate and travels with existing source distributions.

**3.1.1 TOML**

```toml
METH-000004 = "The total requires every monthly flow in the interval."
METH-000005 = "The closing observation supplies the value for this period."
```

**3.1.2 YAML**

```yaml
METH-000004: "The total requires every monthly flow in the interval."
METH-000005: "The closing observation supplies the value for this period."
```

**3.1.3 JSON**

```json
{
  "METH-000004": "The total requires every monthly flow in the interval.",
  "METH-000005": "The closing observation supplies the value for this period."
}
```

**3.1.4 Delimited text**

```text
METH-000004	The total requires every monthly flow in the interval.
METH-000005	The closing observation supplies the value for this period.
```

The last example has one tab per record and no header. It is a useful control for the cost of a general parser. A Markdown heading per note, a front matter block per file, one file per identifier or a list of objects with repeated `id` and `text` labels all require extra structure for the same two facts. They become interesting if a note grows into an article. The stated use is short contextual help.

### 3.2 Which errors survive the parser

TOML admits dashes in bare keys and rejects repeated definitions. It also has tables, dates, arrays and several kinds of strings [E01]. Python supplies `tomllib` beginning with 3.11 and raises `TOMLDecodeError` for invalid documents [E02]. The assessed project requires Python 3.11 or newer and declares no mandatory runtime dependencies. That makes a conventional TOML reader available throughout the declared Python range. The project already reads TOML for project settings.

YAML mappings require unique keys in the language model [E03]. The actual loader still matters. PyYAML describes `safe_load` in terms of permitted tag construction [E04]. A separate test must establish the behavior on duplicate keys. JSON recommends unique object member names and documents differing implementation behavior [E05]. Python's standard JSON decoder accepts repeated names by default and exposes the pairs through `object_pairs_hook` [E06].

The trial used Python 3.12.16 and PyYAML 6.0.3. The adversarial file assigned `"First."` and then `"Second."` to the same ID. The comparison below concerns these specific readers.

| Code | Reader | Duplicate within one document | What the application still has to do |
|---|---|---|---|
| FM01 | `tomllib.loads` | Raised `TOMLDecodeError`, including a bare key followed by its quoted equivalent | Reject extra structure, non-text, blank values and repetitions across files. |
| FM02 | `json.loads` with defaults | Returned only `"Second."` | Inspect the ordered pairs before building the mapping. Checking its final length cannot restore the first definition. |
| FM03 | JSON with a rejecting `object_pairs_hook` | Raised a duplicate error | Apply the same flat shape and cross-file checks. |
| FM04 | `yaml.safe_load` | Returned only `"Second."` | Enforce unique scalar keys before ordinary construction loses information. |
| FM05 | Restricted YAML trial | Raised a duplicate error | Keep one document, reject aliases, anchors and explicit tags, require a mapping of string scalars and inspect pairs. |
| FM06 | Tab-delimited text with a rejecting pair reader | Raised a duplicate error | Specify delimiter, line-ending, blank-line and quoting conventions. Pasting a tab can change the shape. |

**3.2.1 Ambiguous plain text.** With the tested YAML reader, unquoted `yes` became a Boolean, `2026-03-31` a date, `7.0` a number and `plain # comment` the string `plain`. A quoted string containing a colon and number sign survived. Two keys could point to a shared scalar through an alias. The restricted trial rejected the alias and the non-string values. It still received only `plain` once the unquoted comment was gone. A strict YAML authoring profile should require quoted values if preserving such punctuation matters.

**3.2.2 Values a valid TOML document can still get wrong.** The TOML parser accepted a Boolean, a date, an integer, an array and an inline table as values. The trial's flat mapping check rejected all five. A string containing an escaped line break failed the single-line check after decoding. A quoted value followed by a comment and a triple-quoted one-line string both yielded ordinary strings. This distinction matters. The proposed format standardizes the **data**. The preferred source style is one assignment per line. Enforcing the spelling of every quote would require more machinery than the reader needs.

**3.2.3 Ordinary punctuation.** Round trips with Cyrillic letters, decimal commas, percentage signs, a colon, `#`, quotation marks, a long dash and a backslash preserved the intended text in all five configured readers. A TOML literal string in single quotes is convenient for wording containing double quotes or a backslash. A basic string in double quotes is convenient for an apostrophe. Text is plain data throughout. The client should render literal text even when the first character resembles a formula or a markup instruction.

### 3.3 Cost of grouped files and singletons

The experiment used six-digit IDs and identical short English sentences in UTF-8. Each run enumerated one temporary directory, read each file, parsed, checked the flat mapping, checked for duplicate keys across files and constructed the final dictionary. The table shows median milliseconds across seven warm repetitions after an equality check. The benchmark used a simple printable-string check. Section 10 admits two additional typographic spaces and adds filename and registry controls. Timings exclude network access, package activation, tree extraction, UI work and workbook creation.

| Code | Reader | 1,000 statements in 40 files | 1,000 statements in 1,000 files | 10,000 statements in 400 files |
|---|---|---:|---:|---:|
| TM01 | TOML | 19.38 | 60.81 | 201.31 |
| TM02 | JSON with pair checking | 3.26 | 29.81 | 88.00 |
| TM03 | YAML with `safe_load` only | 152.64 | 322.01 | Unmeasured |
| TM04 | YAML with event and scalar checks | 325.23 | 352.69 | Unmeasured |
| TM05 | Tab-delimited pairs | 2.90 | 33.52 | 86.60 |

At 1,000 statements grouped by 25, the source bodies occupied 89,000 bytes for TOML, 93,120 for formatted JSON, 88,000 for YAML and 85,000 for plain pairs. The figures describe this fixture and this machine. File system caching, the YAML implementation, the overhead of two parsing passes in the restricted reader, concurrent work and the sentence distribution all affect the result. Comparing rows is useful for a design choice here. It cannot establish a general ranking of languages.

**3.3.1** Choose TOML as the default. Its native duplicate check, readable bare IDs, independent lines, existing runtime support and absence of trailing comma edits are useful on every change. It needs one small resource-inclusion adjustment for the tested packaging route. The cost is paid at collection time.

**3.3.2** Strict JSON is a strong alternative where existing package inclusion or machine generation dominates. The rejecting pair hook is essential. A requirement to leave the packaging rules unchanged would strengthen the case for JSON together with a plain `.txt` ID list. YAML is feasible where an organization already standardizes on a strict reader. For these two strings its extra expressive features have little value. Delimited text is economical at the cost of an invisible structural character.

**3.3.3** Adopt one project format. Supporting simultaneous JSON, YAML and TOML definitions would introduce three readers, more error conventions and another source of duplicate definitions. Allow several entries per file. A file with one entry is valid whenever it is convenient. There is no prescribed number of entries or central partition scheme.

### 3.4 A direct-reading and editing trial

The study also tested a small analyst-facing sample in Cyrillic, using the same Latin IDs and the same schema. The file contained six practical period explanations grouped into two blocks of three. It occupied 912 UTF-8 bytes with LF endings. The six assignment lines occupied 83, 69, 100, 98, 88 and 100 display columns in a character-width check. The example was edited for clarity and a manageable line length. Use the measurements as an example. Actual line wrapping depends on the viewer and font.

| Code | Ordinary editor task simulated | Result | Design consequence |
|---|---|---|---|
| HR01 | Search case-insensitively for a stem meaning turnover, for a balance, for a quarter and for rounding | The four searches returned 4, 1, 3 and 1 statements respectively. An exact fifth-ID search found one. | Keep words in native characters. Phrase search should be useful before anyone learns the codes. |
| HR02 | Encode the same words with ASCII-only JSON escapes | Decoding recovered every value, while a literal search for the turnover stem in the raw serialized file found zero hits. | Preserve literal UTF-8 even if another serialization is chosen. JSON can also be emitted with native characters. |
| HR03 | Replace a single phrase without changing its ID | Exactly one value changed. The ID list stayed byte-identical. | A colleague can correct text independently of code and of all reuse sites. |
| HR04 | Save the file with CRLF line endings and substitute single straight quotes for one pair of outer double quotes | The separate checks preserved the same mapping. | Normal editor line endings and the ordinary literal-string alternative are viable. |
| HR05 | Replace an opening delimiter with a smart quote, remove a closing quote, paste unescaped inner double quotes or repeat an existing key | All four malformed edits were rejected. Typographic quotation marks inside a correctly delimited value worked. | Show the specific file and parser location. Preserve the previous good file until the correction succeeds. |
| HR06 | Search for a spelling differing only in a common language-specific diacritic | Case folding alone missed one intended match. A separate tolerant comparison found it. | Optional linguistic tolerance belongs to browsing. Store the exact authored text and compare IDs exactly. |

The tests check recoverability and discoverability. Actual reader preferences still need observation. A short usability trial should ask an unfamiliar reader to find the closing convention by words, find its source using only an ID, correct a phrase, and distinguish an original from a generated preview. Watch where the reader gets stuck before adding an editor or a schema.

A Markdown list can be friendlier in a rendered repository preview. As an authoritative source it requires rules for where an ID begins, how a wrapped sentence continues, and whether formatting should survive display in a plain tooltip. Markdown is a useful generated reading view if desired. With a one-line assignment, recognizable topic names and real characters, TOML already supports direct reading and ordinary corrections in a basic text editor.

## 4. Discovery and the ID list

### 4.1 The complete proposed grammar

| Code | Element | Proposed convention | Reason |
|---|---|---|---|
| GR01 | File name | `methodology-<topic>.toml`, with a topic of one or more lower-case ASCII alphanumeric words joined by hyphens | A predictable search across platforms. The topic helps a person navigate. |
| GR02 | File contents | Nonempty UTF-8 TOML, preferably without any comments, one top-level assignment per statement | The entire semantic content is the set of ID/text pairs. |
| GR03 | Identifier | `METH-000001` through `METH-999999`, case-sensitive, fixed ASCII digits | Human-readable, easily searched and sortable as text. Width and prefix are proposed conventions. |
| GR04 | Wording | A nonempty plain string, normally one or two short sentences, one line after decoding | A direct match for contextual help. No tags, translations table, fields or placeholders. |
| GR05 | Reference list | A single `methodology.ids` for the repository's collection. One identifier per line, sorted, unique, no header or annotations. | Useful for detecting loss and reviewing additions. |
| GR06 | Code reference | One ID or a tuple of IDs on an existing owner or chosen use | One sentence can be shared and several sentences can apply together. |
| GR07 | Reader output | Select references for the result, resolve the wording, retain every relevant location | Names and links come from the consumer's existing selection or layout. |

The topic can repeat in different directories. A path is useful when reporting a collision, yet it never participates in resolving a code reference. A file can be renamed, split or merged. Treat invisible leading and trailing whitespace, control characters, empty strings, nested fields and extra keys as errors. Preserve deliberate spaces and punctuation inside the sentence. Avoid sentence counting by splitting on a period. Decimal numbers and abbreviations make that rule unreliable. Review excessive length in context, especially in the workbook. Silent truncation defeats the completeness requirement.

A note contains no version, timestamp, author, owner name, source path, title, display order, status, effective interval, priority, type, link, formula, list of children or applicability condition. When a sentence genuinely explains a historical boundary, it can say so in ordinary language. The computational test for that boundary stays in the responsible code.

### 4.2 Discover by name, associate by reference

A useful collector takes a stream of authorized relative paths and a function that reads one selected file. It does not import candidate modules or execute declarations to find prose. This separation also permits testing a repository tree, a plain source directory and a ZIP with the same parser.

| Code | Step | Concrete behavior |
|---|---|---|
| SC01 | Select the boundary | For a full audit use the explicit repository and its tracked files. A development preview can also include intended additions. For delivery inspect the exact files the recipient will receive. |
| SC02 | Select names | Consider basenames with the designated prefix and suffix. Report wrong-case or malformed matching candidates. Ordinary Markdown, source strings and test illustrations in unrelated files stay outside. |
| SC03 | Check physical entries | Enumerate regular entries only. Refuse ambiguous path aliases, repeated ZIP members and symlink escapes before opening content. Use explicit package roots for composed sets. |
| SC04 | Parse and validate | Apply one parser and a flat string check. A malformed selected file fails the collection. Report its relative path and the offending key or parser location where possible. |
| SC05 | Merge without precedence | Check each incoming key before inserting it. Report both locations on a collision, including identical copies. Sort the validated result for reproducible inspection. |
| SC06 | Reconcile | Compare with the generated list, the previously accepted ID set and the code references that the selected catalogue exposes. |
| SC07 | Give the reader an immutable view | Publish a complete validated lookup for the chosen scope. A failed refresh must not expose a partly updated map. |

An unrestricted recursive search from the current working directory could find a virtual environment, a copied release, an unrelated checkout, examples, unpublished work or a generated distribution. Repository-wide means the selected project's own files. It does not mean every file that happens to be on the machine. Test fixtures can create files in a temporary directory or use a different suffix. A real tracked file matching the convention is a real candidate, whatever its directory.

The assessed repository tree held 6,048 file entries and no existing candidate for the proposed naming convention. Adding five candidate names to that list and using the trial reader caused exactly five content reads among 6,053 paths. The median of 31 in-memory enumerations with parsing was about 2 milliseconds. This measures filtering a supplied list and parsing 19 small statements. It excludes the cost of obtaining the list, accessing a network or traversing a physical disk. The useful result is the read count.

### 4.3 The list should catch a lost ID without becoming a second catalogue

Let `D` be the set of defined keys after duplicate checking. Let `R` be the keys in the committed reference list, `B` the keys in its previously accepted state, `U` the references found in the complete set of assembled declarations and declared branch options, and `A` the references selected for a particular result. A runtime branch may add a reference that static inspection missed. Validate it when selected as well.

| Code | Check | Meaning of failure | Recommended response |
|---|---|---|---|
| CK01 | One definition per ID | Two files claim the same statement or a key repeats within a file. | Stop. Do not select by path order, import order, date or matching wording. |
| CK02 | `R = D` in a complete collection, with canonical ordering and multiplicity | An entry was added or removed without reconciling its list, or the list itself is damaged. | Show missing and extra IDs. Generate additions from validated definitions. |
| CK03 | `B ⊆ D` for the default update | Someone lost a file and regenerated the list, or removed an established ID. | Surface the disappearance before replacing the list. Retain the definition even after its last current use. |
| CK04 | `U ⊆ D` | A declared reference has no text. | Reject that proposed catalogue. Point to the referring declaration. |
| CK05 | `A ⊆ D` at resolution, and every selected branch authorized for this result | A runtime reference is unresolved or improperly selected. | Prevent a false claim of complete methodology. Diagnose the affected selection. |
| CK06 | Review `D − U` | Valid wording is unused in the inspected declarations, reserved for later use or attached dynamically. | Report as a review aid. A partial selection is insufficient evidence to delete anything. |

A pure regenerated list only answers “what do I see now?” If a file disappears and the list is regenerated in the same edit, `R = D` still holds. Comparing with the earlier accepted **set of keys** detects the disappearance. Ordinary repository history supplies that comparison. It adds no field to any note. A fresh standalone copy without an earlier list can check internal consistency, with no claim about past loss.

**Recommended operating rule.** Commit the sorted list, let a check propose additions automatically and refuse silent subtraction. An update that introduces no new IDs leaves the list alone. Unused valid definitions can remain in their files. The reader selects active references, so retention adds nothing to a workbook. The initial creation uses an empty prior set. An explicit exceptional removal needs review of retained consumers and the no-reuse promise. No general deletion operation is required for the proposed everyday workflow.

A genuine deletion policy would force a choice. An append-only list of all IDs ever issued can reserve obsolete numbers even after their definitions disappear. With only IDs, a missing definition then looks exactly like an accidental deletion. Keeping the definition solves this in the common case. Introducing a status column, tombstone record or second lifecycle ledger would surrender the original simplicity.

### 4.4 Allocation under concurrent editing

A readable sequential key is a good starting choice for a small shared collection. Offer a candidate after inspecting the current accepted list and all proposed files. Choose the next unused number above the largest issued number. The suggestion is provisional until the **combined** set passes the uniqueness check.

Consider two independent edits, each starting from keys 1 through 19. Both choose `METH-000020`. Their sorted lists can merge into one line even while two different files define the ID. A set comparison alone misses this. An insertion check before deduplication catches both definitions. Preserve the already accepted allocation, change the incoming definition and **only its own intended references**, then run the combined check again. A global search-and-replace would damage the first author's uses.

A subtler collision exists when both edits choose the same file, ID and wording. A textual merge can erase all evidence that two independent meanings were intended. Reviewing the new uses against the intended proposition remains necessary. Neither a parser nor a longer ID can prove that a correct-looking binding is semantically right.

| Code | Alternative identifier | Strength | Cost for this use |
|---|---|---|---|
| AL01 | Sequential opaque ID | Easy to type, search and review in a common list | Requires checking simultaneous proposals. |
| AL02 | Semantic slug | Reads well in code | Renaming a domain, sector or interpretation pressures authors to change references. Local code constants already supply readability. |
| AL03 | Path plus local key | Simple local authoring | Moves and reuse now depend on directory structure. A single global key no longer suffices. |
| AL04 | Digest of wording | Automatic generation | Every editorial correction changes the reference. Independent identical sentences collapse. |
| AL05 | Long random ID | Independent authoring by many teams | Harder to read and compare. A combined uniqueness check is still needed. |

For a jointly loaded collection, test uniqueness over the union of all explicitly selected contributors. A separately delivered component may reference an existing public statement without redefining it. A common issuance pool is easiest when everyone works together. Independently issued collections need either coordinated number allocation or a different globally unique key convention before they are combined. Silent prefixing by folder during import would make the ID depend on deployment. The format does not require the collection to span every future project from day one.

## 5. How a sentence travels with the source

### 5.1 Repository discovery and delivery answer different questions

The full collector can find a file anywhere in the selected project. A reader running on a copy can read only what was copied. The single most useful default is to put ordinary methodology files **anywhere inside the portable source package**, including ordinary subdirectories beside domain, sector and calculation code. Place the single reference list at `src/stratbox/methodology.ids` for the base collection. A consuming application then needs neither a Git checkout nor a particular working directory.

Keep repository-wide discovery. If another location is more convenient for an author, the collection step can include it. A release must either carry those statements through its existing source preparation or report exactly which ones it would lose. The arrangement below preserves both freedom of authorship and a predictable direct-copy route.

| Code | Source of wording | Full repository audit | Direct package copy | Required handling |
|---|---|---|---|---|
| DL01 | File alongside the calculation under `src/stratbox` | Included | Included when the package is copied intact | Preferred ordinary placement. No transformation. |
| DL02 | File in a plain subdirectory inside the package | Included | Included by a complete directory copy | A package resource check should also traverse this directory. |
| DL03 | File elsewhere in the selected repository | Included | Absent if that area is stripped | Transfer its validated pairs within the delivered source or relocate the original before release. |
| DL04 | Definition in a separately selected source package | Included in the combined check when authorized | Depends on the selected package | Validate the combined set explicitly and keep the source owner unique. |
| DL05 | File in an unrelated repository, installed dependency or local output | Outside this audit | Outside the intended delivery | Never use it to repair an unresolved ID. |

There is a strict physical limit. A user who deletes the only copy of a sentence before running the program leaves only a key. The key contains no text. A runtime search, a naming convention and an accurate ID list cannot reconstruct those bytes. The practical choice is easy for most cases. Keep ordinary definitions with the code that travels, and support out-of-package placement through collection before a reduced copy is made.

### 5.2 A direct test of the notebook source selector

The assessed `scripts/build_analytical_notebooks.py` contains the hosted source selection logic. It retains `pyproject.toml`, `LICENSE` and files under `src/stratbox/`. The trial ran the actual `_hosted_source` and `_tree_digest` functions in a temporary environment with an in-memory ZIP in place of a network response. It used the real source files and controlled additions. The active notebook service and a live network download were outside the test.

The ZIP included two TOML files in the core package, one under a regular domain and one below a directory without an initializer. It also included JSON, YAML and text controls, the in-package ID list, an outside statement under documentation, a repository-root list and a neighboring sample package. The test deliberately put the third ID's definition outside the retained tree.

| Code | Observation | Implication |
|---|---|---|
| PK01 | The local hosted selector retained 2,044 files, comprising 2,036 assessed core files, six in-package additions and two root files. | Both in-package TOML documents survived regardless of directory depth or a Python initializer at the leaf. |
| PK02 | The outside statement, root ID list and neighboring example were absent. | Put the list inside the portable package. Perform discovery before filtering if authors may use outside locations. |
| PK03 | Renaming an in-package methodology file changed the hosted tree digest. A reuse attempt raised `SOURCE_INCOMPATIBLE`. | A stable statement ID does not exempt source changes from session consistency checks. Start a coherent session with the updated source. |
| PK04 | The package digest routine in `sdk/source_layout.py` changed when the resource files were added. | Resource edits can legitimately change source identity even when the economic calculation is unchanged. |

An edit can be invisible to analytical identity while visible to source integrity and delivery bytes. These checks serve different purposes. Excluding methodology files from the ordinary source checks to make edits appear free would weaken the assurance that every reader uses a coherent set of files.

### 5.3 A second route has a different inclusion rule

Setuptools distinguishes inclusion through the source manifest from explicit package data rules [E07]. At assessment, `pyproject.toml` enabled package data and listed several particular data families. The general pattern in `MANIFEST.in` included CSV, JSON, XLSX, XML, TXT and typed resources. It did not generally include TOML, YAML or `.ids` resources.

A local `build_py` trial used the project's configuration, the core source, the six additions and setuptools 84.2.1. The test used separate build directories and regenerated the package metadata between runs. It produced no installer or distributed library.

| Code | Resource in the trial package | Hosted source selector | Existing `build_py` | With the trial inclusion line |
|---|---|---|---|---|
| BF01 | Domain `methodology-periods.toml` | Present | Absent | Present |
| BF02 | Nested `methodology-cases.toml` below a plain directory | Present | Absent | Present |
| BF03 | Package-root `methodology.ids` | Present | Absent | Present |
| BF04 | JSON and TXT controls | Present | Present | Present |
| BF05 | YAML control | Present | Absent | Absent |

The only experimental addition to the manifest in the temporary project was the following line.

```text
recursive-include src/stratbox methodology-*.toml methodology.ids
```

This line illustrates what one existing build route needs. There is no reason to introduce an installation step for a direct source deployment. A future packaging change should be checked on the actual delivered tree, since an alternative inclusion mechanism or a different selection can give a different result. No production manifest was changed by the study.

### 5.4 A portable solution when authors genuinely need arbitrary locations

For a prepared source copy, calculate the complete key/value mapping before selecting files. Collect the mapping already present under the delivered package. Check that the retained pairs agree with the complete mapping. Generate **only the difference** as an ordinary flat methodology file inside that temporary delivery tree if the difference is nonempty. The generated filename must be reserved within the staging area and collision-checked. Reopen the final payload independently.

| Code | Step in the ZIP trial | Result |
|---|---|---|
| ZP01 | Start with 19 definitions in five files and a 228-byte reference list. Place the three enterprise statements outside the portion that travels. | The complete mapping contained 19 pairs. |
| ZP02 | Copy only the retained package and its list. Open it as a ZIP-backed Python resource package. | 16 definitions remained. Comparison with the list failed and exposed the missing three. |
| ZP03 | Add a temporary TOML file containing just those three accepted pairs. Reopen a fresh ZIP-backed package. | All 19 IDs and all 19 wordings matched the original collection. |
| ZP04 | Include the original external file as well as the generated three pairs. | The first duplicate, `METH-000017`, was rejected with both paths. |

This trial used minimal ZIP packages with an empty initializer and the standard resource reader. Python resources can be addressed inside a ZIP without assuming that each has a conventional file system path [E08]. It proves the transfer of the mapping. It does not establish that the full analytical application runs directly from an archive.

**5.4.1** A generated difference belongs only to a particular reduced source copy. A complete development tree should never acquire a second permanent copy. Do not copy all notes into a second maintained file or add text to the ID list. The consumer sees regular methodology files and needs no extra utility. If all definitions already travel, the generated difference is empty.

**5.4.2** A hosted reader that currently discards outside entries would need an explicit change to collect them from the authorized complete archive before filtering. The local ZIP trial demonstrates that such a projection is feasible. Until a route actually does this, place every required statement inside the surviving package or let the delivery check fail. A manually stripped archive cannot be repaired after the original is gone.

**5.4.3** For an application allowed to receive only a subset, establish that subset from the permitted product and its uses before transferring wording. Reconcile it against its own expected projection. Do not infer the existence or contents of other statements from a partial client. A workbook usually needs just the selected text and links. There is no reason to send its readers the whole repository ID list.

### 5.5 Collect on demand, resolve many times

For a plain source tree, enumerate the known package root once on the first request for methodology or once when preparing a workbook. For a resource package, traverse the selected package's resources. For a repository audit, inspect the complete authorized file list. None requires walking parent directories from a notebook cell or importing arbitrary Python modules discovered by filename.

Keep one validated lookup for the life of a consistent selected source set. A cold collection and a repeated lookup have different costs. A hover should resolve a handful of IDs in the already built lookup. Loading the XML workbook, reacquiring the original source or reading thousands of files on every hover would dominate the interaction.

A failed refresh should report the failed collection. Retaining a prior complete lookup for an explicitly retained older session is reasonable. Representing that old lookup as the newly requested one would produce misleading explanations. Ordinary application session boundaries suffice here. The notes require no refresh timestamps, personal cache database or version fields.

## 6. Where code should bind the ID

### 6.1 Put the optional argument where the program knows the meaning

The most convenient code is usually one line added beside an existing declaration or where a result is associated with a chosen treatment. The public shape proposed here is one keyword, `methodology=`. A single ID is sufficient for the common case. A tuple covers several simultaneous statements. Absence means there is no local contribution. An empty value must never clear inherited applicable explanations by accident.

```python
FLOW = explain(BUDGET_PERIOD_FLOWS, methodology="METH-000001")
```

The line pairs an existing declaration with a sentence explaining its cumulative input. The output selection can then narrow the account.

```python
FIRST_PERIOD = "METH-000002"
LATER_PERIOD = "METH-000003"

selected = explain(
    result,
    methodology=FIRST_PERIOD if starts_at_reset else LATER_PERIOD,
)
```

Here `starts_at_reset` is the result of the actual calendar and treatment decision. The UI can use that decision directly. A missing input should lead to the applicable requirement and actual gap or failure state. The successful-result wording above applies only to a completed result. The sentence about the cumulative input should be shown under **Inputs**, so a reader does not mistake the resulting period flow for a cumulative series.

### 6.2 Four places that look interchangeable until tested

The fiscal trial used the assessed scientific flow configuration for `minfin.budget.period_flows` and `command.calculate.flow`. A reviewed cumulative revenue series had amounts 10 for January and 25 for January through February. The actual `calculate_flow` returned 10 for the first period and 15 for February. The test compared the last numerical value, the derived definition identity, the derived methodology identity, the derivation settings identity and the dataset identity.

| Code | Placement tested | Numerical answer | Other observations | Interpretation |
|---|---|---:|---|---|
| BD01 | Unmodified settings, repeated run | 15 | All four identities repeated. | Baseline. |
| BD02 | Add `methodology=()` to the settings mapping | 15 | All four identities differed from baseline. | Even an empty extra setting is observable by the numerical route. |
| BD03 | Add a tuple with one ID, then a tuple with two IDs to the settings mapping | 15 | Each differed from baseline on all four identities. | Replacing prose with an ID does not solve pollution of numerical settings. |
| BD04 | Supply the corresponding key through the low-level parameters mapping in this fixture | 15 | The dataset identity stayed equal. Neither returned row received the key. | This particular path discarded the desired association. Other operations may treat parameters differently. |
| BD05 | Supply a new keyword directly to the existing `calculate_flow` | No call completed | Python raised an unexpected keyword error. | The proposed optional argument is a design choice for an explanation-aware boundary. It is unavailable on the current numerical function. |
| BD06 | Wrap the declaration externally, pass its original settings to the command | 15 | All four identities and the tested declaration identity matched baseline for zero, one and two IDs. | A companion to the declaration can carry references without changing the existing statistical object. |

The mechanism is visible in `_qualified_derived`. It fingerprints the settings. It uses that identity together with the operation, operand meanings and output attributes when deriving definition and methodology identities. Other steps also fingerprint command and declaration details. The identifier of an explanatory sentence and `methodology_identity` are different things. Replacing the latter with a note key would change the meaning of statistical comparison.

An additional observed subtlety makes this a poor lookup key even for a read-only association. January and February in the same trial had **equal** derived methodology identities. One result used a single operand at the reset, the other used two operands. Neither row supplied a nonempty preceding evidence reference in this fixture. A lookup by the common methodology identity cannot select the different explanations. Testing whether the preceding reference is nonempty would also fail. The period context and the derivation evidence resolve the distinction.

### 6.3 A small integration with existing declaration assembly

The current fiscal domain uses explicit imports and a finite sequence of calculation declarations. The domain constructor builds a mapping by declaration ID. The lifecycle builder verifies the actual declarations. That is a useful place to collect presentation associations, without building a second catalogue of economic rules.

In a local trial, a temporary binding was paired with just one of the five fiscal calculations. Separating the pairs into their original descriptions and the nonempty references produced a calculation mapping equal to the assembled domain's mapping and one explanatory association. **Zero of the five original Python objects was identical by `is` to the corresponding assembled object** in this test. Equality of declarations survived assembly. Object identity did not. An object-address dictionary, a weak reference or an attribute added after construction would be a fragile attachment mechanism.

The proposed assembly is explicit. The following example illustrates the split, including the need to reject duplicate owner keys before turning entries into a dictionary. It uses two representative members and the owning domain ID.

```python
members = (
    explain(BUDGET_PERIOD_FLOWS, methodology="METH-000001"),
    explain(BUDGET_RATIOS),
)
calculations = {}
references = {}
for member in members:
    owner = member.item.id
    if owner in calculations:
        raise ValueError(("duplicate calculation", owner))
    calculations[owner] = member.item
    if member.ids:
        references[("calculation", domain_id, owner)] = member.ids
```

The mapping in the example is derived at assembly time. It is not another file for an author to maintain. A real integration can accept existing unannotated entries directly. The economically significant object goes through its existing validation and identity path. The companion uses qualified references that survive reconstruction. A product builder can apply the same split to an indicator, a sector, a chosen period treatment or a product-specific use. The key type should follow the owner already present in the domain.

The assessed `author_calculation` accepts scientific scope, limitations, status and mode. It currently returns a calculation record. Passing a wrapper through every existing code path as though it were a calculation would break those expectations. Split at the owner boundary, or let a future builder collect the companion explicitly when declarations are assembled. Either implementation can present the same single keyword to the author.

### 6.4 Alternatives for code authors

| Code | Technique | Where it works | Decision |
|---|---|---|---|
| AP01 | Literal ID in a named keyword | One straightforward association | Default for a single use. Validate against the collection. |
| AP02 | Local named constant holding an ID | A rule selected in several branches or a long expression | Useful when it makes the calculation legible. Keep it close to the use. |
| AP03 | Single global Python enumeration of every ID | Autocompletion and static discovery | An additional manually maintained copy competes with the list. Optional editor completion can read the generated list directly. |
| AP04 | Decorator on a function | A function whose every invocation has one uniform meaning | Too broad for a general transfer, period conversion or ratio function capable of several treatments. Wrappers can also affect callable identity. |
| AP05 | Argument threaded through every mathematical helper | A small isolated chain | An irrelevant dependency for most helpers. It is easy to drop on return and costly to introduce across the entire system. |
| AP06 | Mutable global accumulator or implicit current context | Appears convenient in a single notebook cell | Loses ownership across independent requests, retries, parallel tasks or discarded candidates. |
| AP07 | Automatic inference from folders, function names, comments or caption strings | Finding candidates for manual review | A move, a translation or an unexecuted branch can assign a false explanation. |
| AP08 | An explicit result or declaration companion | A call where the code already knows the applicable owner or branch | Recommended common mechanism. Reference validation and transport are independent from numerical settings. |

The reader should be able to request methodology without forcing all calculations to read files. Binding an ID is cheap. Resolving text is optional. If a later consumer will require a distinction that the result would erase, record the reference or recoverable existing rule at the time of the decision.

## 7. Which explanations reach a result

### 7.1 Three different methods, one identical period object

A raw value of 6 can arise in many ways. The more interesting question is whether a complete returned period object, including its inputs and missing dates, is sufficient to choose an explanation. The experiment exercised `aggregate_period` directly and repeated the distinction with typed series through `convert_series`. All requests ended on 31 March 2026.

| Code | Source and rule | Output value | Dates in period detail | Required explanation in this fixture |
|---|---|---:|---|---|
| PR01 | Native quarterly flow, `direct` | 6 | 31 March | `METH-000006`, a directly published quarter |
| PR02 | Monthly stock, `end` | 6 | 31 March | `METH-000005`, a closing observation |
| PR03 | Cumulative monthly flow from January, `difference` at the first calendar quarter | 6 | 31 March | `METH-000002`, the first interval after reset |
| PR04 | Monthly flows 1, 2 and 3, `sum` | 6 | 31 January, 28 February and 31 March | `METH-000004`, complete monthly coverage |
| PR05 | Monthly flows 1 and 3 with February absent, `sum` | Missing | The same three dates, with 28 February missing | `METH-000004` as a requirement, plus the observed gap reason |

For PR01, PR02 and PR03 the returned `PeriodValue` compared equal across **every field**. The start, end, amount, input dates and missing tuple were identical. A dictionary keyed by period objects collapsed the first four successful explanations into two keys. A dictionary keyed only by numerical value collapsed them into one. Both silently lose information.

The richer converted `TimeSeries` supplied a way out. Its lineage retained the actual `PeriodConversion`. In the trial, the directly supplied flow and the first-quarter conversion even had equal output coordinates and equal values. Their retained rules were different. Reusing the rule where available saves an unnecessary new field.

A separate SDK exercise used `StrategyBox.preflight` and `StrategyBox.invoke` with `operation.timeseries.aggregate`. March and June cumulative observations of 100 and 260 gave 160 for April through June. The result retained `difference` in the conversion, with 30 June and 31 March as the period operands. The assessment status was `unknown` in this illustrative series. The ability to explain the arithmetic conveys no additional statistical assurance.

**Operational conclusion.** Resolve from the existing typed rule and its context while they are available. At a boundary that discards them, pass the selected IDs against the output use. When neither survives, the correct answer is that the precise treatment is unavailable. Do not recover it from the resulting number or a familiar caption.

### 7.2 Carry uses, group only for the reader

For an output occurrence `x`, collect the bindings on its applicable declaration, the selected operation, the particular branch and the relevant inputs actually used. Retain the role of each input and the identity of each placement. Apply any product-only explanation when projecting the output into that product. Each contribution can be understood as a pair of existing scope and ID. This is runtime information, never another field in the source statement.

For a reader selection `S`, the complete explanation set is the union of those applicable IDs across the authorized occurrences in `S`. For every distinct ID, keep the ordered set of its relevant scopes. This second part is essential. A plain union can tell a reader *which* statements exist while losing *where* they apply.

| Code | Transformation | Information that should survive | Error to avoid |
|---|---|---|---|
| TP01 | Select or filter | The selected rows, their own uses and relevant input evidence | Carrying explanations from rows that were discarded |
| TP02 | Rename, translate or reorder | The same owner and selected occurrence, with a new presentation address | Re-associating prose by translated labels or worksheet position |
| TP03 | Aggregate a flow | The actual rule, interval and qualifying input uses, grouped where equivalent | Importing all other rules available to the aggregator |
| TP04 | Calculate a share | The selected numerator, denominator and ratio rule under distinct roles | Presenting a numerator-only scope as a property of the denominator or of the whole universe |
| TP05 | Prefer a published value, otherwise derive it | The successful branch, plus a general selection convention when relevant | Claiming both derivation and direct publication because both were available |
| TP06 | Harmonize or substitute | The treatment actually used and any source convention still essential to interpretation | Claiming a conversion merely because a converter was inspected |
| TP07 | Derive a seasonal result | The completed treatment and the appropriate output component when evidenced | Claiming adjustment on a raw series, failed attempt or fallback. A note cannot establish successful estimation. |
| TP08 | Render a rounded workbook amount | The underlying result's explanations plus the scale or rounding note for that display | Leaking a workbook display convention into a raw Universe observation |
| TP09 | Explain a gap | The applicable requirement and existing gap reason | Telling the reader that a calculation succeeded when the number is unavailable |
| TP10 | Retry, fan out or recombine | Distinct applicable uses with repeated equal pairs removed | Duplicating text for a retry or dropping one branch because the other used the same ID |

In a join, identify a use by its role as well as its subject when the roles matter. If the same population rule applies to both sides of a ratio, the reader may see one sentence with two labeled uses. If it applies to only one side, retain that qualifier. The sentence itself does not need to name either role.

### 7.3 Prevent excessive inheritance

“Everything related” means every explanation required to interpret the selected output and its relevant scope. It cannot mean everything the process once touched. Loading a domain, using a generic reader, opening an input workbook or considering a rejected candidate creates no automatic explanatory relation.

A useful division is to distinguish **a convention that applies to a selection** from **a claim that a particular event occurred**. A statement that all three monthly observations are required can explain both an available quarterly sum and a deliberately blank cell. A statement that a particular estimate was substituted can describe only an actual substitution. The human sentence needs no category field. Put the first binding on the declared requirement and the second on the successful substitution branch.

Where branch selection varies by period within one series, a series-wide list can be misleading. A published first quarter and an internally aggregated second quarter need two separate scopes. Group adjacent equal uses into readable ranges in the consumer when that helps. Preserve any gaps or changes of treatment. One general statement covering the whole series remains a single use at that broader level.

**7.3.1** Avoid destructive overrides. A narrower statement can explain an exception to a general rule only if the general statement still reads correctly in that selection. Otherwise move the general binding to the branches for which it is true. Do not create priorities, negative references or “suppress inherited” flags in the files.

**7.3.2** Avoid copying a growing list of text into every intermediate row. Many adjacent observations share the same declaration and treatment. Keep such associations on that existing owner, selected series or interval. Retain more detailed occurrences for the branch changes that matter. A materialized list of text belongs at the reading boundary.

### 7.4 A result opened tomorrow

There are three materially different cases.

| Code | What survives reopening | How to explain the result |
|---|---|---|
| RE01 | A stable owner and enough retained context to identify the applied rule | Resolve the existing qualified owner and treatment against the allowed collection. No additional per-value carrier is necessary. |
| RE02 | A result whose chosen branch would otherwise disappear | Preserve its selected IDs against the existing result or evidence location before crossing the boundary. Do this only where needed. |
| RE03 | A delivered workbook or other self-contained document | Render the selected wording and uses into the delivered document. The recipient can read it without code or a repository. |

The research trial serialized the four successful period-detail representations with their separate output keys and one ID per use. A second Python process read those references against the relocated definition files and recovered four different explanations despite only two distinct period representations. This was an isolated transport check. The prototype did not add fields to existing Universe tables or claim that all existing result codecs already preserve these associations.

A live lookup using a stable ID can show today's corrected sentence. It cannot prove the exact wording seen during an earlier run. A previously delivered workbook can answer that question for itself. If exact historical words are required for an existing retained result, use the actual delivered representation or the already retained source context. There is no need to start a separate time history of notes. Where neither survives, label the explanation as current guidance.

There is a second limitation. A later change of binding could reassign an old method to a different explanation. For a historical result, use retained applicable references or a rule that can still be resolved unambiguously for that result. A current default for a different historical branch is insufficient. Preserve uncertainty when only generic guidance remains.

## 8. Universe and notebooks

### 8.1 A common answer with two levels of detail

The default hover should help the reader decide what a number means in a few seconds. Begin with the statement attached to the most specific applicable treatment. A direct selection can supply a measure definition if it has no more specific treatment. Show the unit, actual period and current status using ordinary selection data. Offer the full related list for a keyboard, click or touch interaction. The application owns the gesture and placement.

For the April through June example, a compact answer could read as follows.

> **Quarterly increment · April through June · 160**
>
> For later periods the preceding cumulative amount is subtracted within the same year.
>
> Selected endpoints give 260 − 100 = 160. Open the inputs to see their coverage.

The first line and the numerical substitution come from the selected output. The sentence between them comes from one statement. The detailed view can show the definition of the cumulative input, operand labels, any qualification or missing information, and why that rule applied. When qualification is unknown, the user should see that state alongside the result.

The default text should remain useful without opening a second panel. A dense selection can offer a count and a full list. Priority follows the current question and role, with declaration order as a predictable tie-breaker within that role. There is no reason to add hover rankings, short and long versions or screen-specific text to the source file.

### 8.2 A fresh-process test with actual Universe evidence

The experiment used the project's `SpaceStore`, `Universe`, mapping registration, integration, slicing and evidence lookup. Synthetic contributions from two sources mapped to one enterprise-count measure at one reporting date. Local trial bindings supplied a common measure statement (`METH-000017`), an enumeration statement (`METH-000018`) and a monitoring statement (`METH-000019`). These three proposed explanations were external to the database.

One process wrote the accepted and conflicting snapshots and exited. A new process reopened them, queried the fact projection, obtained the contributions and joined the three applicable bindings. Another new process repeated the read after all 19 definitions had been redistributed. The two serialized views agreed byte for byte.

| Code | Query or selection | Observed data | What the prototype could explain |
|---|---|---|---|
| UV01 | Accepted value 7 reported by two sources | One fact row, two evidence rows | The common statement once and both source statements, three distinct IDs in all |
| UV02 | First contribution only | One contribution in a one-row page | A deliberately truncated evidence list returned the common statement and one source statement. A seemingly valid list silently missed one ID. |
| UV03 | Sources reporting 7 and an additional conflicting report of 8 | Two conflicting fact-projection rows at a shared fact identifier, three evidence rows | The common statement once, two uses of the enumeration statement and one use of the monitoring statement |
| UV04 | Inspecting the two conflicting alternatives separately | In this fixture, 7 had two contributing sources and 8 had one | The contextual lists had three and two IDs respectively. The second alternative could not inherit the monitoring explanation. |
| UV05 | Reopening after file relocation | Five original files became two in new directories with different ordering | The same IDs, exact words, scopes and occurrence counts were recovered. |

The example deliberately used easy-to-inspect values. The test separated the conflicting alternatives by the known fixture values for inspection only. A production design must retain the actual alternative and contribution references. Equal displayed numbers, rounding, independent evidence or different snapshots can invalidate value-based matching.

For an accepted fact, use the selected snapshot, fact and its full eligible support. For a conflict, keep the shared definition and the separate alternative-specific support. A contribution can be identified with the relevant snapshot, source, evidence key and row position as appropriate to the existing model. The reader must respect the same selection and visibility constraints as the evidence it explains. An omitted or restricted source must not be reconstructed from unrelated catalogue content.

### 8.3 Partial views and notebooks

The tested interface exposes a paged `slice`, a streaming `iter_slice` and per-fact `evidence`. Asking for a page is reasonable for rendering a table. Treating that page as the full support of a value is a different claim. A hover may provide immediately available common wording and offer to load details. Until selection is complete, avoid promising that the shown count includes every source.

A notebook requires the same interpretation without a hover. An ordinary call can return a tuple of plain rows for inspection. Section 10's `project` already returns a key, text and associated uses. The same data can be printed, put in a table or displayed in a notebook. This is sufficient for direct Python work. No special notebook widgets, application dependency or additional lookup service are necessary.

| Code | Reader request | Useful response | Completeness boundary |
|---|---|---|---|
| NV01 | What does this value mean? | One relevant sentence, with an action to read more | A deliberate preview |
| NV02 | Which rules and sources explain this value? | All applicable notes grouped by role and contribution | All eligible evidence for the selected value or alternative |
| NV03 | Which methodology appears in this exported selection? | Unique statements and all of their included destinations | The exact exported content |
| NV04 | What methodology exists at all? | A searchable on-demand reading view of the authorized collection | The selected complete collection, including currently unused statements when appropriate for development |

No annotation on a subject is an ordinary empty result. A selected ID that cannot be found is a broken reference. Incomplete evidence is a third case. Keeping these cases distinct prevents a missing resource from masquerading as a deliberate absence of methodology.

## 9. One methodology sheet per wiki workbook

### 9.1 A workbook is a selected publication

A reader who opens an economic workbook should be able to find the explanations that apply to that book, without access to the application or the source tree. Start from the approved placements and actual evidence used by that edition. Add the general rules applicable to its included subjects, the actual treatments and the explanations for deliberate gaps. Exclude alternatives, domains, statements and other books outside that scope.

Use a single **Methodology** sheet. Its first part can show the explanation and a link giving the number of applicable places. The second part can list the indicator, frequency or other existing location label with a link to the destination and a return link to the explanation. A short localized heading or a book-local row number is sufficient for ordinary readers. A support-oriented view can expose the durable ID. Neither choice adds fields to the authored text.

Control the required wording and links from the same authorized selection as the edition. For each expected ID, verify the exact wording and the complete set of target locations. Verify the reverse relationship too, so no unrelated entry appears. The screen may show one leading statement. The workbook must carry all applicable ones.

### 9.2 A controlled change across four real workbook layouts

The local experiment created an intentionally sparse records selection. It used the economic workbook test fixture for a national observation issue, one legal-entity register row and one small-enterprise register row with the input horizon through November 2026. The assessed `pin_records` and `build_marts` produced the unmodified national and regional books. Both results were partial by design. The experiment exercised the actual projection code and layout checks. Neither full economic coverage nor permission to issue a complete edition follows from this test.

The trial corpus covered 19 statements. Twelve were used by the four workbook plans. The others concerned a different fiscal path, seasonal adjustment and separate Universe fixtures. The following bindings describe the controlled selection sufficiently to reproduce its counts. The illustrative assignments cover only the selected cases.

| Code | IDs used in the test | Binding in the selected layouts |
|---|---|---|
| WB01 | 000007 | One book-level explanation of display rounding, linked to the contents in every book. |
| WB02 | 000008 and 000009 | Separate conventions for the selected corporate lending issuance and closing debt metrics in each regional book. |
| WB03 | 000004 and 000005 | One reference per sheet with the matching `sum` or `end` rule in the quarterly and annual regional plans. |
| WB04 | 000010, 000011 and 000012 | Monthly industrial comparisons against the previous month and the same month of the prior year, and the annual comparison for the selected annual index. |
| WB05 | 000013 | Three legal-entity measures per regional book, and two national measures across three tabs. |
| WB06 | 000014 | One selected enterprise register metric in each regional book. |
| WB07 | 000006 and 000015 | A selected native quarterly retail row and the deliberately unpopulated monthly investment position in the national book. |

The full prefix `METH-` is omitted in this table for space. The native-quarter assignment was made against a controlled example with known native input. Evidence of a populated quarterly cell alone would be insufficient to generalize this binding to arbitrary future branches.

| Code | Book | Original sheets | Distinct statements | Statement-to-location pairs | Uses of the edited legal-entity statement |
|---|---|---:|---:|---:|---:|
| BK01 | National | 4 | 4 | 9 | 6 |
| BK02 | Regional monthly | 93 | 7 | 9 | 3 |
| BK03 | Regional quarterly | 91 | 7 | 97 | 3 |
| BK04 | Regional annual | 92 | 8 | 98 | 3 |
| BK05 | Across all four | 280 | 26 book entries | 213 | 15 |

The 26 entries are counted once per distinct ID per book. They refer to 12 distinct IDs across the four books. The 213 uses count associations with destinations, excluding the additional navigation links on the methodology sheet. In each of the quarterly and annual regional plans, 73 locations used the closing convention and 17 used the summation convention. A global count of twelve or a per-cell printout would hide this distribution.

### 9.3 Three changes a useful design must survive

**9.3.1 Relocation.** The original 19 entries were grouped into five files with 3, 3, 9, 1 and 3 entries. The trial moved every definition into two files in different directories with reordered keys. The sorted ID list and decoded mapping agreed. All four projected lists of IDs, wording and destinations compared equal. This comparison concerns the logical plans. It does not claim that regenerating arbitrary ZIP files yields identical archive metadata.

**9.3.2 Editorial change.** The trial then changed just the sentence about the legal entity register. One entry in each of the four lists received different wording. Its 15 destinations and the destinations of every other entry stayed fixed. Updating the sentence required one source edit. No code references or ID-list lines had to change.

**9.3.3 Grouping.** A separate control bound two distinct IDs with exactly the same text to one location, repeated one of the pairs and reused one ID at a second location. The reader retained two distinct entries with two and one uses. It removed only the repeated pair. Deduplicating on the sentence would have merged two separate meanings. Deduplicating globally on the ID before collecting locations would have lost the second destination.

### 9.4 Readback caught a real integration boundary

The research writer created two sets of four trial workbooks using the actual national and regional row generators, existing layout helpers and an additional methodology projection. It used XlsxWriter 3.3.5 in constant-memory mode with automatic formula and URL conversion disabled. The additional sheet contained plain text and generated internal navigation. The validation used the existing XML checks with an explicitly extended list of expected sheets and a separate readback through openpyxl 3.1.5.

| Code | Check performed | Observed result |
|---|---|---|
| RV01 | Compare every original worksheet and drawing part in the unmodified books with the corresponding parts after adding the sheet | No changed original worksheet or drawing parts in either four-book pass. |
| RV02 | Check the expanded books using the original expected layout alone | All eight expanded books were rejected by the layout check. |
| RV03 | Provide the proposed additional sheet and expected rows to the layout and sheet checks | The expanded layouts and methodology rows passed the local checks. |
| RV04 | Reopen each book and follow the count link, every destination and each return link | The expected text and links matched. The destination cells used in the trial existed and contained values or labels. |
| RV05 | Compare the four edited books with their pre-edit methodology expectations | All four stale expectations were rejected. |
| RV06 | Compare uncompressed ZIP members between the two renderings per book | The changed members in each pair were the additional worksheet XML and `docProps/core.xml`. Original data sheets remained stable. |

The original writer and release contracts remain authoritative. Adding a worksheet after a finished book has been verified would produce a different artifact. A product implementation must include the planned methodology sheet in the ordinary writer, the checks, the final workbook digest and publication readback. The trial did not bypass the production checks to issue a book.

The test separately confirmed that a stale expectation detects changed text. It cannot prove a wrong upstream assignment correct simply because the same plan fed both writing and verification. For that, use independent economic examples such as a quarterly closing balance paired with a deliberately incorrect flow note. Check exact expected scopes as well as output bytes.

### 9.5 Readability at larger scale

Where one ID describes many rows, keep the full sentence in one place and the destinations in a compact list. Display a meaningful subject label and frequency. Let the reader search the wording as ordinary cell text. Do not scatter long comments across every cell or use the ID by itself as a substitute for an explanation.

Test long text at the real column widths, font and zoom. Soft wrapping on an explanatory sheet or more than one visual row for a long sentence may be appropriate without altering the data tabs. The XML comparison proves stability of the original sheets. It does not prove that every new line fits a given desktop or mobile display. If a sheet grows beyond practical navigation, group equivalent destinations while retaining a way to recover every applicable use.

Where no statement applies, do not insert unrelated filler. For a publication with a fixed sheet contract, an explicit empty explanation state is acceptable. For a selected but missing statement, stop the claim of completeness. The missing ID signals a delivery or authoring error.

## 10. A small executable model

### 10.1 Collect, check and project without importing domains

The three Python blocks below run consecutively in a fresh Python 3.11+ interpreter. They use only the standard library. The model accepts previously enumerated, trusted relative paths with forward slashes and a byte reader. A caller must enforce the selected roots, regular-file checks, safe archive access, limits and authorization before providing them. No distributed service, source-tree modification or package installation is involved.

```python
from collections import defaultdict
import re
import tomllib

NAME = re.compile(r"methodology-[a-z0-9]+(?:-[a-z0-9]+)*\.toml")
KEY = re.compile(r"METH-[0-9]{6}")

def valid(key):
    return type(key) is str and KEY.fullmatch(key) and key != "METH-000000"

def collect(paths, read):
    notes, source = {}, {}
    seen = set()
    for path in sorted(paths):
        name = path.rsplit("/", 1)[-1]
        folded = name.casefold()
        if not (folded.startswith("methodology-") and folded.endswith(".toml")):
            continue
        if not NAME.fullmatch(name) or path.casefold() in seen:
            raise ValueError(("file", path))
        seen.add(path.casefold())
        try:
            rows = tomllib.loads(read(path).decode("utf-8"))
        except (UnicodeError, tomllib.TOMLDecodeError) as error:
            raise ValueError(("parse", path)) from error
        if not rows:
            raise ValueError(("empty", path))
        for key, text in rows.items():
            if not valid(key) or type(text) is not str:
                raise ValueError(("shape", path, key))
            plain = text.replace("\u00a0", " ").replace("\u202f", " ")
            if not plain or plain != plain.strip() or not plain.isprintable():
                raise ValueError(("wording", path, key))
            if key in notes:
                raise ValueError(("duplicate", key, source[key], path))
            notes[key], source[key] = text, path
    return dict(sorted(notes.items()))

def registry(notes):
    return "".join(k + "\n" for k in sorted(notes)).encode("ascii")

def check(notes, current, previous, uses):
    if current.replace(b"\r\n", b"\n") != registry(notes):
        raise ValueError("ID list differs from definitions")
    lost = set(previous.decode("ascii").splitlines()) - notes.keys()
    if lost:
        raise ValueError(("lost", sorted(lost)))
    referenced = set()
    for key in uses:
        if not valid(key) or key not in notes:
            raise ValueError(("unresolved", key))
        referenced.add(key)
    return sorted(notes.keys() - referenced)

def project(notes, occurrences):
    result = defaultdict(dict)
    for location, keys in occurrences:
        if type(keys) is not tuple:
            raise TypeError("expected an ID tuple")
        for key in keys:
            if not valid(key) or key not in notes:
                raise ValueError(("unresolved", key))
            result[key][location] = None
    return [(key, notes[key], tuple(locations))
            for key, locations in result.items()]
```

`collect` sorts and validates the incoming map. It remembers locations only for reporting a collision. A developer-facing reader can expose those in-memory locations for *Open definition*. `registry` renders the generated file. `check` expects the actual current list and a separately trusted prior list. Using `registry(notes)` as the only evidence for both arguments would destroy the loss check.

`project` expects occurrences in display order. A location can be an existing qualified result key or a tuple describing an actual placement. It must be hashable and distinguish the uses a reader needs. The sample implementation groups by ID and retains the first occurrence of each equal location. A caller preparing a short hover can select its first applicable statement without changing the full list.

### 10.2 Normalize the optional author argument once

```python
from dataclasses import dataclass
from typing import Generic, TypeVar

T = TypeVar("T")

@dataclass(frozen=True)
class Bound(Generic[T]):
    item: T
    ids: tuple[str, ...]

def explain(item: T, *, methodology: str | tuple[str, ...] = ()) -> Bound[T]:
    keys = (methodology,) if type(methodology) is str else methodology
    if type(keys) is not tuple or not all(valid(k) for k in keys):
        raise ValueError("invalid methodology reference")
    return Bound(item, tuple(dict.fromkeys(keys)))
```

The author can pass one literal, a named variable or a tuple. The helper rejects malformed inputs. Existence is checked by the assembled catalogue and again at selection for any dynamic references. Optional compile-time typing can distinguish this convention further in a production package. The runtime check remains necessary for files and for values arriving from another process.

For clarity, `explain` in the sample makes one binding. It does not walk operands, discover unselected branches or automatically propagate annotations through arbitrary Python functions. Code that already owns the dependency and result relationships must supply the relevant occurrences. Automatically scanning for variables whose names resemble a method cannot provide those relationships.

### 10.3 Inspect all wording, verify moves and exercise the failure cases

```python
def browse(notes, words=""):
    query = " ".join(words.casefold().split())
    return "\n\n".join(
        key + "\n" + text
        for key, text in sorted(notes.items())
        if query in " ".join((key + " " + text).casefold().split())
    )

a, b = "METH-000004", "METH-000005"
files = {
    "domain/methodology-periods.toml":
        b'METH-000004 = "The total requires every monthly flow in the interval."\n',
    "sector/methodology-balances.toml":
        b'METH-000005 = "The closing observation supplies the value for this period."\n',
}
notes = collect(files, files.__getitem__)
prior = b"METH-000004\n"
current = b"METH-000004\nMETH-000005\n"
assert check(notes, current, prior, (a, b)) == []
assert registry(notes) == current

row1 = explain("Quarterly lending", methodology=a)
row2 = explain("Annual lending", methodology=a)
row3 = explain("Closing debt", methodology=b)
uses = [(row.item, row.ids) for row in (row1, row2, row3, row1)]
view = project(notes, uses)
assert [key for key, _, _ in view] == [a, b]
assert view[0][2] == ("Quarterly lending", "Annual lending")
assert view[1][2] == ("Closing debt",)
assert browse(notes, "closing") == b + "\n" + notes[b]

moved = {"other/methodology-combined.toml": b"".join(reversed(list(files.values())))}
assert project(collect(moved, moved.__getitem__), uses) == view
edited = {**notes, a: "All monthly flows must be available."}
assert registry(edited) == current
assert project(edited, uses)[0][2] == view[0][2]

for bad in ({**files, **moved}, {"x/methodology-bad.toml": b'METH-000004 = 7'}):
    try:
        collect(bad, bad.__getitem__)
    except ValueError:
        pass
    else:
        raise AssertionError("invalid collection accepted")

print(browse(notes))
```

The simple `browse` function illustrates a reading view. Searching for `closing` finds the same statement as searching for `METH-000005` in the two-entry example. An empty query shows every entry in ID order, even entries with no use in the current workbook. Give it only the collection approved for that reader. A generated preview has no role in the next source scan.

### 10.4 Deliberate limits of the sample

The model shows the data contract in a few functions. It omits production filesystem traversal, validation of archive member types and size, access decisions, transactional file replacement, localization, integration with the existing catalogue and a complete resolver for every computational route. It deliberately does not attempt to govern how the sentences are phrased. A production adapter should surface parser locations and helpful messages while keeping the shape of the authored file unchanged.

## 11. What the experiments do and do not establish

### 11.1 Reproduction conditions

Implementation observations refer to the public Strategy Box core at `072e0fcf90f5de7fbe51040c01abe8dfc105b289`, assessed on 30 December 2026. All 2,036 core source files in the local working copy matched the corresponding repository file identities. The selected test files were checked against that source state. The study used local disposable copies, synthetic records and the existing fixtures. Its proposed file convention was absent before the trials.

The following routes isolate the principal findings. The code in section 10 reproduces the small reader independently. The larger trials additionally require the corresponding implementation, fixtures and the experimental bindings described here.

| Code | Trial | How to repeat the decisive comparison |
|---|---|---|
| RP01 | Format behavior | For each format encode a mapping with the same key assigned twice, then exercise the default and rejecting readers described in section 3. Repeat with quoted punctuation and non-string values. Check the decoded mapping before converting it to text. |
| RP02 | Registry and movement | Group 19 IDs into five topic files. Keep the prior list. Move the entries into two files with reversed and interleaved insertion order. Compare the decoded mapping, registry bytes and projected uses. Then delete one file and regenerate the list in isolation. Compare with the prior set. |
| RP03 | Portable delivery | Start with the project's core tree and the controls in section 5. Exercise the hosted selector using a local ZIP response and the separate package build with and without the candidate inclusion line. Open an intentionally reduced ZIP through package resources. |
| RP04 | Numerical identity | Use the fiscal flow fixture from `tests/domains_target/test_scientific_calculation_profiles.py`. Compare the four identities in section 6 after each placement of the same extra ID. Keep the actual input series constant. |
| RP05 | Ambiguous period detail | Construct a quarterly native flow of 6, March stock of 6, March cumulative flow of 6 and monthly flows 1, 2 and 3. Call `convert_series` with the respective rules. Compare both `PeriodValue` and the last conversion in the output lineage. |
| RP06 | Universe | Use the synthetic records and approved mapping helpers in `tests/integration/space/test_universe.py`. Create two contributions of 7 and another of 8. Close the store and reopen it in a new interpreter. Compare a single contribution with full evidence and with each known conflict alternative. |
| RP07 | Workbook changes | Use `tests/integration/standard_routes/test_economic_marts.py` for the national sample. For the two minimal register rows, use a national legal-entity total of 500 with 401 commercial entities at the start of 2020 and a regional enterprise total of 6 split evenly across six categories in December 2025. Derive the four scope plans, render the additional sheet, edit only ID 13 and check each expected row and target again. |
| RP08 | Editorial usability | Save six short native-language assignments in two groups. Test case-insensitive word stems, an exact ID, a one-phrase correction, a duplicate, quote errors and CRLF. Verify that only the corrected value changes and that the ID list remains identical. |

The focused regression run comprised scientific calculation profiles, Universe integration, Universe transitions, economic marts and regional mart tests. It returned **46 passed** with one test harness deprecation warning. These are existing tests of the assessed code. They provide a baseline for the seams being discussed. The proposed note reader and its simulated integration were evaluated separately.

### 11.2 What the small reader caught

The negative trials invoked the same collection, registry and projection functions printed in section 10. Forty-seven cases were rejected. The following breakdown counts individual inputs.

| Code | Family | Rejected inputs | Examples |
|---|---|---:|---|
| NG01 | Invalid file contents | 25 | Empty file, comments only, invalid UTF-8, leading byte order mark in the tested reader, duplicate keys, invalid shape, wrong scalar type, hidden or blank text, malformed IDs |
| NG02 | Invalid candidate spelling | 6 | Uppercase variations, missing topic, doubled separator or underscore |
| NG03 | Colliding definitions or paths | 4 | Same ID with equal and unequal text across files, repeated physical name, case-colliding paths |
| NG04 | List and use errors | 9 | Duplicate or extra ID, missing ID, prior loss, unexpected blank line and malformed or unresolved references |
| NG05 | Delete and regenerate | 1 | Empty new mapping and matching new list failed against the earlier nonempty baseline |
| NG06 | Bad runtime projections | 2 | Missing statement and raw string where the internal projection expects an already normalized tuple |

Additional positive controls covered ordinary line endings, native characters, typographic spaces, equivalent quoted keys, unused but valid definitions, repeated uses and distinct equal-text statements. With a deterministic random seed of 243, 1,000 trials shuffled the five files and generated variable lists of locations and IDs. Each collection reproduced the same mapping. Each projected list agreed with an independently expressed first-occurrence grouping. Replaying a list twice produced the same grouped output.

These tests cover the specified cases. They do not prove tolerance of every Unicode form, every filesystem alias, arbitrary corrupted archives, a complete inventory of dynamic Python branches or correctness of every possible workbook integration. Verification needs a supplied inventory. The parser cannot infer which material was omitted.

### 11.3 Failures that a valid list cannot detect

| Code | Apparently healthy state | Remaining defect | Strongest useful check |
|---|---|---|---|
| BL01 | Same ID set, every key defined once | Two wordings were exchanged or a sentence was changed to a false statement. | Review the text change and compare both the delivered keys and their wording with the intended collection. |
| BL02 | Every referenced key exists | The closing balance points to the summation note. | Keep an economic example whose expected branch and exact ID are independently known. |
| BL03 | A rendered sheet matches its own generated rows | A planned declaration or blank-row requirement was omitted before rendering. | Check selected product coverage independently of the writer. |
| BL04 | Current list and current definitions agree | Both were regenerated after a file disappeared. | Compare with the preceding accepted set before publication. |
| BL05 | All defined statements resolve on a full checkout | A reduced source package omitted the files or incorrectly selected another set. | Reopen the actual payload and compare its required mapping. |
| BL06 | All selected IDs resolve for one page | Additional authorized contributors or alternate uses were never enumerated. | Compare with complete eligible support or clearly label a partial response. |
| BL07 | A retained snapshot still refers to a known ID | The current sentence cannot prove the precise words previously seen. | Use the rendered deliverable or previously retained source context for exact historical wording. |
| BL08 | Automatic scanning finds valid files and recognizes literal uses in code | A branch resolves a value dynamically or discards the original choice. | Validate selected references at runtime and test the branch after reopening. |

The reader trial explicitly accepted two different valid wordings under the same key and accepted a valid reference to a different existing key. This is correct for a shape validator. The economic claim needs a different check. No number of extra administrative fields on a statement could prove that it describes the selected value.

### 11.4 A small first adoption with a clear stopping point

**11.4.1 Authoring.** Agree on one prefix, a single format and one ID shape. Start with a few legible topic files under the source tree. Make the ordinary task an edit to a sentence or a reference. Supply a generated list and plain-text browsing over the same validated mapping. Confirm that a colleague can find and correct a statement without writing Python.

**11.4.2 Calculation.** Demonstrate the first-period and later-period cases on one cumulative flow. Keep the numerical identities unchanged when only text or display associations change. Then include the three equal period objects from section 7. A solution that attaches different statements to these cases has passed a stronger test than one that distinguishes three differently named buttons.

**11.4.3 Reading.** Reopen a Universe result with two contributors, inspect one conflict and explain one gap. Ensure the short view and complete view use the same selected associations. Produce one national and three regional books. Change a single reused sentence and demonstrate that only the expected explanations and ordinary delivery metadata change.

**11.4.4 Portability.** Test the exact source copy used for each intended route. Keep out-of-package authorship conditional on a route that actually carries its statements. Verify that a deleted file, a stale copied definition and a cross-package collision become actionable errors before a complete deliverable is claimed.

**11.4.5 Stop there.** The problem needs short searchable statements, reliable references and correct selection. A separate service, database, editorial workflow, per-note lifecycle, manually maintained enum, mandatory GUI and hierarchy of explanatory objects have no demonstrated benefit for this scope. The one optional argument is enough at the right boundary. The central engineering task is preserving the decision that made the statement true.

## 12. External evidence

| Code | Source | Specific claim used in this study |
|---|---|---|
| E01 | [TOML specification, keys and strings](https://toml.io/en/v1.0.0) | TOML uses UTF-8, admits dashes in bare keys, prohibits repeated definitions and supports multiple value types. This permits the proposed bare IDs and explains why a flat string check is still needed. |
| E02 | [Python documentation for tomllib](https://docs.python.org/3.12/library/tomllib.html) | The standard library introduced the TOML reader in Python 3.11. Its decoding functions report invalid documents with `TOMLDecodeError`. |
| E03 | [YAML specification, representation and node comparison](https://yaml.org/spec/1.2.2/) | A YAML mapping has unique keys. Anchors and aliases participate in representing data. The loader-specific duplicate observation in section 3 comes from a local test. |
| E04 | [PyYAML documentation for safe loading](https://pyyaml.org/wiki/PyYAMLDocumentation) | Safe loading restricts the kinds of tags constructed. Those restrictions alone do not establish the flat unique string-pair contract. |
| E05 | [RFC 8259, section 4 on JSON objects](https://www.rfc-editor.org/rfc/rfc8259#section-4) | Object member names should be unique. Readers can disagree about duplicate names. |
| E06 | [Python JSON decoder and repeated object names](https://docs.python.org/3.12/library/json.html#repeated-names-within-an-object) | The default decoder retains the last value for a repeated name. A pair hook permits explicit duplicate checking before reduction to a dictionary. |
| E07 | [Setuptools guidance on package data files](https://setuptools.pypa.io/en/latest/userguide/datafiles.html) | Manifest-based inclusion and explicit package-data patterns are distinct mechanisms for delivering non-code resources. Section 5 reports direct tests on this project's configuration. |
| E08 | [Python package resource access](https://docs.python.org/3.12/library/importlib.resources.html) | Package resources can be traversed without assuming conventional filesystem paths. ZIP-backed resources are supported by the documented model. |
