# RESE-011. Execution environments and resource placement

**Assessment** 29 December 2026 · **Stratbox main examined** `470fb822ae11ffb415f4f4b3f8ce144c2a34f534` · **Scope** Statistical work, source delivery, workspace lifetime, publication, transfer and recovery

**Recommendation for review.** Start with a process and the smallest verified input that answers the question. For each result or unfinished action that must survive, identify its owner and how a fresh session can verify it. For a recurring four-book release, keep working state private to one writer, designate the exact set in one conditional decision and let a second reader verify that set independently. Add an unattended executor only when a named party must finish work after the initiating process disappears. This is a proposed division of responsibility. The experiments below qualify individual functions of the public core.

**Observed.** Two writable copies of a closed space returned 206 and 208 under the same space identifier and member key. A transfer remained confirmed after a recipient byte changed. In a separate workbook experiment, all four member checks passed after a wrong book and its expected digest changed together. Recomputing one number caught the error. Conversely, in two actual public editions only the national book changed and all 14,042 positions of the original series agreed. The decision a successor needs is which evidence remains valid for the specific use, including who can still act.

## Contents

1. **What has to survive** separates the decisions and shows where their evidence lives.
2. **Seven operating profiles** place each obligation on the least demanding viable host.
3. **Which code is running** tests source ZIPs, resources, imports, kernels and optional requirements.
4. **What opening a space actually reads** follows one request through local and shared intake.
5. **How a copy becomes a different history** tests revisions, detached records and competing writers.
6. **A four-book handover** follows two synthetic editions from an input workbook to a fresh reader.
7. **How to designate a set** compares stable names, a current pointer, Git and managed publication.
8. **What survived a real workbook change** checks two national editions, their regional counterparts and one series.
9. **Who can finish an interrupted action** separates clients, executors, delivery, notification and restoration.
10. **How to change one component** defines portable evidence and criteria for adding or retiring services.
11. **How to qualify a host** gives a bounded site protocol, repeatable test selections and open decisions.
12. **Findings for synthesis** identifies the decision each result can support.
13. **External evidence** limits each platform claim to its documented scope.

## 1. What has to survive

### 1.1 Ask what the next person must be able to do

An analyst can calculate a quarter in memory. Someone who needs to quote it tomorrow must be able to locate the selected value and its meaning. A second analyst challenged about a correction needs the operands that were eligible at the earlier cutoff. Someone finishing a delivery needs the original intent and evidence at the destination. Keeping the largest available directory can still leave that last person without an answer.

| Code | Decision and accountable role | Minimum state that crosses a process boundary | What can expire |
|---|---|---|---|
| R1 | Client asks for a use, period and result | For asynchronous work, a submission key, request meaning and a way to ask for status | Window, selection widgets, connection |
| R2 | Executor admits the specific calculation | Exact inputs or a reproducible selection, loaded implementation, method, attempt and outcome if future verification is promised | Interpreter objects, threads, uncommitted intermediates |
| R3 | Resource provider performs an operation | Resource identity, scope, operation, conditions, observation or receipt and time | Session handles, open streams, temporary grants |
| R4 | Workspace owner coordinates one working history | Catalog, pinned revisions, definitions, run evidence, any pending work and the rules for excluding another writer | Rebuildable indexes, scratch and disposable views where independently regenerable |
| R5 | Storage owner retains identified objects | Contents or retrievable immutable references, digest, retention term and availability checks | Display alias, mount point, physical replica |
| R6 | Release authority accepts an edition for a purpose | Expected membership, actual identities, cutoff, limitations, audience, predecessor and recorded decision | The publisher's client and build directory |
| R7 | Recipient establishes present usability | Exact edition, independently obtained expectation, observed bytes, applicable controls and time of reading | Sender's session and its progress display |

**Proposed placement.** These roles can share one process. Separating them becomes useful where one can fail or change independently. A notebook can host R1 and R2 while R3 reaches a shared resource, R4 stays local, R5 retains selected files and R6 belongs to a different reviewer.

```mermaid
flowchart TD
    C["Client"] -->|request key and scope| X["Executor"]
    X -->|exact selection and run| W["Private workspace"]
    X -->|admitted action| P["Resource provider"]
    P -->|conditional write| S["Retained objects"]
    W -->|candidate and checks| A["Release authority"]
    A -->|decision and exact members| D["Release history"]
    D -->|resolve once| R["Independent reader"]
    S -->|read by identity| R
    P -->|effect evidence| W
```

### 1.2 Three questions for every restart

**1.2.1 Meaning.** Is the same statement still supported? Compare subject, population, dates, scale, value status, method, source revision, knowledge cutoff and intended use. A matching workbook hash fixes a representation. A matched value can survive a rendering change. Neither observation alone identifies the original decision.

**1.2.2 Authority.** Which history decides what is current? An immutable edition can remain readable after replacement or withdrawal. A reader can inspect it without acquiring a right to continue its delivery. A copied database can answer historical questions while another history remains authoritative.

**1.2.3 Effects.** Was this particular external action completed, and can the recipient still use the result? A lost response leaves the first question open. A confirmed old receipt can leave the second open. The safest small design records those answers separately, with an explicit unknown when the evidence ends.

### 1.3 Existing boundaries and how to interpret the experiments

In `sdk/profile.py`, `LocalProfile` binds a catalog snapshot and codecs to an `OperatingProfile` and exposes a `StrategyBox` client. The profile owns durable evidence, source state, effect and notification state, and selected storage providers. `DataSpace` coordinates a data root, its own catalog, receipts and projections. `sdk.economic_marts` can work directly from a plain records directory. The explicit transfer journal has another location. A product token, a shared directory manifest and a notebook's saved run are three different records. No experiment assumes they form a single transaction.

Sections 3–9 report new local experiments unless explicitly marked otherwise. “By inspection” identifies a code path. “Test” refers to a named assertion reached in a repository test. A simulated host supplies only the named behavior. Section 8 identifies actual archived observations. Recommendations concern design and require separate adoption. All injected failures, publication races and channel calls were confined to disposable local resources.

## 2. Seven operating profiles

### 2.1 Minimum capabilities and honest limits

| Code | Profile and smallest useful setup | What the user can do | First boundary to verify and fallback |
|---|---|---|---|
| P1 | Local Python, supplied file, package with its resources, appropriate reader | Inspect one value or calculate from supplied observations. Supply writable scratch only where the route needs it | Check the selected file and dependencies. Keep a plain input folder separate from managed initialization. Save inputs and rule if later replay matters |
| P2 | Temporary cloud notebook, compatible kernel and a means of export | Explore a table, render and take away a selected result | Establish which filesystem survives runtime loss. Export and independently open the result before expiry. A saved notebook cannot stand in for its files [E2] |
| P3 | Restricted Jupyter, admitted source tree and active kernel, permitted input or retained edition | Reopen locally, recalculate offline, or fetch only through separately admitted routes | Verify the actual import, feature requirements, publisher access and storage access separately. Preserve the last usable edition if refresh fails |
| P4 | Store with history, one retained tree per edition and an authorized decision over the current reference | Keep familiar names while resolving old and current sets | Pin one revision for all reads. Test retention and stale updates. If these fail, retain immutable directories and serialize acceptance |
| P5 | Shared files, private working roots, independent reader and one designated publisher | Many analysts prepare candidates, one releases a set, readers check the same edition | Verify exclusive creation, readback and authority across clients. If replacement is unsafe, use separate editions and one controlled decision |
| P6 | Long-lived executor, durable admission, job owner, status, cancellation, retained effect evidence | Finish or account for a job after the user leaves | Lose the submit response and restart the worker. If a job cannot be resolved, keep supervision and restrict unattended effects |
| P7 | Desktop, remote or mobile client with a compatible request and result interface | Inspect a value, submit work or obtain an approved member, according to grants | Negotiate features, recover by request key after disconnect and recheck access on return. A viewer can remain read-only when execution is unavailable |

P1, parts of P3 and the local mechanisms underlying P4–P5 were exercised. P2's expiry is a deployment constraint. The tested kernel and simulated resource providers cover only parts of P2–P5. P6 and P7 are proposed host contracts. No hosted notebook service, multi-host filesystem, production scheduler, desktop application or mobile application was qualified.

### 2.2 The smallest useful route

