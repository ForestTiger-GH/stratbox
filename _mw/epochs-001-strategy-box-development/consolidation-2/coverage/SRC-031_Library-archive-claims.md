# Using the original library examples as evidence

Work 12 on SYN-001 B with U, H and O. Use SYN-032 for the comparison and dispositions. At S `8dd5bc5f7c5713098bc08dd3e28b17742758e59e`, G024 is tree `fcadb35b50e81a028317413e42915b87612148a4` under `docs_old/1.0/`. The six root texts below account for 350 lines. Short keys belong to these two records. Lines are inclusive. The technical distinctions concern the general library and its public boundary only.

| Key | File | Lines | Bytes | Git blob |
| --- | --- | --- | --- | --- |
| L | README.md | 11 | 1363 | `e2785cc7c6647a9937f1944da9398fb0d3a7486b` |
| A | architecture.md | 27 | 1232 | `0480c729a6634a48defc26b35c2b25cd58c974d7` |
| D | development.md | 38 | 842 | `c20020db6af732d6733429e061fd8e2ac70adb9a` |
| E | examples.md | 16 | 644 | `2fb30521accf16911c9763dbf9b0d3fc7ba6fba4` |
| I | plugin-integration.md | 34 | 1296 | `b0169410b7a1f620989f44f9bdc2941f29bcf163` |
| C | files_catalog_methods.md | 224 | 9274 | `e2ef72c07db3bd3387ea6570936f29b8f3442b5d` |

| Group | Historical meaning and use in SYN-032 |
| --- | --- |
| L1–11 | Retain the former sources and account for their use. A navigation claim is dated. Compare the tree and location independently in §1. |
| A1–12 | Library responsibilities in five families covering basic infrastructure, common functions, subject logic, packaged reference data and text handling. Historical names and present responsibilities differ. §1 |
| A13–19 | Domain independence, client dependency on the library, delivery and extension boundaries. Use as a stated separation. §§1–2 |
| A20–27 | Exclude client code, interface requirements and transient environments from the core. Repository guidance, insufficient to prove compliance. §1 |
| D1–20 | Editable installation with optional test or PDF support. Compare declarations, not an installed environment. §1 |
| D21–28 | Proposed release integrity and import checks, then tests. No result or execution. §1 |
| D29–38 | Adjacent editable projects under separate ownership. Compare exact version selection. §1 |
| E1–6 | Example collection for library consumers. §4 |
| E7–14 | Collector, industry calculations and pivot export, restoration and crosswalk, escrow, first data processing, cleanup, dispatched and direct spreadsheet operations. Check the last pair here. Other uses stay with the corresponding domains. §§1, 4 |
| E15–16 | Example and interactive entry point serve different purposes. §4 |
| I1–9 | Locally available versus supplied capabilities. §2 |
| I10–16 | Automatic selection and a fallback claim. Compare omission with ambiguity, prohibition and construction failure. §2 |
| I17–25 | Distinct technical roles. Suitability of one role cannot qualify all operations. §2 |
| I26–31 | Historical operating controls. Retain the question of what selection is effective. No settings or site procedure carried forward. §2 |
| I32–34 | Preserve the public integration boundary. §§1–2 |
| C1–11 | Can operations have common meaning across stores? §§2–3 |
| C12–36 | Historical entry points for spreadsheets, delimited data, bytes and directories. Check only the current equivalents named in §§3–4. |
| C37–58 | Relative naming, interpretation by a store and location syntax. §3 |
| C59–72 | Three read and write pairs. Byte preservation, text decoding and table meaning can diverge. §§3–4 |
| C73–88 | List, existence, type, creation, deletion of a file, an empty directory or a tree and two kinds of rename. §3 |
| C89–129 | Small table and byte round trips. No independent expected result or negative control. §4 |
| C130–166 | Create nested content, read back a file, rename a file and directory, then clean up. Earliest conflicting operation after translation of the interface. §3 |
| C167–180 | Present, directory, file and first twenty names. Distinguish an observation from a guarantee. §3 |
| C181–201 | Optional capability diagnosis. Presence can precede a failure. §§2–3 |
| C202–212 | Process freshness and isolation of protected inputs. General caution only. §2 |
| C213–224 | Four example locations. Compare both trees before attributing a broken route to change. §4 |

At `a13020ee19065d1a4095f5fbd72e78fd61bb5dcf`, resolve the other root file in coverage/SRC-024 D and SYN-023, and the twelve descendants in coverage/SRC-030 and SYN-029. The 19 files thus have extraction routes for 350 + 168 + 863 = 1,381 lines. The later article X of SRC-030 is outside this count. Individual findings remain subject to cross-theme reconciliation and the relevant publication or historical disposition. The archive is preserved.
