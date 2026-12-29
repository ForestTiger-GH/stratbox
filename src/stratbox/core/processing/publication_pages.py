"""Finite publisher windows, independent of document and delivery state."""
from datetime import date

from stratbox.shared.errors import StratboxValueError


def window(options):
    if not options:
        return 'regular'
    if set(options) != {'period_from', 'period_to'}:
        raise StratboxValueError('publication.observation_scope_invalid')
    start, stop = options['period_from'], options['period_to']
    try:
        for period in (start, stop):
            if date.fromisoformat(period + '-01').isoformat()[:7] != period:
                raise ValueError
        if start > stop:
            raise ValueError
    except (ValueError, TypeError):
        raise StratboxValueError('selection.invalid_date') from None
    return start + '/' + stop


def _candidate(head, item, notify):
    issue = item['issue']
    jobs = head.setdefault('jobs', {})
    old = jobs.get(issue)
    if old:
        if any(old[key] != item[key] for key in ('publication_date', 'period', 'title')):
            old.update(status='needs_review', reason='conflicting_card')
        return
    jobs[issue] = dict(item, status='pending', generation=0, notify=notify)


def advance(head, update):
    """Only move the regular frontier after a complete overlap or initial release."""
    key = update['window']
    regular = key == 'regular'
    initial = regular and not head.get('anchor')
    cursor_key = 'cursor' if regular else 'backfill'
    cursor = head.get(cursor_key, {})
    if cursor.get('window', key) != key:
        cursor = {}
    page = update['page']
    rows = update['rows']
    following = update['next_page']
    if not rows or page != cursor.get('page', 1) or following not in (None, page + 1):
        raise StratboxValueError('publication.observation_scope_invalid')
    top, bottom = rows[0], rows[-1]
    if (update['proof'] == cursor.get('last_proof') or top[1] > cursor.get('last_day', top[1])
            or top[0] == cursor.get('last_top')):
        head.pop(cursor_key, None)
        return 'coverage_incomplete', {'reason': 'unstable_pagination'}
    cursor.setdefault('start', list(top))
    # This is a bounded diagnostic sample, never an index of all news.
    reviews = head.setdefault('review', {})
    for issue, title in update['review']:
        if len(reviews) < 5 or issue in reviews:
            reviews[issue] = title[:160]
    candidates = update['candidates']
    if initial:
        candidates = sorted(candidates, key=lambda a: (a['publication_date'], a['publication_time']),
                            reverse=True)[:1]
    elif regular:
        # The overlap proves continuity. It must not import older news on the
        # first refresh after a silent bootstrap.
        candidates = [i for i in candidates if i['publication_date'] >= head['anchor'][1]]
    if not regular:
        start, stop = key.split('/')
        candidates = [i for i in candidates if start <= i['period'] <= stop]
    for item in candidates:
        _candidate(head, item, regular and not initial)
    if initial:
        complete = bool(candidates)
    elif regular:
        anchor, day = head['anchor']
        cursor['overlap'] = cursor.get('overlap', False) or any(row[0] == anchor for row in rows)
        complete = cursor['overlap'] and (bottom[1] < day or following is None)
    else:
        complete = bottom[1][:7] < start or following is None
    fields = {'page': page, 'candidates': len(candidates), 'complete': complete}
    if complete:
        if regular:
            head['anchor'] = cursor['start']
            head['successful_at'] = head['attempted_at']
        head.pop(cursor_key, None)
        return 'window_complete', fields
    if following is None:
        head.pop(cursor_key, None)
        return 'coverage_incomplete', dict(fields, reason='no_release_or_overlap')
    cursor.update(window=key, page=following, last_day=bottom[1],
                  last_top=top[0], last_proof=update['proof'])
    head[cursor_key] = cursor
    return 'window_pending', dict(fields, next_page=following)
