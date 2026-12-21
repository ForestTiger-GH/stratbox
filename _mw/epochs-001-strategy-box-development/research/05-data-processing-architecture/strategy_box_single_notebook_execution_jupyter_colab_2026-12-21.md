# Sharing one Stratbox notebook across Jupyter and Colab

**21 December 2026 · Research and implementation proposal**

The baseline is Stratbox 26.1219.1920 at `7c09306`. The new interfaces below describe proposed behavior.

Give a second analyst a single, clean `.ipynb` containing the selection of publications and a sensible output choice. Move it to an empty folder, change the working directory, start the prepared kernel and run all cells. The analyst should see the active data root, any missing inputs, progress, the exact publications obtained, coverage and a usable result. Starting a second notebook on that root after completion should work. Repeating the task should reuse eligible data. In a fresh hosted runtime, opening the same bytes should lead to the same analytical request after provisioning the missing runtime.

Choose **one portable notebook per task**, with one source of settings and a common execution body. Package installation belongs to the environment owner. A disposable hosted runtime may use a small, bounded first-use installer. Exact release qualification belongs to the release process. The three decisions can fail independently. A missing distribution is an environment problem. An unrecognized period is a request problem. A denied publication is a source-access problem. None of these proves an empty time series.

## Contents

1. **Current behavior.** Trace how a working installation can be rejected before the first data request.
2. **Distribution model.** Separate the portable request, the kernel and release evidence.
3. **Compatibility.** Decide which Python, packages, readers and formats are necessary for each task.
4. **Lifecycle.** Specify the five cells, repeated execution, visible failures and download lifetime.
5. **Policy.** Resolve environmental restrictions and retain evidence without mixing data and installation state.
6. **Delivery plan.** Migrate in order and test the final artifact on both runtime families.
7. **External specifications.** Identify the platform constraints underlying the decisions.

## 1. Why a usable kernel can fail before the first request

This follows the earlier work on [operational readiness](strategy_box_operational_readiness_functional_model_2026-11-27.md), [data roots](strategy_box_data_space_and_source_directory_architecture_2026-12-16.md) and [goal-driven execution](strategy_box_operation_transitions_and_data_space_implementation_design_2026-12-19.md). The notebook describes the goal. `DataSpace` owns the data and the run. The user's download has its own lifecycle. Provisioning software is outside the graph of publication transformations.

### 1.1 How client settings interact with release verification

The public generator, its generated clients and the packaging code have different responsibilities. All eight public client files reference source revision `7e925f18c8d64663eb9fff20c09fce7583432a4d`. The later client and test commits explain why this differs from the baseline commit. A revision mismatch with the tip of a branch alone says nothing about the identity of the installed code.

| ID | Boundary in the baseline | Behavior | Consequence for portability |
|---|---|---|---|
| B1 | Settings and installation (`scripts/build_analytical_notebooks.py L179–341`) | Standard clients start with strict verification, detect a module, choose Git under certain conditions, and leave the local wheel unset. An explicit local wheel is resolved strictly before considering what is installed. | A file expected next to a notebook can fail even in a fully provisioned kernel. A working directory has no reliable relationship to the notebook's origin. |
| B2 | Installed distribution branch (`scripts/build_analytical_notebooks.py L1038–1074`) | A known Git URL and exact commit pass. Otherwise a matching archive digest, release record and build are required by default. | An ordinary versioned installation from an index can be valid yet unrecognized. Providing a record alone cannot create a missing archive digest. |
| B3 | Workspace checks (`scripts/build_analytical_notebooks.py L376–452`) | The client compares package location, version, implementation identity, dependency metadata and provenance. It creates provider policy from editable settings. | Useful checks are tied to the distribution channel. Loaded dependencies in a live interpreter may differ from the metadata visible after an installation. |
| B4 | Compressed archives (`scripts/build_analytical_notebooks.py L344–375`) | The child interpreter uses `-I`. Some routes attempt system installation. A RAR-only selection can raise after the installation flag was set. | A child process may have a different import path. A stale success flag cannot prove readiness to run. |
| B5 | Regional client (`scripts/build_analytical_notebooks.py L899–1036`) | Separate settings, import, rendering and replay. It uses a different Git condition. | A correction in the normal template can miss the eighth client. The regional data profile and the environment profile require separate names. |
| B6 | Qualification (`scripts/release_qualification.py`) and release packaging (`scripts/package_analytical_release.py`) | The gate checks generation, five code cells, all eight tasks, exact bytes and two installation routes. Packaging includes a wheel and release evidence. | Keep these controls at publication time. A wheel and a JSON record alone do not constitute a complete offline environment. |

