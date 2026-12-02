# Product lifecycle acceptance matrix

These are required outcomes. Execution status and exact evidence bindings belong
to the machine-readable traceability record.

| ID | Required behavior | Success condition | Stage |
| --- | --- | --- | --- |
| PL-Q01 | Frozen baseline and exact HEAD | Source tree, version, inventory and native evidence linked; open issues preserved. | PL00 |
| PL-Q02 | Full action/domain/product census | All baseline entries enumerated with exact IDs and source hashes; 12 original product IDs. | PL00 |
| PL-Q03 | ProductSpec/slot schema | Typed normalization, fixed/rolling scopes; wrong/duplicate axes rejected. | PL01 |
| PL-Q04 | Definition/manifest/edition identity | Same bytes and independent occurrences distinct; no self-reference or destination in content identity. | PL01 |
| PL-Q05 | Portable positive/negative matrix | All new types roundtrip exact; unknown fields/types/epochs/runtime handles rejected. | PL01 |
| PL-Q06 | Receipt distinctions | Physical receipt, canonical publication and delivery aggregate cannot substitute for each other. | PL01 |
| PL-Q07 | Pure metadata import | No renderer/solver/runtime imports required for definitions and pure codecs. | PL01/02 |
| PL-Q08 | All product declarations valid | Typed contracts, rules and profiles resolve in single snapshot; no duplicate definitions. | PL02 |
| PL-Q09 | Finite ad hoc definition | Closed finite inputs accepted; arbitrary code/unsupported targets/oversize rejected. | PL02 |
| PL-Q10 | KEP2 product/profile decision | Both baseline IDs have evidenced disposition; exact CSV/XLSX semantics preserved. | PL02/12 |
| PL-Q11 | Independent expected set | Actual subset cannot redefine expectation; matching exact role keys. | PL03 |
| PL-Q12 | Required/optional/alternative | Complete required set with optional missing passes; alternatives respect minimum. | PL03 |
| PL-Q13 | Missing required member | Known closed missing → partial and strict refusal. | PL03/04 |
| PL-Q14 | Open/failed listing | Unknown, not known empty/partial or complete. | PL03 |
| PL-Q15 | Duplicate/conflicting/unexpected members | Typed conflict/refusal; no last-wins by list order. | PL03 |
| PL-Q16 | Candidate identity binds contract | Changing scope, expected membership, rules/basis changes identity even if bytes same. | PL03 |
| PL-Q17 | Content vs representation requirements | Two formats cannot satisfy two scientific roles; required internal sheets/member mapping checked. | PL03/04 |
| PL-Q18 | Exact accepted member authority | Wrong stream/producer/port/value or forged ref refused. | PL04 |
| PL-Q19 | Same-body different accepted use | No claim transfer; exact expected occurrence required. | PL04/05 |
| PL-Q20 | Cross-member time/perimeter/unit | Individually accepted incompatible members do not qualify product. | PL04 |
| PL-Q21 | Conditional claim | Explicit permitted assumption accepted; denied/unknown refused. | PL04 |
| PL-Q22 | Known partial policy | Full expected set retained; only explicit policy-permitted partial published; hard-required omission refused. | PL04/07 |
| PL-Q23 | Scientific invalidation after evaluation | Commit-time reliance check rejects new publication/use. | PL04/07 |
| PL-Q24 | Raw archive scope | Preserved original may form archive even if semantic interpretation unsupported; no false data qualification. | PL04/05 |
| PL-Q25 | One-shot partial product retention | Actual retained artifact succeeds with visible partial assessment; no managed edition. | PL05 |
| PL-Q26 | Material carrier equivalence | RAM/staged/immutable original → equivalent scientific/representation output with appropriate provenance. | PL05 |
| PL-Q27 | Logical artifact binding under physical dedup | E1 receipt reused, U2 separately bound; no forged new effect or old authority. | PL05 |
| PL-Q28 | Physical availability observations | Missing/changed/denied/unavailable/unknown correctly distinguished; historical truth unchanged. | PL05 |
| PL-Q29 | Exact repair | Same ByteIdentity restored by explicit repair, edition unchanged; wrong content refused. | PL05 |
| PL-Q30 | Profile representation checks | XLSX/CSV/ZIP/DBF qualified scope and data statuses preserved; format alone not scientific authority. | PL05/12 |
| PL-Q31 | Edition seal | Exact accepted candidate + qualification → immutable accepted edition and ref. | PL06 |
| PL-Q32 | Unsuitable/retired/session-only candidate | No durable managed edition with insufficient proof or required body unavailable. | PL06 |
| PL-Q33 | Atomic edition acceptance | Injected failure leaves no accepted/index/root prefix; lost ack resolve exact group. | PL06 |
| PL-Q34 | Edition history/cursor | Exact occurrence identity and historical pages, bounded cut, no accidental body substitution. | PL06 |
| PL-Q35 | Initial publication | Empty-slot exact token + qualified edition → confirmed canonical transition/current pointer. | PL07 |
| PL-Q36 | No implicit publish | Retained file/manifest mirror exists but no authoritative transition. | PL05/07 |
| PL-Q37 | Concurrent publish CAS | One of competing same-token commits succeeds; other conflict; no pointer fork. | PL07 |
| PL-Q38 | Idempotent transition | Same intent replay original receipt; different payload same ID rejected. | PL07 |
| PL-Q39 | Atomicity under failure | No partial pointer/transition/fact/roots or quota counters on rollback. | PL07 |
| PL-Q40 | Lost acknowledgement after commit | Reconcile exact transition; no duplicate publish/generation. | PL07 |
| PL-Q41 | Receipt acceptance failure | Canonical confirmed publication preserved while Run/receipt output can fail/unknown. | PL07 |
| PL-Q42 | Actual effect admission | Scope/provider/qualification changes after preflight refused; dynamic graph same guarantees. | PL07/11 |
| PL-Q43 | Exact old source/result impact | Affected edition and roles proved from exact old occurrence; no NEW seed confusion. | PL08 |
| PL-Q44 | New expected member | Selection/composition basis detects impact without prior exact data edge. | PL08 |
| PL-Q45 | Pinned/as-of vs latest | Historical exact use remains when valid; strict latest stale/unknown refused. | PL08 |
| PL-Q46 | Bounded impact | Depth/fanout/scan/bytes/horizon limit yields continuation/incomplete not completeness. | PL08 |
| PL-Q47 | Template-only actual work | Re-render/encode, retain new representation, no scientific recompute/acquisition. | PL08 |
| PL-Q48 | Destination-only actual work | Re-materialize exact artifact, no new scientific value/edition by default. | PL08 |
| PL-Q49 | Mixed actual finite graph | Reuse some exact retained members, acquire/process only needed branches, qualified output. | PL08 |
| PL-Q50 | Atomic replacement | Old→new exact relation and pointer update in one commit; old history preserved. | PL09 |
| PL-Q51 | Withdrawal/tombstone | No current old edition, no silent fallback/deletion; historical read with reason. | PL09 |
| PL-Q52 | Historical withdrawal | Other current edition retained, generation/history consistent. | PL09 |
| PL-Q53 | Stale token/ABA/cross-slot | Rejected before mutation. | PL09 |
| PL-Q54 | Content correction route | Qualified impact→recompute→new edition→explicit replacement; no automatic resend. | PL09 |
| PL-Q55 | Local single-member delivery | Verified exact content/destination and receipt with explicit guarantee. | PL10 |
| PL-Q56 | Multi-member delivery | Independent required set; partial/unknown effects do not become full confirmed. | PL10 |
| PL-Q57 | Manifest marker failure | Confirmed copies remain; overall marker obligation incomplete/unknown, logical publish unchanged. | PL10 |
| PL-Q58 | Delivery lost ack | Exact reconcile no duplicate unsafe write; pending intent preserved. | PL10 |
| PL-Q59 | Withdraw/replace during delivery | Existing factual effects preserved, new current-purpose writes checked/refused as appropriate. | PL10 |
| PL-Q60 | Corrected delivery | New exact edition + new intent linked to prior delivery, no claim of erasing old copy/read. | PL10 |
| PL-Q61 | Compact facts / normalized index | Large members/proofs not copied into fact or every source/member row; bounded projection. | PL11/13 |
| PL-Q62 | Notification and observer failure | Confirmed product and delivery truth remain; notification reads committed facts, no sync blocking. | PL11 |
| PL-Q63 | Typed diagnostics propagation | Root cause, exact location/attempt/edition, consequences and safe machine detail retained. | PL11 |
| PL-Q64 | SDK bounds | Metadata/manifest/history/impact/delivery reads have explicit limits, cut, cursor, truncation and no hidden writes. | PL11 |
| PL-Q65 | Resource exhaustion | Exact reserve/delta refusal, no partial canonical state, service reserve supports reconcile. | PL11/13 |
| PL-Q66 | Retirement/GC | Active edition/current/pending deliveries/downstream uses protected; historical metadata and roots valid. | PL11 |
| PL-Q67 | Recovery/restore/suffix | Exact product and effect states, roots, pointers and history recovered; conflicts/corruption refused. | PL11 |
| PL-Q68 | Direct target schema cutover | Incompatible old formats rejected pre-mutation, old state preserved; no compatibility alias. | PL12 |
| PL-Q69 | Full migration | All baseline Actions/products/bindings/composites/fixtures/examples/test nodes accounted; no active retired path. | PL12 |
| PL-Q70 | All domains actual routes | Every baseline ProductSpec disposition with actual controlled positive/negative scope; five domain entrances, scientific regressions. | PL12/13 |
| PL-Q71 | Installed/frozen regression | Clean wheel/sdist, all maintained examples, exact full collected/executed/skip nodes, architecture checks. | PL13 |
| PL-Q72 | Cost/real-input qualification | Exact final paired evidence, scale matrix, explicit open flags and unavailable real-input scope; no silent waiver. | PL13 |
