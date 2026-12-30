# Transcription and numerical evidence

**A reviewer can verify every digit and still give the wrong answer about the amount.** The number may depend on a unit above the table, a qualification below it or a symbol shared with another row. Check the evidence for the intended reading, including what the transcription could have omitted.

Suppose a release contains the entry `123*`. An analyst wants the total for all establishments. The note says that starred figures exclude newly opened establishments. This example separates the geometry of the captured text, the fidelity of the reading and the economic claim. It applies to human, automated and mixed transcription.

## Contents

1. Test what a high recognition score establishes.
2. Count the ways ordered blocks can miss part of the source.
3. Identify the regions needed for a particular claim.
4. Check the scope of a review when a heading changes.
5. Decide how far a correction travels.

## 1. A perfect score on the wrong population

Take four single-byte characters, numbered from zero. A block covering positions from 0 up to but excluding 3 reads `123` perfectly. A score of 10,000 on a scale with a threshold of 9,500 passes the score test on every emitted block. It says nothing about the omitted fourth character.

Now cover all four positions and transcribe `132*`. No gap check will detect the swapped digits. Finally transcribe `123*` exactly and omit the note elsewhere on the page. A reader can see that the figure is qualified and still lack grounds to include it in the all-establishments total. Comparing the claimed source identity with a retained copy catches a substituted document. It cannot resolve any of these readings by itself.

## 2. How much does interval coverage establish?

Suppose n bytes can be covered by k ordered, non-overlapping blocks. Every block has positive integer length, touching endpoints are allowed and each interval includes its start and excludes its end. Assume 1 ≤ k ≤ n.

Reserve one byte per block. The remaining n − k bytes can go into k block lengths and k + 1 gaps, including the two ends. A distribution into these 2k + 1 ordered places determines all intervals. Using 2k separators among n + k positions gives C(n + k, 2k) choices. Full coverage instead requires zero in every gap. Choose the k − 1 internal cuts from n − 1 boundaries.

| Blocks for four bytes | All arrangements | Full covers | At least one byte missing |
| ---: | ---: | ---: | ---: |
| 1 | 10 | 1 | 9 |
| 2 | 15 | 3 | 12 |
| 3 | 7 | 3 | 4 |
| 4 | 1 | 1 | 0 |

For two blocks the full covers split after byte one, two or three. Splitting inside an encoded character may make a block unsuitable for independent decoding. A chart, a merged heading or two overlapping interpretations of a region require different units of comparison. The table counts intervals only.

## 3. Five indispensable regions

For the proposed use identify seven regions independently of the extractor's output. Let the required five be the row identity, period heading, scale, cell with its mark and text explaining that mark. Let two decorative panels be irrelevant. Assume no substitute evidence. An inspection of five regions can choose C(7,5) = 21 sets. Just one contains all five required regions. Of seven ways to check six regions, two omit only decoration. The other five each lose a different premise.

The numbers describe possible selections. A reviewer who deliberately checks all five can do better than an untargeted inspection of six. Even perfect coverage of those five only establishes what the source says. If newly opened establishments have an unknown amount, the all-establishments total remains unknown.

A verified companion identifying the scale for this issue can replace the scale heading. List both sufficient combinations before assessing coverage. A note that merely repeats the heading from the same uncertain reading adds no independent support. If two credible readings disagree, expose the dispute and seek the determining evidence.

## 4. One heading, two rows

An accepted rendition labels two entries, 123 and 45, as millions. The source actually says thousands. For illustration assume the rows refer to disjoint populations, have the same coverage rule and form the intended subtotal. The correct result in millions is 0.168. The earlier reading gave 168. Reviewing only the first entry and converting it gives 0.123 + 45 = 45.123, still wrong.

Identify the exact source occurrence and rendition, the regions and their connections, the question decided, who was entitled to review it and the resulting disposition. A decision about the old rendition still describes that review. Correcting a shared heading changes the use of both rows. A decision about legibility does not accept a population definition. An attractive chart with an unlabelled point can remain unsuitable for an exact amount after the image has been copied perfectly.

## 5. When another calculation survives

Trace the changed information forward. If a number came directly from structured source fields with an independently established scale, a changed display transcription need not affect the arithmetic. If a separate review depended on that transcription, revisit the review. If the transcription supplied the scale, check every dependent result, including text and charts that may still display the same rounded number.

Keeping original regions and a map of shared headings costs more than retaining extracted values. It can reduce the scope of later review. When that map is incomplete, checking only the changed cell assumes the very independence in question. Widen the review to the smallest population known to contain every affected use, or leave the dependent conclusion open.

## Related reading

[Statistical routes and admission](05-Statistical-routes-and-admission.md) distinguishes a source input from a separate review. [Unresolved amounts in a selection](../04-Inference-and-reconstruction/05-Unresolved-amounts-in-a-selection.md) considers what remains when the reasons survive only as counts.
