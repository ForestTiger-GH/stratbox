"""Contiguous journal consumption proofs and content-pinned replay admission."""
from dataclasses import dataclass, field, replace
from collections.abc import Mapping
from itertools import islice
import json

from stratbox.shared.data.journal import JournalFact, JournalPage
from stratbox.core.storage.filestore.types import MutationRejected
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.codecs.immutable import immutable
from stratbox.shared.data.codecs.canonical import canonical_tree

MAX_PAGE_POSITIONS = 10000
MAX_ACCEPTANCE_MEMBERS = 10000
MAX_MEMBER_BYTES = 64 * 1024**2
MEMBER_PAGE_BYTES = 1024**2
MEMBER_PAGE_ITEMS = 128
MEMBER_FIELDS = frozenset({'output_name', 'accepted_value_id', 'value_identity', 'data_stage',
    'output_role', 'output_disposition', 'producer_outcome', 'producer_action_id',
    'producer_authority', 'source_id', 'issue_id', 'asset_id'})
MEMBER_SUMMARY_FIELDS = MEMBER_FIELDS | {'accepted_use_ref', 'record_ref', 'forwarded',
    'action_stage', 'action_id', 'action_kind', 'output_authority_epoch'}


class NotificationRejected(MutationRejected, ValueError):
    def __init__(self, code):
        super().__init__(code, code=code)


@dataclass(frozen=True)
class Consumption:
    stream_id: str | None
    after: int
    through: int
    facts: tuple[JournalFact, ...]
    retained_after: int = 0


@dataclass(frozen=True)
class Selection:
    fact: JournalFact
    member: Mapping | None = None


@dataclass
class _MemberBudget:
    bytes_left: int = field(default_factory=lambda: MAX_MEMBER_BYTES)
    members_left: int = field(default_factory=lambda: MAX_ACCEPTANCE_MEMBERS)

    def consume(self, size, members=0):
        if size > self.bytes_left or members > self.members_left:
            raise NotificationRejected('notification.member_limit')
        self.bytes_left -= size
        self.members_left -= members


