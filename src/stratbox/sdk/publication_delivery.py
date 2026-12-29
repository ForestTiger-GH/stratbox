"""Finite notification dispatch for durable publication subscriptions."""
from stratbox.core.notifications import recover_journal_cursor
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.errors import StratboxValueError


def _policy(feed, entry):
    return {'subscription_id': entry['id'], 'route': entry['route'],
            'selector': {'watch_id': feed, 'publication_notice': True}}


def _register(profile, feed, entry):
    journal, state = profile.journal, profile.providers['notification_state']
    sub = entry['id']
    policy = _policy(feed, entry)
    if sub not in journal.checkpoint().consumers:
        journal.register_consumer(sub, after=entry['start'])
    state.register(sub, stream_id=journal.stream_id, after=entry['start'],
                   selector=policy['selector'], route=entry['route'])
    return policy


def subscribe(profile, feed, route):
    """Reuse the original start even after a crash halfway through registration."""
    if not isinstance(route, str) or not route.strip() or len(route) > 160:
        raise StratboxValueError('notification.invalid_selector')
    identity = 'publication.' + fingerprint((feed, route))
    store = profile.store.lifecycle
    head = store.publication_state(feed)
    entry = head.get('subscriptions', {}).get(identity)
    if entry is None:
        entry = store.record_publication(dict(feed=feed, sequence=head['sequence'],
            kind='subscription', run_id=identity, route=route, subscription_id=identity,
            start=profile.journal.checkpoint().tail))
        if entry.get('status') == 'superseded':
            raise StratboxValueError('evidence.commit_conflict')
    _register(profile, feed, entry)
    return identity


def _deliver(box, profile, intent):
    """Resolve unknown outcomes before completing an existing intent."""
    previous = profile.providers['effect_state'].get(intent['id'])
    if previous and previous.status == 'rejected':
        return 'rejected'
    if previous and previous.status in ('unknown', 'pending'):
        with box.invoke('command.notification.reconcile', inputs={'receipt': previous}) as result:
            if result.outcome != 'succeeded' or result.output('assessment').status != 'confirmed':
                return 'unknown'
    with box.invoke('command.notification.deliver', inputs={'intent': intent}) as result:
        if result.outcome == 'succeeded':
            return 'confirmed'
        return next((d.code for d in result.diagnostics if d.code.startswith('provider.')), result.outcome)


def dispatch(box, profile, feed, entry, cut, *, max_pages, max_deliveries, deliver):
    state = profile.providers['notification_state']
    journal = profile.journal
    policy = _register(profile, feed, entry)
    sub = policy['subscription_id']
    restored = recover_journal_cursor(journal, state, sub, max_pages=max_pages)
    pos = restored['sequence']
    if restored['complete']:
        for _ in range(max_pages):
            if pos >= cut:
                break
            limit = min(500, cut - pos)
            page = journal.read_page(after=pos, limit=limit, scan_limit=limit)
            if not pos < page.scanned_through <= cut:
                raise StratboxValueError('notification.sequence_gap')
            with box.invoke('command.notification.prepare', inputs={'page': page},
                            parameters=policy) as result:
                result.require()
            pos = journal.acknowledge(sub, page)
    outcomes = {}
    if deliver:
        for intent in state.pending(sub, limit=max_deliveries):
            outcomes[intent['id']] = _deliver(box, profile, intent)
    return dict(feed=feed, subscription_id=sub, scanned_through=pos, cut=cut,
                caught_up=pos >= cut, deliveries=outcomes,
                pending=state.pending_count(sub))
