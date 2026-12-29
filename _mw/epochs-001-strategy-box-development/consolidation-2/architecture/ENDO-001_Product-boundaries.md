# Engineering responsibilities across the six products

The product anchors organize the target knowledge. They do not assert six repositories, processes or distributions. Preserve the difference between where an implementation sits today and who should own a decision in the design. Recheck the public code examples below on the actual input cut. Keep shared rules at the narrowest owner that can enforce them, with explicit consumer duties on the other side.

## 1. Stratbox — statistical library

**Question.** What number, qualification or statistical product can be obtained from which evidence, with which method and permitted reuse?

- Keep direct Python and notebook use independent of application startup. Inspect `src/stratbox/` across `actions`, `core`, `domains`, `shared`, `sdk`, `forecasting` and the public extension and transfer interfaces. Distinguish the functional hierarchy of commands, operations, scenarios and cascades from the physical execution graph. Reconcile supplied inputs, one selected method, delegated goal selection and an imposed procedure. Cover preparation, typed ports, output roles, intermediate lifetimes, sharing, optional persistence, evidence, replay and partial results.
- Reconcile the logical external boundary, originals, readables, records, universe, wiki and reference registry with the actual contracts, including permitted shortcuts and same-position transformations. Preserve the difference between a storage address, byte equality, source issue, revision, accepted use and edition. Explain where interpretation, alignment, a calculation, scientific qualification and rendering can each fail. Test direct publication from qualified records without enforcing unnecessary intermediate storage.
- Examine every discovered publisher family and every significant product. At preparation Russian groups include CBR, FNS, Minfin, Rosstat, Frank RG, DOM.RF, the Ministry of Economic Development and MOEX. World includes J.P. Morgan. Verify whether each offers monitoring, acquisition, records, calculations or products. Issuer location and economic geography differ. Preserve bank and territorial identities, historical classifications, time windows, units, rounding, affected populations and missingness through each transition.
- Cover source-specific contracts, including lending, funding, rates, escrow, reporting forms, industries, service networks, tax registers, population and reconstruction, fiscal series, publication monitoring and workbook products. Distinguish directly reported national values from aggregates. Preserve economic validity, comparability and recalculation limits. Carry the specific operating knowledge needed to reproduce regional and macroeconomic releases and read them after correction.
- Separate library execution and resource lifetime from an application's acceptance of responsibility after the caller exits. Trace first reliance in a calculation, in a published product and in a new reader. Qualify availability, formal acceptance, test scope and performance separately.

## 2. Forecast — documents, forecasts and agreement

**Question.** What object did someone forecast, share, revise, discuss or approve, and what remains true when the table, the facts or the participants change?

- Study actual definitions in `src/stratbox/forecasting/`, `src/stratbox/sdk/forecasting.py`, local history, evaluation, scenarios, export, `tests/forecasting/` and the Windows editor. A sealed local revision is evidence of a particular local action. Establish what additional facts are needed for shared review or agreement.
- Distinguish a document, scenario, author's variant, imported representation, recognized range, indicator, period, cell, note, draft, revision, proposal, discussion thread, review assignment, decision and approved issue. Evaluate the least required recognition for viewing, comparison and editing. Preserve original coordinates alongside durable meaning. Include authority over calculated versus entered values, locale, missing values, stale formula caches, reconciliation and reproducibility.
- Treat collaboration around a supplied table without a factual database as a first-class design case. Test optional links to selected facts, availability at a cutoff, later comparison and recalculation separately. Preserve questions and decisions against the exact object even after changes. Cover distinct participants, late responses, withdrawal, conflicting edits, delegated review, duplicate messages and the recipient's durable view.
- Examine a distinct importable forecast package beside the core under `src/` and extraction into a separate checkout with stable client imports. Treat `stratbox_forecast` as a candidate import name. Prove the same review path can remain meaningful without access to the facts store in either layout. Check present imports, errors, data contracts, discovery, dependency direction, package selection, history reopening and coexistence with a neutral extension. Keep target placement separate from installation evidence. No code movement is authorized.
- Forecast owns the meaning and validity of a decision. Engine may authenticate, route, order and record it through an agreed contract. A transport receipt by itself confers no approval. Desktop and Mobile present decisions against explicit revisions.

## 3. Engine — application runtime independent of Windows

**Question.** Who accepts a user's request, retains responsibility when clients disappear and gives the next client an authoritative answer?

