# Which files does a resource check actually cover?

Work 09,05 and bounded 06, DEC-371 at b90a53d4fdeeb71a5b91d463280e9d0093c99464. Use SRC-294 ordinals for scripts and tests and S = src/stratbox at 9340d34e. Rechecked complete trees against b90a53d4. G028 has 61 files, 954,777 bytes. G040 has 637, 6,194,180 bytes. S has 2,039 files. The recipient has a reported inventory, a possible resource discrepancy and a number. The question is whether any of these can be used to settle the others. Static source and exact Git object comparisons only.

## 1. Count by the inspector's rule

G028 23.12–70 inspect_reference_wheel.py with 19.131–194 check_release_integrity.py, 60.9–20 reference_assets.py, S/shared/build.py 7–40 and SRC-293. The archive comparison uses its actual source directory. Distinguish archive-only extras from excluded source entries. Under the archive package prefix Markdown is excluded from actual assets. A compiled or hidden extra there can cause a mismatch even though ignored when collecting expected files. Reject unexpected roots under different wheel and source rules, duplicates under the prefix, unsupported package entries in the source tar, retired entries, missing, changed and extra assets. G040 620.31–47 omits a manifest. Despite the test name it does not independently modify a retained member.

Apply the inspector and implementation selectors separately to the 2,039 files. The inspector expects 1,979 including 1,951 Python files and 28 other files totaling 598,442 bytes for the latter. The implementation uses 1,975 files. The exact four-file difference is the marker and three methodology files in SRC-293. Inspecting all archives or an installed package remains outside this comparison.

| Within the 28 | Files | Bytes | Additional evidence needed |
| --- | ---: | ---: | --- |
| Shared family descriptions | 3 | 3,820 | Expected families and roles |
| Shared declared payloads | 11 | 562,077 | Receipt, parsing, semantic use |
| Financial model tables | 6 | 20,169 | Applied model and source operands |
| Conditional SORS mapping | 4 | 11,924 | Actual configuration and identified result |
| Two authored statements, ID list and typing marker | 4 | 452 | Intended membership and effective statement |

## 2. Compare raw inputs before interpretation

Under S/shared/reference read each banks, geography and okved2 _resources/manifest.json and every named file. Compare the union to all 14 tree members in those three directories. For all 14 recover exact raw length and Git blob ID including the byte-count header. For the other 13 nonempty non-Python inspector resources repeat that Git comparison. The empty marker is a separate entry. For the three shared families additionally recompute SHA-256 and length against every declared payload and compare the seven independently pinned historical pairs of G040 618.79–100. The two OKVED2 text deliveries first appeared as 446,837 and 7,053 encoded bytes. The rendered main text maps back through Windows-1251 and the metadata characters through their byte values. Accept the recovered 259,822 and 6,804 bytes only after both exact Git identities and both independent file checks agree. The comparison never replaces a source file.

| Family | Actual required payloads | Bytes | Historical pairs in that test |
| --- | --- | ---: | ---: |
| banks | official_xlsx, aliases, default_selection, legacy_selection | 144,959 | 4 |
| geography | aliases, territories, transitions, regional | 149,766 | 0 |
| okved2 | data, meta, structure | 267,352 | 3 |

S/shared/reference/assets.py 55–83,100–125,156–223 and G040 618.15–75,103–126,619.58–184,620.14–28. Parsing requires four bank roles, three classifier roles and the geographic alias role. Requiring a role name and reading the associated payload when required are different checks. All eleven actual entries are required here. The census in 618 additionally checks 4,3,4 in its own order. build.py tests present manifests against their declared assets. Its loop alone cannot require each manifest to exist. Both G028 19 and 60 explicitly request all three families. These repeated calls share an owner. They cannot establish effective dates, a usable table or the edition applied in a particular calculation.

On a fresh import geography/__init__.py 1–10 via regional.py 11–14 reaches _regional_data.py 146–151. An absent display file can block a call before alias reading. Conversely, an intact display and aliases do not settle dated territory transitions. registry.py 51–53,87–113 asks for the two territory roles separately and checks ancestors at effective start dates. The dataset still says partial. Compare banks/registry.py 92–96,121–145 and okved2/registry.py 12–43. Preserve the earlier receipt and companion caveats in Stratbox How 02/02.

## 3. A catalogue is different from the selected model

Under S/domains/russia/cbr/calculations/reporting_forms, inspect all models/form*.csv as quoted CSV. Require the exact 13 columns, filename agreement, unique form and ID, and order. The 101,102,123 files have 11,8,3 formula rows. The 135,802,805 files have 13,86,7 direct rows. Orders run from one to the respective count. This gives 128 distinct positions. Review model.py 70–165 against methods.py 74–128,161–203. The directory loader checks each file it finds and the combined catalogue. It can succeed with a proper subset. The actual calculation admits supported inputs and then reads the particular packaged CSV by form. Its derived lineage contains the dataset identity, model byte identity and selection fingerprint after inherited entries. When the qualification branch applies, the proof includes model_identity, selection_identity, row counts, absent subjects and checked axes. It can return unknown even with a complete data assessment if scientific operand authority is missing. The workbook alone cannot establish that proof.

For the other four calculation resources see SRC-318. Retain the package and missing explanations in 01/05. Keep startup, capability resolution, actual installed calls, the separate model semantics and historical checks at their respective owners.
