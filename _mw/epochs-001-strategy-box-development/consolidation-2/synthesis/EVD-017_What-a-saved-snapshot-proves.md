# What a saved snapshot proves

Work 06 for DEC-085 and SYN-001 V and E. At fcc575aeba2bbb06ea4259dd2520aee0503fe130, determine whether a retained, complete inventory establishes selection. The consumer is the analyst reconstructing a current records choice. The controlling comparison is between a saved proposal, a committed choice and a fresh read of that choice. Include the two worksheet callers below and an existing test expectation. Stop at this local contract. No claim about deployment, frequency, durability under hardware faults, or arbitration between independent processes.

## 1. Which acts leave evidence?

Read src/stratbox/core/storage/space/store.py, blob 318b7519380ac78d8ea47ebdb2758c34b5bd20af.

- Lines 392–462, 477–525 and 653–703 distinguish checks and reuse, reservation, pending membership, materialisation, confirmation and projection. Recovery of a known pending entry depends on evidence of the reservation. Discovering a file at a plausible location is a different observation.
- Lines 735–780 verify references, collect members by key, include metadata, write a document and store a row. A reader of snapshot_info needs the row, the matching document and compatible space and layout. Inspecting the member list checks identities against recorded members. This alone leaves current contents untested. See synthesis/EVD-016 for a separate result consumer.
- Lines 705–733 read two names for one scope, initially empty. A valid records proposal reaches snapshot before comparison with the expected candidate. Equality with the current candidate returns the identity immediately. A different identity with a stale expectation raises records.stale_generation. Only the remaining branch writes both names together. A complete choice advances both. Any other successful change advances the candidate and carries forward the accepted name.

A 'latest attempt' in the accessor description has to be read narrowly. An attempt that reaches the stale branch can have a durable inventory yet leave the two names unchanged. The equality branch also means a successful return need not imply a fresh change. Equality of an identifier alone does not count intervening changes.

## 2. Which proposals reach the comparison?

Read src/stratbox/sdk/analytical/cbr_workbooks.py, blob 04cefd528fc68416b9ddae4ec710dbb82e2615d0, lines 88–139. Scope depends on series, issue, sorted wanted tables, selection and use. Two editions can compete in the same scope. An empty set, incoherent editions, repeated table, wrong profile or ineligible profile use can fail before selection. For eligible profiles, the caller opens the source, checks use and pending controls, requires coverage completeness for uses beyond source and checks all wanted tables. A coherent subset can reach the lower owner as incomplete.

One valid complete proposal A already occupies both names. Submit a different valid complete C for the same scope while still expecting the empty name. The lower owner can leave C recorded and A in both positions. Replacing only the expectation by A permits C to take both positions with the same inventory. Give both histories an intact copy of every member. A content comparison still cannot tell them apart. A later successful incomplete B after A leaves B first and A second. The test declaration at tests/integration/standard_routes/test_cbr_worksheet_goals.py, blob 0fc45de45cabe3c76db92efb0af60f1aaa3fa93e, test_corrections_and_separate_visibility, also expects the stale refusal and the split pair. It is an expectation for the partial branch, separate from the complete counterexample. No test was run.

## 3. Where does the counterexample stop?

Read src/stratbox/sdk/analytical/sors.py, blob 57e5a6b23585071a590979e9c7fde31c407d1949, lines 188–249. Here retain_inputs checks the expected candidate earlier. On mismatch it permits an already active, accepted match with the exact metadata and loadable snapshot. Otherwise it refuses before retaining this set. A general claim that every stale request produces a new inventory fails. The later call requests a complete publication. On reopen the default follows the accepted name. Supplying an explicit identity selects a different question about inputs and still requires scope, kind, issue, profile, completeness, membership and worksheet checks. The pin alone never attests to which name is current.

With only the document, the inspected reader lacks its row. With the row and document but no member, inventory inspection cannot supply its bytes. With everything except selection evidence, a complete inventory can still be an unsuccessful proposal. These three losses require different accounts. A rebuild rule that treats them as one recovery problem needs revision. Pass the distinction to SYN-121. Reopen for changes to either caller, the order of writes, the meaning of complete or the recovery authority.