For a supplied pair of comparable observations, the two-row computation in §6 needs neither a data root nor an HTTP provider. A retained input plus an offline command can serve the next analyst without a job service. A release to other people introduces a separate decision even if the workbook calculation stays identical. A recurring deadline can require an independent worker even for a single small file. Data volume alone fails to separate these cases.

## 3. Which code is running

### 3.1 A transfer envelope that worked

**Local reproduction.** Use a clean extraction outside the checkout. The measured interpreter was CPython 3.12.16 on Linux. `pyproject.toml` declares Python 3.11 or later and no unconditional dependencies. The following selection contains the public package and project metadata. Use the clean notebook archive separately. Resolve both from the same reviewed checkout.

```sh
git archive --format=zip --prefix=stratbox/ -o "$scratch/core.zip" HEAD src/stratbox pyproject.toml
git show HEAD:examples/notebooks/Stratbox_Notebooks_26.1223.zip > "$scratch/notebooks.zip"
```

Here `$scratch` is an existing empty temporary directory outside the project. Extract both archives there. The extracted core contained 1,970 files totaling 10,218,142 bytes. The eight notebook files matched their adjacent templates byte for byte. No third-party libraries were packaged. This is a sufficient source envelope for the tested routes. A build from project metadata, a complete development checkout and every optional task have different requirements.

**Direct control.** Start `python -I -B -S` and insert the absolute extracted `stratbox/src` into `sys.path`. Prepare `encoded(fixture(count=2))` from `tests/domains_target/fns/fixtures.py` separately. In `DataSpace.open(root, mode="offline")` put those bytes into `incoming("fns.sme") / "manual.json"` and run `scenario.series.refresh` with `target="fns.sme", product=True`. Delete the manual input in this disposable copy. In a second isolated process reopen the same root and supply `issue="2026-11-10"`. Both returned 21 counter rows, national total 202 from 101 + 101, identical counter and product bytes. Hooks for `socket.connect` and `socket.getaddrinfo` observed zero calls. The fixture establishes an offline calculation and a partial product, with no live source or population coverage claim.

| Code | Change in a fresh extraction | Observed first useful distinction |
|---|---|---|
| Z1 | Full package | `shared.build.implementation_identity()` returned an identity. `read_territories().units` contained 20 entries |
| Z2 | Keep all 1,887 Python files and project metadata only | Import and identity succeeded. Reading geography stopped at `reference.manifest_missing` |
| Z3 | Remove only `territories.csv`, preserve its manifest | Identity failed at `build.reference_integrity_mismatch` |
| Z4 | Remove only `pyproject.toml` | Same implementation identity and 20 territory entries. `sdk.notebook_requirements.source_project()` reported `invalid_source_metadata` |
| Z5 | Remove only `form101.csv` | Changed identity, geography still worked. That calculation was outside the probe |

`implementation_identity` walks selected package files and checks reference manifests it finds. A missing entire reference family can remove the very declaration that would trigger its checks. Project metadata is outside that walk. Compare the extraction against an independently approved inventory and require a first consumer for each necessary resource. An arbitrary new digest cannot establish completeness.

### 3.2 Source placement and interface negotiation

Create the neutral regular package `stratbox_sample` with an empty initializer, `data.txt` containing `160` and the following `_stratbox_runtime.py`. This exercises the public extension convention.

```python
from importlib.resources import files
from stratbox.extensions import Providers

def activate():
    assert files(__package__).joinpath("data.txt").read_text() == "160"

def create_providers():
    return Providers(http=None)
```

Place it first under `stratbox-sample/src` beside the core project, then under `stratbox/src` in a separate clean process. After importing the intended core, call `extensions.activate_sources(require_host=True)` and `extensions.discover_provider_factory().load()()`. Both reported one package, the same package digest and a disabled HTTP role. Editing the resource to 120 and reactivating in the same process was refused. Two copies at once were rejected before importing the package. `require_interface(2, ("http", "directory"))` passed. Generation 1 and an unknown capability failed separately. Interface availability says nothing about a particular endpoint.

**Choice.** Independent distribution preserves separate ownership. Colocation saves a search and placement decision at deployment if the selected package and resources remain exactly the same. Keep a single unambiguous active copy and record its identity independently. Neither layout justifies coupling the statistical method to resource selection.

### 3.3 A fresh extraction and a running kernel can disagree

Use the extracted Frank RG notebook with `STRATBOX_LAUNCH=local`, `STRATBOX_HOME` pointing to the project, `STRATBOX_DATA_ROOT` to an empty existing directory and `STRATBOX_HOST_POLICY=offline`. Run the first four code cells in order in one namespace, setting `PREFLIGHT_ONLY=True` after the first. Keep the network hooks from §3.1. Use packaging 26.4 for this notebook check. It requires more than the standard-library control in §3.1.

| Code | Intervention and independent expectation | Observed result and decision boundary |
|---|---|---|
| K1 | Fresh extraction, packaging 26.4, no Git metadata. Expect a local review only | Cell 2 reported `INSTALL_VERIFIED=True` and `revision_verified=False`. Cell 3 reported a ready workspace. Cell 4 identified 14 missing inputs and unavailable HTTP. Review created the local lock, catalog, space identity and route registry |
| K2 | Append a comment to the package initializer after cell 2 and before review | Review stopped before data files appeared. `NotebookClient.review` uses its check and the signature captured by `sdk.notebook_source.open_source` |
| K3 | Import the clean package before the first binding. Then append `TEST_NEW_BUILD = 1` to its initializer without changing the version. Run cells 1–2. Compare with a fresh process on the changed files | Both bindings reported the same build identity. `getattr(stratbox, "TEST_NEW_BUILD", None)` returned `None` in the warm interpreter and 1 in the fresh one |
| K4 | In an isolated process change only the loaded `xlsxwriter.__version__` from 3.3.5 to 3.2.5 after a successful requirements check | `inspect_requirements(("notebooks", "excel"))` gave `loaded_version_mismatch` and a restart action despite both values satisfying the minimum. This simulated metadata drift only |
| K5 | With packaging available and the HTTP libraries absent call `inspect_task("cbr_originals")`, then separately use `local=True` and `reopen=True` | The update path found two missing distributions. The two narrower checks required only packaging and passed. Actual parsing or successful access requires its own test |

**Earliest disagreement in K3.** Python can return an already imported module from its cache [E3]. `sdk.notebook_client._installed_build` examines origin and package identity. The identity function reads the files currently present. Local rechecking detects subsequent changes relative to the initial binding. It cannot reconstruct the bytes that supplied an earlier import. A clean process repeated K3 with the new marker present. Two successive processes using `InProcessKernelManager` reproduced the difference. This demonstrates inconsistent provenance, without claiming a difference in calculated values.

**Operational consequence.** Extract to an immutable location, verify the expected package and metadata before import, then bind from a fresh interpreter. Record template, selected checkout if verified, actual loaded origin and dependencies as different facts. A resolver change merits a new binding. A Git-backed startup additionally checks the exact commit, tracked files and local changes in `notebook_source._verify`. A ZIP copied from the same commit needs independent attribution. The template's own revision cannot provide it.

## 4. What opening a space actually reads

### 4.1 The first resource request may precede the user's selection

**Local control.** In a cleanly closed root with the history from §5 and an additional opaque KEP workbook marker, count named Python audit events under the root. `DataSpace.open(root, mode="offline", create=False)` opened the lock, connected to the catalog and read the space and route files. Resolving the marker added zero observed file opens. Reading it added one. Preparing the FNS task added zero. This counts `open` and `sqlite3.connect` events with paths, excluding internal database I/O. It measures no workbook parsing.

**Shared experiment.** Back `SharedRoot` with the local `Files` double in `tests/integration/test_shared_location.py`. Wrap `listdir` and `open_read` with counters. Use a manual writer and two separately sealed synthetic captures, first `rosstat.short_term_indicators` for January 2025 using `synthetic_kep2_bytes()` and then `fns.sme` for 10 November 2026 using §3.1. Wrap each captured reference in a successful `SpaceResult` as in the shared-location fixture solely to test transport. For readers use `publication="never"`. Count calls up to the return of `DataSpace.open(location, mode="offline")`, then request just the first issue by `space.read(space.resolve(target, issue="2025-01"))`.

