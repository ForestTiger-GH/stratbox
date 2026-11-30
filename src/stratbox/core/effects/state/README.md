# Effect state

[Persistent state](persistent.py) provides atomic begin, revision-checked
settlement, bounded hot receipts, transparent archived evidence and explicit
writer fencing. Its checkpoint view is read-only.

[Cache ownership](cache.py) binds every observed receipt to one ledger authority
and protects active logical consumers. Receipt observation and bounded counters
use a short cache lock; ledger calls hold a separate protocol lock. An unrelated
durable read or write therefore cannot hold up coordinator status, cancellation
or metrics through a cache lookup. [Recovery](recovery.py) verifies exact
overlap with surviving authority before a coordinated writer transfer.
