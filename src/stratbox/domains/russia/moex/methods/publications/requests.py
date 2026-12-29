"""Construct GETs from bounded positions or an exact selected exchange news ID."""
from collections.abc import Mapping
from datetime import date
import re

from stratbox.domains.russia.moex.common.publications import (
    ARTICLE_PATTERN, FEED, INDEX_URL, MAX_BYTES, ORIGIN, reporting_period,
)
from stratbox.shared.data.materials.acquisition import RequestSpec
from stratbox.shared.data.publications import AssetSelection, PublicationAsset
from stratbox.shared.errors import StratboxValueError


def index_url(page):
    if type(page) is not int or not 1 <= page <= 999999:
        raise StratboxValueError('moex.request.invalid')
    return INDEX_URL + (f'?page={page}' if page != 1 else '')


def index_anchor(options):
    if 'anchor' not in options:
        return None
    issue = options['anchor']
    if not isinstance(issue, str) or not re.fullmatch(ARTICLE_PATTERN, '/' + issue):
        raise StratboxValueError('moex.request.invalid')
    return issue


def selected_asset(selection):
    if not isinstance(selection, AssetSelection) or len(selection.entries) != 1:
        raise StratboxValueError('moex.request.invalid')
    asset = selection.entries[0]
    if (not isinstance(asset, PublicationAsset) or asset.source_id != FEED
            or asset.asset_id != 'main' or asset.format != 'html'
            or not re.fullmatch(ARTICLE_PATTERN, '/' + asset.issue_id)
            or asset.locator != ORIGIN + '/' + asset.issue_id):
        raise StratboxValueError('moex.request.invalid')
    title = asset.metadata.get('title')
    period = reporting_period(title) if isinstance(title, str) else None
    day = asset.metadata.get('publication_date')
    try:
        if date.fromisoformat(day).isoformat() != day:
            raise ValueError
    except (ValueError, TypeError):
        raise StratboxValueError('moex.request.invalid') from None
    if not period or period != asset.metadata.get('period'):
        raise StratboxValueError('moex.request.invalid')
    return asset


def prepare_request(inputs, settings, context):
    parameters = getattr(context, 'parameters', {})
    role = parameters.get('role', 'index')
    query = inputs.get('query')
    options = query if isinstance(query, Mapping) else {}
    if (inputs.get('locator') is not None or 'url' in parameters
            or parameters.get('method', 'GET') != 'GET'
            or {'url', 'locator', 'method', 'role'} & options.keys()):
        raise StratboxValueError('moex.request.invalid')
    metadata = {'publisher_id': 'moex', 'role': role, 'format': 'html'}
    if role == 'asset' and not {'page', 'anchor'} & options.keys():
        asset = selected_asset(inputs.get('selection'))
        url = asset.locator
        metadata.update(issue_id=asset.issue_id, asset_id='main')
    elif role == 'index' and inputs.get('selection') is None:
        page = options.get('page', 1)
        url = index_url(page)
        metadata.update(page=page)
        anchor = index_anchor(options)
        if anchor:
            metadata['anchor'] = anchor
    else:
        raise StratboxValueError('moex.request.invalid')
    return {'request': RequestSpec(url, 'GET', headers={'accept': 'text/html,application/xhtml+xml'},
        max_bytes=MAX_BYTES, timeout=20, source_id=FEED, metadata=metadata)}