| Code | Reader setup | Listings | Manifest opens | Body opens before request | Result for the requested workbook |
|---|---|---:|---:|---:|---|
| I1 | Cold default | 1 | 2 | 2 | 14,635 bytes, zero further remote reads |
| I2 | Reopen I1's cache | 1 | 2 | 0 | Same local bytes |
| I3 | Cold `location.for_task("kep2")` | 1 | 2 | 1 | Same local bytes |
| I4 | Cold `intake=False` | 0 | 0 | 0 | File absent locally |
| I5 | Cold `roles=("wiki",)` | 1 | 2 | 2 | Same local bytes. Roles restrict publication |

The decision occurs in the space session constructor. With creation and intake enabled it calls `SharedRoot.refresh`. In `sdk/space/results/shared_index.py`, `restore` reads the release index and manifests. `_restore` filters source groups by collection and consults a local inventory before opening missing bodies. Publisher-offline policy still permits this directory traffic. A connection or root check can occur even when the counters show zero.

### 4.2 Three different consequences of damage

1. **I6. Unrelated payload.** Change the last byte of the SME object while keeping its size. A cold general opening stopped at `directory.payload_changed` before asking for the workbook. A cold task-scoped opening succeeded. An existing complete cache succeeded without body reads. After the failed general opening the reported import count was zero, yet opening its cache directly revealed one retained KEP issue and zero SME issues. Two manifests did not form one intake transaction.
2. **I7. Unrelated manifest.** Restore the body and append whitespace to its manifest without changing the manifest name. Both cold and warm task-scoped openings failed with `directory.manifest_changed`. Filtering payloads happens too late to isolate this failure. With an already populated cache, disabling intake or using `create=False` allowed the workbook read with no index or body reads in the probe.
3. **I8. Prior delivery.** Publish a small sample, change a destination byte without changing its size and ask the same shared publisher to verify it again. It stopped at `verify_prior` with `directory.remote_changed` and zero additional writes. A warm opening still served old local bytes. A new private state detected `directory.payload_changed`.

**Proposed policy.** Give the user a choice between reading a pinned local selection and deliberately refreshing it. A common verified index is attractive when cross-collection consistency is required. If a single source must remain available during damage elsewhere, separate the admission of the relevant manifest from scanning every release. A scoped index then needs its own completeness proof, including how it learns about replacements and withdrawals. Skipping verification of the very manifest being relied upon would defeat the purpose.

### 4.3 A check of access is evidence about one operation

By inspection, `core/runtime/access.py` and `grants.py` scope provider methods and mutations to a particular execution, resource and intent. A permanent credential or a successful list operation cannot substitute for that grant. This is a contract for trusted adapters in a process. Arbitrary Python code requires separate host isolation.

Use the same file double and the one-member `SharedTests.result` fixture. Call `check_access(write=True)` before each manual publication. It passed each time. Refusing `write_new` gave a rejected create with zero files. Allowing creation but refusing `open_read` gave an unknown result at `verify_write` with one payload and zero releases. Restoring read access and retrying the same result confirmed one release after two total writes, the payload and the manifest. With reads denied again, `releases()` could list one while `inventory(name)` failed. This single-writer fixture establishes neither replacement rights nor readability by a different principal.

## 5. How a copy becomes a different history

### 5.1 Repeating, reopening and continuing have different prerequisites

**Fixture.** Use the SME rows in §3.1. In process A call `space.run("scenario.series.refresh", target="fns.sme", issue="2026-11-10", material=encoded(rows), product=True)` three times offline. Repeat the first input, then start with a fresh fixture and add two to `cnt_total` and `cnt_ip_total` on the first and last rows and to `cnt_ip_micro` on the last row. The second regional contribution rises from 101 to 103. The independently expected totals are 202, 202 and 204. Save each run ID, table key, digest and snapshot. Close A before copying.

Three distinct runs used one visible counter CSV path and revisions 1, 1 and 2. In process B use `DataSpace.read_only(copy)`, `open_result(task, run_id)`, and `read` on each saved counter reference. Check the national rows with `csv.DictReader`. Use distinct copies for destructive controls.

| Code | State left for B | Observation | Strongest defensible statement |
|---|---|---|---|
| H1 | Empty managed root without supplied material | Offline request found no file | No input evidence |
| H2 | Only the visible originals | Recalculation returned 204 with the revised table digest and a fresh space. It assigned revision 1 again | The latest bytes support the result. The old run and earlier correction history are absent |
| H3 | Only visible records or only visible products | Opening either as an uninitialized managed root refused implicit adoption | A plain consumer may read files. Explicit import or suitable evidence is needed for managed use |
| H4 | Entire closed root, including control state and registry | B read 202, 202, 204 with matching keys and hashes. All observed file contents and modification times stayed fixed. `member` accepted the keys and rejected the alias | Both historical values and run associations survived |
| H5 | H4 without run receipts | Old runs could not open. Both keyed members remained readable and a new calculation gave 204 | Individual history can outlive run reconstruction |
| H6 | H4 without the registry | Verified read-only openings by run and member failed. A writable recalculation returned 204 | A later successful result cannot certify the earlier environment |

A second process holding the same local root for writing blocked both a new writer and the tested read-only opening. After killing the idle holder and waiting for exit, the earlier result opened. A prepared plan retained from a closed session failed with `space.binding_changed`. Repreparing the same request produced the same digest, a new binding and revision 2. This was an idle-owner test. Interruption inside a database write needs a separate recovery experiment.

### 5.2 The counterexample to identifying an object by space and key

Make two copies of H4. Open both writable, then submit fresh variants with increments of four and six relative to the initial fixture. Each writer legitimately advanced its own catalog. Both reported the same space identifier and the same member key ending in `r000003/b000001/counters/part-0001.csv`.

| Code | Read on each branch | Left | Right |
|---|---|---|---|
| H7 | Local value and first 12 hexadecimal characters of SHA-256 | 206, `d7078679cccc` | 208, `ff63746c53dd` |
| H8 | Resolve the other side's string key locally | 206 | 208 |
| H9 | Read using the other side's complete `FileRef` | Rejected | Rejected |
| H10 | Open the other run or inspect its snapshot | Run absent, snapshot unknown | Run absent, snapshot unknown |

`TransferReader.member` resolves a name in its catalog. `SpaceStore._require` checks a complete reference against local evidence. The two histories diverged after copying. Locking a single path cannot arbitrate between these roots. A reader needs a trusted selection of history plus the actual revision, full digest and applicable snapshot. Only the displayed digest prefixes are shortened here.

**Minimal reproduction.** Run this control from a disposable checkout with its root and `src` on the Python import path. The earlier process-to-process checks establish the surviving history. This smaller example isolates divergent local writers and one crossed read.

```python
from csv import DictReader
from io import StringIO
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory

from stratbox.sdk import DataSpace
from tests.domains_target.fns.fixtures import encoded, fixture

def submit(space, increment):
    rows = fixture(count=2)
    for i in (0, -1):
        for key in ("cnt_total", "cnt_ip_total"):
            rows[i][key] += increment
    rows[-1]["cnt_ip_micro"] += increment
    run = space.run("scenario.series.refresh", target="fns.sme",
                    issue="2026-11-10", material=encoded(rows), product=True)
    ref = run.table("counters")
    first = next(DictReader(StringIO(space.read(ref).decode("utf-8-sig"))))
    assert first["metric"] == "cnt_total" and int(first["value"]) == 202 + increment
    return ref

with TemporaryDirectory() as work:
    origin = Path(work) / "origin"
    with DataSpace.open(origin, mode="offline") as writer:
        for delta in (0, 0, 2):
            submit(writer, delta)
    left, right = (copytree(origin, Path(work) / name) for name in ("left", "right"))
    with DataSpace.open(left, mode="offline") as a, DataSpace.open(right, mode="offline") as b:
        x, y = submit(a, 4), submit(b, 6)
        assert x.space_id == y.space_id and x.key == y.key and x.sha256 != y.sha256
    with DataSpace.read_only(left) as reader:
        assert reader.member(y.key).sha256 == x.sha256
        try:
            reader.read(y)
        except ValueError as exc:
            assert "Unconfirmed data-space reference" in str(exc)
        else:
            raise AssertionError("Unexpected cross-history read")
```

**Migration rule for review.** Stop new admissions, settle or inventory pending effects, close and exclude the old writer, copy the closed state, verify past and current controls from the new root, then record which owner may advance it. Keep the old copy read-only. If both sides have advanced, preserve both and reconcile explicitly. Selecting the larger revision would tie in H7. A single authoritative service is worth considering when the host cannot enforce this handover.

