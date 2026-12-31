# Which entry reaches the calculation?

A local quarter computed by the converter, a quarter returned by an SDK call and a quarter delivered in a workbook make different claims. A failure to load the SDK can precede all checks on the dates. Conversely, success with the converter alone cannot establish that the SDK was available.

## Work 05 · Coverage for the analyst

For DEC-080 take the analyst in DEC-001 with two accumulated values and no need to author a forecast. At 67ab84d5203ba6962df82a6f1fad32c9fd3a92df, compare the entry used in coverage/EVD-001 §1 with the narrower arithmetic route and a later request for an adapter. Include a distinction if it changes whether to repair the inputs, the code made available to the process or a selected service. Use implementation at S for the existing article. Test assertions and the comparative trials cited in SYN-014 can challenge it. They cannot establish the installed environment.

A search from the public imports and a reverse search from the command find the same numerical owner. The former also reaches a workspace outside the analyst's task. From the service side distinguish absence, a disabled role, a bad factory and a usable selection. SYN-014 K8 and SYN-024 §5 already show the general import risk. The missing contribution is the specific alternative for this analyst and what it leaves unchecked. The editor can finish discovery here. Deployed dependencies, historical intent and the behaviour of other clients remain unknown. Qualification of a distribution and review of other entry points belong to separate uses.

## Work 06 · A versioned comparison

Under the current-study remit trace the three routes above. The implementation is the tracked source under src/stratbox, tree 1fbb062c404b6fd409d02fa60c7cd43e7c97f9e6. Against S the only additions there are three methodology files. Project metadata at the repository root changed its build requirement and licence declarations. The project still declares no mandatory third-party runtime dependency, offers an Excel extra and selects the main package and its descendants. Compare pyproject.toml 1–26 and the final discovery section at each cut. The only immediate directory under src at this cut is stratbox. The candidate stratbox_forecast has no separate implementation there. Do not infer the contents of any installed archive.

### Loading the entry

Enumerate tracked Python files recursively in src/stratbox. Read each as syntax. Map __init__ to the package and each other stem to its module. Inspect import and from-import nodes, resolving leading dots from the containing package. For the structural reachability probe take only statements directly in the module body. Include each known parent, the named module and an imported name when it resolves to another tracked module. Close this set recursively, counting distinct modules once. This syntactic comparison can include a same-named attribute. It misses computed imports, calls, conditional execution and the state of a running interpreter. Treat it as a locator, never an executed trace.

| Starting point | Local modules reached, including start and parents | Nested Forecast files other than its initializer |
| --- | ---: | ---: |
| stratbox | 1 | 0 |
| stratbox.shared.data.timeseries | 29 | 0 |
| stratbox.shared.data.period_conversion | 34 | 0 |
| stratbox.sdk | 391 | 12 |
| stratbox.sdk.client | 391 | 12 |
| stratbox.forecasting.models | 34 | 2 |

There are 1,951 source files in this search, 181 in sdk. Among all direct import statements outside the nested Forecast package only sdk/forecasting.py imports its modules. The 178-file denominator in SYN-014 concerns a different study cut. The decision rests on the following explicit imports even without any count.

- __init__.py 1–4 publishes the version. In a fresh ordinary Python process, importing StrategyBox from the SDK requires completing sdk/__init__.py. The client import at 7 precedes the unconditional workspace import at 9. Requesting the child sdk.client also initializes the parent. Under the same ordinary resolution rules and without another supplier, absence of the nested package prevents completing this entry. No claim about which error appears first.
- sdk/forecasting.py 10–22 imports ten nested modules directly. For instance local_repository.py 4–10 imports sqlite3 and the schema, and evaluate.py reaches the rule definitions. Those imports are distinct from constructing a workspace at sdk/forecasting.py 27–30, which takes a repository or a path. Loading an export definition does not render a workbook. forecasting/export.py 105–115 evaluates the subject and requests openpyxl when rendering.
- A warm process, a substituted package, an altered initializer as in SYN-014 L1, or an import stopped by some earlier exception changes the question. A root version check or a policy disabling provider discovery cannot prove that the SDK can load. StrategyBox only begins choosing its catalogue and configuration at sdk/client.py 134–186.

### Which result can be compared?

Read shared/data/timeseries.py 13–31 and period_conversion.py 19–38, 50–119. With the fixed dates and units in coverage/EVD-001 §1, convert_series returns a series with its assessment and a tuple of period records. The default checkpoint does nothing. The one closed endpoint reaches shared/time/aggregation.py 48–64, 80–106. The second operand is the preceding close, even outside the requested output bounds. Replacing 100 by zero, removing it or replacing the June close by 29 June separates a numerical change, a missing operand and a rejected date. Fingerprinting in shared/data/codecs/identity.py 16–18, 192–196 includes imports inside a call, another reason to limit the structural claim.

From the other end, actions/commands/timeseries/aggregate.py 10–22 binds core/commands/timeseries.py 26–30. That adapter supplies a checkpoint and exposes the same result as three outputs. It defines no additional numerical comparison. The invocation applies the checks in coverage/EVD-001 §1. Neither a second invocation of the same converter nor a second copy of the input independently establishes comparability. To check the arithmetic use the two original closes independently. Avoid prescribing internal imports as a stable interface beyond S.

### When a provider is present

At core/runtime tree 27f442220742b322bd5418cf565f8b060cf36a63 compare bundle.py 13–49, configuration.py 27–44, policy.py 84–105 and resolution.py 265–298, 323–385, 397–462.

| Condition in an open scope | What changes the answer |
| --- | --- |
| A role is omitted | Discovery, if enabled, can first load a bundle. A technical default requires a still absent role and permission under the policy. A required role or a specific selection rules out that default. |
| A role is explicitly disabled with None | Either the initial declaration or admission of a returned offer refuses it. An offered default elsewhere does not turn it back on. |
| A lazy offer exists | Description can remain deferred. A failing role factory after the bundle is established can leave another role usable. A failing common factory can affect every role needing that bundle. |
| A concrete offer exists | Admission can still fail on role, selection or a missing guarantee. An Excel style offer has a further shape check and copy at resolution.py 36–55. |
| A recorded attempt failed | A later lookup of that key in the same scope can reproduce the failure. A new attempt elsewhere does not establish a prior external outcome. Early declaration rejection can precede creation of the attempt. |

At sdk/readiness.py 160–195 method resolution, provider description and a selected operation can yield different findings. Compare tests/core_target/test_provider_scope.py 90–135 for assertions about passive description, a working role, a failed role and a required missing role. These are controls on the generalization, not extra requirements on the numerical command.

Return the two calculation paths to Work 15 for use at the existing article. Retain the provider comparison for SYN-119. No build, product, notebook, installation or test ran. Reopen for a changed initializer, conversion contract, invocation binding, package selection, role policy, supplier lifecycle or a claim about a different deployment.
