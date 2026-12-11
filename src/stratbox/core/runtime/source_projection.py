"""Compose source-state replay from its history, evidence and capacity ports."""

from stratbox.core.storage.source_state.projection import SourceStateIndex


def advance_source_state(source_state, journal, evidence, reconcile_capacity, *,
                         max_pages=10, page_limit=1000, consumer_id='source-state', through=None, check_cancelled=None):
    return SourceStateIndex(source_state, consumer_id=consumer_id).advance(journal,
        evidence=evidence, reconcile_capacity=reconcile_capacity,
        max_pages=max_pages, page_limit=page_limit, through=through, check_cancelled=check_cancelled)


def bind_source_state(store, source_state):
    def catch_up():
        return advance_source_state(source_state, store.journal, store.evidence,
            store.capacity.reconcile_projection_capacity, max_pages=1000, page_limit=1000)

    store.bind_source_state(source_state, catch_up=catch_up)