### 5.3 A smaller portable object can be sufficient

Run the exact SME `R3` records goal from `test_durable_selected_group_has_independently_verified_descriptor` with `complete_sme()` and `retain=("records",)`. Export `space.offer(result.selection(("r", "group")))`. In another process combine the JSON descriptor with `data=csv_bytes`, take the descriptor's selection ID and `PROFILES["R3"]`, then call `verify_group`, `retain_records` and, after closing and reopening, `open_records` with that profile and selection.

The 533-byte table and 27,374-byte companion reproduced 44 typed rows with equal dataset identity and no retained originals. The national subtotal independently checked as 13,169 + 1,598 + 163 = 14,930. One appended byte failed with `records.pin_mismatch`. Requesting `purpose="universe"` failed with `records.ineligible_use`. Capturing just the CSV as records made its bytes readable while typed opening required a basis. For one tiny table the descriptor cost over 51 times the CSV size. Carry it when the next user needs the qualified operation. For inspection, explicitly offer the smaller, weaker object.

## 6. A four-book handover

### 6.1 Two independent ways to arrive at the control cell

**Synthetic fixture G.** An input workbook contains two issue observations in a `totals` sheet. Both accumulate from 1 January 2026 on the same definition and survey basis. Each row stores end date, amount, evidence anchor, scale, population and note. A separate `check` sheet contains a directly supplied quarterly observation in A1, a national register count in B1 and a zero in C1. These are designed controls in the public schemas. No statistical publisher supplied these synthetic values.

| Code | March 31, anchor a | June 30, anchor b | A1 in thousands of RUB | B1 count | Independent quarterly amount in RUB |
|---|---:|---:|---:|---:|---:|
| G1 | 100 | 260 | 160 | 500 | 160,000 |
| G2 | 100 | 270 | 170 | 520 | 170,000 |

The two editions are alternatives for the same dates. Each has scale 1,000 and population and note A on both rows. G2 changes the cumulative amount and a separate register count to exercise changes in all four files. The expected quarterly result is the difference of the two totals in base units. The independent reader uses the raw parents and compares against the numeric Excel cell. It never uses the production subtraction or the stored answer to obtain its expectation.

**Calculation path in the producer.** Construct two rows as below. Set `rows` to the two data rows of `totals`. This is a direct scientific function test with asserted complete inputs.

```python
from decimal import Decimal as D
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.datasets.calculations import calculate_flow
from stratbox.shared.data.datasets.models import SourceDataset

def operand(end, amount, anchor, scale, population, note):
    return dict(metric="investment", measure_kind="flow", basis="ytd",
                unit="RUB", scale=D(scale), subject="RU",
                subject_namespace="iso3166-1", perimeter=population,
                dimensions={}, definition_identity="investment",
                methodology_identity="survey", reference_identity="geo",
                value_status="reported", frequency="quarterly",
                period_kind="interval", period=("2026-01-01", end),
                value=D(amount), evidence_ref=anchor, footnote=note)

source = SourceDataset("fixture.investment", tuple(operand(*r) for r in rows),
                       assessment=Assessment("complete"))
quarter = calculate_flow({"observations": source},
                         {"semantic_profile": "scientific"}, {})["dataset"].rows[-1]
```

Both results had `value_status="derived"` and covered April 1 through June 30. A note-only change to B still yielded 160 on G1. Putting B in the typed perimeter separated the observations and produced `calculation.preceding_ytd_required`. Replacing just H1 by the string `"0.26"` at scale 1,000,000 produced the same diagnostic. The grouping precedes subtraction. The host cannot recover from these two failures by applying a single retry rule.

**Design implication.** Keep both original tokens. When the population is unchanged, normalize units before grouping. `0.26 × 1,000,000 − 100 × 1,000` gives 160,000 RUB. A changed population requires evidence about Q1 on the new basis. If the missing Q1 were 130 rather than 100, a half-year of 260 would imply 130 for Q2. Show both originals and withhold the comparable difference until that question is resolved. Converting units has no power to repair a population change.

**First consumer boundary.** In `actions/products/economic_marts/national.py`, `_observation` admits a reported numeric value or an eligible empty state. A quarterly row shaped for the national schema with the calculated status `derived` failed in `project` at the status check. Consequently the production rendering below uses the separately given direct A1 observation after testing equality to the calculation. The parent CSV and calculation remain separate evidence. A new genuinely derived series needs an admitted derived input retaining parents and method. Relabelling the calculation as reported would lose the very distinction under examination.

### 6.2 Exact route through the existing cascade

1. **G3. Intake.** In process A read the supplied workbook with openpyxl in values-only mode. Save the two rows with their header as `parents.csv` outside the records selection. Run §6.1 and compare with A1. Use a separate plain `records` directory. The input file stays outside this directory.
2. **G4. Selections.** Write `i.csv` using the sorted `national._REQUIRED` fields. Use `source_id=rosstat.short_term_indicators`, `issue_id=2026-06`, `metric=investment.absolute`, `subject=RU`, `subject_namespace=iso3166-1`, `frequency=quarterly`, interval 2026-04-01 through 2026-06-30, `basis=absolute`, `perimeter=russia_publisher_scope`, RUB, scale 1,000, A1 as value, `reported` and `check!A1` as evidence. For `legal.csv` use the six columns in `test_registered_cascade_offline_and_atomic` in their original order, with the country label and an empty code. Set active entities to B1, leave proceedings blank, set the liquidation counter to C1 and the commercial count to 401.
3. **G5. Binding.** Select the national CSV with its native schema and availability 12 July 2026. Select the register with target `fns.1yur`, schema `regional-archive.v1` and issue and availability 1 January 2020. These are synthetic coordinates. Include the SHA-256 of each file and the common workbook's `source_sha256`. Use `pin_records(records, entries, through="2026-06", as_of="2026-08-01")`, then `build_marts(snapshot)`. Block Python socket connections. Compare the records directory before and after.
4. **G6. Scope.** Require the same snapshot in both products. Save both audits and the two compressed regional evidence streams separately. Default `publish_marts` refused the incomplete result. A review-only call with `allow_partial=True` installed the four books into a new directory under `wiki`. The manifest in this experiment explicitly limits use to partial review. Removing the national member was refused even under that override.
5. **G7. Handoff.** A local receiver double takes the four books, their expected digests by name, edition ID, snapshot, permitted use and a digest map for the input, CSVs, selection, audits and evidence. Reopen and verify the four members. Persist a receipt binding the edition ID, manifest digest, review destination and `stored` level. End the producer normally for G1. For G2 force exit 47 after the receipt and before recording a sender response. This receipt is a test convention separate from the SDK journal in §9.
6. **G8. Independent reader.** Start process B with `python -I -B` in an empty directory using only the receiver tree, expected edition ID, Python standard library and openpyxl. Require exactly four expected names, compare fresh full hashes, check the receipt independently and match both audits to the snapshot and members. Verify the input and parent rows against the workbook. Check the two exact ends, January start by fixture definition, scale, common population and note. Locate the investment row and June date, then multiply the stored value by the displayed unit's factor of one billion and compare with the raw-parent difference.

The two G4 records have deliberately different economic dates. An edition fixes what was selected together. It need not make every series equally recent. In production the reviewer must state which periods are required for each series.

### 6.3 Which results were actually reproduced

Both full builds reported 898,275 missing regional positions and 3,485 missing national positions. The inputs intentionally cover a very small fraction of the full product. The output directories each contained four books. The selected CSV names and hashes were unchanged. In G1 `build_marts(snapshot, scenario="macro")` returned identical national workbook bytes. A second process given only G1's selected CSVs and entries, without the input workbook or earlier run directory, reproduced the snapshot, both audits and all four workbook hashes. That equality is measured for this interpreter and inputs. It cannot verify the claimed parent workbook when the reader lacks it.

| Code | Control at the receiver | Observation | Decision |
|---|---|---|---|
| G9 | G1, normal completion | Four matches. National quarterly AE8 was 0.00016 billion RUB. Independent result 160,000 RUB | Eligible for the stated review |
| G10 | G2, lost reply, no sender completion record | Four matches, matching receiver receipt, AE8 was 0.00017. Independent result 170,000 RUB | The stored obligation is met. No resend |
| G11 | Remove the receiver receipt in a separate G2 copy | All four files and 170,000 still verified | Present contents known. Authorship, historical handoff and any stronger acceptance remain unproved |
| G12 | Substitute one G1 book in G2, in turn for every role | Four of four variants failed with three matches, even with the earlier receipt still present | Quarantine the set and reconcile its history |
| G13 | Delete one member in turn | Four of four failed. Three files remained in each case | Keep the prior accepted edition available |

