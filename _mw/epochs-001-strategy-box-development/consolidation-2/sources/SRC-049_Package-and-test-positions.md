# Which package and test files are in the comparison?

Work 09 under DEC-389 at 0bc8cfbf239485b0f96c486d3ba9eec159618b1f. Use sources/SRC-001,005,007,014,047–048, coverage/SRC-293–294 and the unchanged program and publication separation. For subsequent 05–06 work give each current leaf a reproducible position. This supplements earlier groups and preserves their keys. No change of research identity.

## 1. Two inventories

At 9340d34e1e5a2eb9080a5e7833267cd6dfd9fae6 read recursive Git trees under src and tests separately, checking nontruncation. Compare each leaf in both directions with a second listing of the actual Git objects including mode, kind, path, object and size. All 2,676 paths match. All have regular mode 100644. Count distinct paths even when objects are identical. Use the same one-based byte order by full path as SRC-294, separately within src/stratbox and tests. Here P denotes the package ordinal only and T in a table denotes a test ordinal, identical to G040. Keep the original cut name T outside those tables.

The product tree 1fbb062c404b6fd409d02fa60c7cd43e7c97f9e6 contains 2,039 leaves, 1,902 distinct blobs and 10,389,948 bytes. All preparation addresses G029–039 still have their original object IDs. Add the separate M1 subtree at SRC-014. Compared to the earlier cut bf9cef2f, these three additions are the only differences in these two groups. No test or existing package path was displaced.

| Prior group | P | Files | Python | Bytes |
| --- | --- | ---: | ---: | ---: |
| G029–030 introduction and entry | 1–2 | 2 | 1 | 1073 |
| G031 actions | 3–422 | 420 | 418 | 1182796 |
| G032 core | 423–750 | 328 | 309 | 2500471 |
| G033 domains | 751–1557 | 807 | 776 | 3007619 |
| G034 extensions | 1558 | 1 | 1 | 4244 |
| G035 forecasting | 1559–1571 | 13 | 13 | 66194 |
| M1 statements | 1572–1574 | 3 | 0 | 452 |
| G036 type marker | 1575 | 1 | 0 | 0 |
| G037 SDK | 1576–1758 | 183 | 181 | 1730754 |
| G038 shared | 1759–2038 | 280 | 251 | 1895698 |
| G039 transfer | 2039 | 1 | 1 | 647 |

There are also 60 Markdown, eighteen CSV, five JSON, two text, one register, one marker and one workbook among the 88 non-Python paths. These counts describe the source checkout. Installation and archive inclusion require the separate predicates at SRC-293.

## 2. Test provenance

Tree 628ddf83d059fb6ce8fe9f5fda354b40d6d49056 contains 637 leaves, 631 distinct objects and 6,194,180 bytes. All preparation paths survive. Compare the original tree aac648a815ac2b117cdf76121175c17522a212fd at SRC-001 with this tree. Only three bodies changed, the notebook observations at G040 316,320,329. Their lengths grew by 418,132 and 204 bytes to 11,876, 41,598 and 2,435 respectively. The 754-byte difference reconciles with the aggregate. Keep the earlier change explanation in SRC-007.

| T | Owner | Files | Python | Bytes |
| --- | --- | ---: | ---: | ---: |
| 1–36 | Action checks | 36 | 36 | 286099 |
| 37–50 | Architecture checks | 14 | 13 | 86679 |
| 51–74 | SORS restoration | 24 | 24 | 155572 |
| 75 | Test configuration | 1 | 1 | 966 |
| 76–244 | Core checks | 169 | 169 | 1689642 |
| 245–281 | Domain checks | 37 | 37 | 261493 |
| 282–299 | Fixtures | 18 | 0 | 1118793 |
| 300–302 | Forecasting | 3 | 3 | 14858 |
| 303–483 | Integration | 181 | 181 | 1643640 |
| 484–488 | Performance | 5 | 5 | 20830 |
| 489–490 | Product helpers | 2 | 2 | 20733 |
| 491–502 | SDK | 12 | 12 | 97548 |
| 503–504 | Smoke | 2 | 2 | 8855 |
| 505 | Extension surface | 1 | 1 | 1716 |
| 506–637 | Unit | 132 | 132 | 786756 |

Keep the ten CSV, six JSON, two HTML and one Markdown positions even when a test file is the only direct reader. A repeated empty body or a function bearing the same name is no basis to collapse locations. Reopen for changed paths, tree or edition. Continue to claim and consumer comparison before treating a located path as a reviewed contribution.
