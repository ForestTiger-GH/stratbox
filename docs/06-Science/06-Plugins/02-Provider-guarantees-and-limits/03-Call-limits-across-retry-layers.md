# Call limits across retry layers

A provider returns one error for one requested publication. It may have called the source sixteen times. A replacement provider promises the same two rounds but retries each address internally. **The number of rounds alone cannot bound the cost of a repeat without the rules for each visit.**

The examples count calls at a declared external boundary. They compare possible behavior of interchangeable readers. They assume no particular provider, network stack or right to repeat a write.

## Contents

1. Choose the observable unit of work.
2. Recover the maximum under nested limits.
3. Count outcomes with a shared allowance.
4. Distinguish a stop during a wait from an exhausted limit.
5. Judge a replacement against the intended use.

## 1. One request, several calls

A request names the publication the reader wants. A provider might try several addresses for it in sequence. Call one encounter with an address a visit. One pass over the ordered alternatives is a round. A visit might end after a single source call or might retry internally. A successful visit ends the search immediately in these examples.

Suppose there are eight alternatives in each of two rounds with exactly one call per visit. If every attempt fails, the provider has made sixteen calls. If the first alternative works in the second round, the cost is nine. A report retaining only the last error can omit the first fifteen attempts. A count of publications processed can remain one in both searches.

A call here begins when the provider issues the specified operation to its source. A connection failure can consume a call even when the source sees no request. A redirect or a retry inside a lower layer may cause more network exchanges. A bound on those exchanges requires a different counting point. A response of sufficient length can also fail the check for usable data. The definition of success determines whether the search continues.

## 2. Two rounds and four alternatives

Change to four alternatives per round, two rounds and up to three calls **including the first** in each visit. Use these outcomes.

- S means success and ends the search.
- M means a definitive miss at this alternative. Advance to the next visit.
- T means a transient failure. Repeat within the visit unless this was its third call, in which case advance.

After eight failed visits the search ends. Assume each new visit starts with its full allowance, even at a previously visited address. The longest possible sequence is eight visits of three calls, or 24 calls. Eight immediate misses exhaust the visits in eight. Success on the first call of round two costs five after four immediate misses, or thirteen after four visits of three failures.

A replacement with three **retries** after the initial call would permit four calls per visit and up to 32 overall. Conversely, an enforceable common limit of five calls caps the three-call model at five. This can prevent even the second visit from finishing. The first visit could consume three calls, leaving only two for the second.

## 3. Distinct outcomes under a common allowance

Give the whole search an allowance of b calls. Count a completed string of outcomes once, stopping on success, failure of the last visit or exhaustion of the allowance. On the final allowed call, classify success first and failure of the eighth visit second. The last column therefore counts only stops that leave unfinished work. There are no outcomes after a stop.

| Allowed calls | Success | All visits failed | Allowance alone exhausted |
| --- | ---: | ---: | ---: |
| 3 | 7 | 0 | 8 |
| 5 | 31 | 0 | 32 |
| 8 | 255 | 1 | 255 |
| 24 | 65,535 | 65,536 | 0 |

For b up to eight, every call before the last has two ways to continue without success. The first success at call j therefore has 2 raised to the power j − 1 possible prefixes. Summing from one to b gives 2 to the power b, less one. For b below eight no path can exhaust the eight visits. At eight only eight straight misses do so. The other 255 unsuccessful strings spend the allowance first.

At 24 calls the common allowance cannot stop the search early. A failed visit has four possible strings, M, TM, TTM and TTT. A successful one has three, S, TS and TTS. Eight failures give 4⁸ = 65,536 strings. For success after j failed visits there are 4ʲ choices for those visits and three ways to succeed. Adding for j from zero to seven gives 65,535.

For an intermediate allowance, track the visits left, the calls remaining in this visit and the common balance. Each S ends one string. Each M consumes one call and opens the next visit if possible. Each T consumes one call and either shortens the current visit or opens the next. Apply the stopping rules before expanding another call. For instance, at nine there would be 512 length-nine strings without success if every length-eight failure could continue. Remove the two extensions of eight immediate misses. Eight more strings finish all visits on the ninth call, with one TM among seven misses. That leaves 502 stops due to the allowance alone. Success accounts for 255 earlier strings and 255 on the ninth call. Counting the earlier eight-miss string gives nine complete failures.

These counts distinguish possible histories. The alternatives have different lengths and can have very different likelihoods. Counting strings cannot estimate a provider's success rate.

## 4. A stop during a wait

After two transient failures a provider may have calls left and be waiting before the third. Suppose an accepted stop bars starting any further call. If the stop takes effect during the wait, only two calls have begun. If the third already began, the stop can prevent the fourth while leaving the third unresolved. A deadline expiring during the wait creates a similar distinction. A check made before the wait cannot establish eligibility afterward.

The shared allowance in the table assumes a single spender, no hidden calls and no reset during recovery. If two readers both observe one remaining place in the allowance and each spends it independently, the stated bound need not hold. If they share a single physical acquisition, charging both as separate calls overstates the expenditure. A tally must identify the population of callers, which events consume the allowance and what survives a restart.

## 5. What can a replacement promise?

For an analyst who needs only an already retained edition, a replacement can provide the answer without contacting the source. For a fresh observation, compare eligible variants, what counts as success, inner limits, shared spending, deadlines and stopping behavior. A stronger cap can protect a source while making a late alternative unreachable. Equal final errors can conceal very different histories.

For an operation that can change external state, a timeout may leave a successful effect without an acknowledgement. Remaining call capacity supplies no evidence about that outcome. Before drawing conclusions from a repeat, see [Replacement after an interrupted transfer](01-Replacement-after-an-interrupted-transfer.md).