The G1 and G2 readers left their working directories empty. A books-only reader can inspect AE8, the heading and date. It lacks the two operands, the exception policy and the decision about current use. Notice how easily visual inspection could miss the difference. The integer number format rounds both small values to a displayed zero. Only the stored number was tested. No spreadsheet GUI was exercised.

### 6.4 When every supplied digest agrees

**G14. Rendering control.** Change the integer format to five decimals in the national workbook's `xl/styles.xml`. The national digest changed, the underlying AE8 value stayed 0.00016. An unchanged audit caused `Changed workbook`. Updating only its expected workbook digest allowed the four-book review copy. A visual change needs a new representation identity and display review. It does not by itself change the statistical inputs.

**G15. Coherent error.** Directly pairing the G1 national result with G2 regional data failed the evidence check. In a separate local negative control, keep G1 evidence and substitute the G2 national workbook while changing the G1 audit's expected national hash to match. The physical installation check accepted four files. The independent G1 inventory initially rejected the substitution. Recomputing the candidate inventory and test receipt from the same wrong package made all four hashes match. The parent's difference still yielded 160,000 while AE8 yielded 170,000. The separate arithmetic check failed.

This tests the scope of a caller-supplied consistency check. It makes no claim about defeating a trusted external approval. The release owner should retain an independent expectation and check material statistics before accepting the set. A digest produced alongside the object can be a useful transport check even when it cannot decide whether the right object was chosen.

### 6.5 The denominator for completeness belongs to the request

Use only the G1 register with `through="2019-12"`, `as_of="2020-02-01"` and the macro scenario. Vary only the liquidation observation from 7 to 0 to an empty field. The first two outputs each contained two country series and the second row's monthly E9 held 7 or 0. The zero counted once and retained 31 December 2019 as its latest date. The last output contained one country series and no coverage entry for the removed measure. All three reported `complete=True` and zero missing within their selected layouts.

`catalogue(tables, country_ids)` chooses country rows after resolving observations. For an exploratory request to show available indicators that result is useful. For a standing obligation to report two named series, only the first two outputs met it. Freeze required roles, series, dates and explicit exceptions before evaluating a replacement. A set of four valid filenames cannot define the statistical denominator.

## 7. How to designate a set

### 7.1 Four ways to publish the same four books

Use G1 and G2 with all four digests different. Call the two expected inventories A and B. The local Git experiment uses a disposable repository containing only synthetic outputs, never a remote ref. Separate the check of the candidate from the act that makes it current.

| Code | Mechanism and competing operation | Observation | Suitable boundary |
|---|---|---|---|
| P8 | Replace four stable files one at a time. Read before the first copy and after each copy | Five deterministic observations. One A, three mixed sets, one B. All four names existed throughout | Single supervised export with readers excluded for the interval, or a cache verified against a separate decision |
| P9 | Keep A and B in distinct directories. Each reader resolves one current file once. Replace that file from a sibling temporary path | The pinned reader still verified A. A new reader verified B. A stale second writer unconditionally wrote A back and won | One exclusive publisher, with old directories retained while readers need them |
| P10 | Store stable names and a manifest in one Git tree. Make two child commits of A. Both publishers expect A | First conditional update to B succeeded. The second update using A as the expected old object failed. Both A and B were readable by exact commit | A retained revision and a controlled current ref with authorization, retention and stale-update rejection |
| P11 | Managed product slot and immutable accepted editions | The two-writer ledger test committed one of two transitions from the same token. Generation and history count were both one | A product requiring durable transitions, withdrawal, reasons, explicit eligibility or delivery history |

P8 samples the distinct boundaries in one write order. It estimates no probability. With four independently chosen old or new versions, exactly two of 16 assignments are the intended homogeneous sets in this fixture. P9 separates atomic visibility of one name from conditional authority over that name [E4]. Neither local rename nor the reader's successful return establishes persistence after power loss.

**Reproduce P10.** Use `git init`, add each book to the index under its stable name and add the expected inventory. Write trees and commits with `git write-tree` and `git commit-tree`. Prepare two successors of the first commit and a third candidate missing one book. Verify each tree by reading `git show <commit>:<name>` for every expected member. Set a local test ref to the first commit. Call `git update-ref <ref> <second> <first>` and repeat with the competing successor and the same old ID [E5]. The stale update failed. A separate unguarded test ref could point to the incomplete commit, which failed member verification. The conditional update orders transitions. It has no knowledge of the required books. Retain the old commit through an explicit retention mechanism if history must outlive ref changes or cleanup.

### 7.2 Physical installation and acceptance have different owners

**By inspection and execution.** `sdk.economic_marts.publish_marts` checks names, snapshot, audits, evidence, layout, completeness policy and workbook digests. It stages and rereads bytes beside the destination, then renames a directory to a new name. Repeating against an existing edition is refused. It offers no current-slot selection. Two separate new directories can both exist and still leave a reader without a decision.

In `core/storage/evidence/products.py`, `_commit_product_transition` checks an earlier matching intent, the expected token and the edition, then protects the transition at commit. `test_publication_ledger.py` exercised exact replay, same-ID disagreement, two simultaneous writers and competing replacement and withdrawal. Those races used threads on a common in-memory store. They do not establish distributed exclusion. The product lifecycle tests separately exercised historical withdrawal and replacement. The delivery tests preserved a confirmed prefix on conflict without emitting a completion marker. A materialized product manifest in `core/publication/releases.py` is a physical mirror of an exact edition.

**Proposed choice.** Prefer P9 with one accountable publisher when humans need simple files. Choose P10 where the existing store already retains exact revisions and can guard promotion. Choose P11 for governed products whose transition history has independent value. Mapping the four economic books, coverage policy and reviewer decision into that managed contract remains integration work. The P11 test used managed sample editions. It proves no automatic promotion from `publish_marts`. If both a slot and a readable alias exist, name a single authority and treat lag in the other as a projection problem.

## 8. What survived a real workbook change

### 8.1 A legitimate change to one book

**Independent archive check.** The public Tabularium economic release through November 2026 offered a useful counterexample to G12. Compare the four economic roles immediately before the national appendix merge and in the published tree observed on 29 December 2026. Only the national workbook differed in that comparison. The appendix input is separate from the four output roles. The base national file contained 137,440 bytes, SHA-256 beginning `d96dc8aaf5d8`. The extended one contained 208,165 bytes beginning `fb13f806b0e0`. These measurements identify the sample without relying on a mutable current alias.

Using openpyxl in read-only, values-only mode, read the three national frequency sheets. Use row 6 from column E for the date axis. On rows from 7, exclude section and navigation rows. Match each original indicator by label, agency and unit only when that triple is unique in both books. Assert date equality before comparing every stored value including blanks. Separately select total outstanding loans to legal entities and individual entrepreneurs. Compare national row 60 in the base and 97 in the extended book to the country row 7 of the first regional measure sheet, matching dates from column C. Ignore trailing columns only after checking that the date and value cells there are empty. This mattered for six trailing columns in the annual regional book.

| Code | Axis | Dates | Original series × dates | Nonempty | Equal including blanks | Equal country loan positions |
|---|---|---:|---:|---:|---:|---:|
| A1 | Month | 84 | 9,912 | 9,060 | 9,912 | 84 |
| A2 | Quarter | 28 | 3,304 | 3,068 | 3,304 | 28 |
| A3 | Year | 7 | 826 | 710 | 826 | 7 |
| A4 | All three | 119 | 14,042 | 12,838 | 14,042 | 119 |

All 118 original series per sheet matched uniquely. Of these, 84 moved rows on each sheet. The extended layout had 163 indicator rows with only 153 distinct label, agency and unit triples. Ten triples repeated. Adding the section distinguished all 163 in this sample. For continued use, preserve a stable indicator identifier and an edition-specific mapping. A section title itself can change.

The loan series ended at 92,279.481 billion RUB in October 2026 followed by a November blank on the monthly axis. Its September quarter-end was 91,110.656 and its last annual point was 84,950.836 for December 2025. All three comparisons included the actual last date, even where empty. The agreement tests transfer and layout, with shared possible source errors. The 1,204 empty positions in A4 mix structurally inapplicable and missing cells. They cannot be treated as 1,204 missing obligations.

