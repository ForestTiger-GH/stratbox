"""Pure recipes owned by the adjacent action family."""
from stratbox.shared.errors import StratboxValueError
from dataclasses import replace
from pathlib import PurePosixPath
from urllib.parse import urlsplit
from stratbox.shared.data.assessment import Assessment, UpdateAssessment
from stratbox.shared.data.publications import PublicationAsset, PublicationListing
from stratbox.actions.model import Call, GraphBody, InputRef, MapCall, OutputRef
from stratbox.actions.commands._contracts import P, READABLE
from stratbox.actions.operations._transfer import transfer
from stratbox.actions.commands.material.fetch import DEFINITION as COMMAND_MATERIAL_FETCH


def _direct(definition, values, parameters, publication, descriptor):
    settings = getattr(publication, 'settings', None)
    locator = getattr(publication, 'locator', None) or getattr(settings, 'locator', None) or getattr(publication, 'landing_url', None)
    if locator is None:
        raise StratboxValueError('source.declared_locator_required')
    source_id = descriptor.source_id
    suffix = PurePosixPath(urlsplit(locator).path).suffix.lstrip('.').lower()
    fmt = suffix if suffix in descriptor.formats else next(iter(descriptor.formats)) if len(descriptor.formats) == 1 else 'unknown'
    asset = PublicationAsset(source_id, '', 'main', locator, fmt, {'discovery': 'declared_candidate'})
    listing = PublicationListing(descriptor.publisher_id, (asset,), Assessment(qualifications=frozenset({'declared_candidate', 'remote_listing_unobserved'})))
    from stratbox.shared.data.selection import select_publication_assets
    from stratbox.actions.plan import TemplateInput, ValueRef
    query = values.get('query')
    if not isinstance(query, (TemplateInput, ValueRef)):
        selected, report = select_publication_assets(listing, query, source_ids=(source_id,))
        if not selected.entries:
            outputs = {'assessment': UpdateAssessment('unknown', 'declared_candidate', ('source.selected_scope_empty', 'source.remote_unobserved'), evidence=report), 'evidence': listing, 'listing': listing, 'selection': OutputRef('select', 'selection'), 'report': OutputRef('select', 'report')}
            return replace(definition, outputs={**definition.outputs, 'evidence': P('listing', PublicationListing), 'listing': P('listing', PublicationListing), 'report': P('selection_report', required=False)}, body=GraphBody((Call('select', 'command.issue.select', {'listing': listing, 'query': InputRef('query')}),), outputs, required_completions=('select',)))
    steps = [Call('select', 'command.issue.select', {'listing': listing, 'query': InputRef('query')}), Call('request', 'command.request.prepare', {'locator': InputRef('locator'), 'query': InputRef('query')}, {'role': 'asset'})]
    effect = None
    if 'material' in values:
        carrier = InputRef('material')
        identify = {'material': carrier, 'inspection': OutputRef('inspect', 'inspection')}
    else:
        carrier, request, evidence, effect = transfer(
            steps, '', OutputRef('request', 'request'), retained=InputRef('retained'),
            destination=InputRef('destination') if 'destination' in values else None,
            streamed=parameters.get('placement') == 'staged')
        identify = {'material': carrier, 'request': request, 'evidence': evidence,
                    'inspection': OutputRef('inspect', 'inspection')}
    assess = {'evidence': OutputRef('identify', 'material'), 'baseline': InputRef('baseline'), 'query': InputRef('query')}
    if 'material' not in values:
        assess['acquisition_evidence'] = OutputRef('fetch', 'evidence')
    steps.extend((Call('inspect', 'command.material.inspect', {'material': carrier}), Call('identify', 'command.material.identify', identify), Call('assess', 'command.source.assess', assess)))
    outputs = {'assessment': OutputRef('assess', 'assessment'), 'evidence': OutputRef('identify', 'material'), 'material': OutputRef('identify', 'material'), 'listing': listing, 'selection': OutputRef('select', 'selection'), 'report': OutputRef('select', 'report')}
    if 'material' not in values:
        outputs['acquisition_evidence'] = evidence
    return replace(definition, outputs={**definition.outputs, 'evidence': READABLE, 'material': READABLE, 'listing': P('listing', PublicationListing), 'report': P('selection_report', required=False)}, body=GraphBody(tuple(steps), outputs, required_completions=('assess', 'identify', 'select'), required_effects=(effect,) if effect else ()))

