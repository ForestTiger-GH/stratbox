"""Limit publication feeds to their authored operations and exact HTTPS endpoints."""
from __future__ import annotations

import re
from urllib.parse import urlsplit

from stratbox.actions.model.domains import PublicationSpec
from stratbox.shared.data.materials.acquisition import RequestSpec
from stratbox.shared.errors import StratboxValueError


_INDEX = frozenset({
    'command.request.prepare', 'command.publication.scan', 'command.issue.select', 'command.source.assess',
})
_SHARED = _INDEX | {
    'command.material.fetch', 'command.publication.state.read', 'command.publication.record',
    'operation.source.check',
}
_WATCH = 'operation.publication.watch'
_COLLECT = 'operation.publication.collect'
_RENDER = 'operation.publication.render_readable'
_RENDER_COMMAND = 'command.publication.render_readable'
_ALLOWED = {
    'observation_only': _SHARED | {_WATCH},
    'readable_release': _SHARED | {_COLLECT, _RENDER, _RENDER_COMMAND},
}
_PUBLICATION_ACTIONS = {_WATCH, _COLLECT, _RENDER, _RENDER_COMMAND,
                        'command.publication.state.read', 'command.publication.record'}


def restricted_feeds(domains, *, group=None):
    """Select monitoring feeds by the domain that declares each publication."""
    for name in domains.list(group=group):
        domain = domains.domains[name]
        for feed in domain.common.get('publications', {}).values():
            if feed.purpose != 'data':
                yield feed


def allows_action(record, identifier):
    if isinstance(record, PublicationSpec) and record.purpose != 'data':
        return identifier in _ALLOWED[record.purpose]
    return identifier not in _PUBLICATION_ACTIONS


def validate_feed(feed):
    """The index, method owners and policy are one immutable declaration."""
    if feed.purpose == 'data':
        return
    release = feed.purpose == 'readable_release'
    endpoint = urlsplit(feed.index_url or '')
    landing = urlsplit(feed.landing_url or '')
    if (feed.delivery_mode != 'index' or feed.descriptor.delivery_mode != 'index'
            or endpoint.scheme != 'https' or not endpoint.hostname or endpoint.netloc != endpoint.hostname
            or not endpoint.path or endpoint.fragment or not feed.publisher_id
            or landing.scheme != 'https' or not landing.hostname or landing.netloc != landing.hostname
            or not feed.formats or not feed.id.startswith(feed.publisher_id + '.')
            or feed.commands.keys() != (_INDEX | ({_RENDER_COMMAND} if release else set()))
            or release != bool(feed.article_pattern) or not release and feed.page_pattern
            or getattr(feed.settings, 'discovery_page_limit', 0)
            or any(not allows_action(feed, item.operation) for item in feed.transition_bindings)):
        raise StratboxValueError('domain.invalid_publication_descriptor')
    for pattern in (feed.page_pattern, feed.article_pattern):
        if pattern:
            try:
                re.compile(pattern, re.ASCII)
            except (re.error, TypeError):
                raise StratboxValueError('domain.invalid_publication_descriptor') from None


def require_action(record, identifier, *, parent, inputs, parameters):
    """Check direct invocation and nested calls, including unbound generic fallbacks."""
    if not allows_action(record, identifier):
        raise StratboxValueError('definition.transition_unavailable', context={'subject': identifier})
    if not isinstance(record, PublicationSpec) or record.purpose == 'data':
        return
    if identifier == 'command.material.fetch':
        admitted = (parent in {'operation.source.check', _RENDER}
                    and 'retained' not in inputs and parameters.get('placement', 'buffered') == 'buffered')
    elif identifier == 'command.publication.record':
        admitted = parent in {_WATCH, _COLLECT}
    elif identifier == 'command.request.prepare':
        role = parameters.get('role', 'index')
        admitted = (role == 'index' or role == 'asset' and parent == _RENDER)
        admitted = admitted and 'url' not in parameters and parameters.get('method', 'GET') == 'GET'
    elif identifier == 'operation.source.check':
        admitted = (not inputs.keys() & {'material', 'retained', 'destination', 'location', 'cached_pages'}
                    and parameters.get('placement', 'buffered') == 'buffered'
                    and 'locator' not in inputs)
    else:
        admitted = True
    if not admitted:
        raise StratboxValueError('definition.transition_unavailable', context={'subject': identifier})


def _endpoint(feed, request):
    role = request.metadata.get('role')
    if role == 'index':
        if request.url == feed.index_url:
            return True
        return bool(feed.page_pattern and request.url.startswith(feed.index_url)
                    and re.fullmatch(feed.page_pattern, request.url[len(feed.index_url):], re.ASCII))
    if role == 'asset' and feed.purpose == 'readable_release':
        origin = 'https://' + urlsplit(feed.index_url).netloc
        issue = request.metadata.get('issue_id')
        return bool(request.metadata.get('asset_id') == 'main' and isinstance(issue, str)
                    and request.url == origin + '/' + issue
                    and re.fullmatch(feed.article_pattern, '/' + issue, re.ASCII))
    return False


def exact_destination(domains, target, request):
    """Return True for exact, redirect-free reads. Deny requests outside their feed."""
    if not isinstance(request, RequestSpec) or not isinstance(request.url, str):
        return False
    host = urlsplit(request.url).hostname
    feeds = tuple(restricted_feeds(domains))
    feed = next((f for f in feeds if f.id == target), None)
    if feed is None:
        if not any(request.source_id == f.id or host in {
                urlsplit(f.index_url).hostname, urlsplit(f.landing_url).hostname} for f in feeds):
            return False
    elif (request.source_id == feed.id and request.method == 'GET' and request.read_only
          and request.body is None and request.form is None and _endpoint(feed, request)):
        return True
    raise StratboxValueError('http.destination_forbidden')
