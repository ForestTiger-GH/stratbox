# LLD-SBX-A01-001390 · Indicator tokens and coverage

**A percent sign can be an instruction, a unit or just literal text.** This proposed [indicator reading](../../../02-What/01-Stratbox/02-Publisher-coverage/20-Short-term-economic-indicators.md#4-number-and-state) resolves the [actual representation and coverage](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/17-Reading-KEP2-indicators.md) before allowing numerical use. The same token rules apply to a qualified [regional industrial position](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/18-Reading-regional-industrial-comparisons.md).

[Direct dependencies](136-Indicator-tokens-dependencies.md#lld-sbx-a01-001390) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000090#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000090m01) · [R02](#lld-sbx-a01-001390r02). Identifies the actual economic unit, multiplier and percentage representation.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R01](#lld-sbx-a01-001390r01). Confirms the source edition for the chosen observation.
- Contributes [ARC-SBX-A01-000250#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000250m02) · [R01](#lld-sbx-a01-001390r01). Preserves the actual token, applicable format and stored formula evidence.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R02](#lld-sbx-a01-001390r02). Qualifies the exact unit conversion.

## Contents

1. Bind the actual cell.
2. Establish meaning and scale.
3. Preserve the observed state.
4. Determine frequency coverage.

## 1. Bind the original

### LLD-SBX-A01-001390#I01

**FIXED.** The economic indicator interpreter owns the resulting value and status. An adapter can recover an exact token or a supported formula result. It cannot infer the economic unit from the displayed digits.

### LLD-SBX-A01-001390#R01

For the selected [actual material](131-LLD-SBX-A01-001370-Rosstat-issues.md#lld-sbx-a01-001370r02) bind issue, revision, table, section, source row and column, measure, actual period words and year, calendar and comparison role. For national series require the [resolved section](133-LLD-SBX-A01-001380-KEP2-calendar.md#lld-sbx-a01-001380r02), [actual calendar](133-LLD-SBX-A01-001380-KEP2-calendar.md#lld-sbx-a01-001380r03) and [governing row](133-LLD-SBX-A01-001380-KEP2-calendar.md#lld-sbx-a01-001380r04). For an industrial reading require the relevant worksheet, date, headings, territory and methodological evidence at the caller. Keep the original token, native text or numeric type, effective format, formula and stored result, notes, unit, multiplier and qualifiers with the occurrence.

Resolve field and note boundaries before recognizing a number. Match decimal comma or point and any grouping to the established source convention. Separate a verified note marker from the numeric field. A superscript in a unit belongs to the unit. Do not remove arbitrary punctuation, concatenate fragments or guess whether a comma separates groups. Hold an ambiguous token or formula without a supported result. Local evaluation cannot supply a missing original result.

## 2. Establish one supported representation

### LLD-SBX-A01-001390#R02

For a level match the economic concept and one supported unit using the complete title, applicable headings, notes and permitted clarifications. Require a multiplier of one, thousand, million or billion. Retain the native decimal coefficient and scale, multiplying by that factor exactly once for base-unit conversion. A supplied clarification can resolve an omitted term within authority. Preserve the conflict when it contradicts an explicit issuer unit.

For an index require percent at scale one and a comparison with equality at 100. For a numeric fraction with an active percentage format multiply the decimal value by 100. For an explicitly literal percent value parse the number on the stated percent scale. For a stored percent magnitude with verified scale read it directly. Resolve the effective number-format section for this value. Quoted and escaped percent glyphs cannot trigger scaling. A conflict or missing encoding rule leaves the conversion unresolved. Preserve both the original and interpreted quantity.

## 3. Preserve the original state

### LLD-SBX-A01-001390#R03

Classify each expected [position](../01-Issue-and-revision-selection/03-LLD-SBX-A01-000070-Publisher-and-table-scope.md#lld-sbx-a01-000070r03) by existence, physical reading and use decision. Keep a verified literal zero as a number. Preserve an absent row or column, physically empty cell, literal dash, explicit missing mark such as an ellipsis, X for explicit inapplicability, unknown text, protected input and failed interpretation separately. Require a source rule for new marks. A dash alone gives no number or reason. A blank establishes no suppression.

Carry original status into every projection. An otherwise valid number outside this product's time window stays an observed number with a separate use exclusion. A missing comparison heading can prevent an index use without defeating a verified adjacent level. Preserve a restricted reading internally only under authority.

## 4. Determine the actual extent

### LLD-SBX-A01-001390#R04

**BOUNDED_OPEN.** Check one qualified position, a stated excerpt or all selected topics, measures and periods at each requested frequency. Generate the expected keys independently. Resolve every candidate to the selected occurrence or a recorded alternative. Report, per frequency, intended and applicable positions, numbers including zeros, excluded, absent, marked, unexamined and unresolved positions. Keep the count of distinct requested roles separate from observed status counts. An interval with no numerical evidence can remain unconfirmed.

A full national year offers at most 17 calendar positions per series before other controls. Bound actual sheets, inspected cells, formula evidence, width and time independently. At a stop, preserve the affected unfinished set. Reassess all uses of a failed shared calendar and only the dependent uses of a local token or note. Recheck [the affected output set](../05-Selective-recomputation/05-LLD-SBX-A01-000060-Correction-impact.md#lld-sbx-a01-000060r02) after any revision of interpretation or evidence.

### LLD-SBX-A01-001390#V01

A stored 1.034 with active percentage formatting and literal 103.4% both yield 103.4. The number 1.034 followed by a quoted percent sign carries no such conversion by itself. Reading the literal 103.4% as a fraction would produce 10,340 and fail the role check.

### LLD-SBX-A01-001390#V02

One verified zero and eleven blanks give one numerical month. One X and eleven blanks give one explicitly inapplicable position and no numeric month. Twelve blanks in a confirmed run and a missing section also yield no numeric month but require different remedies. A complete quarterly row changes none of these findings.
