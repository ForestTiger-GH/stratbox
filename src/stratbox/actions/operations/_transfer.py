"""One physical asset transfer, independent of how its locator was selected."""
from stratbox.actions.model import Call, OutputRef
from stratbox.shared.data.codecs.identity import fingerprint


def transfer_key(entry):
    """Match the exact attachment, even for equal bytes or a reordered listing."""
    return fingerprint(('asset', entry.source_id, entry.issue_id, entry.asset_id, entry.format, entry.locator))


def transfer(steps, prefix, request, *, destination=None, retained=None, streamed=False):
    """Return the carrier, current request, current evidence and required storage effect."""
    fetch = prefix + 'fetch'
    args = {'request': request}
    if retained is not None:
        args['retained'] = retained
    effect = None
    if destination is not None and streamed:
        steps.append(Call(fetch, 'command.material.receive', dict(args, destination=destination)))
        carrier = OutputRef(fetch, 'reference')
        effect = fetch
    else:
        placement = 'staged' if streamed else 'buffered'
        steps.append(Call(fetch, 'command.material.fetch', args, {'placement': placement}))
        carrier = OutputRef(fetch, 'material')
        if destination is not None:
            effect = prefix + 'commit'
            steps.append(Call(effect, 'command.artifact.commit', {
                'material': carrier, 'destination': destination}))
            carrier = OutputRef(effect, 'reference')
    return carrier, OutputRef(fetch, 'request'), OutputRef(fetch, 'evidence'), effect