### 8.2 A direct check against archived inputs

Take the March through August 2026 national short-term indicator CSV issues. Select only `investment.absolute` at quarterly frequency for Q1 and Q2 of 2026. Preserve each header and both rows including blank statuses. The original issue digests begin `9cd24576d8d4`, `2d45c3686eaa`, `bc484dcccdaa`, `7d40520d60e0`, `80079ca36501` and `8faad55e8618` in order. These are native intervals. Subtracting the first quarter from the second would change their meaning.

For a controlled projection, pin successive prefixes ending in June, July and August. Use `through="2026-11"` and `as_of="2026-12-24"`. Assign the same test availability date of 24 December to each extracted slice. This deliberately isolates issue selection from actual historical availability. Call `build_marts(..., scenario="macro")` and read the quarter sheet by dates.

| Code | Issues included | Rows | Q1 in billion RUB | Q2 in billion RUB | Projection complete |
|---|---|---:|---:|---:|---|
| A5 | March–June | 8 | 6,634.6 | Blank | No |
| A6 | March–July | 10 | 6,634.6 | 9,586 | No |
| A7 | March–August | 12 | 6,634.6 | 9,586 | No |

The March slice had two blanks. Q1 was reported in April. June still had a blank Q2. Both July and August reported 9,586 at scale one billion. The last two controls agree with the stored Q1 and Q2 cells in both national books. These controlled cuts cannot date the first day an analyst could know Q2. That requires observed availability and a stated knowledge policy.

**Limit.** These are new direct checks of archived records and published spreadsheets. The earlier full-corpus replay is distinct from this comparison. This study did not repeat the entire assembly, verify the added appendix values against publishers, or observe a real receiving principal accept a release. The evidence supports member reuse when an edition explicitly includes unchanged members. It supplies no permission to combine whatever files happen to be present.

## 9. Who can finish an interrupted action

### 9.1 Disconnect and process death

In a local in-process kernel inside a child Python process, start a background thread waiting on a file barrier. Stop the client's channels, release the barrier and let the thread read the territory reference. A newly connected client observed both the variable and a file containing 20. Start a second cell that writes a pending marker and waits before its second write. Terminate the process at the marker. A fresh process saw the first file, no second write and no previous variable. This used ipykernel 7.4.0 and jupyter_client 8.10.0. Ordinary TCP and IPC kernels could not bind in the test environment. JupyterLab documents the distinction between closing a document and shutting down a kernel [E1]. A service enforcing expiration presents another boundary [E2].

**Separate-process control.** Launch the client and worker as independent subprocesses under a test parent. The client signals intent and waits. The worker performs the actual transfer in §9.2. The parent stops one process at a known write boundary while the other stays alive. This arrangement tests the consequences of independent ownership. It does not imply that closing a particular notebook automatically creates a worker.

### 9.2 Recovery by the original transfer intent

Create three one-byte originals for `fns.sme`, 10 January, February and March 2026 with bodies `1`, `2` and `3`. The captures are opaque transport inputs. Start `DataSpace.read_only(root)`, call `space.offer("originals", operation="operation.delivery.files", scratch=scratch)`, then `lease.plan_send(destination, target="set", level="stored", journal=journal, attempt_id="a")` and `lease.send` with that plan and journal.

Use the local recipient pattern from `tests/integration/space/test_transfer_restart.py`. Set `atomic_batch=False`. Require an absent precondition, create exclusively, close the member, store the exact intent by effect ID and stop before returning the answer for ordinal 1. Lookup reconstructs the recorded intent, rereads the bytes and returns `HandoffEvidence` for the observed coverage digest, size and level. The plan in `sdk/space/results/transfer_journal.py` binds the space, selection, proof, package, target, resource scope and conditions. It contains neither a portable writer grant nor the payload.

| Code | Change at the barrier or after recovery | Evidence after the change | Correct next owner and action |
|---|---|---|---|
| F1 | Close the client, allow the worker to proceed | Worker completed three stored members. Normal exit left no scratch payload | Another client can show the result if it can query the worker's durable record |
| F2 | Kill the worker with client still live | Two files and one scratch payload remained. No final result | Executor owner settles the recorded attempt. The client cannot infer failure of both writes |
| F3 | Add April after F2. Load `transfer_plan` from the old journal | Three original members remained. Changing destination scope refused the plan | Keep the old selection and the original effect boundary |
| F4 | Reconcile ordinal 1 on behalf of a lookup-only operator | One lookup confirmed the second member, zero sends. A subsequent resume with writes denied was rejected with two confirmed | Reader reports the confirmed prefix. An authorized replacement can finish the third |
| F5 | Give a replacement executor the same admitted scope and permission to finish | It wrote only ordinal 2 and reported three confirmed at `stored` | Keep that receipt. Do not start a fresh three-member transfer |
| F6 | Hide the sender journal in a separate F2 repetition | Plan loading failed before lookup or send | Inspect independent recipient evidence if available. The tested SDK cannot resume the missing attempt from files alone |
| F7 | Change the first received byte after confirmation, keeping size | Both resume and reconciliation still reported confirmation with zero lookup or send. A fresh digest disagreed | Recipient flags present damage. The original operator preserves past evidence and requests a distinct repair decision |

**Why F7 differs from I8.** In `sdk/space/results/handoff.py`, `_recover` looks up an unknown occurrence. A previously confirmed one is checked against its recorded intent. The separate `SharedRoot` publication path verifies earlier destination content on retry. One answers whether the transfer was settled. The other can also discover later drift. Repeating an earlier confirmation is insufficient evidence of present availability.

**Identity condition.** F4 and F5 use an explicit test policy that varies the caller's write permission behind one stable destination scope. This models delegation by a continuing owner. It does not authorize assuming another principal's identity. The public shared-directory contract changes `scope_id` when the effective resource, profile or principal changes. In that case the replacement needs the original authorized owner to reconcile or a separately approved handover with new preconditions. Copying a journal supplies neither. A read-only source view also leaves an independent writable recipient and journal possible.

### 9.3 Cancellation, publication, delivery and notice can end differently

| Code | Reached test boundary | Observed outcome | Implication |
|---|---|---|---|
| F8 | `test_cancellation_respects_publication_reservation_and_preserves_committed_fact` before effect and after commit | Both calls reported cancellation. Slot generation was 0 or 1 respectively. The latter preserved the confirmed effect | Query the transition before promising that a cancellation prevented publication |
| F9 | `test_process_exit_preserves_pending_publication_and_reconciles_exact_commit` on both sides of commit | Recovery started uncertain. Exact positive evidence confirmed the committed case. Without it the outcome stayed unknown. No new commit call | An empty response cannot authorize blind replacement |
| F10 | `test_lost_physical_acknowledgement_reconciles_exact_bytes_after_withdrawal` | A prior delivery could be confirmed even when the slot no longer had a current edition | Distinguish the old delivery from present permission to distribute it |
| F11 | `test_product_delivery_and_external_manifest_remain_confirmed_when_notification_fails` | CSV, manifest, current decision and delivery stayed confirmed. Notification outcome was unknown | Only the notice needs investigation |

`core/notifications/dispatch.py` separates preparation, delivery and acknowledgment. The paired memory and file notification tests retained three publication-related intents after publish, replace and withdraw. Two attempts on an uncertain notice made one channel call. Preserve the intent ID and channel scope. If an outcome is ambiguous, look it up before any permitted repeat. When the channel cannot settle it, the communication owner chooses whether a clearly identified follow-up is safe. A notification alone never changes the release decision.

### 9.4 A verified recovery package may still be unable to take over

Create a `LocalProfile(old, artifact_root=files)`. Append one journal event with `kind="probe", run_id="sample"`. Call `export_recovery(backup)` and try `core.recovery.restore_recovery_package(backup, new)` while the original is live. It raised `BlockingIOError`. Close the profile and rename its original root in this disposable experiment. `validate_recovery_package` still returned the exported package ID. Restore now stopped at `recovery.original_owner_exclusion_required`. Restore succeeded once the original root was back and closed, with journal tail 1 and the original stream identity. Reopening the predecessor as a writer failed with `profile.writer_namespace_closed`.

