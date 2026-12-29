# Rolling statistical worksheets and native observations

Work 12 on SYN-001 M with V. Use G025 `docs_old/2.0/current-how/cbr-statistical-workbooks.md` at S `8dd5bc5f7c5713098bc08dd3e28b17742758e59e`, 5,981 bytes, Git blob `fefe019ad9f6fd80fc2247fefc7e4860c66cde3f`, SHA-256 `84ab6e64c91b6f4da9439fde9be71fb7b8fbf428b22ffe5914efd118fc14cba9`. Same blob in docs/current-how at H `13dc1e7ecc915bcc4e4bbb328f74d9f34b6209e7`. H here denotes the revision of the guide. Follow sources/SRC-005. Retain the former cross-references as historical routes. Resolve the meaning of the claims below at the actual sources in SYN-055. The guide's links do not establish the adequacy of the adjacent contracts.

| Lines | Material contribution | Use and limitation in SYN-055 |
| --- | --- | --- |
| RS01 · 1–4 | Family declarations, physical evidence, extraction and interpretation. | §1. A series and a role restrict a search. Interpretation still needs observations. |
| RS02 · 5–6 | Independent dates, conflicts, ambiguity, literal markers and explicit failures. | §§1–3. Blank and dash can merge for numerical use while retaining different source states. An unsupported reading can leave a named qualification. |
| RS03 · 7–8 | Coordinates, alignment retaining origins, multiple dimensions of change. | §§2–3. Native controls apply to this path. Keep the general comparison and downstream alignment claim with their own mechanisms. |
| RS04 · 9–12 | Material, basis, shared and pipeline links, offline codecs and checks. | §§3–4. A particular transport round trip is testable. Universal replay and destination support remain open. |
| RS05 · 13–16 | Thirteen rolling books exclude lending, funding and the separate large feed. | §1. Compare SYN-036 at its separate population. |
| RS06 · 17–20 | Annex with adjustment, balance in four roles, aggregates in five, three surveys with positions, transactions and three changes. | §§1–2. Count the growth bases separately from monetary levels. |
| RS07 · 21–23 | Exchange month, quarter and shares. Household levels and transactions each with adjustment variants. | §§1–2. Rate direction, period basis and seasonal status matter. |
| RS08 · 24–26 | Three external debt series and four securities valuation and frequency roles. | §§1–3. Ranges are instantiated from the sheets. They do not date the issue. |
| RS09 · 27–38 | Read supplied bytes and inspect names, state, role and bounds. | §1. Inventory, material identity and signature carry different information. |
| RS10 · 39–46 | Retain two native tables from the central bank survey offline. Check outcome, position edition and pending controls. | §4. The integration fixture selects a different second role. |
| RS11 · 47–53 | Reopen locally, request positions by edition and compare dataset. | §§3–4. Repetition and independent cell comparison answer different questions. |
| RS12 · 54–55 | Optional memory, original retention, exact periods and interval ends, coverage selection, input identity, chronology unknown. | §§2–4. The recorded file name abbreviates identities. Equal rows can have different scopes. |
| RS13 · 56 | Visibility, hierarchy, date tokens, percent formats, balance signs, exchange and maturity limits, reconciliation of overlapping evidence with explicit choices. | §§1–3. Read the actual signature and check an equal-signature tie, an unused choice and a changed label. |
| RS14 · 57–59 | Source-only uses and independent comparison pending despite synthetic and transport controls. | §§2 and 4. No automatic indicator, alias, external validation or comparability. |
| RS15 · 60 | Optional reviewed files, series coverage, reviewer, path, digest, ordered inventory, role counts and cells with bounds and selected dimensions, period extremes and changes of basis, reopening. | §4. Distinguish the requested review procedure from what the fixture enforces. No external files or results assumed. |

For the file comparison in SYN-055 use the following bindings. At S, C is `src/stratbox/domains/russia/cbr/`. At H remove `russia/`. All other paths have the same location in both. I compared the complete bytes in each pair after substituting only the dotted domain prefix `domains.cbr` with `domains.russia.cbr` on H. All ten comparisons agreed. This establishes no general equivalence of their callers, settings or dependencies.

| Key | File at S | Git blob at S |
| --- | --- | --- |
| R | C common/survey_roles.py | `42ea2bf6213cfa01d4f466ee6b1f06fa2db84c94` |
| P | C common/surveys.py | `b402533296bb29b5bd489a9ade2258150802b6f0` |
| N | C methods/records/surveys.py | `97ee63c9638148ff035a6d178a78ca57c0cca80e` |
| Q | C methods/records/survey_checks.py | `3095db5a77d39d491d5bea9b5d51c41a33477161` |
| X | C methods/tables/statistics/extraction.py | `c6660919f44b0726c25c5a04abaf14f7c6d5597d` |
| M | C methods/tables/statistics/matching.py | `2f7fb2aad859eadf05bdbc7e4da3016905ffa52f` |
| I | C methods/interpretation/statistics.py | `06d7fddd4e315b158b7c9cdb628410d772a29b43` |
| K | src/stratbox/sdk/analytical/cbr_surveys.py | `2b8d173bd81d140b320a7446af6fbfd9d60a11d0` |
| U | tests/unit/cbr_statistics/test_survey_records.py | `67f2d622c0d4f6910fc5d82b56e534301f46c1ca` |
| T | tests/integration/standard_routes/test_cbr_survey_goals.py | `2da50121775204774bb3163a959d8ad310b86e2f` |
