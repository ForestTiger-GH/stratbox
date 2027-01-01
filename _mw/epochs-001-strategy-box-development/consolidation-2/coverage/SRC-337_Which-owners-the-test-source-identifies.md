# Which owner can the test source actually identify?

Work 05 under DEC-389 at 0bc8cfbf. Follow sources/SRC-049, G027 5–57, SRC-293–294, SRC-335–336 and verification/EVD-041 §4. For the editor assigning present-behavior checks find omissions from a search based on test names. Include every Python leaf from both trees. Path identity is primary. A mention, a callable path, a checked effect and a recorded run answer four different questions. No application import or test execution.

## 1. Count before interpreting

Parse decoded UTF-8 Python bodies including nested scopes and guarded branches. No path collision after dropping src, converting separators to dots and stripping the extension and a final __init__. There are 1,951 package files with 175,470 split lines including blanks, 1,143 classes and 7,597 synchronous or asynchronous function definitions. The 618 test files have 96,324 lines, 325 classes, 6,203 function definitions and 16,917 assert statements. All 3,825 definitions beginning test_ lie in the 588 test_*.py or *_test.py files. Every one of those files has such a definition. These are lexical counts. Decorators can multiply cases, helpers can check several conditions and an expected failure can contain no assert.

For A take the module named by import or from, resolving leading dots from the containing package. B adds from-items that themselves name files. L takes exact string constants starting with stratbox. up to the first colon when the prefix names a file. Count distinct package destinations from all test files, with no deduction for duplicates across columns. C follows B transitively. D follows B and L transitively. E adds every existing ancestor initializer and follows the same edges to a fixed point. Include named test helpers in traversal. Preserve bare sibling imports and constructed names for separate inspection. No ordinary package import head under stratbox lacks a module or namespace. No B edge from a package file names a test module.

| P owner | Files | A | B | L | C | D | E |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Entry | 1 | 1 | 1 | 0 | 1 | 1 | 1 |
| Actions | 418 | 81 | 84 | 7 | 298 | 320 | 417 |
| Core | 309 | 159 | 172 | 35 | 276 | 295 | 304 |
| Domains | 776 | 284 | 299 | 13 | 626 | 645 | 760 |
| Extensions | 1 | 1 | 1 | 0 | 1 | 1 | 1 |
| Forecasting | 13 | 3 | 3 | 0 | 12 | 13 | 13 |
| SDK | 181 | 87 | 99 | 6 | 177 | 180 | 181 |
| Shared | 251 | 97 | 102 | 7 | 244 | 246 | 250 |
| Transfer | 1 | 1 | 1 | 0 | 1 | 1 | 1 |
| All | 1951 | 714 | 762 | 68 | 1636 | 1702 | 1928 |

Without literal edges, adding ancestors to C yields 1,871. E adds 225 initializers to D and one other file, P398. P395.2 reexports its transitions function, which passes filters to the selected snapshot at P398.2–3. Thus an implicit parent can expose an additional call. Of 346 package initializers some serve only as namespace documentation. Full locators without a matching module led to four names. T44.12–24 compares substituted helpers and owners and T82.14–20 checks presentation of an example basis. Keep these invented targets out of broken production imports.

## 2. Compare the other direction

| T | Named files with tests | test_ definitions | assert | B | E |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1–36 | 35 | 237 | 691 | 105 | 1797 |
| 37–50 | 13 | 97 | 237 | 17 | 1747 |
| 51–74 | 22 | 101 | 337 | 66 | 1798 |
| 75 | 0 | 0 | 0 | 0 | 0 |
| 76–244 | 167 | 1280 | 5758 | 216 | 1752 |
| 245–281 | 30 | 218 | 763 | 180 | 1882 |
| 300–302 | 3 | 8 | 48 | 7 | 1747 |
| 303–483 | 176 | 1023 | 6210 | 310 | 1901 |
| 484–488 | 5 | 15 | 56 | 18 | 1747 |
| 489 | 0 | 0 | 5 | 18 | 1802 |
| 490 | 0 | 0 | 6 | 6 | 1747 |
| 491–502 | 12 | 81 | 415 | 38 | 1754 |
| 503–504 | 2 | 8 | 11 | 0 | 1832 |
| 505 | 1 | 4 | 0 | 2 | 1757 |
| 506–637 | 122 | 753 | 2380 | 288 | 1847 |

Restricting the roots to those 588 preserves the exact 1,928 package positions, yet reaches only 610 test files. T51,75,86 are test configuration, including selection of src and reporting of passed call measurements at T75.6–27. T52,85,489,490,589 need helper or local-name inspection. Smoke T503.5–15 loops through fourteen names including the package itself. T504 uses release scripts. B misses the former, E vastly exceeds the specific claims of both. The most generous search still misses confirmed dispatch cases in SRC-338.

The only common blob across trees is empty. Preserve P851,1575,2034 and T252,260,269,506,524,584 by path. Retain the 88 and 19 non-Python positions separately. Use the consumer tests in SRC-338 and SYN-320 before translating any incidence to a claim. Rebuild on a different cut, import resolver, file population, assertion criterion or entry mechanism.