def _member_summary(record, budget):
    summary = immutable({key: value for key, value in record.items() if key in MEMBER_SUMMARY_FIELDS})
    encoded = json.dumps(canonical_tree(summary), sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()
    budget.consume(len(encoded))
    return summary


@dataclass(frozen=True)
class _MemberViews:
    evidence: object
    fact: JournalFact
    checkpoint: object

    def __iter__(self):
        return self.read(_MemberBudget())

    def read(self, budget):
        """Charge compact reads before advancing, with no shared-proof expansion."""
        self.checkpoint()
        if budget.bytes_left < 1:
            raise NotificationRejected('notification.member_limit')
        details = self.fact.data.get('details_ref')
        try:
            common = self.evidence.resolve_fact(self.fact, max_bytes=budget.bytes_left).data
        except ValueError as error:
            if getattr(error, 'code', None) == 'evidence.object_limit':
                raise NotificationRejected('notification.member_limit') from error
            raise
        if details is not None:
            budget.consume(details.size)
        common = {key: value for key, value in common.items() if key in MEMBER_SUMMARY_FIELDS}
        cursor, offset = None, 0
        while True:
            self.checkpoint()
            if budget.bytes_left < 1 or budget.members_left < 1 and offset < self.fact.data.get('member_count', 0):
                raise NotificationRejected('notification.member_limit')
            requested = max(1, min(MEMBER_PAGE_ITEMS, budget.members_left))
            try:
                page = self.evidence.acceptance_page(self.fact, limit=requested,
                    scan_limit=requested, max_bytes=min(MEMBER_PAGE_BYTES, budget.bytes_left), cursor=cursor)
            except ValueError as error:
                if getattr(error, 'code', None) == 'evidence.page_limit':
                    raise NotificationRejected('notification.member_limit') from error
                raise
            entries = page['entries']
            if (page['offset'] != offset or page['scanned'] != len(entries)
                    or page['total'] != self.fact.data.get('member_count')):
                raise NotificationRejected('notification.invalid_fact')
            budget.consume(page['bytes_used'], page['scanned'])
            for record in entries:
                yield _member_summary({**common, **record}, budget)
            offset += len(entries)
            if not page['has_more']:
                if offset != page['total']:
                    raise NotificationRejected('notification.invalid_fact')
                return
            if not entries or not page['next_cursor'] or page['next_cursor'] == cursor:
                raise NotificationRejected('notification.invalid_fact')
            cursor = page['next_cursor']


def member_views(evidence, fact, *, checkpoint=lambda: None):
    """Return lazy compact members, sharing the preparation's finite read budget."""
    return _MemberViews(evidence, fact, checkpoint)


def verify_journal_source(journal, source):
    """Bind every supplied event and scanned position to the configured journal."""
    if isinstance(source, JournalPage):
        stream, after, through, facts = source.stream_id, source.after, source.scanned_through, source.facts
        run_id = source.filters.get('run_id')
    else:
        facts = tuple(source)
        if not facts:
            return
        stream, after, through, run_id = facts[0].stream_id, facts[0].sequence - 1, facts[-1].sequence, None
    head = journal.checkpoint()
    if stream != head.stream_id:
        raise NotificationRejected('notification.journal_stream_changed')
    if after < head.retained_after:
        raise NotificationRejected('notification.cursor_expired')
    if not after <= through <= head.tail or isinstance(source, JournalPage) and source.tail > head.tail:
        raise NotificationRejected('notification.invalid_fact')
    if through == after:
        if facts:
            raise NotificationRejected('notification.invalid_fact')
        return
    expected = journal.read_page(after=after, limit=MAX_PAGE_POSITIONS, run_id=run_id,
        scan_limit=through - after, max_bytes=64 * 1024**2)
    if expected.scanned_through != through or fingerprint(expected.facts) != fingerprint(facts):
        raise NotificationRejected('notification.invalid_fact')


def selected(fact, selector):
    if fact.data.get('origin') == 'notification' and selector.get('origin') != 'notification':
        return False
    return all(getattr(fact, key, fact.data.get(key)) == value for key, value in selector.items())


def selections(fact, selector, resolve_members, budget=None):
    member_selector = {key: value for key, value in selector.items() if key in MEMBER_FIELDS}
    grouped = fact.kind in {'acceptance.committed', 'output.reported'} and 'manifest_ref' in fact.data
    if not grouped or not member_selector:
        return (Selection(fact),) if selected(fact, selector) else ()
    if not selected(fact, {key: value for key, value in selector.items() if key not in MEMBER_FIELDS}):
        return ()
    if resolve_members is None:
        raise NotificationRejected('notification.member_resolver_required')
    budget = budget if budget is not None else _MemberBudget()
    resolved = resolve_members(fact)
    members = resolved.read(budget) if isinstance(resolved, _MemberViews) else resolved
    result = []
    for member in members:
        if not isinstance(resolved, _MemberViews):
            budget.consume(0, 1)
            member = _member_summary(member, budget)
        if all(member.get(key) == value for key, value in member_selector.items()):
            result.append(Selection(fact, member))
    return tuple(result)


def normalize(source, selector):
    """Bare facts certify only their own contiguous extent; a page certifies its scan."""
    if not isinstance(selector, Mapping):
        raise NotificationRejected('notification.invalid_selector')
    if isinstance(source, JournalPage):
        if source.scanned_through - source.after > MAX_PAGE_POSITIONS:
            raise NotificationRejected('notification.page_limit')
        if any(selector.get(key) != value for key, value in source.filters.items()):
            raise NotificationRejected('notification.page_filter_not_bound')
        facts = source.facts
        stream, after, through, retained = source.stream_id, source.after, source.scanned_through, source.retained_after
    else:
        facts = tuple(islice(iter(source), MAX_PAGE_POSITIONS + 1))
        if len(facts) > MAX_PAGE_POSITIONS:
            raise NotificationRejected('notification.page_limit')
        stream, after, through, retained = None, 0, 0, 0
    snapshots = []
    previous = None
    for fact in facts:
        if not isinstance(fact, JournalFact) or type(fact.sequence) is not int or fact.sequence < 1:
            raise NotificationRejected('notification.invalid_fact')
        if not isinstance(fact.stream_id, str) or not fact.stream_id:
            raise NotificationRejected('notification.mixed_or_unknown_fact_stream')
        if previous is not None and fact.sequence <= previous:
            raise NotificationRejected('notification.duplicate_or_reordered_fact')
        if not isinstance(source, JournalPage) and previous is not None and fact.sequence != previous + 1:
            raise NotificationRejected('notification.sequence_gap')
        if stream is not None and fact.stream_id != stream:
            raise NotificationRejected('notification.mixed_or_unknown_fact_stream')
        stream, previous = fact.stream_id, fact.sequence
        snapshots.append(replace(fact, data=immutable(fact.data)))
    if not isinstance(source, JournalPage) and snapshots:
        after, through = snapshots[0].sequence - 1, snapshots[-1].sequence
    return Consumption(stream, after, through, tuple(snapshots), retained)


def prepare_consumption(page, *, cursor, previous_stream, seen, selector,
                        resolve_members=None, max_additions=MAX_PAGE_POSITIONS):
    """Return a staged cursor and ledger delta without mutating any owner."""
    if page.stream_id is not None and previous_stream is not None and page.stream_id != previous_stream:
        raise NotificationRejected('notification.journal_stream_changed')
    if cursor < page.retained_after:
        raise NotificationRejected('notification.cursor_expired')
    if page.after > cursor:
        raise NotificationRejected('notification.sequence_gap')
    supplied = {fact.sequence: fact for fact in page.facts}
    updates, additions = {}, []
    member_budget = _MemberBudget()
    for sequence in range(page.after + 1, page.through + 1):
        fact = supplied.get(sequence)
        matches = selections(fact, selector, resolve_members, member_budget) if fact is not None else ()
        admitted = bool(matches)
        identity = fingerprint(fact) if fact is not None else None
        if sequence <= cursor:
            if sequence not in seen:
                raise NotificationRejected('notification.replay_expired')
            previous_identity, previous_selected = seen[sequence]
            if fact is None:
                if previous_selected:
                    raise NotificationRejected('notification.replay_content_conflict')
            elif previous_identity is None:
                if admitted:
                    raise NotificationRejected('notification.replay_content_conflict')
                updates[sequence] = identity, False
            elif previous_identity != identity:
                raise NotificationRejected('notification.replay_content_conflict')
        else:
            updates[sequence] = identity, admitted
            if admitted:
                if len(additions) + len(matches) > max_additions:
                    raise NotificationRejected('notification.capacity_exhausted')
                additions.extend(matches)
    return max(cursor, page.through), page.stream_id or previous_stream, updates, tuple(additions)
