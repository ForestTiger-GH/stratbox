# Which Stratbox copy supplied the result?

**Check the copy used by the original request before relying on an explanation found today.** Two source editions of Stratbox `26.1229.1437` have identical implementation inputs. Only the later one contains the first two standalone methodology statements.

This current guide compares the sources at `e082529b` and `9340d34e` and the eight trial notebooks configured for the first revision. It describes what to look for in existing evidence. The comparisons assume ordinary, complete files at the named revision. They cannot establish which files arrived in another installation.

## Contents

1. Identify the library behind an existing answer.
2. Check the files expected in that copy.
3. Decide what a successful check established.
4. Recover after the source changes.

## 1. Identify the original library

Keep the run identifier, task, effective data location, time, first diagnostic and any file or delivery receipt. Retain the original result. A new task can use another input edition even on the same machine.

Read the environment report and any saved installation record. Distinguish the following evidence.

- The notebook's `REVISION` identifies the template's requested source. Its startup check can detect an edit to this choice. A local session can load a compatible project of a different revision.
- For a verified Git launch, look for the actual core commit and the identity of any other selected source. Use the complete saved identifiers where available. A short displayed prefix is a clue for lookup. A branch name can move.
- For a source folder, locate the project with `pyproject.toml` and the imported `src/stratbox/__init__.py`. For an installation, use the actual package location and distribution evidence. The nearest checkout may belong to another session.

If the original evidence is missing, label any inspection of today's copy accordingly. A version match cannot reconstruct the old selection. For a conflict in the current interpreter, [check which provider was selected](../../06-Plugins/01-Discovery-and-activation/01-Current-provider-discovery.md). Discovery itself can change that session.

## 2. Check the expected files

Choose the comparison that matches the delivery. Counts below cover regular files, excluding directory entries, caches and container metadata. They are cross-checks for these two trees only.

| Complete selection | Earlier | Later | What the selection covers |
| --- | ---: | ---: | --- |
| Library folder | 2,036 | 2,039 | Everything under `src/stratbox`, including package reading material |
| Source export using the repository exclusions | 2,039 | 2,042 | The library plus the root README, project declaration and LICENSE |
| Hosted source selection from a complete export | 2,038 | 2,041 | The library, project declaration and LICENSE |
| Package files expected by the archive inspector | 1,976 | 1,979 | Library contents after excluding the 60 Markdown files in these trees |
| Files selected for implementation identity | 1,975 | 1,975 | Selected code, rules and resource files |

For example, the counts under Earlier apply to a trial notebook when its hosted launch retrieves its complete configured revision. The later column illustrates the same selection applied to the second source. For a project delivered by another route inspect the actual members. The source export omits the examples and documentation archives. A link from a retained README into those directories can fail even in a complete export.

**To verify an explanation,** look inside the selected package's `methodology` directory. The earlier tree lacks that directory. In the later tree, `methodology.ids` has the lines `000001` and `000002`, in that order. Preserve the leading zeros. Check each line once against the expected list and each file once against its intended entry.

| Entry | Where to look under that directory | What to check in the actual text |
| --- | --- | --- |
| `000001` | `03-Domains/01-Offices/` | The observation concerns mobile offices in the regional office table. Check the applicable population and issue before quoting it. |
| `000002` | `01-Core/01-Periods/` | Quarterly and annual loan disbursements use the sum of the corresponding months. Check that the selected months cover the period on the required basis. |

Each file starts with `2026-12-`, followed by its six digits and a short subject. Compare the full name and contents with the intended source. A duplicated number can conceal a missing one at a fixed line count. An edited sentence can leave both numbers in place. Two correct sentences still cannot establish which rule a particular calculation applied.

If only the list is missing from the later copy, individual text may still be readable. Withhold the claim that the collection arrived intact. If a necessary qualification is unavailable, withhold the conclusion that depends on it. A missing optional explanation alone gives no reason to replace a saved number.

## 3. What did a successful check cover?

An implementation identity uses the package version and selected names and bytes. It covers Python, JSON, CSV and XML files and files in `_resources` directories, skipping dot-prefixed entries and `__pycache__`. The three methodology files lie outside this selection. The zero-byte `py.typed` marker also lies outside it. Even equal byte totals can hide a missing file. For a bank, industry or geography lookup, follow the [reference reader for the original call](../02-Collection-and-decoding/02-Current-reference-readers.md).

