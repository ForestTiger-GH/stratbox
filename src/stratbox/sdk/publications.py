"""Finite publisher operations for notebooks, schedulers and applications."""
from __future__ import annotations

from contextlib import nullcontext
from threading import RLock
from uuid import uuid4

from stratbox.actions.model.targets import FeedTarget
from stratbox.shared.errors import StratboxError, StratboxValueError


def _limit(value, maximum):
    if type(value) is not int or not 1 <= value <= maximum:
        raise StratboxValueError('evidence.scan_limit')
    return value


class PublicationAPI:
    """One owner for checkpoints, release jobs and bounded notification delivery."""

    def __init__(self, box):
        self._box = box
        self._lock = RLock()

    @property
    def _profile(self):
        self._box._check_open()
        if self._box._profile is None:
            raise ValueError('Publication monitoring requires a persistent LocalProfile.')
        return self._box._profile

    def feeds(self, *, group=None):
        """Return the monitoring feeds of active publishers in the requested group."""
        from stratbox.actions.catalog.publication_policy import restricted_feeds
        return tuple(sorted(feed.id for feed in restricted_feeds(self._box.domains, group=group)))

    def _purpose(self, feed):
        if feed not in self.feeds():
            raise StratboxValueError('publication.observation_scope_invalid')
        return self._box.sources.descriptor(feed).purpose

    def status(self, feed=None, *, group=None):
        """One short current row per family. No history, jobs, cards or subscription metadata."""
        selected = self.feeds(group=group)
        if feed is not None and feed not in selected:
            raise StratboxValueError('publication.observation_scope_invalid')
        if not selected:
            return {}
        summary = self._profile.store.lifecycle.publication_summary
        return {key: summary(key) for key in selected} if feed is None else summary(feed)

    def details(self, feed):
        """Read operational diagnostics separately, only on explicit request."""
        self._purpose(feed)
        profile = self._profile
        head = profile.store.lifecycle.publication_state(feed)
        for sub, subscription in head.get('subscriptions', {}).items():
            state = profile.providers['notification_state']
            subscription.update(checkpoint=state.checkpoint(sub), pending_count=state.pending_count(sub))
        return head

    def preview(self, feed, *, index=None, baseline=None):
        """Read or replay a listing without changing a subscription or checkpoint."""
        self._purpose(feed)
        inputs = {}
        if index is not None:
            inputs['index'] = index
        if baseline is None and self._box._profile is not None:
            baseline = self.status(feed).get('day')
        if baseline:
            inputs['baseline'] = baseline
        with self._box.invoke('operation.source.check', target=FeedTarget(feed), inputs=inputs) as result:
            result.require()
            return {k: result.output(k) for k in ('assessment', 'listing', 'selection', 'report')}

    def _observe(self, name, feed, inputs):
        profile = self._profile
        try:
            with self._box.invoke(name, target=FeedTarget(feed), inputs=inputs) as result:
                if result.outcome == 'succeeded':
                    return dict(result.output('decision'))
                codes = tuple(d.code for d in result.diagnostics)
                reason = next((code for code in codes if not code.startswith('acceptance.')),
                              codes[0] if codes else result.outcome)
        except (StratboxError, OSError) as exc:
            reason = getattr(exc, 'code', type(exc).__name__)
        owner = profile.store.lifecycle
        current = owner.publication_state(feed)
        return owner.record_publication(dict(feed=feed, sequence=current['sequence'], kind='failure',
                                            run_id=uuid4().hex, reason=reason, silent=bool(inputs.get('options'))))

    def watch(self, feed):
        """Advance a date-only feed. The first successful run is silent."""
        if self._purpose(feed) != 'observation_only':
            raise StratboxValueError('publication.observation_scope_invalid')
        with self._lock:
            return self._observe('operation.publication.watch', feed, {})

    def collect(self, feed, *, space=None, data_root=None, mode='incremental',
                period_from=None, period_to=None, notify=None, max_pages=5,
                max_documents=3, refresh=False):
        """Resume bounded discovery and release work. Only verified Markdown is persisted."""
        from stratbox.core.processing.publication_pages import window
        from stratbox.sdk.publication_documents import drain
        from stratbox.sdk.space import DataSpace
        if self._purpose(feed) != 'readable_release':
            raise StratboxValueError('publication.observation_scope_invalid')
        if space is not None and data_root is not None:
            raise ValueError('Supply one data space or one data root.')
        _limit(max_pages, 50)
        _limit(max_documents, 50)
        if mode == 'backfill' and (notify is None or notify is False):
            options = dict(period_from=period_from, period_to=period_to)
            window(options)
        elif (mode == 'incremental' and period_from is None and period_to is None
              and (notify is None or notify is True)):
            options = {}
        else:
            raise ValueError('Use incremental notifications or a silent bounded backfill.')
        profile = self._profile
        with self._lock:
            opened = (nullcontext(space) if space is not None else
                DataSpace.open(data_root if data_root is not None else profile.artifact_root / 'publications',
                               mode='offline', snapshot=self._box.snapshot))
            with opened as selected:
                known = profile.store.lifecycle.publication_state(feed).get('jobs', {})
                if any(job.get('space_id', selected.store.space_id) != selected.store.space_id
                       for job in known.values()):
                    raise ValueError('This feed belongs to another data space.')
                pages = []
                for _ in range(max_pages):
                    page = self._observe('operation.publication.collect', feed, {'options': options})
                    pages.append(page)
                    if page['status'] != 'window_pending':
                        break
                releases = drain(self._box, profile.store.lifecycle, selected, feed,
                                 limit=max_documents, refresh=refresh, options=options)
                return dict(feed=feed, root=str(selected.root), pages=tuple(pages),
                            complete=pages[-1].get('complete', False), releases=releases)

    def audit(self, feed, *, space):
        from stratbox.sdk.publication_documents import audit
        if self._purpose(feed) != 'readable_release':
            raise StratboxValueError('publication.observation_scope_invalid')
        return audit(space, self.details(feed))

    def export_readables(self, feed, *, space, data_root, issues=None):
        """Export checked Markdown to a separate local collection without overwriting files."""
        from stratbox.sdk.publication_documents import export
        if self._purpose(feed) != 'readable_release':
            raise StratboxValueError('publication.observation_scope_invalid')
        with self._lock:
            return export(space, self.details(feed), data_root, issues)

    def subscribe(self, feed, *, route):
        """Bind a logical notification route before observing. Idempotent across restarts."""
        from stratbox.sdk.publication_delivery import subscribe
        self._purpose(feed)
        with self._lock:
            return subscribe(self._profile, feed, route)

    def dispatch(self, *, group=None, max_pages=4, max_deliveries=20, deliver=True):
        """Prepare and resume only the selected subscriptions, up to a fixed journal cut."""
        from stratbox.sdk.publication_delivery import dispatch
        _limit(max_pages, 100)
        _limit(max_deliveries, 1000)
        selected = self.feeds(group=group)
        if not selected:
            return ()
        profile = self._profile
        with self._lock:
            cut = profile.journal.checkpoint().tail
            reports = []
            for feed in selected:
                head = profile.store.lifecycle.publication_state(feed)
                for entry in head.get('subscriptions', {}).values():
                    try:
                        reports.append(dispatch(self._box, profile, feed, entry, cut,
                            max_pages=max_pages, max_deliveries=max_deliveries, deliver=deliver))
                    except (StratboxError, OSError, ValueError) as exc:
                        reports.append(dict(feed=feed, subscription_id=entry['id'],
                                            error=getattr(exc, 'code', type(exc).__name__)))
            return tuple(reports)

    def run(self, *, group=None, space=None, data_root=None, deliver=True):
        """Check selected feeds independently and drain their queues even after a source outage."""
        reports = {}
        for feed in self.feeds(group=group):
            try:
                reports[feed] = (self.watch(feed) if self._purpose(feed) == 'observation_only'
                    else self.collect(feed, space=space, data_root=data_root))
            except (StratboxError, OSError, ValueError) as exc:
                reports[feed] = {'status': 'unavailable', 'reason': getattr(exc, 'code', type(exc).__name__)}
        return dict(feeds=reports, notifications=self.dispatch(group=group, deliver=deliver))
