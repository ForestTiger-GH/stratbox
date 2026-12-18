# Dependency direction

Definitions and prepared plans depend on pure model and shared data contracts. The execution service consumes prepared plans and binds their method references to executable callables. Source interpretation depends on shared values and neutral technical utilities. The SDK joins the preparation and execution boundaries.

## Local responsibilities

| Boundary | Input and decision | Dependency direction |
| --- | --- | --- |
| Managed planning | A frozen request, available revisions and network policy determine the next step. | The facade supplies product-specific review functions. |
| Managed execution | A session owns writer lifetime and publisher admission. Each child has its own identity and receipt. | Execution consumes the selected resolution and records the work it actually performed. |
| Analytical jobs | An explicit catalog resolves eight entry points lazily. Selection and replay share typed evidence. | Task implementations receive capture and lookup capabilities. |
| Regional products | The pilot and period editions have independent obligations. | Products consume public publisher facts, then assess coverage before deciding on publication. |
| Canonical data | Observation identity and the knowledge cut are shared by history, selection and codecs. | History validation reads view signatures without invoking ledger assembly. |
| Action preparation | Reference values belong to the action model. Dependency analysis belongs to the graph being validated. | The compiler and the independent verifier each enforce their own checks. |

## Composition and validation

No command definition imports a domain implementation. The explicit domain manifest loads root `DOMAIN` objects only. Each domain root links simple immutable mappings; there is no second builder or executable contribution registry.

`python scripts/check_internal_imports.py` rejects missing internal modules and imports through retired execution or registry owners. Metadata import checks run without optional dataframe, workbook or solver packages.

`CatalogSnapshot` assembles the three pure catalogs and caches derived closures.
Local recipes own graph variation; the compiler owns universal lowering. Neutral
error and value models depend on low-level codecs, while the portable registry
composes explicit trusted types in the opposite direction. A stored value never
chooses an implementation import. Execution consumes sealed plans and supplies
actual binding/admission facts.

The executable composition root is `core.execution.service`. Its coordinator
receives independently constructed admission, scheduling, runner, graph, value,
acceptance, effect, diagnostic and fact owners. The service injects
`LocalPythonBackend` into Runner through the internal `ExecutionBackend`
protocol. Scheduling creates the single worker pool. `WorkOwner` owns the
generation's submitted future and takes precomputed method identity data for
work keys. Method resolution belongs to `runner.methods`.

Lower material, effect, format, storage, processing and publication owners
consume shared contracts or narrow callable ports. They do not import command
adapters or the service implementation. Operating profiles compose execution
directly under `core.runtime.profiles`, below the SDK facade.

The runtime owner assembles options and adapters independently of Admission.
Discovery supplies factory descriptors to activation, which validates and owns
the resulting resources. Admission consumes a narrow provider-selection port
and records actual selection in the binding. Low-level format, HTTP and style
helpers use explicit adapters or their documented local defaults. SDK preflight
reads configuration and known role state before opening the service.

The service and operating profile compose one `StateEvidenceStore`. Acceptance,
Journal, Evidence and capacity are distinct interfaces on that owner.
Observability calls the ordinary append sink and receives confirmed acceptance
facts from the coordinator. Source State projection and Notifications consume
Journal pages and request canonical details through Evidence. The storage owner
receives projection catch-up as an injected callback. Store assembly and storage
recovery are the entry points to the physical SQLite implementation.

The architecture gate inspects absolute, relative and function-local imports,
literal dynamic imports, context accesses, state assignments and owner cycles.
It checks retained consumers as well as runtime modules. Runtime tests separately
exercise provider authority, catalog correspondence and installed locators;
arbitrary Python reflection is outside a claim of static isolation.