The distinction is measurable. In the two public clients for publication collection and escrow, the final result cell alone contains about 17,600 characters of Python, including display, availability and transfer logic. Sharing this code inside each notebook forces every bug fix to be distributed to every analyst. Keep the public functions in the notebook SDK (`src/stratbox/sdk/notebook.py`) and move shared lifecycle logic next to them. Keep task parameters visible and editable.

### 1.2 A minimal reproduction and two controls

Run these cases only in disposable test environments with a known installation. The following predictions come from the baseline branches and are acceptance fixtures for the proposed change.

1. Select the local archive option on a public client and point it at a deliberately absent parent directory. The strict path resolution in the install cell raises a filesystem error before the installer, the data root, or publisher access can participate. An explicit operator request should retain this behavior with an actionable diagnostic. A forwarded client should have no such setting.
2. Remove the archive option and start a kernel containing an index installation with no direct URL record. The current strict branch requests separate release evidence. With only a JSON path and no archive digest, its equality condition still cannot pass. A runtime checked against supported capabilities should be able to run here. A host enforcing exact approval must verify a separate installed-build identity.
3. Launch with a supported interpreter and a verified pinned source installation. The baseline can pass provenance and still fail an import, reader or service check. Preserve these later checks. Setting strict verification to false everywhere would hide the distinction.

### 1.3 Four independent checks

1. **Can this kernel load the requested client contract?** Inspect the imported module, the distribution in that interpreter, its origin, supported contract versions and required behavior.
2. **Is this installation approved here?** Evaluate the host's runtime rules, capabilities and any installed build attestation. An exact-build requirement stays exact when requested.
3. **Can this specific task run?** Resolve formats, optional readers, input locations, policies, output writers and required effects against the request.
4. **Can the outcome satisfy this goal?** Validate coverage, material identities and output purposes after execution. Display any partial or unconfirmed result accurately.

The direct URL specification [E1] explicitly excludes ordinary name-and-version installs from producing `direct_url.json`. Its absence is an expected state. Use it as positive provenance when present. Never synthesize a source revision, set a verification flag to true for convenience, or infer a wheel hash from installed Python files.

## 2. Distribution and launch choices

| ID | Choice | What the analyst receives | First use | Suitability |
|---|---|---|---|---|
| D1 | Local package path embedded in every client | Notebook plus matching filesystem | Resolve a repository of wheels and run an installer | Useful for a technician preparing an isolated runtime. Fragile as an analyst interface. |
| D2 | Always install at the start | One notebook | Download code even if a compatible environment is available | Avoid on long-lived and restricted kernels. Risk of an unexpected dependency change or restart. |
| D3 | Embed package sources or archives in cells | Large notebook | Extract and adjust import paths | Duplicates the installation, complicates origin checks and makes updates hard to audit. |
| D4 | **Prepared environment with controlled hosted bootstrap** | **One notebook per task** | Import existing capabilities. Provision only on an allowed, empty hosted runtime. | Recommended. The analytical body remains identical. The distribution owner controls code and compatibility. |

Maintain three deliverables with separate audiences.

* A **client** is executed directly. No adjacent files, installer flags, kernel paths, URL overrides, dictionaries of providers, archive manifests or secrets are required. The same bytes must survive forwarding, renaming and upload.
* A **runtime** is created once for a defined kernel or image. It supplies Stratbox, selected dependencies, a configured default data root and policy. A package index, image, prebuilt environment or an optional administrator-only offline kit can produce it.
* A **release record** binds the tested code, resource manifests, client hashes, capability matrix, source revision and package hashes. Store it in the distribution system. A managed image can carry a read-only approval record outside the data root. A clean client does not search for it next to itself.