The check in `core/recovery/restore.py` requires access to exclude the original local owner and examines surviving history. It answers a different question from the physical integrity of the exported package. The probe transferred a local owner with minimal history. It establishes no general recovery after destruction of the original site, no restoration of an unrelated transfer journal and no distributed election. A promise to recover when the old writer cannot be reached requires an independently enforceable exclusion mechanism and a tested recovery objective.

## 10. How to change one component

### 10.1 Portable information depends on the promise

| Code | Consumer | Smallest useful retained information | Independent acceptance question |
|---|---|---|---|
| T1 | Reader quoting an accepted release | Issuing authority, exact decision and edition, use, cutoff, limitations, required member list and identities, accessible books and a mapping from indicator and period to cell | Can I resolve the decision, read each required member and identify this cell today? |
| T2 | Analyst reproducing the value | T1 where an edition is claimed, plus exact operands or resolvable selections, native units, available dates, notes, definitions, scope, reference identities, transformation, precision, coverage and method identity | Can I recompute it after replacing every current alias with a later issue? |
| T3 | Operator reproducing exact bytes | T2 plus renderer, settings, dependencies, input order and relevant environment. Retain the actual artifacts when exact historical delivery matters | Have the bytes been preserved, or has only statistical equality been demonstrated? |
| T4 | Executor finishing a handoff | Intended edition and coverage, stable attempt and occurrence IDs, original selection and package, recipient, level, conditions, verified receipts and pending effects, durable lookup and authority to act | Can I distinguish confirmed, unresolved and unsent members and exclude the previous writer? |
| T5 | Replacement service owner | History owner, last accepted decision, explicit cutoff for new submissions, consistent export, surviving dependencies, pending work, checkpoints, restoration and exclusion proof | Can I resolve a prior request, recover one historical result and ensure only the chosen owner advances it? |

**Proposed placement by lifetime.** Keep decoded workbooks, session handles and cancellable scratch near the worker. Put a private cache, the working catalog and personal runs under the responsible executor's local ownership with explicit retention. A cache ceases to be disposable if it contains the only surviving operand. Place accepted members and a verifiable edition record where the authorized reader can reach them. Retain the decision history, frozen statistical basis, outstanding effect records and backups for the promised interval under recoverable ownership. Personal settings and secrets stay with the host. A supportable claim of continued work cannot depend on access to a departed person's home directory.

### 10.2 A successor should be able to ask one precise question

**Candidate interface, illustrated for G2.** A host that accepts asynchronous work should record a caller-scoped request key and normalized request digest before acknowledging submission. A repeated key with different intent is a conflict. An authorized client can recover the same request after losing the response. A simplified answer might look like this.

```json
{
  "request": "quarter-review",
  "edition": "G2",
  "use": "partial-review",
  "calculation": "completed",
  "coverage": "partial",
  "current_release": "undecided",
  "transfer": {"level": "stored", "confirmed": 4, "remaining": 0},
  "independent_read": {"members": 4, "control_rub": 170000},
  "notification": "not_requested",
  "allowed_now": ["inspect", "recompute"]
}
```

This is a view for a reader. Persist the actual identities, decision basis and evidence times behind it. Reevaluate `allowed_now` for the present principal on every request. Older clients that cannot express a required restriction should offer the compatible subset or stop before mutation. The example is a target contract. A generic cross-host job registry and version negotiation for remote clients were outside the implemented paths tested here.

| Code | Replace one element | Must remain fixed | New evidence before granting a stronger operation |
|---|---|---|---|
| X1 | Client only | Prior request, frozen inputs, outcome, effect identities and current decision owner | Compatible response interpretation, access and fresh permitted actions. Disconnect during submission and recover by key |
| X2 | Executor only | Admitted request, revision, accepted prefix, operation conditions and obligations | Rebind resources in a fresh process. Exclude the old executor, qualify the loaded code and identify unresolved effects before allowing another write |
| X3 | Storage only | Exact objects, relationships, previous decisions, active selection and pending operations | Read old and revised controls at the new location. Verify identity mapping, retention, writer exclusion and conditional semantics. Keep old-scope reconciliation separate |
| X4 | Author or effective principal | Historical attribution, accepted set and original scope | A reviewer may inspect. A delegated operator needs explicit new authority. If scope changes, resolve the former occurrence with its competent owner |

The user action follows the missing proof. **Reopen** a known result through its receipt. **Recalculate** a new result from an explicit historical or revised selection. **Resume** an admitted incomplete plan under valid authority. **Reconcile** a possibly completed effect against its original identity. **Repair** damaged present contents under a new decision. An unresolved historical effect and a current need for valid files can both exist.

### 10.3 Keep the scope of change explicit

**Proposed division of work.** The domain author declares the statistical interpretation once. A product owner decides whether to require that series and which representation is acceptable. The host supplies capabilities for the operation. Only a genuinely new capability needs an additional host binding. No notebook-specific arithmetic is necessary.

| Code | Change, holding other requirements fixed | Preserve if verified | Repeat or renegotiate |
|---|---|---|---|
| X5 | A corrected source arrives after the original cutoff | Earlier edition, operands and receipt | Select the requested vintage. For a revised answer recompute the affected intervals and dependent products. A corrected Q1 can change Q2 even when H1 is unchanged |
| X6 | A territory mapping changes | Native codes, values, periods and anchors | Revalidate affected identities, populations, joins and dependent aggregates. An unchanged number can conceal a changed population |
| X7 | The flow method changes | Compatible native facts and original definitions | Recompute affected derived observations, qualify their next use and recheck dependent products |
| X8 | Only the display changes | Qualified inputs, values and previous representation | Render and verify the affected book. Record a new member identity and obtain the decision required for the revised set |
| X9 | Only the client changes | Statistical rules, canonical result and receipts | Check capability negotiation, visibility and allowed actions. Reuse an existing effect instead of submitting it again |

For a one-off G1 calculation the cost is the supplied pair, one method and its applicability check. Reuse by another analyst adds retention and qualification. A third consumer wanting four books adds the projection, denominator, rendering and release policy. A second client for the same use should add zero statistical definitions. An additional destination changes the transfer obligation even when it consumes exactly the same bytes.

### 10.4 When the next service earns its cost

| Code | Observed need that could justify escalation | Smallest response and competing design | Condition for stepping back |
|---|---|---|---|
| S1 | The deadline is missed when a user session ends, or the execution route is available only elsewhere | First run one supervised independent process with durable status. Use a managed worker when supervision or restart ownership is insufficient | Measured completion including verification fits a supervised session, and no unattended obligation remains |
| S2 | Several analysts repeatedly copy, rescan or reconcile the same issues | Publish a frozen selection and small index. Add a shared catalog when lookup, ownership and corrections cannot be maintained reliably by editions alone | A few bounded selections cover the workload and restore faster than maintaining a service |
| S3 | Repeated joins, revision queries and cross-series dependencies require consistent historical cuts | Benchmark pinned tables against an integrated history with equal revision and provenance guarantees. Include ingestion, update, query and recovery costs | One-off reads dominate, or the integration cost exceeds avoided work for the same guarantees |
| S4 | Competing triggers, overlapping workers or a lost submit response can duplicate work | One durable request register and one owner first. Add a queue for bounded admission, backpressure, retries and multiple controlled executors | Serialized admission meets the deadline and queue maintenance or waiting is the larger cost |
| S5 | Another user needs a distinct access boundary, offline reading or a smaller result | Start with a read-only export or the existing API. Add a dedicated client when user testing shows that those cannot express the task safely | A supported common client passes access, compatibility and reconnection checks |
| S6 | Two publishers can replace the same slot, or approvals and withdrawals must be explained | Designate one accountable publisher. Introduce conditional acceptance and durable transition history when people or processes genuinely compete | Keep prior decisions readable. Simplify future operation only when an enforceable single publisher covers all writers |

**Decision rule.** Exclude routes that cannot satisfy authorization, currency, retention, replay or deadline requirements. On the remaining routes compare the observed time from arrival to independent read, queue delay, operator effort, retained bytes, correction cost and recovery time. For a database over one planning interval compare construction, updates, queries and verified restoration with the corresponding repeated table work. A system that discards old editions cannot compete on a task requiring both old and revised answers. Count the cost of ownership even on days with no publication.

**Retreat procedure.** Freeze admission, resolve or explicitly transfer every open obligation, preserve old lookup keys, verify the last accepted and one superseded edition in the simpler arrangement, switch reader discovery once and fence the retired writer. If an old effect still requires a provider-specific lookup, retain that capability or a responsible owner until settlement.

