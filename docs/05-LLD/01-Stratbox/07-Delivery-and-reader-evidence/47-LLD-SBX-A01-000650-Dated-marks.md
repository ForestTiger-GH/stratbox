# LLD-SBX-A01-000650 · Time, gaps and signed bars

**A measured segment needs evidence at both ends and continuity between them.** This proposed [dated view](../../../02-What/01-Stratbox/01-Statistical-objects/59-Time-lines-bars-and-missing-values.md#1-what-does-the-horizontal-position-mean) derives [points, runs and bars](../../../03-How/01-Stratbox/06-Edition-and-delivery/30-Drawing-dated-amounts-and-index-comparisons.md) from the expected axis. A blank date and a zero-length bar have different readings.

[Direct dependencies](48-Dated-marks-dependencies.md#lld-sbx-a01-000650) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000210#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000210m01) · [R02](#lld-sbx-a01-000650r02). Builds runs and isolated points from their scheduled positions.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-000650r01). Supplies the eligible intervals and corresponding operands of a change.
- Contributes [ARC-SBX-A01-000210#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000210m03) · [R03](#lld-sbx-a01-000650r03). Checks the visible zero and signed geometry at actual size.
- Contributes [ARC-SBX-A01-000210#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000210m02) · [R04](#lld-sbx-a01-000650r04). Carries the interrupted reading and signed values beyond the active view.

## Contents

1. Recover the schedule and choose distance.
2. Build segments before reduction.
3. Draw signed amounts from their origin.
4. Audit a reduced view and its boundaries.

## 1. Recover positions

### LLD-SBX-A01-000650#I01

**FIXED.** The presenter owns the correspondence between a qualified answer and its depiction. The analytical owner supplies the calendar, definitions, comparisons and actual values. A renderer cannot infer continuity from neighboring visible rows.

### LLD-SBX-A01-000650#R01

For each [ordered occurrence](45-LLD-SBX-A01-000640-Table-evidence.md#lld-sbx-a01-000640r02) preserve the period, calendar, zone and granularity, closing instant for a stock, both interval limits for a flow or both operands for a change. Bind revision, series, role, direction, unit, transformation, range and display origin. Resolve one unambiguous reading per expected coordinate within each trace. Separate distinct roles sharing a date. An unresolved duplicate prevents a single trace there.

**BOUNDED_OPEN.** Use elapsed distance from a stated origin on a common time basis or equally spaced positions on the selected schedule. Give the reader the actual dates and distance convention. Use an explicit anchor for an interval mark and retain the whole interval. A scheduled axis can omit an unscheduled weekend. Its next expected Monday keeps its place even if missing. A crop preserves the original schedule and units.

## 2. Establish continuous runs

### LLD-SBX-A01-000650#R02

Scan the expected positions in order for each series and role. At each position resolve applicability, presence, permission and the intended layer. Keep absent, withheld, inapplicable, deliberately hidden and reduced detail distinct at the permitted extent. A missing status itself leaves the reading unsupported. Emit a point for every usable measured observation in the selected visible extent, including zero.

Start a run at the first such point. Extend it only if the previous scheduled position in this trace is also eligible and visible, the definitions are continuous and the timing relation qualifies. Otherwise close the preceding run and begin a new one. Record each permitted edge by its two occurrences. Close any open run at the end. Isolated points require their own visible mark. Give an authorized interpolation, estimate or bridge a separate role, method, extent and appearance. It creates no measured edge.

Before reduction check that the number of measured edges equals the number of visible measured points less the number of nonempty runs. Also match each endpoint. Counts alone miss a segment moved across a gap.

## 3. Check signed lengths

### LLD-SBX-A01-000650#R03

For amount bars require an increasing value direction identified on the axis and an affine scale with visible zero. For lower and upper limits l and h require l ≤ 0 ≤ h and h greater than l. For amount v require l ≤ v ≤ h. Measured from the lower limit in the stated direction, place the baseline at −l/(h − l) and the tip at (v − l)/(h − l). The signed displacement is v/(h − l). Reverse both screen coordinates together where screen order descends. Check the actual geometry and label after rounding to the available display.

Keep a true zero identifiable at the baseline even without visible bar area. If the scale hides a nonzero sign or a mark is clipped, supply a verified alternative treatment or withhold the length comparison. Use labelled points or lines with explicit limits for a narrow range excluding zero. Never silently truncate a bar or use a fabricated minimum length as the magnitude.

## 4. Bound the delivery

### LLD-SBX-A01-000650#R04

Require the ordered dates, signed values, roles, units, gaps, edition and limitations without color or hover. For an approved reduction preserve each represented run, its extent, interruptions and isolated points relevant to the claim. Identify omitted detail and its exact underlying positions within rights. A summary over a continuous interval must be labelled as such. It cannot turn a nonconsecutive pair into a measured segment. If the space cannot support the claim, retain the table, narrow the graphic or decline that form.

The ordered test consumes one pass per trace with the last eligible position and its continuity basis as carry. Store the recovery map and visible evidence separately within the allowance. At a page break retain that carry only with the verified sequence and selection. On interruption leave the unverified boundary open. Recheck incoming and outgoing edges on any local visibility change. A changed schedule, definition or eligibility set requires a new comparison of every affected position and boundary.

### LLD-SBX-A01-000650#V01

For 7, gap, 0, gap, 9 recover three points in three runs and zero measured edges. If the next page starts with a qualified 10 at the next scheduled date on the same definition, the single new edge joins 9 to 10. A definition change there gives four runs.

### LLD-SBX-A01-000650#V02

The signed amounts 0, 4, −3, 0, −1, 2, −2 and 1 give three gains totaling seven, three losses totaling six in magnitude and two unchanged positions. A range of −3 to 4 puts zero three sevenths of the way up. A range from zero to four hides all three losses and cannot justify the net increase of one.
