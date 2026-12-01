"""Bounded read entrances to canonical evidence and derived source state."""
from stratbox.shared.data.state_evidence import AcceptedUseRef, AuthorityQuery
from stratbox.shared.errors import StratboxValueError
from stratbox.sdk.evidence_models import AcceptancePage, EvidenceSummary


class EvidenceAPI:
    """Exact committed evidence, authority and direct/reverse dependencies."""
    def __init__(self, box):
        self._box = box

    @property
    def _journal(self):
        return self._box.session.journal

    def bind(self, reference):
        """Select an exact accepted body as a deferred ordinary action input."""
        from stratbox.actions.plan.models import CanonicalValueRef
        return CanonicalValueRef(reference)

    def accepted(self, reference, *, max_bytes=4 * 1024**2):
        return self._journal.accepted_record(reference, max_bytes=max_bytes)

    def summary(self, reference, *, max_bytes=1024**2):
        return EvidenceSummary.from_record(self._journal.accepted_summary(reference, max_bytes=max_bytes))

    def value(self, reference, *, max_bytes=4 * 1024**2):
        return self._journal.value(reference, max_bytes=max_bytes)

    def read(self, reference, *, max_bytes=4 * 1024**2):
        return self._journal.read_object(reference, max_bytes=max_bytes)

    def proof(self, reference, *, max_bytes=4*1024**2):
        return self._journal.proof(reference, max_bytes=max_bytes)

    def authority(self, query):
        return self._journal.authority(query)

    def knowledge_cut(self):
        return self._journal.knowledge_cut()

    def basis(self, query):
        return self._journal.basis_uses(query)

    def changes(self, query):
        return self._journal.changes(query)

    def currentness(self, request):
        return self._journal.currentness(request)

    def impact(self, request):
        return self._journal.impact(request)

    def source_change(self, previous_ref, candidate_ref, *, observed_at=None, max_bytes=4*1024**2):
        """Build an observed source-content change from exact qualified uses."""
        from stratbox.sdk.source_changes import source_change
        return source_change(self._journal, previous_ref, candidate_ref,
            observed_at=observed_at, max_bytes=max_bytes)

    def result_supersession(self, old_ref, new_ref, *, observed_at=None,max_scan=10000,max_bytes=4*1024**2):
        """Build a qualified exact scientific successor candidate without mutation."""
        return self._journal.supersession_candidate(old_ref,new_ref,observed_at=observed_at,
            max_scan=max_scan,max_bytes=max_bytes)

    def qualifications(self, reference, *, limit=100, scan_limit=1000, max_bytes=1024**2, cursor=None, cut=None):
        """Read exact committed claims; equal content establishes no claim transfer."""
        return self._journal.qualifications(reference, limit=limit, scan_limit=scan_limit,
            max_bytes=max_bytes, cursor=cursor, cut=cut)

    def dependencies(self, reference, *, reverse=False, limit=100, scan_limit=1000,
                     max_bytes=1024**2, cursor=None):
        return self._journal.dependencies(reference, reverse=reverse, limit=limit,
            scan_limit=scan_limit, max_bytes=max_bytes, cursor=cursor)

    def fact(self, fact, *, max_bytes=4 * 1024**2):
        return self._journal.resolve_fact(fact, max_bytes=max_bytes)

    def acceptance(self, fact, *, limit=100, scan_limit=1000, max_bytes=1024**2, cursor=None):
        """Return compact member summaries with an exact manifest and continuation."""
        return AcceptancePage.from_mapping(self._journal.acceptance_page(fact, limit=limit,
            scan_limit=scan_limit, max_bytes=max_bytes, cursor=cursor))


class StateAPI:
    """A projection cut and a query budget are visible at every read entrance."""
    def __init__(self, box):
        self._box = box

    @property
    def _store(self):
        return self._box.session.resolve_provider('source_state')

    def advance(self, *, page_limit=256, max_pages=8):
        from stratbox.core.observability.projections import SourceStateIndex
        return SourceStateIndex(self._store).advance(self._box.session.journal,
            page_limit=page_limit, max_pages=max_pages)

    def read(self, keys, *, minimum_applied_through=0, limit=100, max_bytes=1024**2,
             scan_limit=10000, cursor=None, view='current', stages=(), basis_identity=None,
             producer_action_id=None, accepted_ids=()):
        return self._store.read(keys, stream_id=self._box.session.journal.stream_id,
            minimum_applied_through=minimum_applied_through, limit=limit, max_bytes=max_bytes,
            scan_limit=scan_limit, cursor=cursor, view=view, stages=stages,
            basis_identity=basis_identity, producer_action_id=producer_action_id, accepted_ids=accepted_ids)

    def query(self, query, *, horizon=None, budget=None):
        return self._store.query(query, horizon=horizon, budget=budget)

    def result(self, reference, *, max_bytes=1024**2):
        return self._store.result(reference, max_bytes=max_bytes)

    def links(self, reference, *, keys=(), horizon=None, budget=None, cursor=None, view='history'):
        return self._store.links(reference, keys=keys, horizon=horizon, budget=budget,cursor=cursor,view=view)
