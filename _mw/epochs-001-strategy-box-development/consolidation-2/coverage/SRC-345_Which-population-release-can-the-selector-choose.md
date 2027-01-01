# Which population release can the selector actually choose?

Work 05 and 06 under DEC-395. At bb544ab6d175e157d11588ccc8d602017e8db613 use P and T at 9340d34e in sources/SRC-049. Follow a reader of an existing local space from request to saved choice and back. Authority here is a description of code and declared observations, with What PJ as the contrary requirement. No source was fetched or registered.

## 1. Which materials enter?

P1694.64–97,1678.83–103,1738.16–148. The direct population selector takes issue years, not mean years. Omission enumerates grouped inventory, including old builds. Explicit years are normalized as strings, deduplicated and sorted. An explicit absent year yields a choice with a restriction. Use exact channel identifiers from P1477.6–10 and role keys from P1479.15–24. Empty or repeated channel selections fail. Unsupported role names fail. No requested role means no required subset in this selector.

For each year take originals whose members begin with `source.`, plus record references lacking a corresponding original by target and recorded source digest. A child cannot fill in a parent clock. P1738.110–114 uses source_sha256 when present, otherwise the member digest, received_at and the first truthy published_on or publication_date. Multiple encounters still reduce to distinct available digests per channel. A detached group uses the role hashes, target and issue in a separate fingerprint at P1687.53–76. It can supply local data without identifying a publisher workbook. See T378.383–414.

P1709.33–56,75–93,135–141 starts with supplied metadata and sets a UTC receipt only by default. It excludes receipt time from the stable identity fields. P737.392–420 requires a metadata mapping, canonical encoding and valid source identity when supplied. An explicit null receipt with a valid publication date survives those guards in a fresh capture. For another entry, shared metadata checks a truthy receipt when present at P1752.254–270 and P1751.349–364 publishes the group directly. Do not infer this combination is frequent or caused by the normal timestamp default. For local copied records neither import nor the capture timestamp establishes an earlier public release.

## 2. Which clock controls?

P1480.18–65. Timezone-aware instants normalize to UTC. A date means the end of that UTC day on either side. An instant without a zone fails when evaluated. For each requested clock an absent candidate time marks the channel unknown and ends that candidate. A known late time excludes it immediately. Equality passes. Receipt is first. Available digests alone enter the sorted alternatives. A channel can be unknown even with a known eligible member or with no entry in alternatives.

| Receipt | Publication | Current default candidate contribution | PJ-02 joint rule |
| --- | --- | --- | --- |
| Late | Any | Excluded | Excluded |
| Missing | Late | Unknown | Excluded |
| Missing | Timely or missing | Unknown | Unresolved |
| Timely | Missing | Unknown | Unresolved |
| Timely | Late | Excluded | Excluded |
| Timely | Timely | Digest | Eligible |

Hold both cutoffs fixed and all known times precise. A timely estimate with suitable records and a single bulletin in the second row will give availability_unknown on the bulletin. Reversing the missing and late times admits the estimate. A day-only publication compared with noon of the same day is treated as later by this code. The underlying fact of availability at noon still lacks support. T376.14–22 tests the separate cutoffs and competing revisions. It does not settle either mixed case.

Visit bulletin then operational. Without an explicit digest, unknown precedes a conflict and a conflict precedes a choice. Empty known channel falls through. A truthy requested digest from the year-keyed mapping skips channels lacking it and bypasses other uncertainties and competition in a matching channel. Its own eligible occurrence remains necessary. An unavailable requested digest yields pin_unavailable. If the same digest qualifies twice, the channel order still matters. Restrict channels for a channel-specific question. Layout validation follows choice. An unsupported choice does not trigger a retry on another channel.

## 3. Can the selected publication supply the tables?

P1738.115–148,1687.17–50,1479.117–128,737.265–289. Retain the selected target and digest. An original association also constrains child paths when present. Group by revision and build. Keep groups containing the requested roles and then select the largest such tuple. A younger subset lacking the requested role can be skipped. A selected group that fails qualification does not lead to an automatic older retry. Structural errors can raise during validation.

Require a single prefix, revision, build, basis, parent, space and metadata, exact declared members with distinct names in the permitted population, native layout, source identity, per-member digest, schema, columns, length and coverage. Live selection also checks current method fingerprint and reader identity. Verify the complete projected catalogue group and receipt. This does not read every statistical body or require every statistically possible role. If no eligible group, records_required retains the selected source. Accessing records_refs on a restricted choice raises. A successful role filter may return additional members. It never unions two builds.

P1694.91–97,1738.35–47,79–92,139–146 and P737.216–234,735–787. Pinning runs selection anew. Verify all returned bodies and freeze the ordered distinct references with decisions. Save the original request separately. The stored evidence includes alternatives and member keys and hashes but omits the original cutoff arguments. Inspect the decision metadata and compare the chosen members after pinning. Replay checks identity and space, all saved issues and reference counts and channel membership before the requested subset. Preview resolves inventory without verifying bodies. Ordinary load verifies all members and can materialize current paths. An unrelated missing body can therefore interrupt a narrower reading. A pin cannot be combined with a fresh cutoff or a nonempty revisions map. Replay uses structural qualification with the receipt, then matches target, source digest and ordered key and hash pairs. Saved alternatives return. A new live method match is not established by replay.

## 4. Distinguish the other caller

P1732.74–146,258–288 uses preview under specific goal, output, issue, profile and material conditions. It checks applicable channels and annual roles, can discover a local unregistered candidate in a fresh request, and can report conflict before reuse. An absent historical result has its own stop. Rebuild, retained originals and missing members can require a parent. Probe results can cause restore or recomputation. A plan for that operation and the direct inventory answer are different objects. Use T376.25–50, T378.383–414 and T398.121–150 for a new bulletin, a detached subset and a restored parent group. Preserve the exact regional exception in SRC-346. Return here for changes to capture, inherited times, saved choices, validation order or claim of current qualification.
