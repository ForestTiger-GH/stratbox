# Independent use and the evidence required together

**Independence is directional and depends on the operation.** A statistical library can remain useful without a forecast reader. The reader might still require the library to open a saved forecast. A third arrangement can permit both to open independently and require them to cooperate only when a new comparison with actuals is requested.

The comparisons below use hypothetical public capabilities and a small set of supporting records. They explain how to challenge a claim of separability. No particular package layout, distribution or loading convention is assumed.

## Contents

1. Test the first useful operation in each direction.
2. Separate removal of a component from replacement of a service.
3. Determine whether three inputs can be supplied independently.
4. Distinguish presence from common origin and usable evidence.
5. Find the first decision affected by a change.

## 1. The direction of dependence

Consider a statistical library S, a forecast reader F and a provider P that can supply an approved set of observations. A participant already holds a forecast with a recorded base of 100, a growth assumption of 10% and an amount of 110. Define three tasks precisely.

| Task | Success criterion | A stronger claim still open |
| --- | --- | --- |
| D1 · Use S alone | Interpret a supplied observation with its unit and period, with F and P absent | A separate application that loads F at startup could still fail. |
| D2 · Use F alone | Open the saved assertion and check 100 × 1.10 = 110 with S and P absent | The historical availability of the base has yet to be established. |
| D3 · Obtain a fresh comparison | Resolve an eligible observation from the intended source and compare on the same definition and information boundary | The reader's ability to publish a revision or authorize an effect remains open. |

Suppose S obtains a definition from F whenever a statistical session starts. D1 can fail even if listing the library's version works. Suppose instead that F obtains its calendar from S when opening a saved assertion. D2 can fail despite D1 succeeding. If both have the definitions needed for their limited tasks, D1 and D2 can pass while D3 still needs an external provider.

Performing D1 and D2 in one running session can hide either dependence. A definition or resource loaded before the omission can still be available. The comparison needs an environment where the omitted capability was never acquired, with the remaining providers, resources and permissions accounted for. A result obtained after altering selection or loading rules establishes a property of that altered arrangement.

## 2. Removal, replacement and the first meaningful result

Removing P and offering another service with the same name answer different questions. If an alternative can supply exactly the eligible input, D3 may survive loss of P while still depending on the capability. A library may perform D1 with a supplied local file yet be unable to resolve the actuals required by D3.

For a concrete check, remove an area dictionary and its listing from a bundle. All remaining entries can agree with their own inventory. A separate expectation for the first supported comparison can reveal that the dictionary is missing. A catalog of operation names need not exercise that comparison. Conversely an omitted display theme can be immaterial to a numerical reader while preventing reproduction of a specified report.

An apparent failure can also occur before the method is reached. A supplied identity may disagree with the input contract, or the selected authority may be unable to release a resource for this purpose. Trying the same arithmetic directly can locate the boundary. It cannot establish that the original route was usable.

## 3. Three inputs that appear optional

A reader can request a national table with evidence of a particular regional selection. Suppose an operation accepts three possible companions.

| Role | Contribution |
| --- | --- |
| R · Regional selection | Identifies the chosen regional observations and their edition |
| A · Assessment | States the coverage and qualifications of that selection |
| M · Mapping | Relates the selected observations to the national calculation |

The comparison has two possible modes. With none supplied, assume the operation has an authorized independent route to obtain the complete basis. With supplied evidence, it must examine the three companions together. Combining supplied and newly obtained fragments is outside this example.

There are eight patterns of presence. One supplies nothing, one supplies all three and six contain just one or two companions. Under the assumed rule the six partial patterns fail the group condition. An empty submission can succeed only when the independent route actually supplies the necessary evidence. The full submission still needs content checks.

If another task merely asks for a quotation of the recorded assessment, A alone may suffice. A rule requiring all three for every inspection would overstate the dependency. Conversely allowing any one of the three to stand for the joint evidence would silently lose the relationship being checked.

## 4. When every companion is present

Assume two editions, old and new. Each companion is absent, from the old edition or from the new one. For this comparison require a common edition and assume that every component is individually authentic. The complete population has `3³ = 27` assignments.

| Class | Count | Derivation and consequence |
| --- | ---: | --- |
| C1 · None supplied | 1 | Only the independent route can establish the basis here. |
| C2 · A partial group | 18 | Three choices for one supplied role times two editions, plus three choices for two supplied roles times four edition pairs. |
| C3 · Complete with one common edition | 2 | All old or all new. The request still has to admit that edition. |
| C4 · Complete with mixed editions | 6 | Eight fully populated assignments minus the two uniform ones. All three individual checks can pass. |

An old assessment can describe a set that omits one area added to the new selection. The new mapping can contain the new area. Treating the old assessment as a judgment of the new selection can silently overstate coverage. Even a common edition label can be too weak when several selections exist within it. Check the actual selection and the scope the assessment covers.

The counts change if a mapping is explicitly valid across editions or if a provider can establish equivalence for a particular use. Then a mixed origin need not imply incompatibility. An independently supplied mapping with the same name alone gives no such assurance. These are counts of possible assignments, with no assumption about their probability.

## 5. Which change requires another check?

An additional reader can change what must be exposed without changing the calculation. An additional writer brings a separate question about authority and effects. Changing the source encoding can leave the values intact but invalidate a reconstruction of physical rows. Changing the meaning of an area can invalidate comparison across otherwise identical rows. Locate the first decision whose answer can change and then follow its actual consumers.

For a proposed independent delivery, compare the promised task under omission, substitution and restoration of the original capability. Include the first real resource use, the absence or disagreement of a companion and the reader's ability to recognize a refusal. A global check that every component starts is too weak for these claims. Requiring every operation to survive every omission would be too strong for a task whose purpose includes using an external service.

## Related reading

- [Provider compatibility for a specific use](01-Provider-compatibility-for-a-specific-use.md)
- [Evidence for using a table in another calculation](../../01-Stratbox/07-Data-roles-and-transformations/01-Evidence-for-another-calculation.md)
- [Provider replacement after an interrupted transfer](../02-Provider-guarantees-and-limits/01-Replacement-after-an-interrupted-transfer.md)