A normal local Jupyter kernel without Stratbox should stop before any install, write or publisher call, identify the selected Python and suggest the prepared kernel by its display name. A notebook cannot manufacture dependencies in an environment that has neither the package nor permission to obtain it. Document this constraint prominently.

### 2.1 Choosing an environment safely

Use an explicit, trusted host setting for managed and offline runtimes. Supply it with the kernel image, a launch wrapper or a provisioned kernel specification. Set policy independently of whether a provider can be discovered. The absence of an expected provider must never reclassify a restricted kernel as an ordinary connected host.

| ID | Runtime | Installation behavior | Source access | Default storage |
|---|---|---|---|---|
| H1 | Prepared Jupyter | Import in the running kernel. No package or OS commands. | Intersect request, host policy and registered endpoints. | Persistent per-user root, with an explicit override where allowed. |
| H2 | Ordinary local Jupyter | Import compatible installation. Show a short remedy if absent. | Use admitted runtime policy. No implicit publisher requests during inspection. | Configured path or a stable user data directory. |
| H3 | Fresh hosted Colab | If explicitly eligible and missing, obtain one qualified public runtime. Recheck after installation. | Only requests admitted by task and policy. | Temporary root under `/content` with a visible persistence warning. |
| H4 | Offline, rebuild, or reopen | Zero provisioning by default. No automatic import of remote data. | Disabled for local work, including network discovery. | Existing local inputs or saved run. |

A frontend name, `find_spec("google.colab")`, a directory named `content`, or the existence of an IPython shell is insufficient authorization to install packages. Colab can connect to a local runtime. Prefer an explicit runtime declaration, then check hosted runtime evidence in combination. Default to import-only when evidence conflicts or is incomplete. An explicitly approved hosted bootstrap may be allowed independently of publisher networking, but the default for an offline request is zero network of either kind. Track these channels separately.

For an eligible clean Colab VM, prefer a pinned published wheel with a verified release identity and allowed dependency source. If that artifact is unavailable, an approved source installation from an immutable full Git revision is a separate, tested option. The baseline uses Git. Do not promise a registry release that has not been published. Avoid floating `main`, upgrades of unrelated packages and forced reinstalls. Classify availability of Git, build tools, package index, certificate chain and package permissions separately from publisher failures. Apply the same rules to the regional client. See pip VCS support [E2] and the Colab FAQ [E3].

When a loaded module would have to be replaced, leave the kernel unchanged and present a single restart or kernel-selection action. Do not reload binary libraries in place. After a successful clean installation, invalidate import caches and perform normal admission again. Record acquisition method and version without exposing local directories or URL parameters. On the second run, a matching installation must produce zero package commands.

## 3. Kernel compatibility and capability selection

### 3.1 A version policy with three distinct contracts

Adopt **Python 3.11 as the minimum for the next release**. The baseline project metadata (`pyproject.toml`) currently says `>=3.10`. Change `requires-python`, build and release checks, test environments, documentation, generated preflight and artifacts together. Retain the previous distribution unchanged for rollback. Test at least the 3.11 floor, 3.12 and the actual hosted interpreter used for release acceptance. Test exact OS and architecture when native code is involved. A `py3-none-any` wheel can still have a Python floor and native transitive dependencies. A platform-specific `cp312-cp312` wheel cannot serve as a CPython 3.11 build. Check the compatibility tags [E4] rather than guessing from an archive name.

| ID | Contract | Intended question | Rule |
|---|---|---|---|
| K1 | Client interface | Can the SDK interpret these settings and produce the specified result? | Version a small notebook interface and the task input/output schema. Check the requested features and supported version range before opening the data root. |
| K2 | Environment qualification | Can this installation perform the selected work? | Use distribution specifiers, tested combinations, import checks and focused probes. A host may require an approved runtime manifest. |
| K3 | Exact replay or release | Are these the same qualified bits and inputs? | Verify the appropriate artifact, implementation, resource and input identities, method versions and result evidence. Never derive exactness from an interface version. |

