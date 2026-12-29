"""Publisher observations bound to the current feed and accepted graph inputs."""
from collections.abc import Mapping
from datetime import datetime, timezone, timedelta

from stratbox.actions.catalog.resolution import target_id
from stratbox.core.processing.publication_pages import window
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.publications import AssetSelection, PublicationAsset
from stratbox.shared.errors import StratboxValueError


def _asset(feed, job):
    return PublicationAsset(feed, job['issue'], 'main', job['url'], 'html',
        {key: job[key] for key in ('title', 'period', 'publication_date', 'publication_time')})


def read(inputs, settings, context):
    feed = target_id(context.target)
    if not feed:
        raise StratboxValueError('publication.observation_scope_invalid')
    head = context.provider('lifecycle').publication_state(feed)
    key = window(inputs.get('options'))
    cursor = head.get('cursor' if key == 'regular' else 'backfill', {})
    page = cursor.get('page', 1) if cursor.get('window') == key else 1
    selection = ()
    if 'issue' in inputs:
        job = head.get('jobs', {}).get(inputs['issue'])
        if job is None or job.get('reason') == 'conflicting_card':
            raise StratboxValueError('publication.observation_scope_invalid')
        selection = (_asset(feed, job),)
    # A finite checkpoint is sufficient for the graph. The SDK offers full diagnostics.
    state = {key: head[key] for key in ('feed', 'sequence', 'day', 'issue', 'status') if key in head}
    query = {'page': page}
    if key == 'regular' and head.get('anchor'):
        query['anchor'] = head['anchor'][0]
    return {'state': dict(state, window=key, page=page), 'baseline': head.get('day', ''),
            'query': query, 'selection': AssetSelection(selection)}


def _day(assessment, entries, selection):
    day = assessment.candidate or ''
    expected = {(a.issue_id, a.asset_id) for a in entries if a.issue_id == day}
    actual = {(a.issue_id, a.asset_id) for a in selection}
    if day and (not expected or expected != actual or day != max(a.issue_id for a in entries)):
        raise StratboxValueError('publication.observation_scope_invalid')
    qualified = assessment.status in ('first_seen', 'changed', 'unchanged')
    regressed = 'publication.date_regressed' in assessment.findings
    primary = selection[0].metadata if selection else {}
    return dict(kind='date', day=day, qualified=qualified or regressed,
        title=primary.get('title', ''), topics=primary.get('topics', ()),
        count=primary.get('item_count', len(selection)), url=selection[0].locator if selection else '',
        reason='' if qualified else ','.join(assessment.findings)[:256],
        # The publisher calendar has already been checked by the scoped
        # assessor. Reject only a day beyond all possible local calendars here.
        today=(datetime.now(timezone.utc) + timedelta(hours=14)).date().isoformat())


def _page(listing, state):
    boundary, = listing.lineage
    if boundary['page'] != state['page']:
        raise StratboxValueError('publication.observation_scope_invalid')
    return dict(kind='page', window=state['window'], page=boundary['page'],
        rows=boundary['rows'], next_page=boundary['next_page'], review=boundary['review'],
        candidates=[dict(issue=a.issue_id, url=a.locator, title=a.metadata['title'],
            publication_date=a.metadata['publication_date'], period=a.metadata['period'],
            publication_time=a.metadata.get('publication_time', '')) for a in listing.entries])


def record(inputs, settings, context):
    feed = target_id(context.target)
    state, listing = inputs['state'], inputs['listing']
    observed = listing.observation
    if (not feed or state['feed'] != feed or observed is None or observed.source_ids != (feed,)
            or observed.access_state != 'observed' or observed.date_axis != 'publication_date'
            or any(a.source_id != feed for a in listing.entries)
            or any(context.accepted_input(key) is None for key in inputs)):
        raise StratboxValueError('publication.observation_scope_invalid')
    page = listing.lineage and isinstance(listing.lineage[0], Mapping) and 'rows' in listing.lineage[0]
    change = (_page(listing, state) if page else
              _day(inputs['assessment'], listing.entries, inputs['selection'].entries))
    change.update(feed=feed, sequence=state['sequence'], proof=observed.proof_identity,
                  run_id=context.run_id)
    provider = context.provider('lifecycle')
    intent = {'scope': provider.storage_scope(), 'digest': fingerprint(change)}
    identity = 'publication:' + fingerprint(intent)

    def commit():
        return {'status': 'confirmed', 'effect_id': identity,
                'decision': provider.record_publication(change)}

    receipt = context.effect('publication.record', identity, commit, resource=feed, intent=intent)
    if receipt.status != 'confirmed':
        raise StratboxValueError('evidence.commit_conflict')
    return {'decision': receipt.value['decision']}
