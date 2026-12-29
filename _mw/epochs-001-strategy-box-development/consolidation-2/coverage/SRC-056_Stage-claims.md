# What survived the processing boundary?

Work 12 on SYN-001 E with M. Read all six G025 texts below, using sources/SRC-005 and S `8dd5bc5f7c5713098bc08dd3e28b17742758e59e`. Resolve the stems with extension .md under docs_old/2.0/current-how. At H `563156da0f9a42b5f925eb2a5f38d3642fb757bc` the same Git blobs occur under docs/current-how. These are one origin. For PC, SYN-002 used the complete guide for a quarterly question. The rule comparison in SYN-056 §3 extends that reading without counting it as confirmation.

| Key and stem | Lines | Bytes | Git blob |
| --- | ---: | ---: | --- |
| UF universal-data-flow | 5 | 705 | `4364a1aa0b6a00f1c87040d598fd8b8e02db0cd1` |
| CP cbr-data-pipeline | 11 | 1,584 | `b2b0c515805ecb24a120aea712a9c331e0581961` |
| SC shared-semantic-contracts | 12 | 1,610 | `f76f283c56c2223b99e3a1f535d0f543b8617c66` |
| LS logical-dataset-snapshots | 7 | 867 | `901f037a312720691a1bbfec26fda5e7745c0f6a` |
| EP extraction-assessments-and-analytical-pairs | 7 | 895 | `011db8ca1e37465bc87a18ee5175b74cd35eb067` |
| PC period-conversion | 52 | 2,944 | `b501d45c18cd1f49570edb292abf43c247c7b052` |

| Interval | What can affect the analyst | Disposition in SYN-056 |
| --- | --- | --- |
| UF01 · 1–4 | Publication observation, selected acquisition, physical reading, interpretation, validation, alignment, calculation, presentation and retention. | §1. Distinguish the role of a stage from a requirement to execute it. |
| UF02 · 5 | Direct invocation, typed boundaries and entry with suitable existing values. | §§1–2. A value's eligibility is target specific. A view cannot enter every scenario. The universal claim needs the complete command catalogue. |
| CP01 · 1–4 | Declared series specialize commands. Standard operations and scenarios are outside the domain. | §1. Compare actual recipe and independent native rules. |
| CP02 · 5–6 | Listing, supplied original or evidence and fresh selection. Issue versus period. | §1. Discovery can be paged. Identify the selected input. |
| CP03 · 7–8 | Distinct workbook, form, network, lending and escrow rules. Valid inputs precede derived uses. | §§1–3. One successful table cannot qualify other families. |
| CP04 · 9–11 | Worksheet and industry reuse, six named paths including the earlier example. | §1. Bind the historical example directly. Keep each family guide at its own owner. |
| SC01 · 1–4 | Material, physical evidence, observations, integrated and derived data, single-grain series, presentation and storage references. | §§1–2. A dataset can have empty context. A token map can be empty. |
| SC02 · 5–6 | Meaning of coordinates and temporal types, domain versus executor checks. | §§2–3. Conditional applicability survives type acceptance. |
| SC03 · 7–8 | Content fingerprints, asserted attribution, reference and archive use, complete axes and incomplete cells. | §§1, 4. A source key does not identify every dependency. |
| SC04 · 9–12 | Bounded vocabulary and dedicated extensions. Pointers to stages, execution and portable identity. | §4. Use the actual registry. Leave the historical design separate. |
| LS01 · 1–4 | Encoding and decoding admitted data with decimals, assessment and evidence. | §4. Compare matched vocabularies and an unrecognized type. |
| LS02 · 5–6 | Immutable retention and separate reading, interpretation, use and publication. | §§1, 4. A storage step can refer to a different dataset than the visible output. |
| LS03 · 7 | Fingerprint versus retained material. | §4. Actual availability can change without rewriting a reference. |
| EP01 · 1–4 | Recognition, declarations, roles of missingness, withholding, ambiguity and partial results. | §§1–2 and SYN-055 §2. An ambiguous selection can fail before a row exists. |
| EP02 · 5–6 | Comparable operands for ratios, stock changes, cumulative differences and events. | §§2–3. Check relation, selection, scale and status separately. |
| EP03 · 7 | Marginal versus joint coverage and limits of filtered data. | §2. Distinguish permission to use a partial result from an unknown population. |
| PC01 · 1–8 | One grain and revision basis. Source calendar before conversion. | §3. These are premises left to the caller. |
| PC02 · 9–25 | Twelve monthly amounts, four quarterly sums, second-quarter inputs. | §3. Arithmetic independently reconstructed. |
| PC03 · 26–34 | Command versus operation, accepted values and dates, duplicate conflicts, operand and evidence output and incomplete history. | §3. Check the underlying calculation and separate bound source evidence. |
| PC04 · 35–43 | Six choices of measure, frequency, endpoint and window. | §3. Compare each method and the narrower meaning of direct. |
| PC05 · 44–49 | Explicit and implicit limits, prior support, open end, missing versus zero. | §3. No eligible end can mean failure. |
| PC06 · 50–52 | Direct reuse inside the regional calculation. | §3. A shared implementation makes equal results dependent. |

The five complete path pairs for the central comparisons of SYN-056 have matching blobs at S and H. Use src/stratbox as the root.

| Path | Git blob |
| --- | --- |
| actions/scenarios/series/_recipe.py | `60f24cbb1219010c0da520725e50c7c9e341d159` |
| shared/data/codecs/registry.py | `3ecf1782eff6bda2a49050761250cbb12aa8dabc` |
| shared/data/assessment.py | `5114654810ed10e147c6b43eb0aab4561b57a2e7` |
| shared/data/period_conversion.py | `1c2764505dfa4ccb73f27280e3a854a25702a09d` |
| shared/time/aggregation.py | `3a986ecb0b688bc5ff4c4483d3935bcab143a302` |
