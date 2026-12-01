# Final source cost review

The final `f3bee8d` source was measured against the pristine 0.31 baseline
with one warmup and five fresh processes per variant for each of three
workloads. All 36 native samples passed without source changes. The five
increases above 15% remain open for an explicit cost decision. No release
exception or operational SLA is inferred.

| Workload | Metric | Baseline median | Final median | Increase | Decision |
|---|---|---:|---:|---:|---|
| W01-small | Core pipeline | 251.294 ms | 306.945 ms | 22.145% | Open |
| W01-small | End-to-end | 454.172 ms | 576.694 ms | 26.977% | Open |
| W01-small | Peak Python allocation | 2,250,703 B | 2,768,709 B | 23.015% | Open |
| W02-ports-3 | End-to-end | 1,123.243 ms | 1,566.709 ms | 39.481% | Open |
| W02-ports-3 | Peak Python allocation | 2,852,701 B | 3,324,805 B | 16.549% | Open |

W02 core time increased 10.544%; its end-to-end ranges overlap
(baseline 1,061.700–1,317.111 ms; final 1,226.668–1,605.151 ms). This variability
does not remove the median threshold flag. No RSS or W03 metric crossed 15%.
W03 core/end-to-end increases were 0.659%/0.649%, with peak Python allocation
up 0.924% and RSS up 1.370%.

Exact numerical-row and source-use identities and explicit resource settings
match across variants. Full value identity differs in exactly two fields:
`Assessment.status` is `complete` versus `unknown`, and its schema is 1 versus
2. Native full-identity comparisons remain false. This is a reviewed scoped
cost comparison, not a claim of identical scientific guarantees.

The measurements include fixture construction, interpretation, canonical
acceptance, projection, queries and exact reread under tracemalloc. The final
pipeline preserves stronger explicit uncertainty and lifecycle obligations;
the observed increments are not attributed to an unmeasured individual
function. Source phase medians and complete ranges remain in the native
reports. Medians of separate phases must not be added to reconstruct a
median end-to-end duration.

The bounded profiles and proof/index obligations remain intact. Further
optimization would need focused profiling of the measured invocation and
reread paths followed by fresh paired measurements. Acceptance of any
observed cost needs a recorded scope, limit and rationale; changing a
scientific guarantee or relaxing a quota is not an implicit mitigation.

The native report, exact two-field audit and five-metric analysis are bound
by hashes in the performance artifact. Historical ad9 measurements retain
their original three flags and interruption note. No older measurement is
substituted for the final-source capture.
