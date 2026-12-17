"""Select issues from live, supplied or previously observed publisher indexes."""
from dataclasses import replace
from pathlib import Path

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.materials.carriers import Material


def index_locator(definition):
    """Both a feed and a series can describe a shared publication index."""
    publication = getattr(definition, 'publication', getattr(definition, 'settings', definition))
    return (getattr(publication, 'locator', None) or getattr(publication, 'landing_url', None)
            or getattr(definition, 'landing_url', None))


def observed_publications(context, target, query, *, index=None, listing=None, pool=None):
    """Use the publisher's ordinary Actions with an exact local index snapshot."""
    if index is not None and listing is not None:
        raise ValueError('Supply either the source index or the publication listing.')
    box = context.box
    source_id = target if isinstance(target, str) else target.id
    snapshot = context.workspace / 'retained' / 'indexes' / f'{fingerprint(source_id)}.html'
    live = index is None and listing is None and context.mode in {'update', 'refresh'}
    shared = getattr(getattr(getattr(context, 'capture', None), 'space', None), '_index_pool', None)
    if pool is None:
        pool = shared
    definition = box.sources.source(source_id) if live and pool is not None else None
    locator = index_locator(definition)
    if locator and shared is not None and ('index_error', locator) in shared:
        raise shared['index_error', locator]
    if locator and locator in pool:
        index = pool[locator]
    elif locator and shared is not None and locator in shared:
        index = shared[locator]
    if not live and index is None and listing is None:
        if not snapshot.is_file():
            raise FileNotFoundError(f'No retained publication index for {source_id}. Run update first or supply an index.')
        index = snapshot
    if isinstance(index, (str, Path)):
        with context.invoke('command.material.read', inputs={'location': context.relative(index)}) as loaded:
            index = loaded.require().output('material')
    inputs = {'query': query}
    if index is not None:
        inputs['index'] = index
    if listing is not None:
        inputs['listing'] = listing
    with context.invoke('operation.source.check', target=target, inputs=inputs) as checked:
        checked.require()
        selection, report = checked.output('selection'), checked.output('report')
        listing = checked.output('listing')
        evidence = checked.output('evidence')
    if locator and isinstance(evidence, Material):
        pool[locator] = replace(evidence, source_id=None)
        if shared is not None:
            shared[locator] = pool[locator]
    if live and isinstance(evidence, Material) and listing.entries:
        destination = context.relative(snapshot)
        named = {'material': evidence, 'destination': destination}
        parameters = {'policy': 'create_only'}
        try:
            previous = context.store.inspect_file(destination).identity
        except FileNotFoundError:
            previous = None
        if previous is not None:
            named['expected_destination'] = previous
            parameters['policy'] = 'replace_if_matches'
        if previous != evidence.identity:
            with context.invoke('command.artifact.materialize', inputs=named, parameters=parameters) as retained:
                if retained.require().output('receipt').status != 'confirmed':
                    raise RuntimeError(f'Could not retain the publication index for {source_id}.')
    return selection, report, listing