For normal execution, allow supported package revisions within the client contract. A differing patch release can be accepted when requirements and behavioral checks pass. An incompatible major, unresolved native dependency, incompatible marker or missing required feature blocks that route. A version outside a tested set but within the declared supported range should be reported as such, with stricter environments able to require explicit approval. Avoid rules such as “accept a difference of one version”. Use version specifiers [E5]. Calendar version labels are useful to users but do not describe interface compatibility.

The evaluator must distinguish a missing distribution, a missing transitive import, an unsupported version, a native import error, a shadowed package, an unexpected origin and an already loaded incompatible module. Compare the imported package with the intended installation. Recognize metadata and import names separately, for example `XlsxWriter` and `xlsxwriter`. Inspect the active interpreter via importlib.metadata [E6]. Read full dependency markers for the selected extras. Detect a module already in memory from a different installation even if the package on disk now looks valid. Preserve the existing `MissingExtra.reason` in dependency checks (`src/stratbox/core/runtime/dependencies.py`). A missing feature must identify one remedy and the affected task.

### 3.2 Project the task, then verify requirements

Start from TaskSpec.installation_extras (`src/stratbox/sdk/analytical/catalog.py`). Its current extras are distribution groups. They are a starting point for selection. Verify which imports are actually required for each invocation. All generated clients currently add `notebooks`, which provides `packaging`. The table lists additional groups in the current catalog. Installation and request-time checks should consume one versioned projection generated from that source.

| ID | Task | Catalog groups before reductions | Acceptance for a portable client |
|---|---|---|---|
| T1 | `cbr_originals` | `http` | Fetch one workbook without a dataframe stack. Preserve the original and report. Reopen, validate 304, and handle denied sources explicitly. |
| T2 | `escrow_history` | `http, dataframe, excel, excel-legacy` | Read a dated workbook, distinguish gaps from zeroes, publish records and a verified workbook, reopen by run ID. Qualify modern and historical readers separately. |
| T3 | `industry_apk` | `http, dataframe, excel, excel-legacy` | Check both families and dates, workbooks, partial coverage and cancellation. Avoid treating the extraction phase as a stalled installation. |
| T4 | `frank_rg` | None beyond notebook support | Use local input and review. A preview must not authorize file changes. Test unchanged files and a changed file after preview. |
| T5 | `dbf_csv` | `http, rar` | Direct DBF and ZIP should run without an external RAR tool when allowed. Verify CSV and preservation evidence, then a genuinely compressed member. |
| T6 | `banking_forms` | `http, dataframe, excel, dbf, rar` | Check form, subject and period selection, writer and reader capabilities, exact record coverage and visible absence. |
| T7 | `kep2` | `excel` | Accept a local workbook and explicit issue, then produce the expected tables without publisher discovery. |
| T8 | `regional_mart` | `http, dataframe, excel, excel-legacy, rar` | Pass the actual data profile. The catalog has an Excel-only branch for the pilot profile. Test import, edition, partial coverage and offline snapshot replay separately. |

Two specific mismatches deserve tests. The baseline generator builds its extras table from local/online and RAR preference flags, without passing the actual regional profile. The metadata for `excel-legacy` includes `xlwt` while the runtime module list checks `xlrd` and `olefile`. Establish whether a dependency is for producing fixtures, reading data or writing user results and test each claim in an isolated kernel. A test installation with every extra present can conceal both omissions and excessive requirements.

Use a two-pass check. First validate the minimum client, input parameters, mode, permissions and known output requirements. Then let a local plan identify which materials need acquisition, which formats are known, and which outputs are already reusable. Check remaining requirements before each irreversible action. For an unresolved remote format, declare the uncertainty until the index or signature is available. If only a RAR member is available and the decoder is unavailable, report the exact blocked publication. Never silently narrow the selection or promote partial coverage to complete.

A Python import of `rarfile` alone proves no extraction ability. Probe a small compressed RAR5 fixture in the selected execution context, compare the decoded bytes and classify missing binary, process prohibition, timeout, invalid data and import problems separately. Isolated subprocesses can see a different environment. Remove package-manager and OS commands from managed notebooks. Host preparation owns system tools. Test fingerprints must include the reader and output method that actually influenced the result.

## 4. One notebook and one execution lifecycle