A successful archive comparison means the checked members agreed with the chosen reference folder within that inspection's scope. Check which source supplied the expected list. An earlier folder and an earlier archive can agree perfectly while both lack the later statements. A report that checks only metadata or compatibility answers a narrower question. The Python floor of 3.11 and a successful base import cannot establish availability of the optional readers required for a task.

For the later source, the 1,979 expected package members include 1,951 Python files and 28 other files. The latter cover three shared definitions, eleven declared payloads, [six banking form models](../08-Recipient-verification/01-Current-banking-form-results.md#which-model-supplied-a-form), [four SORS mapping files](../08-Recipient-verification/05-Current-SORS-crosswalks.md#2-recover-the-requested-scenarios), the typing marker and the three methodology files. A count can survive a substitution. Compare exact paths and bytes. A hidden or compiled extra under the archive package prefix can cause a discrepancy even when the source selection ignores it.

When the evidence concerns a notebook, [match its bytes to the reported client](06-Current-notebook-copies.md) before relying on the library comparison. The source archive and qualified archive have different layouts.

### What did the installed checks try?

When reading a full release report, separate the original client checks from later checks after the test dependencies were added. Compare `installed_contract_smoke` with `sdist_installed_contract_smoke` for the two installations. The lighter path can reuse the current interpreter. Check the actual environment and stage results.

| Evidence | What a successful check can support | What remains open |
| --- | --- | --- |
| `locators` and `resolved_locators` | Distinct method locations resolved and accepted the tested positional argument count. | A location can serve several bindings. Resolving a method supplies no result for your arguments. |
| `analytical_tasks` | The eight task entrances resolved to their declared modules. | Which tasks actually ran and which outputs were reopened. |
| `routes` | The controlled examples checked an exact decimal, a DBF export with a deleted row still identified in the evidence and retention of CSV input identity. | The interpretation of your file and whether the marked row belongs in your calculation. |
| `portable_and_carrier_matrix` | The selected type checks and eighteen comparisons across XLSX, CSV, JSON, DBF, DOCX and ZIP, each in memory, staged and retained. | Other type combinations and the separate failure case of an unavailable store. |
| `operating_profile` | One session, an unresolved effect preserved on restoration and refusal of a new unqualified write. | The actual external outcome. [Inspect recovery evidence](../07-Monitoring-and-recovery/03-Current-local-profile-recovery.md) before considering another attempt. |
| `native_payloads` | Five checks of the selected scientific representations, including reopening both forms of the view. | Other values and the separate large-payload limit check. |

The provider comparison appears once as `provider_matrix`, for the wheel installation. With no example provider, automatic choice expects a direct route and a required routed choice expects `provider.missing`. For the required routed choice, one example provider supplies a routed selection and two give `provider.binding_conflict`. The examples stop at selection. Check [the requested operation](../../06-Plugins/01-Discovery-and-activation/02-Current-provider-operation-checks.md) separately.

## 4. Recover after a change

A hosted startup can compare the saved revision and the extracted project with the earlier observation. That check can detect a change since extraction. It cannot prove a file was present on first receipt. On an ordinary source launch without a verified Git binding, the client can also compare the selected package folders and project declaration again before review, execution or presentation. Editing a statement can stop that step even when the implementation identity agrees. A verified Git session checks its selected commits and working files separately.

Keep the first failure and check which step was reached. A failed source check can start closing the workspace and clearing temporary transfers. Cleanup can itself fail. Neither a closed workspace nor a missing offer tells you whether a previous transfer arrived.

1. Preserve the available diagnostic and check the existing destination and receipt within your access.
2. Resolve the source conflict against the intended revision. After changing code or packages, use a fresh kernel. Review the [notebook setup and choices](../05-Execution-and-evidence/04-Current-notebook-steps.md#1-check-the-final-selection-and-environment-in-cells-1-and-2) before opening data.
3. For an existing run, [recover the same run after a failed handoff](../05-Execution-and-evidence/04-Current-notebook-steps.md#5-recover-the-same-run-after-a-failed-handoff). A request to send another copy needs its own justification. A new calculation cannot settle the earlier delivery.
