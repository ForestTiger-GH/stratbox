# LLD-SBX-A01-001290 · Fund documents and converted deposits

**A converted deposit table can refer to the correct original and still reverse an adjustment.** This proposed [fund document reading](../../../02-What/01-Stratbox/02-Publisher-coverage/18-Fund-volume-shares-and-deposits.md#1-the-claim-made-by-the-title) checks [association, position and fidelity](../../../03-How/01-Stratbox/02-Collection-and-decoding/13-Checking-fund-reports-and-converted-deposits.md) independently for fund volume, preferred shares and deposits with VEB.

[Direct dependencies](116-Fund-documents-dependencies.md#lld-sbx-a01-001290) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000080#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000080m01) · [R02](#lld-sbx-a01-001290r02). Resolves the financial subject, actual date and supported document grid.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R01](#lld-sbx-a01-001290r01). Supplies the eligible original at the required information cutoff.
- Contributes [ARC-SBX-A01-000250#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000250m02) · [R01](#lld-sbx-a01-001290r01). Establishes the original and converted occurrences and bounded read.
- Contributes [ARC-SBX-A01-000250#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000250m03) · [R01](#lld-sbx-a01-001290r01). Checks preservation of signs, headings, identifiers and measured values through conversion.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R03](#lld-sbx-a01-001290r03). Verifies quantity and scale without changing the denomination.

## Contents

1. Bind the actual original and any conversion.
2. Select the applicable grid.
3. Identify the observation and its units.
4. Qualify the reading.

## 1. Bind the original

### LLD-SBX-A01-001290#I01

**FIXED.** The fiscal interpreter owns the economic identity and bounded source finding. The file adapter owns the material it actually read or converted. An associated copy can support a statement about that copy while leaving fidelity to its source open.

### LLD-SBX-A01-001290#R01

Resolve the [actual report attachment](109-LLD-SBX-A01-001260-Fiscal-selection.md#lld-sbx-a01-001260r02) under its native issue and cutoff. For volume and preferred shares inspect the DOCX original. For deposits require the actual DOC. Distinguish custody of that body, permission to read it, permission to convert, capability and the right to retain a derivative. A retained original remains evidence even when its table cannot be read.

**BOUNDED_OPEN.** Use an eligible existing deposit conversion or a specifically authorized conversion to DOCX. Bind exact parent and output identities, responsible operation, result, observed limitations and selected reading. Check original and converted subject, date, headings, row and column alignment, notes, identifiers, strings, number tokens and signs at the affected positions. An independent native comparison is required for promised source fidelity. A successful conversion receipt alone establishes association. A dropped minus sign disputes the affected quantity. Preserve the native evidence.

## 2. Establish the applicable table

### LLD-SBX-A01-001290#R02

Require the governing heading to identify the National Wealth Fund and the requested role. Volume requires whole fund volume without a competing placement identity. Shares require both share and preferred status. Deposits require both deposits and VEB. A narrative mention or filename cannot fill a missing condition.

Resolve one applicable as-of date or a labeled date for each observation under a heading that permits a history. Require agreement where both apply. Keep competing fixed dates unresolved. Never take a position day from a download or a narrative example. Require one eligible grid with a single identifiable header, distinct nonempty field names, aligned data rows and a known interpretation of every column. Derive and retain the actual coordinates. Reject unexplained overhangs, short rows, ambiguous merges or competing grids. Retain prose outside this table profile within authority.

## 3. Establish distinct positions

### LLD-SBX-A01-001290#R03

For volume key the observation by whole fund, actual day and quantity including its currency or percentage basis. For a placement add native institution or issuer and actual contract, instrument or issue identifier. Preserve original aliases and resolve them before testing multiplicity. Two contracts at one institution can contribute two positions. A published total for those contracts supplies a separate control. Hold a missing identity or competing duplicate at the affected key.

Keep outstanding amount, nominal value and valuation distinct. Require quantity, status, date, valuation terms, currency and actual multiplier. For RUB, USD, EUR and CNY support unit, thousand, million and billion. Multiply the exact signed decimal coefficient by the verified integer multiplier and retain scale and precision. Preserve the original and refuse an implicit exchange. For the GDP percentage apply the [verified percentage representation](113-LLD-SBX-A01-001280-Fund-positions.md#lld-sbx-a01-001280r02). A supported percentage cannot supply the missing monetary role, the GDP denominator or any movement observation.

## 4. Qualify the actual reading

### LLD-SBX-A01-001290#R04

Match requested fields and roles to the [inspected material](../07-Delivery-and-reader-evidence/19-LLD-SBX-A01-000510-Members-and-companions.md#lld-sbx-a01-000510r02) and verified native positions. Keep exact extraction scope, date, comparison performed, omitted cells, protection, competing values and unexamined portions. Distinguish extraction, source fidelity, independent numerical confirmation and whole-report coverage. A dated placement gives no period flow or independent liquidity determination.

Bound document parts, expanded bytes, rows, fields, numeric width, conversion work and elapsed time. An incomplete search can leave grid uniqueness open. On recovery verify surviving material and authority before crediting prior checks. A replacement conversion reopens every affected comparison. Transfer of either document or its evidence needs its own grant.

### LLD-SBX-A01-001290#V01

A preferred issue has nominal two million RUB and valuation 1.8 million RUB. The positions give 2,000,000 and 1,800,000 in base units on their respective roles. Neither can replace the other. Two labels for that same nominal position still require resolution.

### LLD-SBX-A01-001290#V02

The selected deposit adjustment is −7 in the original and +7 in the conversion. Matching headings, dates and conversion identity leave this reading disputed. A second eligible grid defeats uniqueness even after sign repair. An independent volume table containing only a qualified GDP percentage still supplies no fund amount.