Preserve the five code-cell convention initially, so the existing release gate remains meaningful. The new SDK names in the example are illustrative. No new operation level or second scheduler is needed.

| ID | Cell | Visible content | Owner of substantive logic |
|---|---|---|---|
| C1 | 1. Request | Task and relevant choices, optional path, dates, reuse, delivery and reopen options | Shared generator with a task-specific settings schema |
| C2 | 2. Environment | One bounded import/hosted-bootstrap step and a compact diagnostic | A minimal generated pre-import fragment, then SDK admission |
| C3 | 3. Plan | Data root, eligible sources, required readers, gaps, network policy and planned work | `DataSpace.prepare` and `preflight`, or a regional adapter |
| C4 | 4. Execute or reopen | Progress and run identity | Existing execution service or `open_result` |
| C5 | 5. Results | Primary outputs, coverage, reports and a download action | SDK presentation, transfer lease and cleanup |

```python
# Proposed public client shape, omitting cell boundaries and error handling
request = dict(task="escrow_history", data_root=None, mode="update",
               reuse="missing", options={"issues": ["2026-06-01"]})
client = bootstrap(request, client_api=1)
review = client.review(discover=False)
outcome = client.run_or_reopen(review)
client.present(outcome, delivery="files")
```

The first executable lines must work before Stratbox is imported. Keep the bootstrap bounded and generated from one maintained source. Do not copy the catalog, provider selection, result validation or recovery logic into the fragment. Generate the same bootstrap for all eight tasks. A separately typed regional adapter is appropriate because its business stages include local intake and replay. It uses the same environment admission, transfer ownership and diagnostics.

The library-side session should own a frozen request, a monotonic attempt ID, the active kernel identity, effective policy digest, environment report, plan and any pending transfer. Invalidate admission when settings change. Separate display-only changes from request changes. Do not cancel an active job just because a cell was run twice. Provide an explicit wait, resume or cancel action. If a previous run is still closing, attach to it or explain how to wait.

```mermaid
flowchart TD
    A["Request and host policy"] --> B{"Compatible runtime?"}
    B -->|Yes| E["Validate capabilities"]
    B -->|No| C{"Clean hosted install allowed?"}
    C -->|No| D["Stop with one remedy"]
    C -->|Yes| F["Provision once and recheck"]
    F -->|Failed or restart required| D
    F -->|Verified| E
    E -->|Blocked| D
    E -->|Admitted| G{"Intent"}
    G -->|Reopen| H["Verify saved run"]
    G -->|Inspect| I["Review and close"]
    G -->|Execute| J["Prepare and execute"]
    H --> K["Report coverage and offer outputs"]
    J --> K
```

### 4.1 Failure and state invariants

* Reset the current attempt before any action that can fail. The previous successful manifest remains reopenable by explicit ID. Never reuse `result`, credentials or a previously verified status as proof for a new attempt.
* Publish one immutable readiness object only after all mandatory checks pass. Capture one primary diagnostic. Later cells invoked by Run All either display the same concise reason or return without side effects. Preserve the initiating exception for debugging, scrub sensitive paths and avoid cascading generic exceptions.
* A preflight may describe deferred HTTP readiness. Show `SpaceReview.http_readiness` alongside counts. The existing `summary()` does not report it. A preview with source discovery disabled must not imply that a remote resource was checked.
* Reopen bypasses prepare, submit, remote discovery and acquisition. Verify stored data and the requested output roles. A historical result must remain distinguishable from a new calculation under a newer method.
* Release the data-root writer on success, failed admission, preview, interruption and exceptions. Never close an active handle under a running worker. Define a finite lifetime for download data which can outlive a session. If the current transfer pins the store, stage the verified selection outside the root before closing, or present the pending lease and a safe completion action. Test a second notebook against the same root immediately after completion.
* Keep all five stored data roles and `_registry` unchanged. The installation location, package cache and delivery scratch are separate. A browser link is an offer. Mark storage or receipt as confirmed only when evidence exists. Show a completed computation even when browser delivery failed. Retry the transfer independently.

### 4.2 What the analyst sees

