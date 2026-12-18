"""Select issues from live, supplied or previously observed publisher indexes."""
from pathlib import Path

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.materials.carriers import Material

from stratbox.sdk.space.acquisition.indexes import index_locator


def observed_publications(context, target, query, *, index=None, listing=None, pool=None):
    """Use the publisher's ordinary Actions with an exact local index snapshot."""
    if index is not None and listing is not None:
        raise ValueError('Supply either the source index or the publication listing.')
    box = context.box
    source_id = target if isinstance(target, str) else target.id
    snapshot = context.workspace / 'retained' / 'indexes' / f'{fingerprint(source_id)}.html'
    live = index is None and listing is None and context.mode in {'update', 'refresh'}
    shared = getattr(getattr(getattr(context, 'capture', None), 'space', None), '_index_pool', None)
    if shared is not None:
        pool = shared
    if not live and index is None and listing is None:
        if not snapshot.is_file():
            raise FileNotFoundError(f'No retained publication index for {source_id}. Run update first or supply an index.')
        index = snapshot
    if isinstance(index, (str, Path)):
        with context.invoke('command.material.read', inputs={'location': context.relative(index)}) as loaded:
            index = loaded.require().output('material')

    def check(inputs):
        with context.invoke('operation.source.check', target=target, inputs=inputs) as checked:
            checked.require()
            return {name: checked.output(name) for name in ('selection', 'report', 'listing', 'evidence')}

    if live and pool is not None:
        locator = index_locator(box.sources.source(source_id))
        result = pool.check(target, query, check, locator=locator)
    else:
        inputs = {'query': query}
        if index is not None:
            inputs['index'] = index
        if listing is not None:
            inputs['listing'] = listing
        result = check(inputs)
    selection, report = result['selection'], result['report']
    listing, evidence = result['listing'], result['evidence']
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