Design Engine as an application runtime separable from Windows. Require an application service entry that can be described and tested without creating a Qt application or importing a Desktop coordinator. Show how a different client can make the same permitted request. Do not equate Engine with the existing analytical execution subsystem. Distinguish four uses of “runtime”.

| Boundary | What to resolve |
| --- | --- |
| Stratbox library | Technical execution, operation results, effects, providers, evidence, SDK and data-space lifetime in a library invocation. A live call need not imply a durable application job. |
| Engine | Toolkit-independent application state and services. Resolve host identity, user and machine-client attachment, workspace, case, run, assignment, work queue, accepted request, rights, job state, artifact visibility, event order, supervision, reconnect and recovery. |
| Desktop or Mobile | Presentation lifecycle, local interaction and cached projection. Specify when closing or disconnecting has any effect on a run. |
| External platform or provider | Installation, activation, infrastructure and technical capability promises. Verify the supported contract separately from the application's outcome. |

Review the earlier commitment census alongside the later host decision in `docs_old/2.0/what/strategy-box/host-deployment-commitment.md`. The earlier conditional host discussion is insufficient. Preserve the planned web-accessible host and the Windows-managed host with a distinct connecting client, subject to later direct decisions. Cover browser access as an explicit Engine delivery and interaction profile with its own client obligations. Do not lose web behavior between Desktop and Mobile or add a seventh product without a decision.

Audit the Windows bootstrap, application services, case stores, history, session projections, adapter and Qt coordinator separately. Establish which behavior can live behind a toolkit-independent contract. Compare local foreground, independently running host, managed attachment and authorized remote use. Identify the point where work becomes durable, crash behavior on either side, admissible client actions, old-host fencing, resource loss, partial outputs, unknown effects, inquiry and cancellation. A separate responsibility settles neither process count nor deployment technology.

## 4. Desktop — interactive application

Start with Windows as a concrete client. Inspect `src/stratbox_windows/runtime/bootstrap.py`, `runtime/session_runtime.py` within that package, `application/`, `presentation/` and `adapters/` in the Windows repository. Trace the manifest declaration and activation parser to their respective contract owners. Check the activation payload at the actual consumer. Never infer interoperability by matching version numbers printed in a guide.

Design discovery, setup, selection preview, locally initiated work, attachment to an existing authority, progress, background activity, cancellation, issue inspection, workbook handoff and forecast review. Trace window and session lifetime, UI thread boundaries, stale replies, drafts, history, accessibility, localization, partial availability and restart. Identify which user-visible fact is a local observation and which is a confirmed server outcome. Preserve actual standalone and managed variants. The client cannot silently substitute a local execution for an acknowledged host request.

## 5. Mobile — remote participation

Start with user tasks and constraints. Address host selection, identity, status, permitted requests, result inspection, forecast review, notification, interruption, small-screen comparison, access expiry and recovery after process eviction. Analyze offline drafts separately from pending operations, cached decisions and authoritative updates. Define what can safely appear in a notification, which data expire and how stale actions are revalidated. Cover a late decision against an obsolete revision.

Reassess Android and other platform proposals at their actual maturity. Do not infer native analytical execution, desktop parity, a shipped client or a functioning backend. A target-only subject still needs a concrete conditional design and checks for every supported behavior. Assign shared meaning to its product owner. Give the mobile client its own interaction and recovery choices.

## 6. Plugins — public extension contracts

Use public declarations, `src/stratbox/extensions.py`, provider activation and scope, examples and tests. Distinguish a package, extension capability, runtime provider, application host and client. Establish discovery, generation and capability checks, installed and source layouts, explicit selection, binding, effective rights, resource scope and release. Separate availability from permission, staged writes from durable effects and delivery from recipient use.

Use fictional interchangeable providers for a directory, transfer, notification, styles or notebook session. Exercise absence, duplication, unsupported generation, partial capability, refusal, replacement and ambiguous completion. Explain who owns resources passed in by a caller and which bindings survive restart. The core owns its required public contract, the extension owns its promised service and the Engine owns application policy. Check absence of a reverse import into a concrete provider.

No named deployment, closed method, real configuration, private actor or distinctive environment belongs here. Apply the same restriction to every other subject and every service record.

## 7. Shared responsibilities

Resolve cross-product behavior at both ends. For each material exchange establish who requests, decides, stores, communicates, can repeat a call, can settle an uncertain outcome and has evidence. For an operation invoked from a notebook, a desktop client and a host, identify which claims can agree and which depend on a particular environment. Compare administration, installation, observability, performance, compatibility, automation and recovery as recurring questions across all six products. A private implementation or a UI convention cannot decide a shared contract.