Make the first screen useful without debugging. Show a short task label, the active period, the resolved root in the private live UI, mode, reuse choice and a clear statement about temporary storage. For tasks requiring a local file, give the accepted names and the single intake folder. Run All should not invent missing input. The last screen should distinguish “all requested materials”, “some materials missing”, “no new download needed”, “saved run reopened”, “blocked before execution” and “delivery pending”. Include counts, selected outputs, a run ID when one exists and one next action. Keep the full diagnostic available through an explicit control.

The hosted runtime may use browser download facilities. Ordinary Jupyter should provide links only to files the server can actually serve. For paths outside the served root, use a supported authenticated download handler or a bounded user-visible temporary export. Do not expose the entire data root or publish a machine-local absolute path as a browser URL. A downloadable archive must be temporary, selectable and independently verifiable. Close it after transfer or expiration. In a temporary hosted runtime, distinguish a download of products from a backup of the entire closed data root.

## 5. Runtime policy inside the existing architecture

A single notebook is safe to reuse across installations only if the host can impose a policy without trusting a cell to remember it. Introduce a typed, independent host policy at the RuntimeConfiguration boundary (`src/stratbox/core/runtime/configuration.py L57–86`). Retain ProviderPolicy (`src/stratbox/core/runtime/policy.py`) for actual role admission. Define the following composition rather than relying on keyword precedence.

| ID | Dimension | Effective decision |
|---|---|---|
| P1 | Provisioning | A host prohibition always wins. Unknown host means no automatic provisioning. Evaluate before any install-capable fragment. |
| P2 | Network | Local-only intent disables outbound requests. Otherwise intersect host and request publisher sets. `cbr` limits publishers and does not specify the transport. |
| P3 | HTTP | Disabled wins, then routed-only, then automatic. Missing or conflicting required bindings must stop network-dependent work before a direct request. |
| P4 | Technical roles | Union required capabilities. For mutually exclusive selections reject a conflict. Explicit role injection is still subject to admission. |
| P5 | Discovery | Host permission and request permission must both allow automatic discovery. Explicitly disabled discovery cannot weaken a required guarantee. Domain index discovery is independent. |
| P6 | Storage | Use a validated root with the required ownership and recovery semantics. A file-transfer destination does not automatically qualify as a transactional working root. |

A pre-import preamble cannot call an SDK which has not been installed. Give it only the minimal host declaration needed to disallow provisioning or identify an eligible hosted runtime. Validate the full policy after import and before opening a mutable root. In environments where a host declaration is mandatory, verify it in the kernel launcher independently of the library. Enforce system-level network restrictions at the environment boundary. An editable Python notebook cannot secure arbitrary code in the interpreter.

Reuse role resolution (`src/stratbox/core/runtime/resolution.py L208–230`) and space session ownership (`src/stratbox/sdk/space/session.py L331–374`). Freeze a single effective policy per session. Child executions borrow role handles under that policy. They may narrow their permissions. Do not rediscover a provider or reinterpret environment variables on every operation. Use scoped lifetimes and release only resources owned by the session. Cached discovery also means a new process is the reliable boundary after a managed upgrade.

A missing network capability need not prevent opening a valid local result. Check it when the plan actually requires outbound work. If the proxy or endpoint policy changes, do not carry validators into a different access scope. Test an initial 200 with a strong ETag, a matching conditional request after kernel restart, a 304 with an intact original, a changed 200, a lost baseline and an out-of-scope validator. A 304 without acceptable evidence cannot prove the identity of a file. A permitted bounded retry stays on the admitted route. A denial must not trigger an alternate path.

### 5.1 Evidence without coupling the caches

Record separate fields for client schema and hash, runtime build, host policy digest, input and method identities, effective resource versions, observation proof, presentation and delivery. A user changing a chart style may invalidate a workbook. It should not by itself invalidate accepted publisher bytes. A new source reader can invalidate records. A changed route can invalidate conditional evidence. A failed transfer can be retried without rebuilding the analytical product. Where current cache keys combine these fields, introduce a versioned decision with conservative misses for old evidence. Never silently reinterpret existing manifests.