## 11. How to qualify a host

### 11.1 A bounded protocol for a real deployment

Use an authorized test area, one permitted issue with a known control and an independent receiving identity. Name the scope and time for each observation. Stop a dependent step on missing authority or ambiguous evidence. Continue independent checks on retained inputs. Do not induce a production failure, race or message.

| Code | Who acts and what they do | Observable pass condition | What remains to prove |
|---|---|---|---|
| Q1 | Operator starts clean and inspects a named directory and selected object | Effective runtime, provider scope, listing and a bounded read of the intended object recorded separately | Publisher retrieval, output mutation and recipient rights |
| Q2 | Executor obtains one permitted source issue | Expected issue and format, source identity, actual byte count and hash, observed availability and a readable control cell | Interpretation and representativeness |
| Q3 | Analyst processes the saved input with publisher access disabled | Exact source and table identities, independent unit and period check, expected value or documented gap and coverage | Persistence and delivery |
| Q4 | Writer creates a new disposable copy at the actual target | Closed object exists, independent byte count and digest agree after reopen. Record scope and level | Replacing a prior set, accepting the edition and access by others |
| Q5 | Publisher selects a candidate in a test slot | All required roles, series, exceptions, predecessor and one accepted decision are independently retrievable | Reader visibility and suitability |
| Q6 | Recipient starts with empty private state and no sender journal | Resolves the designated edition, reads every required member, checks known values and can name the remaining limitations | Long-term retention and disaster recovery |
| Q7 | Designated successor reopens later | Finds the exact request, distinguishes old from revised and identifies the owner and next legal action for every incomplete effect | A new host or principal requires renewed scope checks |

A preview can pass Q1 only to the extent it actually performs those operations. A plan listing future downloads cannot pass Q2. A private workbook result cannot pass Q4. If the intended recipient is unavailable, report the writer's observation and leave Q6 explicitly open. Keep tests of interruption, competing publishers and notice loss local until a separate controlled exercise is authorized.

### 11.2 What was checked in the repository

**Test environment.** Use a disposable checkout or copies of the test tree with the reviewed `src` on the import path. The principal selection used pytest 9.2.0, openpyxl 3.1.5 and XlsxWriter 3.3.5. Run the following in a shell supporting brace expansion. No workflow execution is required.

```sh
python -m pytest -p no:cacheprovider -q \
  tests/integration/standard_routes/test_economic_marts.py \
  tests/integration/standard_routes/test_product_{lifecycle,commit_boundaries,conditional,delivery,notifications,recovery_effects}.py \
  tests/core_target/products/test_publication_ledger.py \
  tests/integration/space/test_transfer_{acknowledgement,restart,selection}.py \
  tests/core_target/test_{runtime_activation,scoped_provider_authority,scoped_provider_access}.py
```

**Result.** Of 135 selected cases, 134 passed and one stopped in setup. In `test_science_invalidated_after_effect_preflight_is_refused_by_actual_commit`, the acquired fixture inherits a regional `name` while changing `cnt_name` for the district and country. `domains/fns/methods/interpretation/sme.py` records `fns.sme.geography_alias_differs`. The result is partial and setup demands complete, so this run never tested the commit. In a separate process wrap only the fixture module's `encoded` function, supplying `name=cnt_name` on levels 1 and 2, and repeat that single test. It passed and reached the refusal after invalidation. The unchanged baseline retains its setup error. The control demonstrates the commit check on the adjusted input.

| Code | Additional local checks | Scope and limitations |
|---|---|---|
| V1 | Notebook task `test_source_delivery`, `test_kernel_requirements`, `test_dependency_report` | First run 46 passed and two failed with dbfread unavailable. After adding dbfread 2.0.7 to the test environment, all 48 passed |
| V2 | Unit `test_portable_source_layout` and `test_notebook_source_origin` | 19 passed. No external runtime was certified |
| V3 | `test_shared_location`, durable selected FNS group and flat-originals snapshot rollback | Seven passed. The file adapter was local |
| V4 | Additional recovery checks included `test_persistent_profile_and_recovery` and the process-exit windows in `test_product_publication_failures` | The targeted cases passed. Some transfer and notification checks were also repeated. Counts are kept separate to avoid duplicate credit |

This was a selected verification effort. It excludes a full-suite result, platform performance thresholds, hostile code isolation, real network permissions, crash durability of a particular filesystem and recovery from total loss of the original site. Direct experiment results are distinct from inferences about those environments.

**Evidence boundary for future checks.** Reuse the numerical fixtures, expected refusal conditions, role definitions and receipt matching rules across hosts. Requalify loaded origin, package availability, resource scope, filesystem behavior, session lifetime and reader access on each actual route. A different store requires a new conditional-write and retention check even if every byte was copied faithfully.

### 11.3 Decisions still requiring an owner

**Coverage.** Specify the required series before evaluating a regular release, who may admit a limited edition and which slot it may occupy. Compare a removed indicator with an explicit gap using the same two-period request.

**Retention.** Choose how long to preserve exact bytes, qualified inputs, run records, revision history and unresolved handoffs. Test the oldest promised edition after cleanup. If a reader must recover from total site loss, require a witnessed restoration with independent ownership controls.

**Service responsibility.** Set the deadline and identify who owns accepted but unfinished requests, successor access and communication. A trial should compare one supervised period with one delegated period using the same acceptance tests, including a late correction. Until those obligations are defined, capacity measurements cannot decide the deployment.

## 12. Findings for synthesis

| Code and finding | Applies when | Evidence and counterexample | User consequence | Destination for review |
|---|---|---|---|---|
| D1. A verified extraction and an active interpreter answer different questions | Code can change during a session | K2 caught a post-binding change. K3 missed a pre-binding import difference | Restart into verified immutable contents after a change | Current HOW, Target HOW |
| D2. Restrict intake as well as output | Shared roots contain unrelated releases | I3 skipped an unrelated body. I7 still failed on its manifest | Offer a deliberate pinned-read mode and explain any broader refresh | Current HOW, Architecture |
| D3. A key is local to a history | A space is copied or migrated | H7–H10 gave 206 and 208 under the same key. Full references rejected the crossing | Pin history and object, then transfer one writer | Architecture, Target HOW |
| D4. Preserve basis and eligibility | A later calculation uses a reported or derived value | G1–G2 agree numerically. A changed scope or a derived status changes admissibility | Show source totals where subtraction is unsupported | Science, Target WHAT |
| D5. Acceptance needs an independent denominator and control | A recurring set is replaced | G15 passed fresh matching hashes. A1–A4 legitimately reused three books | Check the named set and important numbers before promotion | Target WHAT, Quality |
| D6. Confirmation and present usability are separate | Another client or recipient returns later | F7 retained confirmation after damage. A fresh reader detected drift | Reconcile the original effect and test current availability independently | Current HOW, Target HOW |
| D7. The executor and the release owner have separate lifetimes | Work must survive a lost session | F1 completed without a client. F2 stopped with a live client. Recovery still required exclusion | Name the continuing owner or keep work supervised | Target WHAT, Architecture |

## 13. External evidence

| Code | Specific limit or mechanism used above |
|---|---|
| E1 | [JupyterLab, Managing Kernels and Terminals](https://jupyterlab.readthedocs.io/en/stable/user/running.html) describes a server kernel continuing after its document closes. It supports the lifecycle distinction in §9.1, without guaranteeing retention after server shutdown. |
| E2 | [Colab FAQ, execution state and resource limits](https://research.google.com/colaboratory/faq.html) describes virtual machine deletion after idle time and enforced maximum lifetimes. P2 therefore requires a separate retained copy for later use. |
| E3 | [Python 3.12 import system, the module cache](https://docs.python.org/3.12/reference/import.html#the-module-cache) explains why an existing module object may satisfy an import. K3 separately measures the package identity in Stratbox. |
| E4 | [Python 3.12, os.replace](https://docs.python.org/3.12/library/os.html#os.replace) describes atomic successful renaming and the cross-filesystem limitation. P9 tests a single sibling replacement, without a comparison to an expected predecessor. |
| E5 | [Git, git-update-ref](https://git-scm.com/docs/git-update-ref) specifies checking the old object ID in the three-argument update. P10 separately verifies member contents because the ref operation only checks the expected object. |