def _content(definition, values, parameters):
    """Compare one observation. Its identified carrier is reusable by save and extraction."""
    steps = []
    effect = None
    if 'material' in values:
        material = InputRef('material')
        evidence = None
    else:
        steps.append(Call('request', 'command.request.prepare', {
            'locator': InputRef('locator'), 'query': InputRef('query')}, {'role': 'asset'}))
        carrier, request, evidence, effect = transfer(
            steps, '', OutputRef('request', 'request'), retained=InputRef('retained'),
            destination=InputRef('destination') if 'destination' in values else None,
            streamed=parameters.get('placement') == 'staged')
        steps.extend((
            Call('inspect', 'command.material.inspect', {'material': carrier}),
            Call('identify', 'command.material.identify', {
                'asset': InputRef('locator'), 'material': carrier, 'request': request,
                'evidence': evidence, 'inspection': OutputRef('inspect', 'inspection')})))
        material = OutputRef('identify', 'material')
    args = {'evidence': material, 'baseline': InputRef('baseline'), 'query': InputRef('query')}
    outputs = {'assessment': OutputRef('assess', 'assessment'), 'evidence': material,
               'material': material}
    if evidence is not None:
        args['acquisition_evidence'] = evidence
        outputs['acquisition_evidence'] = evidence
    steps.append(Call('assess', 'command.source.assess', args))
    return replace(definition, outputs={**definition.outputs, 'material': READABLE, 'evidence': READABLE},
        body=GraphBody(tuple(steps), outputs, required_completions=('assess',),
                       required_effects=(effect,) if effect else ()))


def source(definition, values, parameters, record, catalog=None):

    definition = replace(definition, inputs={**definition.inputs, 'index': P('index', required=False), 'listing': P('listing', required=False), 'location': P('location', required=False), 'material': replace(READABLE, required=False), 'retained': COMMAND_MATERIAL_FETCH.inputs['retained']})
    publication = getattr(record, 'publication', record)
    descriptor = getattr(publication, 'descriptor', None)
    if descriptor is not None and descriptor.delivery_mode == 'fixed_url' and (not {'index', 'listing', 'location'} & values.keys()):
        return _direct(definition, values, parameters, publication, descriptor)
    if not {'listing', 'index', 'location'} & values.keys() and (
            'material' in values or isinstance(values.get('locator'), PublicationAsset)):
        return _content(definition, values, parameters)
    steps = []
    if 'listing' in values:
        listing = InputRef('listing')
        evidence = InputRef('listing')
    else:
        if 'index' in values:
            index = InputRef('index')
        elif 'location' in values:
            steps.append(Call('list', 'command.material.list', {'location': InputRef('location'), 'query': InputRef('query')}))
            index = OutputRef('list', 'inventory')
        else:
            steps.extend((Call('request', 'command.request.prepare', {'locator': InputRef('locator'), 'query': InputRef('query')}, {'role': 'index'}), Call('fetch', 'command.material.fetch', {'request': OutputRef('request', 'request')}, {'placement': 'buffered'})))
            index = OutputRef('fetch', 'material')
        budget = getattr(getattr(publication, 'settings', None), 'discovery_page_limit', 0)
        scan = {'index': index}
        if budget:
            scan['query'] = InputRef('query')
            if 'cached_pages' in values:
                scan['pages'] = InputRef('cached_pages')
        steps.append(Call('scan', 'command.publication.scan', scan))
        listing = OutputRef('scan', 'listing')
        if budget and ('index' not in values or 'cached_pages' in values) and 'location' not in values:
            # One bounded layer. Next-page candidates never trigger recursive fetches.
            steps.append(MapCall('cards', 'command.material.fetch',
                OutputRef('scan', 'listing', path='next_pages'), item_input='request',
                parameters={'placement': 'buffered'}, max_items=budget, window=4,
                completion='eligible_subset', output_port='material'))
            steps.append(Call('merge', 'command.publication.scan', {
                **scan, 'prior': listing, 'pages': OutputRef('cards', 'items')}))
            listing = OutputRef('merge', 'listing')
        evidence = index
    steps.extend((Call('select', 'command.issue.select', {'listing': listing, 'query': InputRef('query')}), Call('assess', 'command.source.assess', {'evidence': listing, 'baseline': InputRef('baseline'), 'query': InputRef('query')})))
    compact = getattr(descriptor, 'purpose', 'data') in {'observation_only', 'readable_release'}
    if compact:
        evidence = listing
    outputs = {'assessment': OutputRef('assess', 'assessment'), 'evidence': evidence, 'listing': listing,
               'selection': OutputRef('select', 'selection'), 'report': OutputRef('select', 'report')}
    if any(step.step_id == 'cards' for step in steps):
        outputs['pages'] = OutputRef('cards', 'items')
    return replace(definition, outputs={**definition.outputs,
        'evidence': P('listing' if compact or 'listing' in values else 'inventory' if 'location' in values else 'material'),
        'listing': P('listing', PublicationListing), 'report': P('selection_report', required=False)},
        body=GraphBody(tuple(steps), outputs, required_completions=('assess',)))