For environmental failures before a run, use a short diagnostic with an attempt ID, stage, stable code, safe summary and one corrective action. Keep the actual cause available through a local diagnostic view. Report interpreter version, selected contract, distribution version, role readiness and feature class. Avoid credentials, request query strings, local account names, full environment dumps and raw third-party tracebacks in forwarded notebooks. Run IDs and output evidence start only when their owners exist.

## 6. Implementation order and release acceptance

| ID | Step | Change | Evidence required to finish |
|---|---|---|---|
| M1 | 0. Characterize | Save the eight reference hashes, expected goals and coverage. Add tests for an empty working directory, a name-based install, a missing explicitly selected local archive and an unknown host. | Reproduce and classify failures before changing the template. Use synthetic paths and clean output. |
| M2 | 1. Prepare runtimes | Set the next Python floor, publish a per-task capability manifest and an administrator test for the actual kernel. Prepare side-by-side environments. | Install from an approved index or image without a nearby wheel. Compare module origins, selected dependencies, loaded package and an exact build assertion where required. |
| M3 | 2. Establish policy | Add the host-policy merge at the shared runtime entry. Make managed and direct clients use it. | Prove local-only and routed-only invariants with absent, conflicting, stale and explicit bindings. No publisher request during capability discovery. |
| M4 | 3. Centralize behavior | Extract lifecycle, feature checks, diagnostics and presentation under the SDK. Keep the existing execution and data-store owners. | Same goals, selection, successful outputs, failure causes and coverage through direct and notebook calls. |
| M5 | 4. Generate clients | Use one settings source and bootstrap, including the regional variant. Remove installer paths and user-editable installation switches from standard clients. | Forward one file to a new directory. No neighboring files, undocumented settings or package-manager calls on a prepared kernel. |
| M6 | 5. Separate distribution | Publish clean notebooks as individual assets. Keep qualified software and optional offline archives on the operator channel. | The final user bytes are the ones tested. No downstream text substitutions. A change to generated bytes requires retesting. |
| M7 | 6. Validate and promote | Run the matrix below, record exceptions by scope, then promote the new kernel and client set together. | Reproduce after a restart. Demonstrate rollback with a previous kernel and a separate data-root backup. |

### 6.1 Ownership of changes

Extend the existing generator and task catalog instead of adding task-local installers. Put pre-import constants and rendering templates in the generator. Resolve policy in `core/runtime/configuration.py` and `core/runtime/policy.py`, dependency evidence in `core/runtime/dependencies.py` and task projections in `sdk/analytical/catalog.py`. Use `sdk/notebook.py` as the public facade, with typed internal request, admission, session, diagnostics and presentation components. Keep the existing space owner in `sdk/space/session.py`. Put release artifacts in the packaging workflow and gate them in `scripts/release_qualification.py`. A generated notebook should be replaceable by a headless client using the same SDK request and the same result evidence.

### 6.2 Tests that expose packaging errors

The current installed example harness (`scripts/installed_examples_smoke.py`), generated-client fixtures (`tests/integration/notebook_tasks/test_build_analytical_notebooks.py L245–290`) and local qualification (`scripts/local_release_check.py L83–106`) provide useful controlled evidence. The fixtures explicitly set `IN_COLAB=False`, override settings and execute cells with Python. The installed tests run after test dependencies are added. This leaves real kernel discovery, individual minimal packages, hosted installation, frontend links and a forwarded standalone file as separate obligations.

Run an **unaltered client test before installing the test extra**. Keep the harness outside the target environment. Launch a real ipykernel from the target interpreter and pass a notebook with no stored outputs through it. Test the final files from the actual distribution location. Provide approved input fixtures through the documented intake mechanism. Compare controlled publisher responses at the transport boundary. A test that must edit hidden variables to succeed is a developer scenario. It does not cover forwarding.

| ID | Case | Expected observation |
|---|---|---|
| A1 | Managed Python 3.11 and 3.12, normal index install, cold and warm runs | Unchanged notebook works with no adjacent files and no installer calls. Warm runs make no duplicate writes. |
| A2 | Python 3.10, wrong kernel, shadowed module, missing dependency, broken native reader, unsupported API | One correct diagnostic for each. No fabricated run or stale download. A valid local-only alternative is visible when applicable. |
| A3 | Change cwd, rename the notebook, path with spaces and non-ASCII text, read-only notebook directory | Same resolved data root unless the user changes it. No packaging search in the working directory. |
| A4 | Unknown host, local kernel bound to a hosted frontend, hosted package present in local Jupyter | No implicit network installation. The chosen policy remains observable. |
| A5 | Clean hosted VM and repeat in the same VM | One approved provisioning path when needed. No repeated install. The browser receives a file or a recoverable offer. Temporary storage is called out. |
| A6 | Unsupported Git access, missing registry or unavailable system extractor | Accurate failure stage. ZIP and direct DBF remain usable when the goal permits them. |
| A7 | No outbound traffic permitted | Deny DNS, socket connection, package-manager and remote discovery attempts independently. Reopen local results. Test with no network factory. |
| A8 | Forced route and zero, one or two factories | Missing, admitted or conflict as appropriate. Direct transport count remains zero, including after an error and across buffered and streamed reads. |
| A9 | Interrupted execution, changed parameters, second client, expired ZIP | No stale success, no leftover writer blocking the next job, no transport ZIP in the data tree. Recreate an offer from verified refs. |
| A10 | Each task, both supported distribution routes | Exact client hashes, two runs, verified reopening, coverage and intended primary outputs. Verify companions, byte identity and transfer membership separately. |

Preserve strict release tests for wheel and source distribution. Add name-based runtime checks as a separate assertion with its own proof. Test exact approval records at provisioning time and the installed build at execution time. Do not turn a missing archive hash into a positive exact-archive result. Run both a minimal per-task environment and the complete analytical environment. Use `pip check` [E7] as one check on installed requirements, alongside actual imports, extra selection and behavioral probes.

The release decision should state its scope explicitly. A local simulation does not establish that a given hosted VM accepted Git, a real publisher served a workbook or a browser saved a download. Retain the previous kernel and client set until both runtime families pass. Use IPython kernel registration [E8] and the Jupyter kernel specification [E9] to give users one clear default while administrators keep a rollback option.

**Completion criterion.** A user receives one notebook, runs it in a prepared Jupyter kernel or an eligible fresh Colab runtime and obtains a verified result or one actionable explanation. Moving the notebook does not alter software selection, data ownership, network guarantees or publication semantics.

## 7. External specifications and platform behavior

The following references support the specific runtime and packaging conclusions in sections 1–6.

* **E1** [direct URL specification](https://packaging.python.org/en/latest/specifications/direct-url/) — A distribution installed by name and version should lack direct URL metadata. This is why a working index install must have an admission path independent of archive provenance.
* **E2** [pip VCS support](https://pip.pypa.io/en/stable/topics/vcs-support/) — VCS installation depends on a working VCS executable and supports immutable commit references. A full revision is appropriate for a bounded source fallback.
* **E3** [Colab FAQ](https://research.google.com/colaboratory/faq.html) — Sharing a notebook shares cells and saved outputs. Files and libraries on a private, temporary virtual machine are outside that transfer.
* **E4** [compatibility tags](https://packaging.python.org/en/latest/specifications/platform-compatibility-tags/) — Interpreter, ABI and platform tags jointly determine which built distributions an interpreter can accept.
* **E5** [version specifiers](https://packaging.python.org/en/latest/specifications/version-specifiers/) — Requirement operators express version matching. Numerical closeness is insufficient to admit a dependency.
* **E6** [importlib.metadata](https://docs.python.org/3/library/importlib.metadata.html) — Distribution information, import package names and entry points have distinct roles when inspecting an active interpreter.
* **E7** [pip check](https://pip.pypa.io/en/stable/cli/pip_check/) — This command checks installed package dependencies. It cannot certify reader behavior or a browser download.
* **E8** [IPython kernel registration](https://ipython.readthedocs.io/en/stable/install/kernel_install.html) — An environment can register its own interpreter with a distinct display name in a Jupyter installation.
* **E9** [Jupyter kernel specification](https://jupyter-client.readthedocs.io/en/stable/kernels.html) — The kernel definition selects a process launch command and may supply environment values. This supports a centrally provisioned default.
